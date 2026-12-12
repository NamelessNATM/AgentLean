"""Reconcile anonymized G6 evidence; no model calls or live runtime needed."""
import csv
from decimal import Decimal as D
from pathlib import Path
from collections import Counter
from statistics import median
import unittest
ROOT = Path(__file__).resolve().parents[1] / 'benchmarks'
def read(name):
    with (ROOT / name).open(newline='') as f:
        return list(csv.DictReader(f))

class G6EvidenceTests(unittest.TestCase):
    def test_model_totals(self):
        rows = read('g6-models.csv')
        for generation, expected in [('G6(a)', (290,22129552,21580416,75547,19113)),('G6(a.1)', (449,52386229,51900288,158850,48872))]:
            selected = [r for r in rows if r['generation'] == generation]
            self.assertEqual(tuple(sum(int(r[k]) for r in selected) for k in ('records','input_tokens','cached_input_tokens','output_tokens','reasoning_output_tokens')), expected)
            self.assertTrue(all(int(r['cached_input_tokens']) <= int(r['input_tokens']) for r in selected))
        owners = [r for r in rows if r['role']=='Terra']
        self.assertEqual([(int(r['poll_tagged_calls']),int(r['outer_calls'])) for r in owners], [(12,208),(9,444)])

    def test_job_timing(self):
        rows = read('g6-jobs.csv')
        for generation, expected in [('G6(a)', (D('1051'),D('967.757'),D('5.500'),D('18.407'))),('G6(a.1)',(D('115'),D('14.241'),D('0.484'),D('0.665')))]:
            selected = [r for r in rows if r['generation']==generation]
            self.assertEqual(len(selected),3)
            durations, tails, first, last = [], [], [], []
            for r in selected:
                d=D(r['duration_seconds']);o=[D(x) for x in r['owner_observation_offsets_seconds'].split()]
                self.assertEqual(o,sorted(o));self.assertTrue(all(0<x<d for x in o))
                durations.append(d);tails.append(d-o[-1]);first.append(o[0]);last.append(o[-1])
                self.assertEqual((r['outcome'],r['exit_code'],r['delivery_state']),('succeeded','0','queued'))
            self.assertEqual((sum(durations),sum(tails),median(first),median(last)),expected)

    def test_receipts(self):
        rows=read('g6-receipts.csv')
        self.assertEqual(Counter(r['verification'] for r in rows if r['generation']=='G6(a)'),{'missing':2,'unconfirmed':3})
        self.assertEqual(Counter(r['verification'] for r in rows if r['generation']=='G6(a.1)'),{'running':3})
        self.assertTrue(all(r['state']=='running' and r['reason']=='child-and-supervisor-observed' for r in rows if r['generation']=='G6(a.1)'))
