#!/usr/bin/env python3
"""Validate a complete recovery kit candidate and install exactly those bytes."""

import argparse
import contextlib
import fcntl
import json
import os
from pathlib import Path
import shutil
import signal
import stat
import subprocess
import sys
import tempfile

BASE = Path('/root/rescue/SSS')
STAGING_PARENT = Path('/root')
BACKUP = '.setup-backup'
DIRECTORIES = ('bin', 'offline', 'ausgaben')
TOOLS = (
    'recover.py',
    'start-html.sh',
    'install-voraussetzungen.sh',
    'start-html.command',
    'start-html.bat',
    'start-html.ps1',
    'install-voraussetzungen.ps1',
)
GUIDES = ('START-HERE.md', 'START-HIER.md', 'GUIDE.md', 'BEDIENUNGSANLEITUNG.md')
LOCALIZED = {
    'en': {'START.md': 'START-HERE.md', 'GUIDE-LOCAL.md': 'GUIDE.md'},
    'de': {'START.md': 'START-HIER.md', 'GUIDE-LOCAL.md': 'BEDIENUNGSANLEITUNG.md'},
}
STOP_SIGNALS = (signal.SIGINT, signal.SIGTERM, signal.SIGHUP, signal.SIGQUIT)


class InstallError(Exception):
    """Safe to display: never contains private settings."""


def read_regular(path):
    try:
        fd = os.open(path, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK)
    except OSError as exc:
        raise InstallError(f'Missing or unreadable kit file: {path.name}.') from exc
    with os.fdopen(fd, 'rb') as handle:
        if not stat.S_ISREG(os.fstat(fd).st_mode):
            raise InstallError(f'Expected a regular kit file: {path.name}.')
        return handle.read()


def candidate_files(source, data):
    """Return every managed file as relative path -> (mode, bytes)."""
    language = data.get('language')
    if language not in LOCALIZED:
        raise InstallError('Choose en or de for language.')
    files = {'bin/generate.py': (0o700, read_regular(source / 'files/generate.py'))}
    for name in TOOLS:
        files['offline/' + name] = (0o700, read_regular(source / 'files' / name))
    page = 'notfall_entschluesselung.html'
    files['offline/' + page] = (0o600, read_regular(source / 'files' / page))
    for name in GUIDES:
        files['offline/' + name] = (0o600, read_regular(source / 'guides' / name))
    for target, name in LOCALIZED[language].items():
        files['offline/' + target] = files['offline/' + name]
    empty = [name for name, (_, content) in files.items() if not content.strip()]
    if empty:
        raise InstallError('Empty kit file: ' + ', '.join(empty) + '.')
    files['offline/language.txt'] = (0o600, (language + '\n').encode('ascii'))
    config = {'settings': data.get('settings'), 'people': data.get('people')}
    rendered = json.dumps(config, indent=4, sort_keys=True, separators=(',', ': ')) + '\n'
    files['config.json'] = (0o600, rendered.encode('utf-8'))
    return files


def sync_directory(path):
    fd = os.open(path, os.O_RDONLY | os.O_DIRECTORY)
    try:
        os.fsync(fd)
    finally:
        os.close(fd)


def write_file(path, mode, content):
    """Replace one file atomically with durable contents."""
    fd, name = tempfile.mkstemp(prefix='.setup-', dir=path.parent)
    try:
        with os.fdopen(fd, 'wb') as handle:
            handle.write(content)
            os.fchmod(handle.fileno(), mode)
            handle.flush()
            os.fsync(handle.fileno())
        os.replace(name, path)
        sync_directory(path.parent)
    finally:
        Path(name).unlink(missing_ok=True)


def run_validator(root, *arguments):
    result = subprocess.run(  # noqa: S603 - Fixed interpreter and private root-owned script.
        [sys.executable, '-I', '-B', str(root / 'bin/generate.py'), *arguments],
        stdin=subprocess.DEVNULL,
        capture_output=True,
        text=True,
        timeout=60,
    )
    if result.returncode != 0:
        # The generator reports setting names, never their values. Suppress unexpected tracebacks.
        lines = [line for line in result.stderr.splitlines() if line.startswith(('Aborted: ', 'Check settings'))]
        raise InstallError(lines[-1] if lines else 'The generator could not start. Check the kit files and Python.')


