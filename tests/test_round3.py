"""Replay the new studies without models, network, device access or participants."""

import json
import os
import subprocess
import sys
import tempfile
import unittest
from collections import Counter
from fractions import Fraction as F
from itertools import combinations
from pathlib import Path
from unittest.mock import patch

from research.round3 import generate, models, sampling, trial, votes
from research.round3.cases import cases, prompts
from research.round3.compare import compare, load, resample
from research.round3.sources import PINS, HERE, fetch


class Panels(unittest.TestCase):
    def test_disjoint_by_enumeration(self):
        for labels in ("aaabbcc", "aaabbb", "aaaabbc", "aaaaa", "abcd"):
            for k in range(2, len(labels)-1):
                values = Counter()
                for a in combinations(range(len(labels)), k):
                    trigger = len({labels[i] for i in a}) > 1
                    for u, v in combinations(set(range(len(labels))) - set(a), 2):
                        mismatch = labels[u] != labels[v]
                        values.update(n=1, flag=trigger, mismatch=mismatch, both=trigger and mismatch)
                expected = tuple(F(values[i], values["n"]) for i in ("flag", "mismatch", "both"))
                self.assertEqual(votes.panel(tuple(Counter(labels).values()), k), expected)
        with self.assertRaises(ValueError):
            votes.panel((1, 1, 1), 2)

    def test_no_contrast(self):
        with self.assertRaises(ValueError):
            votes.stats([[5, 0, 0]]*10, 3)

    def test_aggregate_identities(self):
        d = load("humans")
        self.assertEqual(sum(r["votes"] for r in d.values()), 311300)
        for r in d.values():
            for p in r["panels"].values():
                w = F(p["flag_rate"])
                self.assertEqual(w*F(p["flagged_disagreement"]) + (1-w)*F(p["unflagged_disagreement"]),
                                 F(p["baseline"]))


class Instrument(unittest.TestCase):
    def test_key_and_prompt_separation(self):
        items = list(cases())
        self.assertEqual(len({x["key"] for x in items}), 56)
        self.assertEqual(Counter(r["correct"] for r in items), {0: 21, 1: 21, 2: 14})
        for flip in (0, 1):
            for family in trial.FAMILIES:
                same, missing, k0, k1 = [next(r for r in items if
                    r["key"] == f"{family}-{flip}-{kind}") for kind in ("same", "missing", "known0", "known1")]
                self.assertEqual(same["correct"], k0["correct"])
                self.assertNotEqual(k0["correct"], k1["correct"])
                self.assertEqual(missing["correct"], 2)
                self.assertEqual(missing["text"].split("No criterion")[0], k0["text"].split("Use ")[0])

    def test_counterbalanced_order_and_replay(self):
        jobs = {}
        for r, mode, order, q in prompts():
            self.assertEqual(q, trial.stimulus(r, mode, order))
            jobs[models.identity(r, mode, order)] = q
        self.assertEqual(len(jobs), 1456)
        self.assertEqual(len(set(jobs.values())), 1456)
        for r, mode, order, q in generate.trials():
            self.assertEqual(jobs[models.identity(r, mode, order)], q)
        for name in ("small", "base"):
            raw = load(name)
            self.assertEqual(compare(raw, load("greedy-"+name)), load("comparison")[name])
            raw["responses"].popitem()
            with self.assertRaises(ValueError):
                models.score(raw)

    def test_family_uncertainty(self):
        self.assertEqual(resample([1, -1], 4), dict(delta="0", low="-1/2", high="1/2"))
        self.assertEqual(resample([1, 1, 1], 9), dict(delta="1/3", low="1/3", high="1/3"))

    def test_always_first_control(self):
        synthetic = {"responses": {models.identity(i, c, o): dict(index=0, top_is_option=True)
                                    for i, c, o, _ in prompts()}}
        r = models.score(synthetic)["totals"]
        self.assertEqual(r["ordinary"]["correct"], 112)
        self.assertEqual(r["ordinary"]["sensitive"], 56)
        self.assertEqual(r["forced"]["correct"], 42)

    def test_free_decoding_contract(self):
        choices = ("first title", "second title", "ask")
        order = [2, 0, 1]
        for text in ("B", "(B)", "(B) first title.", "First Title"):
            self.assertEqual(generate.interpret(text, choices, order), 0)
        for invalid in ("A or B", "(B) second title", "maybe", "B)", "A explanation", ""):
            self.assertIsNone(generate.interpret(invalid, choices, order))

    def test_schedule_and_clock(self):
        bank = trial.resources()
        self.assertEqual(trial.rehearse(), load("rehearsal"))
        self.assertEqual(trial.rehearse()["unique_assignments"], 560)
        for slot in range(80):
            self.assertEqual(len(set(i["family"] for i, _, _, _ in trial.schedule(slot))), 7)
        ticks = iter(range(21))
        rows = trial.session(0, bank, lambda msg, keys: keys[0], lambda: next(ticks))
        scored = trial.score(0, rows, bank)
        self.assertEqual(scored["predict_ms"], 7000)
        self.assertEqual(scored["review_ms"], 7000)
        self.assertEqual(scored["model_correct"] + scored["repaired"] - scored["introduced"],
                         scored["final_correct"])
        rows[0]["forecast"] = -1
        with self.assertRaises(ValueError):
            trial.score(0, rows, bank)
        with self.assertRaises(ValueError):
            trial.schedule(80)

    def test_private_session_cancel_and_save(self):
        with tempfile.TemporaryDirectory() as d:
            dst = Path(d) / "session.json"
            cmd = [sys.executable, "-m", "research.round3.trial", "--slot", "1", "--save", str(dst)]
            for seq in ("stop\n", "START\nQ\n", "START\n"+"A\n"*14+"discard\n"):
                subprocess.run(cmd, text=True, input=seq, capture_output=True, check=True)
                self.assertFalse(dst.exists())
            subprocess.run(cmd, text=True, input="START\n"+"A\n"*14+"SAVE\n", capture_output=True, check=True)
            self.assertEqual(len(json.loads(dst.read_text())["records"]), 7)
            denied = subprocess.run([*cmd[:-1], str(HERE/"record.json")], capture_output=True, text=True, input="")
            self.assertNotEqual(denied.returncode, 0)


