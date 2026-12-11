"""Offline launcher tests. Fake quota controller and fake supervisor, no model calls."""
import json
import os
from pathlib import Path
import subprocess
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
LAUNCHER = ROOT / 'launcher/codex-long-jobs-quota'
PATCH = ROOT / 'patches/quota-aware-v0.5.0.patch'


class LauncherTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.home = Path(self.tmp.name)
        self.root = self.home / 'tools/codex-long-jobs-quota'
        self.root.mkdir(parents=True)
        subprocess.run(['git', 'apply', '--include=scripts/quota_gate.py', str(PATCH)], cwd=self.root, check=True, capture_output=True)
        self.fixture(self.home / '.local/bin/codex-quota-check', '''#!/usr/bin/env python3
import json, os, sys
assert sys.argv[1:] == ['--estimate-five-hour', '1']
mode = os.environ.get('FIXTURE_MODE', 'PROCEED')
if mode == 'broken':
    print('not JSON'); sys.exit(0)
if mode == 'failure':
    sys.exit(1)
print(json.dumps({'version':'2.0','source':'app_server','decision':mode,
'five_hour_decision':mode,'weekly_decision':mode,
 'task_forecast':{'estimated_five_hour_cost':1,'admission':'ADMIT'}}))
''')
        self.fixture(self.root / 'scripts/codex-long-jobs', '''#!/usr/bin/env python3
import json, os, sys
with open(os.environ['FIXTURE_CAPTURE'], 'a') as f:
    f.write(json.dumps({'argv':sys.argv[1:],'cwd':os.getcwd(),'thread':os.environ.get('CODEX_THREAD_ID'), 'state':os.environ.get('CODEX_LONG_JOBS_STATE_DIR')})+'\\n')
''')
        self.capture = self.home / 'capture.jsonl'
        self.cwd = self.home / 'work area'
        self.cwd.mkdir()
        self.env = dict(os.environ, HOME=str(self.home), FIXTURE_CAPTURE=str(self.capture), CODEX_THREAD_ID='test-thread-123')

    @staticmethod
    def fixture(path, text):
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text)
        path.chmod(0o700)

    def invoke(self, *args, mode='PROCEED', missing_owner=False):
        env = dict(self.env, FIXTURE_MODE=mode)
        if missing_owner:
            env.pop('CODEX_THREAD_ID', None)
        return subprocess.run(['bash', str(LAUNCHER), *args], env=env, cwd=self.cwd, capture_output=True, text=True, timeout=10)

    def test_launch_preserves_arguments_and_owner(self):
        for mode in ['PROCEED', 'CAUTION']:
            p = self.invoke('start', 'fixture', '--', 'printf', 'two words', '; literal', mode=mode)
            self.assertEqual(p.returncode, 0, p.stderr)
        records = [json.loads(x) for x in self.capture.read_text().splitlines()]
        self.assertEqual(len(records), 2)
        for r in records:
            self.assertEqual(r['argv'], ['start','--name','fixture','--delivery','quota-queue','--viewer','none','--','printf','two words','; literal'])
            self.assertEqual(r['cwd'], str(self.cwd))
            self.assertEqual(r['thread'], 'test-thread-123')
            self.assertEqual(r['state'], str(self.home / '.codex/long-jobs-quota'))

    def test_refuses_launch_on_denied_or_unknown(self):
        for mode in ['RESTRICTED','WRAP_UP','STOP','QUOTA_UNKNOWN','broken','failure']:
            with self.subTest(mode=mode):
                p = self.invoke('start','fixture','--','echo','no', mode=mode)
                self.assertNotEqual(p.returncode, 0)
        self.assertFalse(self.capture.exists())

    def test_missing_owner_and_bad_arguments(self):
        self.assertNotEqual(self.invoke('start','fixture','--','echo','no',missing_owner=True).returncode, 0)
        self.assertNotEqual(self.invoke('start','fixture','echo','no').returncode, 0)
        self.assertNotEqual(self.invoke('retry-delivery','--name','fixture','--allow-possible-duplicate').returncode, 0)
        self.assertFalse(self.capture.exists())

    def test_recovery_command_is_not_a_new_launch(self):
        for cmd in ['status','retry-delivery','retry-wake']:
            self.assertEqual(self.invoke(cmd,'--name','fixture').returncode, 0)
        records = [json.loads(x) for x in self.capture.read_text().splitlines()]
        self.assertEqual([r['argv'] for r in records], [[cmd,'--name','fixture'] for cmd in ['status','retry-delivery','retry-wake']])


if __name__ == '__main__':
    unittest.main()
