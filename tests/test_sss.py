import copy
import http.client
import json
import os
from pathlib import Path
import shutil
import signal
import stat
import sys
import tempfile
import threading
import subprocess
import unittest
from unittest.mock import patch
import contextlib
import io

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'files'))
import generate
import recover


def config():
    return {
        'settings': {
            'konfiguration_bestaetigt': True,
            'master': {'threshold': 3, 'shares': 10},
            'infra': {'threshold': 2, 'shares': 6},
            'kontakt': 'Testkontakt',
            'datenorte': 'Offline-USB',
            'master_anlass': 'Dauerhafter Ausfall',
            'infra_anlass': 'IT-Notfall',
        },
        'people': [
            {
                'id': f'p{i}',
                'vorname': f'Test{i}',
                'nachname': 'Testperson',
                'master_id': i,
                'infra_id': i if i <= 6 else False,
            }
            for i in range(1, 11)
        ],
    }


class Configuration(unittest.TestCase):
    def test_second_factor_prompt_normalizes_totp_and_preserves_password(self):
        with (
            patch('builtins.input', return_value='1'),
            patch('getpass.getpass', side_effect=['jbsw y3dp ehpk3pxp', 'JBSWY3DPEHPK3PXP']),
            contextlib.redirect_stdout(io.StringIO()) as output,
        ):
            bundle = generate.prompt_second_factor(' slash / password ')
        self.assertEqual(bundle['password'], ' slash / password ')
        self.assertEqual(bundle['second_factor'], 'JBSWY3DPEHPK3PXP')
        self.assertNotIn(bundle['second_factor'], output.getvalue())
        with (
            patch('builtins.input', return_value='2'),
            patch('getpass.getpass', side_effect=['code-one', 'code-two']),
            contextlib.redirect_stdout(io.StringIO()),
            self.assertRaises(ValueError),
        ):
            generate.prompt_second_factor('password')

    def test_bundle_rejects_unsupported_or_invalid_factor(self):
        for kind, value in [
            ('api_secret', 'example'),
            ('totp', '123456'),
            ('totp', 'otpauth://example'),
            ('recovery_code', ''),
            ('recovery_code', 'x' * 129),
        ]:
            with self.subTest(kind=kind, value=value), self.assertRaises(ValueError):
                recover.validate_bundle({'password': 'pw', 'second_factor_type': kind, 'second_factor': value})

    def test_incomplete_and_mixed_bundle_envelopes_are_rejected(self):
        run = 'a' * 32
        first = recover.encode(run, 'master', 3, 10, '01-' + 'a' * 16 + '~01-' + 'b' * 16, 'SSS2')
        second = recover.encode(run, 'master', 3, 10, '02-' + 'a' * 16, 'SSS2')
        third = recover.encode(run, 'master', 3, 10, '03-' + 'a' * 16, 'SSS1')
        with self.assertRaises(ValueError):
            recover.combine([first, second, third])
        wrong_index = recover.encode(run, 'master', 3, 10, '01-' + 'a' * 16 + '~02-' + 'b' * 16, 'SSS2')
        with self.assertRaises(ValueError):
            recover.parse(wrong_index)

    def test_assignments(self):
        good = config()
        generate.validate(good)
        for value in (True, 0, 11, '1', None, 2):
            bad = copy.deepcopy(good)
            bad['people'][0]['master_id'] = value
            with self.subTest(value=value), self.assertRaises(ValueError):
                generate.validate(bad)

    def test_placeholders_and_paths(self):
        for key, value in [('id', '../../secret'), ('vorname', 'Beispiel01')]:
            bad = config()
            bad['people'][0][key] = value
            with self.assertRaises(ValueError):
                generate.validate(bad)

    def test_personal_document_has_only_assigned_shares(self):
        cfg = config()
        shares = {'master': [f'MASTER_{i}' for i in range(10)], 'infra': [f'INFRA_{i}' for i in range(6)]}
        text = generate.document(cfg['people'][6], cfg['settings'], 'a' * 32, shares)
        self.assertIn('MASTER_6', text)
        self.assertNotIn('MASTER_5', text)
        self.assertNotIn('INFRA_', text)
        self.assertIn('&lt;script&gt;', generate.render_html('<script>'))

    def test_checksum_and_mixed_sets(self):
        first = recover.encode('a' * 32, 'infra', 2, 6, '1-' + 'a' * 16)
        second = recover.encode('b' * 32, 'infra', 2, 6, '2-' + 'b' * 16)
        with self.assertRaises(ValueError):
            recover.parse(first[:-1] + ('0' if first[-1] != '0' else '1'))
        with self.assertRaises(ValueError):
            recover.combine([first, second])
        with self.assertRaises(ValueError):
            recover.combine([first, first])