class Sensors(unittest.TestCase):
    def test_public_trace(self):
        d = load("sensor")
        self.assertEqual(sampling.analyse(d["trace"]), d["analysis"])
        self.assertEqual(len(d["trace"]), 121)
        self.assertTrue(all(r is not None and len(r) == 3 for r in d["trace"]))
        for i, stats in d["analysis"]["stride"].items():
            self.assertEqual(stats["updates"], stats["all_phase_counts"][0])
            self.assertEqual(len(stats["all_phase_counts"]), int(i))

    def test_stale_field_and_clock_reversal(self):
        raw = [[0, 0, 101, -12], [5, 0, 105, -12], None, [15, 8, 101, -12]]
        public = sampling.anonymise(raw)
        self.assertEqual(public, [[0, 0, 0], [5, 0, 1], None, [15, 8, 0]])
        d = sampling.analyse(public)
        self.assertEqual(d["summary"]["changed_inside_stamp"], 1)
        self.assertEqual(d["summary"]["missing"], 1)
        with self.assertRaises(ValueError):
            sampling.analyse(public[::-1])

    def test_two_complement_and_missing(self):
        text = '"Voltage" = 123\n"InstantAmperage" = 18446744073709551613\n"UpdateTime" = 1'
        with patch.object(subprocess, "check_output", return_value=text):
            self.assertEqual(sampling.reading(), (1, -3, 123))
        with patch.object(subprocess, "check_output", return_value=""):
            with self.assertRaises(ValueError):
                sampling.reading()

    def test_subject_split_and_confusions(self):
        data = load("motion")
        self.assertEqual((data["train_people"], data["test_people"]), (21, 9))
        for stride, methods in data["stride"].items():
            base = methods["acceleration"]["correct"]
            for metrics in list(methods.values()) + [data["exploratory"][stride]["evaluation"]]:
                table = metrics["confusion"]
                self.assertEqual(sum(map(sum, table)), 2947)
                self.assertEqual(sum(row[i] for i, row in enumerate(table)), metrics["correct"])
                self.assertEqual(base + metrics["gained"] - metrics["lost"], metrics["correct"])
        self.assertEqual(sum(x["novel"] for x in data["omission"].values()), 2947)

    def test_pinned_inputs(self):
        self.assertEqual(len(PINS), 9)
        for name, source in PINS.items():
            self.assertEqual(Path(name).name, name)
            self.assertRegex(source["sha256"], "^[a-f0-9]{64}$")
        with tempfile.TemporaryDirectory() as d:
            f = Path(d)/"har.zip"
            f.write_bytes(b"invalid")
            with self.assertRaises(ValueError):
                fetch(Path(d), "motion")
            self.assertEqual(f.read_bytes(), b"invalid")

    def test_archived_inputs_if_supplied(self):
        if "AMBIGUITY_ROUND3" in os.environ:
            from research.round3.motion import run
            path = Path(os.environ["AMBIGUITY_ROUND3"])
            self.assertEqual(votes.run(path), load("humans"))
            self.assertEqual(run(path), load("motion"))
        else:
            self.assertEqual(set(load("humans")), {"snli", "mnli_m"})