def check_candidate(root, files):
    found = {}
    for path in root.rglob('*'):
        info = path.lstat()
        if info.st_uid != os.geteuid() or not (stat.S_ISDIR(info.st_mode) or stat.S_ISREG(info.st_mode)):
            raise InstallError('Unexpected entry in the kit candidate.')
        if stat.S_ISREG(info.st_mode):
            found[path.relative_to(root).as_posix()] = (stat.S_IMODE(info.st_mode), path.read_bytes())
        elif stat.S_IMODE(info.st_mode) != 0o700:
            raise InstallError('Unexpected directory mode in the kit candidate.')
    if found != files:
        raise InstallError('The kit candidate is incomplete or changed during validation.')


def validate_candidate(files):
    """Run the candidate generator in its final layout, outside the installed kit."""
    with tempfile.TemporaryDirectory(prefix='.sss-candidate-', dir=STAGING_PARENT) as temporary:
        root = Path(temporary)
        for name in ('bin', 'offline'):
            (root / name).mkdir(mode=0o700)
        for name, (mode, content) in files.items():
            write_file(root / name, mode, content)
        check_candidate(root, files)
        run_validator(root, '--validate-file', str(root / 'config.json'))
        check_candidate(root, files)


def require_directory(path):
    info = path.lstat()
    if not stat.S_ISDIR(info.st_mode) or info.st_uid != os.geteuid() or stat.S_IMODE(info.st_mode) != 0o700:
        raise InstallError('Installation directories must be real directories owned by root with mode 0700.')


def installed_files(names):
    """Return (mode, bytes) for existing managed files and None for missing ones."""
    result = {}
    for name in names:
        path = BASE / name
        if not os.path.lexists(path):
            result[name] = None
            continue
        content = read_regular(path)
        info = path.lstat()
        if info.st_uid != os.geteuid() or info.st_nlink != 1:
            raise InstallError(f'Unexpected owner or hard link: {name}. Review the installed kit manually.')
        result[name] = (stat.S_IMODE(info.st_mode), content)
    return result


@contextlib.contextmanager
def kit_lock():
    """Exclude a parallel setup, generator or cleanup. Locking creates no file."""
    fd = os.open(BASE, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW)
    try:
        try:
            fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            raise InstallError('Another setup or generator is running. Finish it, then run setup again.') from None
        yield
    finally:
        os.close(fd)


def save_backup(previous):
    """Commit the previous kit durably before the first replacement."""
    partial = BASE / (BACKUP + '.tmp')
    if os.path.lexists(partial):
        shutil.rmtree(partial)
    partial.mkdir(mode=0o700)
    state = {}
    for number, (name, entry) in enumerate(previous.items()):
        state[name] = None if entry is None else {'mode': entry[0], 'file': str(number)}
        if entry is not None:
            write_file(partial / str(number), 0o600, entry[1])
    write_file(partial / 'state.json', 0o600, json.dumps(state).encode('utf-8'))
    os.rename(partial, BASE / BACKUP)
    sync_directory(BASE)


def discard_backup():
    # Rename first: a partly deleted backup must never look restorable.
    partial = BASE / (BACKUP + '.tmp')
    os.rename(BASE / BACKUP, partial)
    sync_directory(BASE)
    shutil.rmtree(partial)


def restore_backup(names):
    """Return to the saved kit. The backup stays in place until every file is restored."""
    backup = BASE / BACKUP
    require_directory(backup)
    state = json.loads(read_regular(backup / 'state.json'))
    if not set(state) <= set(names):
        raise InstallError(f'Unexpected entries in {backup}. Restore the kit manually.')
    for name, entry in state.items():
        path = BASE / name
        if entry is None:
            path.unlink(missing_ok=True)
            if path.parent.is_dir():
                sync_directory(path.parent)
        else:
            write_file(path, entry['mode'], read_regular(backup / entry['file']))
    discard_backup()


