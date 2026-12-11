"""Offline tests of the recovered controller; no real account or daemon access."""
import importlib.machinery
import importlib.util
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import time
import unittest

CONTROLLER = Path(__file__).resolve().parents[1] / 'codex-quota-check'
loader = importlib.machinery.SourceFileLoader('controller_under_test', str(CONTROLLER))
spec = importlib.util.spec_from_loader(loader.name, loader)
controller = importlib.util.module_from_spec(spec)
loader.exec_module(controller)


class ControllerTests(unittest.TestCase):
    def test_policy_assertions(self):
        controller.self_test()

    def test_reject_expired_or_invalid(self):
        for short, weekly, sr, wr, estimate in [
            (-1, 1, 200, 300, 1), (1, 101, 200, 300, 1),
            (float('nan'), 1, 200, 300, 1), (1, 1, 100, 300, 1),
            (1, 1, 200, 99, 1), (1, 1, 200, 300, -1),
            (1, 1, 200, 300, float('inf')),
        ]:
            with self.subTest(short=short, weekly=weekly, sr=sr, wr=wr, estimate=estimate):
                with self.assertRaises(ValueError):
                    controller.evaluate(short, weekly, sr, wr, 100, estimate)

    def test_forecast_uses_both_windows(self):
        r = controller.evaluate(5, 88, 200, 300, 100, 7)
        self.assertEqual(r['task_forecast']['admission'], 'DEFER')
        self.assertEqual(r['decision'], 'RESTRICTED')

    def run_with_fixture(self, payload=None, code=0, missing=False):
        with tempfile.TemporaryDirectory() as d:
            home = Path(d)
            fake = home / 'tools/QuotaGuard/.venv/bin/quotaguard'
            if not missing:
                fake.parent.mkdir(parents=True)
                fake.write_text('#!/usr/bin/env python3\nimport sys\nprint(' + repr(payload) + ')\nsys.exit(' + str(code) + ')\n')
                fake.chmod(0o700)
            env = dict(os.environ, HOME=d)
            return subprocess.run([sys.executable, str(CONTROLLER), '--estimate-five-hour', '1'], env=env, cwd=d, capture_output=True, text=True, timeout=10)

    def test_live_schema_fixture(self):
        now = int(time.time())
        good = {'source': 'app_server', 'quota_unknown': False,
                'five_hour': {'used_percent': 10, 'resets_at': now+3600},
                'weekly': {'used_percent': 30, 'resets_at': now+86400}}
        p = self.run_with_fixture(json.dumps(good))
        self.assertEqual(p.returncode, 0, p.stderr)
        d = json.loads(p.stdout)
        self.assertEqual(d['task_forecast']['admission'], 'ADMIT')
        self.assertEqual(d['source'], 'app_server')
        for bad in [dict(good, source='session_jsonl'), dict(good, quota_unknown=True), {}, dict(good, five_hour={'used_percent': 10, 'resets_at': now-10})]:
            p = self.run_with_fixture(json.dumps(bad))
            self.assertNotEqual(p.returncode, 0)
            self.assertEqual(json.loads(p.stdout)['decision'], 'QUOTA_UNKNOWN')
        for p in [self.run_with_fixture('not json'), self.run_with_fixture(json.dumps(good), code=1), self.run_with_fixture(missing=True)]:
            self.assertNotEqual(p.returncode, 0)
            self.assertEqual(json.loads(p.stdout)['decision'], 'QUOTA_UNKNOWN')


if __name__ == '__main__':
    unittest.main()
