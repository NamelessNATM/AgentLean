"""Run against staged G6(a) controller; fake state and clock, no jobs or model calls."""
import argparse
import copy
import importlib.util
from pathlib import Path
import sys
import unittest
from unittest.mock import patch

p = argparse.ArgumentParser()
p.add_argument('--runtime', required=True, type=Path)
a, remaining = p.parse_known_args()
sys.argv = [sys.argv[0], *remaining]
sys.path.insert(0, str(a.runtime.resolve() / 'scripts'))
import codex_long_jobs as lj

class Clock:
    t = 0.0
    def monotonic(self): return self.t
    def sleep(self, seconds): self.t += seconds

class VerifiedStart(unittest.TestCase):
    def setUp(self):
        self.original = dict(name='example', owner_thread_id='synthetic-owner',
            created_at='synthetic-time', command=['example', 'arg with spaces'], cwd='/example',
            delivery=dict(token='synthetic-token', mode='queue', quota_guarded=True))
        self.running = copy.deepcopy(self.original)
        self.running.update(status='running', supervisor_spawn_pid=123,
            supervisor_identity={'pid':123}, child_identity={'pid':456}, child_pid=456)
    def run_states(self, states, alive=True):
        clock = Clock()
        seq = iter(states); last = states[-1]
        def read(name):
            self.assertEqual(name,'example')
            value = next(seq, last)
            if isinstance(value, Exception): raise value
            return value
        with patch.object(lj, 'read_job', side_effect=read), \
             patch.object(lj, 'startup_child_alive', return_value=alive), \
             patch.object(lj, 'identity_alive', return_value=alive), \
             patch.object(lj.time, 'monotonic', clock.monotonic), \
             patch.object(lj.time, 'sleep', clock.sleep):
            result = lj.verified_start('example', self.original, 123, timeout=0.15)
        return result, clock.t
    def test_running(self):
        self.assertEqual(self.run_states([self.running])[0][0], 'running')
    def test_delayed(self):
        result,t = self.run_states([dict(self.running,status='queued'),dict(self.running,status='starting'),self.running])
        self.assertEqual(result[0],'running'); self.assertAlmostEqual(t,.1)
    def test_fast_terminal(self):
        for status in ('succeeded','failed','cancelled'):
            with self.subTest(status=status):
                result,_=self.run_states([dict(self.running,status=status,completed_at='synthetic-end')])
                self.assertEqual(result[:2],('terminal',status))
    def test_dead_child_then_terminal(self):
        result,_=self.run_states([self.running,dict(self.running,status='failed',completed_at='synthetic-end')],alive=False)
        self.assertEqual(result[:2],('terminal','failed'))
    def test_timeout(self):
        result,t=self.run_states([dict(self.running,status='starting')]); self.assertEqual(result,('unconfirmed','starting','startup-deadline')); self.assertAlmostEqual(t,.15)
    def test_stale_running(self):
        self.assertEqual(self.run_states([self.running],alive=False)[0][0],'unconfirmed')
    def test_owner_mismatch(self):
        self.assertEqual(self.run_states([dict(self.running,owner_thread_id='wrong')])[0][2],'identity-or-delivery-mismatch')
    def test_token_mismatch(self):
        bad=copy.deepcopy(self.running); bad['delivery']['token']='wrong'; self.assertEqual(self.run_states([bad])[0][0],'unconfirmed')
    def test_guard_mismatch(self):
        bad=copy.deepcopy(self.running); bad['delivery']['quota_guarded']=False; self.assertEqual(self.run_states([bad])[0][0],'unconfirmed')
    def test_supervisor_mismatch(self):
        self.assertEqual(self.run_states([dict(self.running,supervisor_spawn_pid=789)])[0][0],'unconfirmed')
    def test_malformed(self):
        for bad in (ValueError('bad JSON'), OSError('bad read'), lj.JobError('bad schema'), None, dict(self.running,status='bad'),dict(self.running,status='failed')):
            with self.subTest(bad=bad): self.assertEqual(self.run_states([bad])[0][0],'unconfirmed')
    def test_command_mismatch(self):
        self.assertEqual(self.run_states([dict(self.running,command=['other'])])[0][0],'unconfirmed')

if __name__=='__main__': unittest.main()
