#!/usr/bin/env python3
"""Exact G6(a) -> G6(a.1) transform; isolated startup predicate only."""
import argparse
import hashlib
import os
import stat
import tempfile
from pathlib import Path

BASE = 'c24e79132ea1af0746e1b55949b47b95cbaab20b33f42084acbaecc4854b564e'
G51 = '4e5cf07fd030b872d907e2894bbf810ca3d8a8229102ef9f3e1b40e13a2cb5d2'
ANCHOR = b'def verified_start(name: str, original: dict[str, Any], supervisor_pid: int,'
OLD = b'and identity_alive(child) and identity_alive(supervisor)):'
NEW = b'and startup_child_alive(child, record.get("child_process_group"))\n                        and identity_alive(supervisor)):'
FRAGMENT = (Path(__file__).resolve().parent / 'child_identity.pyfrag').read_bytes()

def digest(data): return hashlib.sha256(data).hexdigest()

def transform(data):
    if digest(data) != BASE or data.count(ANCHOR) != 1 or data.count(OLD) != 1:
        raise ValueError('Unexpected G6(a) controller; no change.')
    result = data.replace(ANCHOR, FRAGMENT + ANCHOR).replace(OLD, NEW)
    compile(result, 'codex_long_jobs.py', 'exec')
    return result

def check(path):
    s = path.lstat()
    if not stat.S_ISREG(s.st_mode) or s.st_nlink != 1 or s.st_uid != os.getuid():
        raise ValueError('Expected owned, singly linked regular file.')
    return s

def replace(path, data, mode):
    fd, temp = tempfile.mkstemp(prefix='.g6a1-', dir=path.parent)
    try:
        with os.fdopen(fd, 'wb') as f:
            os.fchmod(f.fileno(), mode); f.write(data); f.flush(); os.fsync(f.fileno())
        os.replace(temp, path)
        d = os.open(path.parent, os.O_RDONLY | os.O_DIRECTORY)
        try: os.fsync(d)
        finally: os.close(d)
    finally:
        if os.path.exists(temp): os.unlink(temp)

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('action', choices=['plan', 'apply', 'rollback', 'rollback-g51'])
    p.add_argument('--runtime', required=True, type=Path)
    p.add_argument('--quiescent', action='store_true')
    a = p.parse_args()
    path = a.runtime.expanduser().resolve() / 'scripts/codex_long_jobs.py'
    backup = path.with_name(path.name + '.g6a-backup')
    g51 = path.with_name(path.name + '.g5.1-backup')
    try:
        s = check(path); current = path.read_bytes()
        if a.action.startswith('rollback'):
            check(backup); old = backup.read_bytes()
            if current != transform(old): raise ValueError('Unexpected current controller.')
            target = old
            if a.action == 'rollback-g51':
                check(g51); target = g51.read_bytes()
                if digest(target) != G51: raise ValueError('Invalid G5.1 backup.')
            if not a.quiescent: raise ValueError('Quiescence required.')
            replace(path, target, stat.S_IMODE(s.st_mode))
            print('Restored:', digest(target)); return
        new = transform(current)
        print('G6(a):', digest(current)); print('G6(a.1):', digest(new))
        if a.action == 'plan': return
        if not a.quiescent: raise ValueError('Quiescence required.')
        check(g51)
        if digest(g51.read_bytes()) != G51: raise ValueError('Invalid G5.1 backup.')
        with backup.open('xb') as f:
            os.fchmod(f.fileno(), 0o600); f.write(current); f.flush(); os.fsync(f.fileno())
        if path.read_bytes() != current: raise ValueError('Source changed; refusing replacement.')
        replace(path, new, stat.S_IMODE(s.st_mode)); print('Installed; both backups retained.')
    except (ValueError, OSError) as e: p.exit(1, f'Refused: {e}\n')
if __name__ == '__main__': main()
