"""Staged runtime smoke test using upstream test harness; fake Codex and deny gate."""
import argparse
import shutil
import sys
from pathlib import Path
p=argparse.ArgumentParser();p.add_argument('--runtime',required=True,type=Path);a=p.parse_args()
sys.path.insert(0,str(a.runtime.resolve()/'tests'))
from test_runtime import RuntimeTests

test=RuntimeTests();test.setUp()
try:
    env,_=test.queue_env('12345678-1234-4234-8234-123456789abc')
    home=test.root/'isolated-home'; gate=home/'.local/bin/codex-quota-check'
    gate.parent.mkdir(parents=True);gate.write_text('#!/bin/sh\nexit 1\n');gate.chmod(0o700)
    env['HOME']=str(home)
    prlimit=shutil.which('prlimit');assert prlimit,'prlimit unavailable'
    result=test.cli('start','--name','g6a1-prlimit-smoke','--delivery','quota-queue','--viewer','none','--no-desktop-notify','--',prlimit,'--core=0','--',sys.executable,'-c','import time; time.sleep(2)',env=env,check=False)
    print('Launch exit:',result.returncode)
    for line in result.stdout.splitlines():
        if line.startswith('startup_'):print(line)
    state=test.wait_terminal('g6a1-prlimit-smoke')
    delivery=test.wait_delivery_reason('g6a1-prlimit-smoke',{'quota-deferred'})
    print('Final state:',state['status'],'| Exit:',state.get('exit_code'))
    print('Delivery reason:',delivery['delivery']['reason'])
    assert result.returncode==0 and 'startup_verification=running' in result.stdout
    assert state['status']=='succeeded' and state['exit_code']==0
    print('G6(a.1) prlimit integration: PASS')
finally:test.tearDown()
