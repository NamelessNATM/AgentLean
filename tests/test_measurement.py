"""Synthetic, offline regression fixtures. No model, network or shell commands run from logs."""
import csv
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from datetime import datetime, timedelta, timezone

TOOLS = Path(__file__).resolve().parents[1] / 'tools'
sys.path.insert(0, str(TOOLS))
import codex_audit as audit

OWNER = '11111111-1111-4111-8111-111111111111'
WORKER = '22222222-2222-4222-8222-222222222222'
OTHER = '33333333-3333-4333-8333-333333333333'
BASE = datetime(2026, 1, 1, tzinfo=timezone.utc)
SECRET = 'SYNTHETIC_PRIVATE_BODY_NEVER_EXPORT'


def event(t, kind, **payload):
    return dict(timestamp=(BASE+timedelta(seconds=t)).isoformat(), type=kind, payload=payload)


def tokens(t, last, total):
    def fields(values): return dict(zip(audit.FIELDS, values))
    return event(t, 'event_msg', type='token_count', info={'last_token_usage': fields(last), 'total_token_usage': fields(total)})


def call(t, cid, name, **args):
    return event(t, 'response_item', type='function_call', name=name, call_id=cid, arguments=json.dumps(args))


def result(t, cid, output):
    return event(t, 'response_item', type='function_call_output', call_id=cid, output=output)


class UnitTests(unittest.TestCase):
    def test_interval_union(self):
        self.assertEqual(audit.merge_intervals([(1, 4), (7, 10)], 3, 8), ([(1,10)],4))

    def test_candidate_classification(self):
        tags, route = audit.classify('exec_command', '', ['exec_command'], ['cargo fmt && cargo test && git diff'])
        self.assertEqual(set(tags), {'format','build_test','git_read'})
        self.assertEqual(route, 'mixed_review')

    def test_invalid_usage(self):
        self.assertEqual(audit.counts({'input_tokens': 1}), {})
        self.assertEqual(audit.counts(dict(input_tokens=1,cached_input_tokens=2,output_tokens=3)), {})

    def test_static_tool_mask(self):
        code = 'const s="tools.spawn_agent()"; await tools.exec_command({cmd:"cargo test"});'
        _,_,nested,cmds,parallel=audit.extract(dict(name='exec', arguments=code))
        self.assertEqual(nested,['exec_command'])
        self.assertEqual(cmds,['cargo test'])
        self.assertFalse(parallel)


class IntegrationTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.base=Path(self.tmp.name)
        self.root=self.base/'codex'; self.project=self.base/'project'; self.project.mkdir()
        self.out=self.base/'audit'
        self.owner_events=[
            event(0,'session_meta',id=OWNER,cwd=str(self.project),model='owner-model',model_provider='openai'),
            event(1,'turn_context',model='owner-model',turn_id='turn-1'),
            event(2,'response_item',type='message',role='user',content=SECRET),
            tokens(3,(100,50,10,3),(100,50,10,3)),
            tokens(4,(100,50,10,3),(100,50,10,3)),
            call(5,'quota','exec_command',cmd='codex-quota-check'),
            result(6,'quota',json.dumps(dict(version='2.0', source='app_server',decision='PROCEED', admission='ADMIT'))),
            call(7,'launch','exec_command',cmd='cargo fmt && cargo test && git diff'),
            result(8,'launch','Process running; session ID: 12345'),
            call(29,'poll1','write_stdin',session_id=12345),
            result(30,'poll1','Still running'),
            call(40,'poll2','write_stdin',session_id=12345),
            result(41,'poll2',SECRET),
            tokens(42,(200,180,20,4),(300,230,30,7)),
            event(43,'compacted'),
            event(44,'event_msg',type='token_count',info={'last_token_usage':{'input_tokens':999},'total_token_usage':{'input_tokens':999}}),
        ]
        self.owner_path=self.write(OWNER,self.owner_events)
        self.write(OWNER,self.owner_events[:4],folder='archived_sessions')
        self.write(WORKER,[event(9,'session_meta',id=WORKER,cwd=str(self.base/'unrelated'),model='worker-model',source={'subagent':{'parent_thread_id':OWNER}},model_provider='openai'),tokens(10,(80,30,8,2),(80,30,8,2)),call(11,'read','exec_command',cmd='cat example.txt'),result(12,'read',SECRET)])
        self.write(OTHER,[event(0,'session_meta',id=OTHER,cwd=str(self.base/'unrelated'),model='old-model',model_provider='openai'),tokens(2,(40,10,4,1),(40,10,4,1))])

    def write(self,sid,events,folder='sessions'):
        p=self.root/folder/f'rollout-fixture-{sid}.jsonl';p.parent.mkdir(parents=True,exist_ok=True)
        p.write_text(''.join(json.dumps(e)+'\n' for e in events));return p

    def run_tool(self,name,*args,check=True):
        return subprocess.run([sys.executable,str(TOOLS/name),*map(str,args)],capture_output=True,text=True,check=check)

    def run_audit(self):
        return self.run_tool('codex_audit.py','--root',self.root,'--project',self.project,'--out',self.out)

    def rows(self,name):
        with (self.out/(name+'.csv')).open(newline='') as f:return list(csv.DictReader(f))

    def test_audit_counts_and_privacy(self):
        self.run_audit()
        s={r['session']:r for r in self.rows('sessions')}
        self.assertEqual(len(s),3)
        self.assertEqual(s[OWNER]['inference_records'],'2')
        self.assertEqual(s[OWNER]['input_tokens'],'300')
        self.assertEqual(s[OWNER]['compactions'],'1')
        self.assertEqual(s[WORKER]['scope'],'project')
        self.assertEqual(s[OTHER]['scope'],'other')
        manifest=json.loads((self.out/'manifest.json').read_text())
        self.assertEqual(manifest['quality']['duplicate_session_files'],1)
        self.assertEqual(manifest['quality']['repeated_adjacent_total'],1)
        self.assertEqual(manifest['quality']['token_count_missing_usage'],1)
        self.assertEqual(manifest['selected_sessions'],2)
        p=self.rows('polling')[0]
        self.assertEqual(p['polls'],'2')
        self.assertEqual(float(p['elapsed_launch_to_last_poll']),33)
        for path in self.out.iterdir():
            self.assertNotIn(SECRET,path.read_text())
        self.assertFalse((self.project/'example.txt').exists())
        self.assertNotEqual(self.run_tool('codex_audit.py','--root',self.root,'--out',self.out,check=False).returncode,0)

    def test_session_scope(self):
        self.run_audit()
        r=self.run_tool('session_benchmark.py',self.out,'--thread',OWNER)
        self.assertIn('Descendants: 1',r.stdout)
        self.assertIn("'input_tokens': 380",r.stdout)
        self.assertNotIn('old-model',r.stdout)
        self.assertNotEqual(self.run_tool('session_benchmark.py',self.out,check=False).returncode,0)

    def test_baseline_cutoff(self):
        self.run_audit()
        r=self.run_tool('baseline_candidates.py',self.out,'--root',self.root,'--scope','all','--before','2026-01-02T00:00:00+00:00')
        self.assertIn('Scope: all sessions: 1',r.stdout)
        self.assertIn('old-model | sessions: 1',r.stdout)
        self.assertNotIn(SECRET,r.stdout)

    def test_hibernation_launch_and_changed_fingerprint(self):
        self.run_audit()
        args=(self.out,'--thread',OWNER,'--root',self.root)
        r=self.run_tool('hibernation_check.py',*args)
        self.assertIn('Matched target groups: 1 / 1',r.stdout)
        self.assertIn('PROCEED',r.stdout)
        self.assertIn('cargo fmt -> cargo test -> git diff',r.stdout)
        self.assertNotIn(SECRET,r.stdout)
        self.owner_events[7]['payload']['arguments']=json.dumps({'cmd':'cargo check'})
        self.write(OWNER,self.owner_events)
        r=self.run_tool('hibernation_check.py',*args,check=False)
        self.assertEqual(r.returncode,2)
        self.assertIn('fingerprint mismatch',r.stdout)

if __name__=='__main__': unittest.main()
