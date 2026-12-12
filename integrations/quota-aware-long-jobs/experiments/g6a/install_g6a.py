#!/usr/bin/env python3
"""Local G6(a) experiment; exact-base transform, no network or model calls."""
import argparse
import hashlib
import os
from pathlib import Path
import stat
import tempfile

BASE = '4e5cf07fd030b872d907e2894bbf810ca3d8a8229102ef9f3e1b40e13a2cb5d2'
HERE = Path(__file__).resolve().parent
FRAGMENT = (HERE / 'verified_start.pyfrag').read_bytes()
ANCHOR = b'def command_start(args: argparse.Namespace) -> int:\n'
END = b'    return 0\n\n\ndef log_follow_command('
REPLACEMENT = b'''    if args.delivery == "quota-queue":
        outcome, status, reason = verified_start(name, record, supervisor_pid)
        print(f"startup_verification={outcome}")
        print(f"startup_state={status}")
        print(f"startup_reason={reason}")
        if outcome == "unconfirmed":
            print("Registration may exist. Inspect the same job; DO NOT relaunch.")
            return 3
    return 0


def log_follow_command('''

def digest(data):
    return hashlib.sha256(data).hexdigest()

def transform(data):
    if digest(data) != BASE or data.count(ANCHOR) != 1 or data.count(END) != 1:
        raise ValueError('Controller differs from recovered G5.1 baseline; refusing.')
    result = data.replace(ANCHOR, FRAGMENT + ANCHOR).replace(END, REPLACEMENT)
    compile(result, 'codex_long_jobs.py', 'exec')
    return result

def check_file(path):
    s = path.lstat()
    if not stat.S_ISREG(s.st_mode) or s.st_nlink != 1 or s.st_uid != os.getuid():
        raise ValueError('Expected owned regular file with one link.')
    return s

def replace(path, data, mode):
    fd, temp = tempfile.mkstemp(prefix='.g6a-', dir=path.parent)
    try:
        with os.fdopen(fd, 'wb') as f:
            os.fchmod(f.fileno(), mode)
            f.write(data); f.flush(); os.fsync(f.fileno())
        os.replace(temp, path)
        directory = os.open(path.parent, os.O_RDONLY | os.O_DIRECTORY)
        try: os.fsync(directory)
        finally: os.close(directory)
    finally:
        if os.path.exists(temp): os.unlink(temp)

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('action', choices=['plan','apply','rollback'])
    p.add_argument('--runtime', type=Path, required=True)
    p.add_argument('--quiescent', action='store_true', help='Operator confirms no active sessions/jobs using runtime.')
    a = p.parse_args()
    path = a.runtime.expanduser().resolve() / 'scripts/codex_long_jobs.py'
    backup = path.with_name('codex_long_jobs.py.g5.1-backup')
    try:
        s = check_file(path); current = path.read_bytes()
        if a.action == 'rollback':
            check_file(backup); old = backup.read_bytes()
            if current != transform(old): raise ValueError('Current source does not match exact G6(a) transform.')
            if not a.quiescent: raise ValueError('Rollback needs --quiescent.')
            replace(path, old, stat.S_IMODE(s.st_mode))
            print('G5.1 restored; backup retained. Remove G6(a) policy separately.')
            return
        new = transform(current)
        print('G5.1 SHA256:', digest(current)); print('G6(a) SHA256:', digest(new))
        if a.action == 'plan':
            print('Plan only; no files changed.'); return
        if not a.quiescent: raise ValueError('Apply needs --quiescent.')
        # Exclusive backup; refuse overwriting an existing recovery copy.
        with backup.open('xb') as f:
            os.fchmod(f.fileno(), 0o600); f.write(current); f.flush(); os.fsync(f.fileno())
        if path.read_bytes() != current: raise ValueError('Source changed; refusing replacement.')
        replace(path, new, stat.S_IMODE(s.st_mode))
        print('G6(a) installed. Backup:', backup)
    except (OSError, ValueError) as e:
        p.exit(1, f'Refused: {e}\n')

if __name__ == '__main__': main()
