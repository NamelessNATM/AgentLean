"""Linux-only regression tests; never launch Codex or send notifications."""
import argparse
import copy
import os
import shutil
import subprocess
import sys
import time
import unittest
from pathlib import Path
from unittest.mock import patch

p=argparse.ArgumentParser(); p.add_argument('--runtime', required=True,type=Path)
a, args=p.parse_known_args(); sys.argv=[sys.argv[0],*args]
sys.path.insert(0,str(a.runtime.resolve()/'scripts'))
import codex_long_jobs as lj

@unittest.skipUnless(sys.platform.startswith('linux'), 'Linux /proc required')
class ChildIdentity(unittest.TestCase):
    def setUp(self):
        self.child=subprocess.Popen([sys.executable,'-c','import time; time.sleep(30)'],start_new_session=True)
        self.addCleanup(self.stop,self.child)
        self.identity=lj.process_identity(self.child.pid)
        self.group=lj.process_group_identity(self.child.pid)
    def stop(self,proc):
        if proc.poll() is None: proc.terminate()
        proc.wait(timeout=5)
    def test_live(self): self.assertTrue(lj.startup_child_alive(self.identity,self.group))
    def test_executable_mismatch(self):
        old=dict(self.identity,exe='/usr/bin/prlimit')
        self.assertFalse(lj.identity_alive(old)); self.assertTrue(lj.startup_child_alive(old,self.group))
    def test_start_mismatch(self):
        old=dict(self.identity,start=str(int(self.identity['start'])+1)); g=copy.deepcopy(self.group);g['leader']=old
        self.assertFalse(lj.startup_child_alive(old,g))
    def test_wrong_group(self):
        self.assertFalse(lj.startup_child_alive(self.identity,dict(self.group,pgid=self.child.pid+1)))
    def test_wrong_session(self):
        self.assertFalse(lj.startup_child_alive(self.identity,dict(self.group,session=self.child.pid+1)))
    def test_wrong_leader(self):
        self.assertFalse(lj.startup_child_alive(self.identity,dict(self.group,leader={'pid':1,'start':self.identity['start']})))
    def test_missing_group(self): self.assertFalse(lj.startup_child_alive(self.identity,None))
    def test_exited(self):
        self.stop(self.child); self.assertFalse(lj.startup_child_alive(self.identity,self.group))
    def test_zombie_snapshot(self):
        fields=lj.linux_proc_stat_fields(self.child.pid);fields[0]='Z'
        with patch.object(lj,'linux_proc_stat_fields',return_value=fields):
            self.assertFalse(lj.startup_child_alive(self.identity,self.group))
    @unittest.skipUnless(shutil.which('prlimit'),'prlimit required')
    def test_real_exec_via_prlimit(self):
        # Start Python, pause on stdin until original identity is recorded,
        # then exec prlimit, which itself execs the final sleep command.
        target=shutil.which('sleep'); self.assertIsNotNone(target)
        cmd=[sys.executable,'-c','import os,sys; sys.stdin.readline(); os.execv(sys.argv[1],sys.argv[1:])',shutil.which('prlimit'),'--core=0','--',target,'30']
        with subprocess.Popen(cmd,stdin=subprocess.PIPE,start_new_session=True) as proc:
            try:
                identity=lj.process_identity(proc.pid); group=lj.process_group_identity(proc.pid)
                proc.stdin.write(b'go\n');proc.stdin.flush()
                deadline=time.monotonic()+3
                while time.monotonic()<deadline and os.path.realpath(f'/proc/{proc.pid}/exe')!=os.path.realpath(target):time.sleep(.01)
                self.assertEqual(os.path.realpath(f'/proc/{proc.pid}/exe'),os.path.realpath(target))
                self.assertFalse(lj.identity_alive(identity))
                self.assertTrue(lj.startup_child_alive(identity,group))
                # Model the exact production race: persisted child snapshot was prlimit.
                self.assertTrue(lj.startup_child_alive(dict(identity,exe=shutil.which('prlimit')),group))
            finally: self.stop(proc)

if __name__=='__main__': unittest.main()
