"""Kit installation with synthetic settings. Unit tests never touch /root."""

import contextlib
import copy
import io
import json
import os
from pathlib import Path
import pty
import re
import select
import shutil
import stat
import subprocess
import sys
import tempfile
import time
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'files'))
import generate  # noqa: E402 - Load the checkout-local test fixture.
import install_kit  # noqa: E402 - Load the checkout-local test fixture.

MARKER = 'PRIVATE-MARKER'


def english():
    settings = {
        'confirmed': True,
        'language': 'en',
        'master': {'threshold': 2, 'shares': 3},
        'infra': {'threshold': 2, 'shares': 3},
        'contact': MARKER,
        'locations': 'Test storage',
        'master_purpose': 'First test',
        'infra_purpose': 'Second test',
    }
    people = [
        {'id': f'p{i}', 'first_name': f'Test{i}', 'last_name': 'Fixture', 'master_id': i, 'infra_id': i}
        for i in range(1, 4)
    ]
    return {'settings': settings, 'people': people, 'language': 'en'}


def german():
    data = english()
    data['settings']['language'] = data['language'] = 'de'
    return data


def legacy():
    """Field names from before language selection."""
    data = english()
    names = {
        'confirmed': 'konfiguration_bestaetigt',
        'contact': 'kontakt',
        'locations': 'datenorte',
        'master_purpose': 'master_anlass',
        'infra_purpose': 'infra_anlass',
    }
    data['settings'] = {names.get(key, key): value for key, value in data['settings'].items() if key != 'language'}
    for person in data['people']:
        person['vorname'], person['nachname'] = person.pop('first_name'), person.pop('last_name')
    data['language'] = 'de'
    return data


def invalid_settings():
    def change(path, value):
        data = english()
        target = data
        for key in path[:-1]:
            target = target[key]
        target[path[-1]] = value
        return data

    missing = english()
    del missing['people'][0]['id']
    yield 'quorum', change(('settings', 'master', 'threshold'), 4)
    yield 'duplicate id', change(('people', 1, 'id'), 'p1')
    yield 'duplicate share', change(('people', 1, 'master_id'), 1)
    yield 'missing share', change(('people', 2, 'infra_id'), False)
    yield 'missing id', missing
    yield 'alias conflict', change(('settings', 'kontakt'), 'different')
    yield 'unconfirmed', change(('settings', 'confirmed'), False)


def snapshot(root):
    result = {}
    for path in sorted(root.rglob('*')):
        info = path.lstat()
        content = path.read_bytes() if stat.S_ISREG(info.st_mode) else None
        result[path.relative_to(root).as_posix()] = (info.st_mode, info.st_ino, info.st_mtime_ns, content)
    return result