def stop(signum, frame):
    raise KeyboardInterrupt


def publish(files):
    """Install validated bytes. Any failure restores the complete previous kit."""
    previous = installed_files(files)
    if previous == files:
        return False
    handlers = {number: signal.signal(number, stop) for number in STOP_SIGNALS}
    try:
        try:
            save_backup(previous)
            for name, (mode, content) in files.items():
                write_file(BASE / name, mode, content)
            if installed_files(files) != files:
                raise InstallError('The installed kit differs from the validated candidate.')
            run_validator(BASE, '--validate-file', str(BASE / 'config.json'))
        except BaseException as exc:
            for number in STOP_SIGNALS:
                signal.signal(number, signal.SIG_IGN)
            try:
                if os.path.lexists(BASE / BACKUP):
                    restore_backup(files)
                else:
                    shutil.rmtree(BASE / (BACKUP + '.tmp'), ignore_errors=True)
            except (OSError, ValueError, KeyError, TypeError, InstallError) as failure:
                raise InstallError(
                    f'Installation and restore failed. The previous kit is saved in {BASE / BACKUP}. '
                    'Do not generate letters. Fix the disk problem and run setup again.'
                ) from failure
            detail = str(exc) if isinstance(exc, InstallError) else type(exc).__name__
            raise InstallError(f'Installation failed ({detail}). The previous kit is in place.') from exc
        for number in STOP_SIGNALS:
            signal.signal(number, signal.SIG_IGN)
        discard_backup()
    finally:
        for number, handler in handlers.items():
            signal.signal(number, handler)
    return True


def existing_directories():
    present = []
    for path in (BASE.parent, BASE, *(BASE / name for name in DIRECTORIES)):
        if os.path.lexists(path):
            require_directory(path)
            present.append(path)
    return present


def preview(files):
    """Validate and compare without changing the installed kit."""
    validate_candidate(files)
    present = existing_directories()
    if BASE not in present:
        return True
    with kit_lock():
        return len(present) < 2 + len(DIRECTORIES) or os.path.lexists(BASE / BACKUP) or installed_files(files) != files


def install(files):
    validate_candidate(files)
    present = existing_directories()
    created = []
    try:
        for path in (BASE.parent, BASE):
            if path not in present:
                path.mkdir(mode=0o700)
                created.append(path)
                sync_directory(path.parent)
        with kit_lock():
            restored = os.path.lexists(BASE / BACKUP)
            if restored:
                restore_backup(files)
            for path in (BASE / name for name in DIRECTORIES):
                if not os.path.lexists(path):
                    path.mkdir(mode=0o700)
                    created.append(path)
            sync_directory(BASE)
            changed = publish(files)
            return changed or restored or bool(created)
    except BaseException:
        # Remove only empty directories created by this failed run.
        for path in reversed(created):
            with contextlib.suppress(OSError):
                path.rmdir()
        raise


def main():
    os.umask(0o077)
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true', help='Validate the candidate and report pending changes only')
    args = parser.parse_args()
    if os.geteuid() != 0:
        raise InstallError('Run setup with root privileges.')
    files = candidate_files(Path(__file__).resolve().parent.parent, json.load(sys.stdin))
    changed = preview(files) if args.check else install(files)
    print(json.dumps({'changed': changed}))


if __name__ == '__main__':
    try:
        main()
    except InstallError as exc:
        print(exc, file=sys.stderr)
        sys.exit(1)
    except (OSError, ValueError, KeyError, TypeError, AttributeError, subprocess.SubprocessError) as exc:
        # Exception text can quote private input. Report only its type.
        print(f'Setup stopped ({type(exc).__name__}). Check input files, permissions and free space.', file=sys.stderr)
        sys.exit(1)
    except KeyboardInterrupt:
        print('Setup cancelled.', file=sys.stderr)
        sys.exit(130)