class PlaintextOutput(unittest.TestCase):
    """Synthetic shares only. BASE always points to a temporary directory."""

    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        base = Path(temporary.name)
        self.output = base / 'ausgaben'
        self.output.mkdir(mode=0o700)
        self.console = io.StringIO()
        for manager in (patch.object(generate, 'BASE', base), contextlib.redirect_stdout(self.console)):
            manager.__enter__()
            self.addCleanup(manager.__exit__, None, None, None)

    def run_generate(self, *answers, **replacements):
        def fake_split(secret, run, kind, scheme):
            return [f'{kind}-synthetic-{i}' for i in range(scheme['shares'])]

        mocks = {'split': fake_split, 'require_private_terminal': lambda: None, **replacements}
        with (
            patch.multiple(generate, **mocks),
            patch.object(generate.shutil, 'which', return_value='/synthetic/ssss'),
            patch('builtins.input', side_effect=['GENERATE', '0', *answers]) as self.input,
            patch('getpass.getpass', side_effect=['one', 'one', 'two', 'two']) as self.getpass,
        ):
            generate.generate(config())

    def test_collision_preserves_existing_set(self):
        destination = self.output / ('a' * 32)
        destination.mkdir(mode=0o700)
        letter = destination / 'p1.txt'
        letter.write_text('existing')
        with self.assertRaises(FileExistsError):
            generate.deliver(destination.name, {'p1.txt': 'replacement'})
        self.assertEqual(letter.read_text(), 'existing')

    def trace(self, fail=None, error=OSError):
        """Record the commit order and optionally fail at one step (before:step or after:step)."""
        events = []
        real = {name: getattr(os, name) for name in ('fsync', 'rename')}
        unlink = Path.unlink

        def step(name, action):
            events.append(name)
            if fail == 'before:' + name:
                raise error('synthetic')
            action()
            if fail == 'after:' + name:
                raise error('synthetic')

        def fsync(fd):
            info = os.fstat(fd)
            name = 'file'
            if stat.S_ISDIR(info.st_mode):
                name = 'parent' if info.st_ino == self.output.stat().st_ino else 'set'
            name += str(sum(event.startswith(name) for event in events) + 1)
            step(name, lambda: real['fsync'](fd))

        def remove(path, missing_ok=False):
            if path.name == 'UNVOLLSTAENDIG':
                step('marker', lambda: unlink(path))
            else:
                unlink(path, missing_ok=missing_ok)

        def rename(source, target):
            step('rename', lambda: real['rename'](source, target))

        @contextlib.contextmanager
        def patched():
            with (
                patch.object(generate.os, 'fsync', fsync),
                patch.object(generate.os, 'rename', rename),
                patch.object(generate.Path, 'unlink', remove),
            ):
                yield

        return patched(), events

    def test_set_is_released_only_after_a_durable_commit(self):
        manager, events = self.trace()
        seen = []

        def export(prompt):
            seen.extend(events)
            self.assertIn('Created: ', self.console.getvalue())
            (directory,) = self.output.iterdir()
            self.assertEqual({path.name for path in directory.iterdir()}, {'p1.txt', 'p1.html', 'manifest.json'})
            return 'EXPORTED'

        with manager, patch('builtins.input', side_effect=export):
            generate.deliver('a' * 32, {'p1.txt': 'synthetic', 'p1.html': 'synthetic', 'manifest.json': '{}'})
        expected = 'file1 set1 parent1 file2 file3 file4 set2 marker set3 rename parent2'
        self.assertEqual(seen, expected.split())

    def test_failure_at_every_commit_step_releases_nothing(self):
        steps = ('file1', 'set1', 'parent1', 'file2', 'file3', 'set2', 'marker', 'set3', 'rename', 'parent2')
        for step in steps:
            for moment in ('before:', 'after:'):
                for error in (OSError, KeyboardInterrupt):
                    manager, events = self.trace(moment + step, error)
                    with (
                        self.subTest(step=step, moment=moment, error=error),
                        manager,
                        patch('builtins.input') as prompt,
                        self.assertRaises(error),
                    ):
                        generate.deliver('a' * 32, {'p1.txt': 'synthetic', 'manifest.json': '{}'})
                    self.assertIn(step, events)
                    prompt.assert_not_called()
                    self.assertNotIn('Created', self.console.getvalue())
                    self.assertEqual(list(self.output.iterdir()), [])

    def test_killed_process_never_leaves_a_partial_set_under_the_final_name(self):
        names = {'p1.txt', 'manifest.json'}
        for step in ('file2', 'set2', 'marker', 'set3', 'rename', 'parent2'):
            manager, _ = self.trace('before:' + step)
            # SIGKILL runs no cleanup: suppress the deletion to inspect what remains.
            with manager, patch.object(generate, 'remove_set'), self.assertRaises(OSError):
                generate.deliver('a' * 32, {'p1.txt': 'synthetic', 'manifest.json': '{}'})
            (directory,) = self.output.iterdir()
            if step == 'parent2':
                self.assertEqual(directory.name, 'a' * 32)
                self.assertEqual({path.name for path in directory.iterdir()}, names)
            else:
                self.assertEqual(directory.name, '.work-' + 'a' * 32)
            with self.assertRaisesRegex(ValueError, '--cleanup'):
                self.run_generate('EXPORTED')
            with (
                patch.object(generate, 'require_private_terminal'),
                patch('builtins.input', return_value='DELETE'),
            ):
                generate.cleanup()
            self.assertEqual(list(self.output.iterdir()), [])

    def test_set_appearing_before_the_rename_is_preserved(self):
        destination = self.output / ('a' * 32)
        original = generate.verify_set

        def verify(directory, files):
            original(directory, files)
            destination.mkdir()

        with patch.object(generate, 'verify_set', verify), self.assertRaises(FileExistsError):
            generate.deliver(destination.name, {'p1.txt': 'synthetic'})
        self.assertEqual(list(self.output.iterdir()), [destination])

    def test_damaged_or_incomplete_written_set_is_rejected(self):
        original = generate.write_private

        def damaged(path, content):
            if path.name == 'p1.txt':
                content = content[:-1]
            original(path, content)

        def missing(path, content):
            if path.name != 'p1.txt':
                original(path, content)

        for writer in (damaged, missing):
            with patch.object(generate, 'write_private', writer), self.assertRaises(OSError):
                generate.deliver('a' * 32, {'p1.txt': 'synthetic', 'manifest.json': '{}'})
            self.assertEqual(list(self.output.iterdir()), [])
        self.assertNotIn('Created', self.console.getvalue())

    def test_private_modes_and_deletion_after_confirmed_export(self):
        seen = []

        def export(prompt):
            (directory,) = self.output.iterdir()
            files = {path.name: stat.S_IMODE(path.stat().st_mode) for path in directory.iterdir()}
            seen.append((stat.S_IMODE(directory.stat().st_mode), files))
            return 'yes' if len(seen) == 1 else 'EXPORTED'

        old_umask = os.umask(0)
        try:
            with patch('builtins.input', side_effect=export):
                generate.deliver('a' * 32, {'p1.txt': 'synthetic', 'manifest.json': '{}'})
        finally:
            os.umask(old_umask)
        # An unclear answer keeps the files available; only the confirmation deletes them.
        self.assertEqual(seen, [(0o700, {'p1.txt': 0o600, 'manifest.json': 0o600})] * 2)
        self.assertEqual(list(self.output.iterdir()), [])

    def test_complete_generation_leaves_nothing_and_prints_no_shares(self):
        self.run_generate('EXPORTED')
        self.assertEqual(list(self.output.iterdir()), [])
        self.assertIn('was deleted', self.console.getvalue())
        self.assertNotIn('synthetic-', self.console.getvalue())

    def test_failures_and_cancellation_delete_the_set(self):
        for error in (KeyboardInterrupt, EOFError, OSError):
            with self.subTest(error=error), self.assertRaises(error):
                self.run_generate(error)
            self.assertEqual(list(self.output.iterdir()), [])
        original, calls = generate.write_private, []

        def disk_full(path, content):
            calls.append(path)
            if len(calls) == 4:
                raise OSError('synthetic disk full')
            original(path, content)

        with self.assertRaises(OSError):
            self.run_generate(write_private=disk_full)
        self.assertEqual(len(calls), 4)
        self.assertEqual(list(self.output.iterdir()), [])

    def test_signals_delete_the_set_and_restore_handlers(self):
        for number in generate.STOP_SIGNALS:
            before = signal.getsignal(number)

            def send(prompt, number=number):
                self.assertTrue(any(self.output.iterdir()))
                os.kill(os.getpid(), number)
                return 'EXPORTED'

            with (
                self.subTest(number=number),
                patch('builtins.input', side_effect=send),
                self.assertRaises(KeyboardInterrupt),
            ):
                generate.deliver('a' * 32, {'p1.txt': 'synthetic'})
            self.assertEqual(list(self.output.iterdir()), [])
            self.assertEqual(signal.getsignal(number), before)

    def test_failed_deletion_is_reported_as_an_error(self):
        with (
            patch.object(generate.shutil, 'rmtree', side_effect=PermissionError),
            self.assertRaisesRegex(generate.CleanupError, 'may remain'),
        ):
            self.run_generate('EXPORTED')
        self.assertNotIn('was deleted', self.console.getvalue())

    def test_old_python_stops_before_prompts_and_output(self):
        for version in ((3, 9, 2), (3, 10, 12)):
            with (
                self.subTest(version=version),
                patch.object(generate.sys, 'version_info', version),
                self.assertRaisesRegex(ValueError, 'Python 3.11'),
            ):
                self.run_generate('EXPORTED')
            self.input.assert_not_called()
            self.getpass.assert_not_called()
            self.assertEqual(list(self.output.iterdir()), [])
        generate.check_python((3, 11, 0))

    def test_rendering_failure_happens_before_output(self):
        def fail(*args):
            self.assertEqual(list(self.output.iterdir()), [])
            raise ValueError('synthetic')

        with self.assertRaises(ValueError), patch.object(generate, 'deliver') as deliver:
            self.run_generate(render_html=fail)
        deliver.assert_not_called()

    def test_leftovers_block_generation_and_cleanup_requires_confirmation(self):
        old = self.output / ('b' * 32)
        old.mkdir()
        (old / 'p1.txt').write_text('synthetic')
        outside = generate.BASE / 'outside'
        outside.mkdir()
        (outside / 'keep').write_text('synthetic')
        link = self.output / ('c' * 32)
        link.symlink_to(outside)
        with self.assertRaisesRegex(ValueError, '--cleanup'):
            self.run_generate('EXPORTED')
        self.getpass.assert_not_called()
        with patch.object(generate, 'require_private_terminal'):
            with patch('builtins.input', return_value='no'), self.assertRaises(ValueError):
                generate.cleanup()
            self.assertTrue((old / 'p1.txt').exists())
            # Unknown entries and symlinks are reported, never followed or deleted.
            with patch('builtins.input', return_value='DELETE'), self.assertRaisesRegex(ValueError, 'manually'):
                generate.cleanup()
            self.assertFalse(old.exists())
            self.assertTrue((outside / 'keep').exists())
            link.unlink()
            generate.cleanup()