class KitInstallation(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name)
        self.base = self.root / 'rescue/SSS'
        for manager in (
            patch.object(install_kit, 'BASE', self.base),
            patch.object(install_kit, 'STAGING_PARENT', self.root),
        ):
            manager.__enter__()
            self.addCleanup(manager.__exit__, None, None, None)

    def files(self, data):
        return install_kit.candidate_files(ROOT, data)

    def test_valid_configurations_install_identical_bytes_and_are_idempotent(self):
        for data in (english(), german(), legacy()):
            with self.subTest(language=data['language']):
                files = self.files(data)
                self.assertTrue(install_kit.preview(files))
                self.assertTrue(install_kit.install(files))
                self.assertEqual(install_kit.installed_files(files), files)
                install_kit.run_validator(self.base, '--validate-file', str(self.base / 'config.json'))
                before = snapshot(self.root)
                self.assertFalse(install_kit.preview(files))
                self.assertFalse(install_kit.install(files))
                self.assertEqual(snapshot(self.root), before)
                guide = 'START-HERE.md' if data['language'] == 'en' else 'START-HIER.md'
                self.assertEqual((self.base / 'offline/START.md').read_bytes(), (ROOT / 'guides' / guide).read_bytes())
        self.assertEqual({p.name for p in self.base.iterdir()}, {'bin', 'offline', 'ausgaben', 'config.json'})

    def test_preview_of_first_installation_changes_nothing(self):
        self.assertTrue(install_kit.preview(self.files(english())))
        self.assertEqual(list(self.root.iterdir()), [])

    def test_invalid_settings_leave_the_installed_kit_and_output_untouched(self):
        for installed in (False, True):
            if installed:
                install_kit.install(self.files(english()))
                old = self.base / 'ausgaben' / ('a' * 32)
                old.mkdir(mode=0o700)
                (old / 'p1.txt').write_text('synthetic')
            before = snapshot(self.root)
            for name, data in invalid_settings():
                for action in (install_kit.preview, install_kit.install):
                    with (
                        self.subTest(name=name, installed=installed),
                        self.assertRaises(install_kit.InstallError) as caught,
                    ):
                        action(self.files(data))
                    self.assertNotIn(MARKER, str(caught.exception))
                    self.assertEqual(snapshot(self.root), before)

    def test_missing_empty_or_linked_source_stops_before_changes(self):
        install_kit.install(self.files(english()))
        before = snapshot(self.root)
        with tempfile.TemporaryDirectory() as temporary:
            source = Path(temporary)
            for name in ('files', 'guides'):
                shutil.copytree(ROOT / name, source / name)
            for name in ('files/recover.py', 'files/start-html.sh', 'guides/GUIDE.md'):
                path = source / name
                content = path.read_bytes()
                for variant in ('missing', 'empty', 'symlink'):
                    path.unlink()
                    if variant == 'empty':
                        path.write_bytes(b'')
                    elif variant == 'symlink':
                        path.symlink_to(ROOT / name)
                    with (
                        self.subTest(name=name, variant=variant),
                        self.assertRaisesRegex(install_kit.InstallError, Path(name).name),
                    ):
                        install_kit.candidate_files(source, english())
                    path.unlink(missing_ok=True)
                    path.write_bytes(content)
        self.assertEqual(snapshot(self.root), before)

    def test_incomplete_or_broken_candidate_is_rejected(self):
        files = self.files(english())
        broken = {**files, 'offline/recover.py': (0o700, b'raise RuntimeError("PRIVATE-MARKER")\n')}
        with self.assertRaises(install_kit.InstallError) as caught:
            install_kit.install(broken)
        self.assertNotIn(MARKER, str(caught.exception))
        incomplete = {name: entry for name, entry in files.items() if name != 'offline/recover.py'}
        with self.assertRaises(install_kit.InstallError):
            install_kit.install(incomplete)
        self.assertEqual(list(self.root.iterdir()), [])

    def failing_install(self, files, number, error):
        original, calls = install_kit.write_file, []

        def write(path, mode, content):
            installed = install_kit.BACKUP not in str(path) and '.sss-candidate-' not in str(path)
            if installed:
                calls.append(path)
                if len(calls) == number:
                    raise error
            original(path, mode, content)

        with patch.object(install_kit, 'write_file', write), self.assertRaises(install_kit.InstallError) as caught:
            install_kit.install(files)
        self.assertIn('previous kit is in place', str(caught.exception))

    def test_copy_failure_or_cancellation_restores_the_previous_kit(self):
        old = self.files(english())
        install_kit.install(old)
        (self.base / 'offline/operator-note.txt').write_text('keep')
        new = {name: (mode, content + b'\n') for name, (mode, content) in self.files(german()).items()}
        new['offline/language.txt'] = (0o600, b'de\n')
        for number in (1, 5, len(new)):
            for error in (OSError('synthetic disk full'), KeyboardInterrupt()):
                with self.subTest(number=number, error=type(error).__name__):
                    self.failing_install(new, number, error)
                    self.assertEqual(install_kit.installed_files(old), old)
                    self.assertFalse(list(self.base.glob('.setup-*')))
        self.assertEqual((self.base / 'offline/operator-note.txt').read_text(), 'keep')

    def test_failed_first_installation_leaves_no_partial_kit(self):
        files = self.files(english())
        self.failing_install(files, 4, OSError('synthetic'))
        self.assertEqual(list(self.root.iterdir()), [])

    def test_failed_final_validation_restores_the_previous_kit(self):
        old = self.files(english())
        install_kit.install(old)
        original = install_kit.run_validator

        def validator(root, *arguments):
            if root == self.base:
                raise install_kit.InstallError('synthetic')
            original(root, *arguments)

        with patch.object(install_kit, 'run_validator', validator), self.assertRaises(install_kit.InstallError):
            install_kit.install(self.files(german()))
        self.assertEqual(install_kit.installed_files(old), old)

    def test_interrupted_installation_is_restored_by_the_next_run(self):
        old = self.files(english())
        install_kit.install(old)
        # Model SIGKILL or power loss after the backup and one replaced file.
        install_kit.save_backup(install_kit.installed_files(old))
        install_kit.write_file(self.base / 'offline/recover.py', 0o700, b'partial')
        with patch.object(generate, 'BASE', self.base), self.assertRaisesRegex(ValueError, 'interrupted'):
            generate.generate(json.loads(old['config.json'][1]))
        self.assertTrue(install_kit.preview(old))
        self.assertTrue(install_kit.install(old))
        self.assertEqual(install_kit.installed_files(old), old)
        self.assertFalse(list(self.base.glob('.setup-*')))

    def test_failed_restore_keeps_the_backup_and_reports_it(self):
        old = self.files(english())
        install_kit.install(old)
        with (
            patch.object(install_kit, 'restore_backup', side_effect=OSError),
            patch.object(install_kit, 'run_validator', side_effect=[None, install_kit.InstallError('synthetic')]),
            self.assertRaisesRegex(install_kit.InstallError, 'restore failed'),
        ):
            install_kit.install(self.files(german()))
        self.assertTrue((self.base / install_kit.BACKUP / 'state.json').is_file())
        install_kit.install(old)
        self.assertEqual(install_kit.installed_files(old), old)

    def test_setup_and_generator_exclude_each_other(self):
        old = self.files(english())
        install_kit.install(old)
        before = snapshot(self.root)
        with patch.object(generate, 'BASE', self.base):
            with generate.kit_lock(), self.assertRaisesRegex(install_kit.InstallError, 'running'):
                install_kit.install(self.files(german()))
            self.assertEqual(snapshot(self.root), before)
            with install_kit.kit_lock(), self.assertRaisesRegex(ValueError, 'running'), generate.kit_lock():
                self.fail('lock was not exclusive')

    def test_unsafe_installed_paths_stop_before_changes(self):
        files = self.files(english())
        install_kit.install(files)
        target = self.base / 'offline/recover.py'
        outside = self.root / 'outside'
        outside.write_text('keep')
        target.unlink()
        target.symlink_to(outside)
        with self.assertRaises(install_kit.InstallError):
            install_kit.install(files)
        self.assertEqual(outside.read_text(), 'keep')
        self.assertTrue(target.is_symlink())

    def test_command_reports_no_private_values(self):
        bad = copy.deepcopy(english())
        bad['people'] = {MARKER: MARKER}
        errors = io.StringIO()
        with (
            patch.object(install_kit.os, 'geteuid', return_value=0),
            patch.object(sys, 'argv', ['install_kit.py', '--check']),
            patch.object(sys, 'stdin', io.StringIO(json.dumps(bad))),
            contextlib.redirect_stderr(errors),
            self.assertRaises(install_kit.InstallError) as caught,
        ):
            install_kit.main()
        self.assertNotIn(MARKER, errors.getvalue() + str(caught.exception))


