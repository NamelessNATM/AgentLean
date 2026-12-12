"""Reconcile anonymous G5.1 published observations; no live model calls."""
import csv
from decimal import Decimal as D
from pathlib import Path
import statistics
import unittest

ROOT = Path(__file__).resolve().parents[1] / "benchmarks"

class G51EvidenceTests(unittest.TestCase):
    def test_job_timing(self):
        with (ROOT / "g5.1-jobs.csv").open(newline="") as f:
            jobs = list(csv.DictReader(f))
        self.assertEqual(len(jobs), 32)
        self.assertEqual([int(j["job_ordinal"]) for j in jobs], list(range(1, 33)))
        durations, tails, last = [], [], []
        for j in jobs:
            d = D(j["duration_seconds"])
            o = [D(v) for v in j["owner_observation_offsets_seconds"].split()]
            self.assertEqual(o, sorted(o))
            self.assertTrue(all(0 < v < d for v in o))
            durations.append(d)
            tails.append(d - (o[-1] if o else D(0)))
            if d > 0:
                last.append(o[-1] if o else D(0))
            self.assertEqual(j["delivery_state"], "queued")
            self.assertEqual(j["exit_code"], "0" if j["outcome"] == "succeeded" else "101")
        self.assertEqual(sum(j["outcome"] == "succeeded" for j in jobs), 26)
        self.assertEqual(sum(durations), D(3277))
        self.assertEqual(sum(tails), D("2946.064"))
        self.assertEqual(max(tails), D("487.927"))
        self.assertEqual(statistics.median(last), D("9.073"))
        self.assertEqual([sum(v >= n for v in tails) for n in (20, 60, 120)], [29, 18, 9])
        self.assertEqual(sum(v <= D("12.1") for v in last), 29)

    def test_model_accounting(self):
        with (ROOT / "g5.1-models.csv").open(newline="") as f:
            rows = list(csv.DictReader(f))
        for generation, expected in [("G5", (485, 43052139, 42080896)), ("G5.1", (567, 58452057, 57566208))]:
            selected = [r for r in rows if r["generation"] == generation]
            self.assertEqual(tuple(sum(int(r[k]) for r in selected) for k in ("records", "input_tokens", "cached_input_tokens")), expected)
        owners = {r["generation"]: r for r in rows if r["role"] == "Terra"}
        self.assertEqual([(int(owners[g]["poll_tagged_calls"]), int(owners[g]["outer_calls"])) for g in ("G5", "G5.1")], [(95, 375), (2, 493)])