@unittest.skipUnless(
    shutil.which('ssss-split') and shutil.which('ssss-combine'), 'requires ssss-split and ssss-combine'
)
class RealSSSS(unittest.TestCase):
    def test_bundles_all_default_master_quorums(self):
        for factor_type, password, factor in [
            ('totp', '  ü / password " \\ 🔑 ' * 3, 'JBSWY3DPEHPK3PXP'),
            ('recovery_code', '"' * 127, '\\' * 128),
        ]:
            bundle = {'password': password, 'second_factor_type': factor_type, 'second_factor': factor}
            shares = generate.split_bundle(bundle, 'd' * 32, {'threshold': 3, 'shares': 10})
            self.assertTrue(all(s.startswith('SSS2|') for s in shares))
            self.assertIn('~', shares[0])
            self.assertEqual(recover.combine(shares[-3:], kind='master'), bundle)
            with self.assertRaises(ValueError):
                recover.combine(shares[:2])
            with self.assertRaises(ValueError):
                recover.combine(shares[:3], kind='infra')

    def test_service_stops_when_launcher_disconnects(self):
        process = subprocess.Popen(
            [sys.executable, str(Path(recover.__file__)), '--web', '--stop-on-stdin-close'],
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
        )
        try:
            # Drain output with communicate; closing stdin models the Windows starter exiting.
            stdout, stderr = process.communicate(timeout=10)
            self.assertEqual(process.returncode, 0, stderr)
            self.assertIn('http://127.0.0.1:', stdout)
        finally:
            if process.poll() is None:
                process.kill()
                process.communicate()

    def test_roundtrip_all_default_quorums(self):
        for kind, scheme in config()['settings'].items():
            if kind not in ('master', 'infra'):
                continue
            secret = "  Test-'\"-$()-Grüße-🔑  "
            shares = generate.split(secret, 'a' * 32, kind, scheme)
            self.assertEqual(recover.combine(shares[-scheme['threshold'] :]), secret)
            self.assertEqual(recover.combine(shares[: scheme['threshold']], kind=kind), secret)
            with self.assertRaises(ValueError):
                recover.combine(shares[: scheme['threshold']], kind='master' if kind == 'infra' else 'infra')
            self.assertEqual(
                recover.combine(
                    ['\n'.join(s[i : i + 40] for i in range(0, len(s), 40)) for s in shares[: scheme['threshold']]]
                ),
                secret,
            )
            with self.assertRaises(ValueError):
                recover.combine(shares[: scheme['threshold'] - 1])

    def test_lengths(self):
        for secret in ('x', 'x' * 127):
            shares = generate.split(secret, 'b' * 32, 'infra', {'threshold': 2, 'shares': 3})
            self.assertEqual(recover.combine(shares[:2]), secret)
        for secret in ('', 'x' * 128, 'abc\n', '\0abc'):
            with self.assertRaises(ValueError):
                generate.split(secret, 'b' * 32, 'infra', {'threshold': 2, 'shares': 3})

    def test_web_loopback_and_origin(self):
        server, url = recover.create_server()
        thread = threading.Thread(target=server.serve_forever, daemon=True)
        thread.start()
        from urllib.parse import urlsplit

        parsed = urlsplit(url)
        connection = http.client.HTTPConnection(parsed.hostname, parsed.port, timeout=10)
        try:
            connection.request('GET', parsed.path)
            response = connection.getresponse()
            self.assertEqual(response.status, 200)
            self.assertEqual(response.getheader('Cache-Control'), 'no-store')
            self.assertIn(b'Passwort wiederherstellen', response.read())
            shares = generate.split('Web-Test-ä', 'c' * 32, 'infra', {'threshold': 2, 'shares': 3})
            body = json.dumps({'shares': shares[:2], 'kind': 'infra'})
            connection.request(
                'POST',
                parsed.path + 'combine',
                body,
                {'Content-Type': 'application/json', 'Origin': 'https://example.org'},
            )
            response = connection.getresponse()
            self.assertEqual(response.status, 403)
            response.read()
            connection.request(
                'POST',
                parsed.path + 'combine',
                body,
                {'Content-Type': 'application/json', 'Origin': f'http://{parsed.netloc}'},
            )
            response = connection.getresponse()
            self.assertEqual(response.status, 200)
            self.assertEqual(json.loads(response.read())['secret'], 'Web-Test-ä')
            connection.request(
                'POST',
                parsed.path + 'combine',
                json.dumps({'shares': shares[:2], 'kind': 'master'}),
                {'Content-Type': 'application/json', 'Origin': f'http://{parsed.netloc}'},
            )
            response = connection.getresponse()
            self.assertEqual(response.status, 400)
            self.assertIn('selection', json.loads(response.read())['error'])
            bundle = {'password': 'master / "ü"', 'second_factor_type': 'totp', 'second_factor': 'JBSWY3DPEHPK3PXP'}
            master = generate.split_bundle(bundle, 'e' * 32, {'threshold': 3, 'shares': 4})
            connection.request(
                'POST',
                parsed.path + 'combine',
                json.dumps({'shares': master[:3], 'kind': 'master'}),
                {'Content-Type': 'application/json', 'Origin': f'http://{parsed.netloc}'},
            )
            response = connection.getresponse()
            self.assertEqual(response.status, 200)
            self.assertEqual(
                json.loads(response.read()),
                {'secret': bundle['password'], 'second_factor_type': 'totp', 'second_factor': bundle['second_factor']},
            )
        finally:
            connection.close()
            server.shutdown()
            server.server_close()
            thread.join()


if __name__ == '__main__':
    unittest.main()