@unittest.skipUnless(
    os.environ.get('SSS_DISPOSABLE_HOST') == '1' and os.geteuid() == 0, 'requires a disposable Debian container'
)
class DisposableHost(unittest.TestCase):
    """Runs the real playbook and generator. CI sets the variable only inside throwaway containers."""

    base = Path('/root/rescue/SSS')
    private = Path('/root/sss-config')

    def setUp(self):
        for path in (self.base.parent, self.private):
            if path.exists():
                self.fail(f'{path} already exists. Refusing to run outside a fresh container.')
            self.addCleanup(shutil.rmtree, path, ignore_errors=True)
        self.private.mkdir(mode=0o700)

    def configure(self, data):
        for name, content in (
            ('config.yml', {'sss': data['settings']}),
            ('trustees.yml', {'trustees': data['people']}),
        ):
            path = self.private / name
            path.write_text(json.dumps(content))
            path.chmod(0o600)

    def play(self, *arguments):
        result = subprocess.run(
            [
                'ansible-playbook', '-i', 'localhost,', '-c', 'local', '-e', 'ansible_become=false',
                str(ROOT / 'setup.yml'), *arguments,
            ],
            capture_output=True,
            text=True,
            cwd=ROOT,
        )  # fmt: skip
        output = result.stdout + result.stderr
        self.assertNotIn(MARKER, output)
        self.assertEqual(list(Path('/root').glob('.sss-candidate-*')), [])
        return result.returncode, output

    def test_playbook_and_generator(self):
        invalid = dict(invalid_settings())
        self.configure(invalid['quorum'])
        code, output = self.play()
        self.assertNotEqual(code, 0)
        self.assertIn('threshold', output)
        self.assertFalse(self.base.parent.exists())
        for number, data in enumerate((english(), german(), legacy())):
            self.configure(data)
            code, output = self.play('--check')
            self.assertEqual(code, 0, output)
            self.assertEqual(self.base.exists(), number > 0)
            code, output = self.play()
            self.assertEqual(code, 0, output)
            command = ['/usr/bin/python3', '-B', str(self.base / 'bin/generate.py'), '--validate']
            self.assertEqual(subprocess.run(command, capture_output=True).returncode, 0)
            before = snapshot(self.base)
            code, output = self.play()
            self.assertEqual(code, 0, output)
            self.assertRegex(output, r'changed=0\b')
            self.assertEqual(snapshot(self.base), before)
        for name, data in invalid.items():
            self.configure(data)
            with self.subTest(name=name):
                self.assertNotEqual(self.play()[0], 0)
                self.assertEqual(snapshot(self.base), before)
        self.configure(german())
        self.generate_and_export()

    def generate_and_export(self):
        pid, terminal = pty.fork()
        if pid == 0:
            os.execv('/usr/bin/python3', ['python3', '-B', str(self.base / 'bin/generate.py')])  # noqa: S606
        output = ''

        def answer(prompt, reply):
            nonlocal output
            deadline = time.monotonic() + 120
            while not re.search(prompt, output):
                self.assertLess(time.monotonic(), deadline, output)
                if select.select([terminal], [], [], 1)[0]:
                    output += os.read(terminal, 4096).decode('utf-8', 'replace')
            output = ''
            os.write(terminal, (reply + '\n').encode())

        answer('Type GENERATE: ', 'GENERATE')
        for label, value in (('MASTER', 'synthetic-one'), ('INFRA', 'synthetic-two')):
            answer(label + '.*: ', value)
            answer('Repeat password: ', value)
        answer(r'Choice \(0/1/2\): ', '0')
        answer('Type EXPORTED', 'not yet')
        (directory,) = (self.base / 'ausgaben').iterdir()
        self.assertRegex(directory.name, r'^[0-9a-f]{32}$')
        names = {f'p{i}.{suffix}' for i in range(1, 4) for suffix in ('txt', 'html')} | {'manifest.json'}
        self.assertEqual({path.name for path in directory.iterdir()}, names)
        self.assertEqual({stat.S_IMODE(path.stat().st_mode) for path in directory.iterdir()}, {0o600})
        code, text = self.play()
        self.assertNotEqual(code, 0)
        self.assertIn('Another setup or generator is running', text)
        answer('Not confirmed', 'EXPORTED')
        self.assertEqual(os.waitstatus_to_exitcode(os.waitpid(pid, 0)[1]), 0)
        os.close(terminal)
        self.assertEqual(list((self.base / 'ausgaben').iterdir()), [])


if __name__ == '__main__':
    unittest.main()
