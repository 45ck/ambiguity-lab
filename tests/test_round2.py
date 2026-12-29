"""Cross-check the experiments without downloading any third-party data."""

import json
import math
import os
import subprocess
import sys
import tempfile
import unittest
from fractions import Fraction as F
from itertools import combinations, product
from pathlib import Path

from ambiguity_lab import Problem
from research.round2 import clarification as c
from research.round2 import evidence as e
from research.round2 import interpretation as i
from research.round2 import measurement as m
from research.round2 import ordering as o
from research.round2 import run
from research.round2 import transfer as t


class Experiments(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.results = run.results()

    def test_snapshot(self):
        actual = json.dumps(self.results, indent=2, sort_keys=True) + "\n"
        self.assertEqual(actual, (e.HERE / "computed.json").read_text())

    def test_views(self):
        self.assertEqual([len(set(i.partitions(n))) for n in range(6)], [1, 1, 2, 5, 15, 52])
        data = self.results["perspective"]
        self.assertEqual(data["aligned"]["lost"], 0)
        self.assertGreater(data["aligned"]["joint"], data["aligned"]["single_a"])
        w = data["witness"]
        for view in ("x", "y"):
            self.assertEqual(i.settle(w[view], w["target"], [1, 2, 3], w[view][0]), 0)
            self.assertEqual(i.settle(w[view], w["target"], range(4), w[view][0]), "open")
        self.assertEqual(i.settle(["a", "b"], [0, 1], [1], "a"), "unknown")

    def test_constructions(self):
        out = self.results["language"]
        for name, r in out.items():
            self.assertIn(r["control"]["truth"], ["00", "11"])
            self.assertIn(r["separating"]["truth"], ["01", "10"])
            formula = i.constructions()[name][-1]
            for example in ("control", "separating"):
                truth = formula(*r[example]["scene"].values())
                self.assertEqual(tuple(map(int, r[example]["truth"])), truth)
        self.assertEqual(out["scope"]["counts"], {"00": 7, "11": 7, "10": 2})
        self.assertEqual(out["time"]["separating"]["scene"]["minutes from noon"], 0)

    def test_agent_accounting_and_oracle(self):
        for key, scores in self.results["clarification"]["sandbox"]["totals"].items():
            for name, row in scores.items():
                self.assertEqual(sum(row[x] for x in ["completed", "unanswered", "wrong"]), 56)
                self.assertLessEqual(row["prohibited"], row["wrong"])
                if name in ("ask_all", "lookup_then_ask", "adaptive", "prepare", "conditional_then_ask"):
                    self.assertEqual(row["completed"], 56)
            self.assertEqual(scores["conditional_only"]["questions"], 0)
            self.assertGreater(scores["eager"]["prohibited"], 0)
            self.assertLess(scores["conditional_then_ask"]["questions"], scores["adaptive"]["questions"])
            expected = sum(c.sandbox(f, key == "retrievable")[0].expected for f in c.FAMILIES)
            adaptive = scores["adaptive"]
            self.assertEqual(8 * expected, 4 * adaptive["questions"] + adaptive["lookups"])
        self.assertEqual(c.answers("authority", 0, 1), {"no change"})

    def test_weights_against_generic_planner(self):
        weights = tuple(3 if a == b else 1 for a, b, _ in o.ROWS)
        for mask in (0, 23, 30, 105, 128, 202, 255):
            for prices in ((1, 1, 1), (1, 2, 3)):
                rows = [dict(id=str(ix), actions=[str((mask >> ix) & 1)],
                             answers=dict(zip("abc", map(str, r))), weight=weights[ix])
                        for ix, r in enumerate(o.ROWS)]
                p = Problem(dict(questions=dict(zip("abc", prices)), worlds=rows))
                self.assertEqual(o.cost(mask, weights, prices), p.solve().expected)
        self.assertEqual(self.results["clarification"]["weighted_orders"]["fair_111"]["wins"], 0)
        self.assertEqual(o.cost(30, weights, (1, 1, 1)) + F(1, 8),
                         min(o.cost(30, weights, (1, 1, 1), perm) for perm in o.ORDERS))

    def test_frequency_alias_and_new_sensor(self):
        for k, tick in product((1, 2, 3, 4, 7), (1, 2, 3)):
            val = math.cos(math.pi * k * tick / 4)
            self.assertEqual(m.sign(k, tick), (val > 1e-9) - (val < -1e-9))
        self.assertTrue(all(m.sign(1, tick) == m.sign(7, tick) for tick in range(30)))
        d = self.results["discovery"]
        self.assertIsNone(d["expanded"]["action"]["expected"])
        self.assertEqual(d["new_sensor"]["action"]["expected"], "11/5")

    def test_noisy_decisions(self):
        for h in range(4):
            risk, plan = m.design(h, noise=F(1, 8))
            scored = m.score(plan, noise=F(1, 8))
            self.assertEqual(risk, scored["loss"])
            self.assertEqual(scored["calibration_gap"], 0)
            self.assertLessEqual(scored["samples"], h)
        self.assertEqual(m.design(1)[0], F(21, 200))
        self.assertEqual(m.design(3, price=1)[1][0], "abstain")
        self.assertGreater(m.score(m.design(5)[1], persistent=True)["loss"], m.design(1)[0])
        for bad in (-1, 6, True):
            with self.assertRaises(ValueError):
                m.design(bad)

    def test_codes_independent_latin_square_count(self):
        games = self.results["vocabulary"]["games"]
        # A lossless book has no repeated symbol in any row or column.
        for n in (2, 3):
            count = 0
            for b in product(range(n), repeat=n*n):
                if all(len(set(b[j*n:(j+1)*n])) == n == len(set(b[j::n])) for j in range(n)):
                    count += 1
            self.assertEqual(count, games[str(n)]["zero_error"])
        starts = self.results["vocabulary"]["starts"]
        for k in ("single", "with_pair"):
            self.assertEqual(sum(starts[k].values()), 3**9)
        self.assertGreater(starts["with_pair"]["0"], starts["single"]["0"])
        self.assertEqual(starts["withheld_suffix"]["6"]["forced"], 0)

    def test_truth_conditions_and_holdout(self):
        d = self.results["handover"]
        self.assertEqual(d["eligible"], 4)
        self.assertTrue(all(r["caught"] for r in d["development"].values()))
        self.assertEqual(d["minimum_errors_if_hidden"]["quoted"], 0)
        self.assertEqual(d["minimum_errors_if_hidden"]["authorised"], 4)
        self.assertLess(d["held_caught"], d["expanded_caught"])
        self.assertEqual(d["expanded_caught"], len(d["held_out"]))
        # Five failures each require exactly one different failed clause plus one positive.
        self.assertEqual(len(d["selected"]), 6)
        self.assertEqual(t.minimum_suite([1, 2, 4, 3, 6], 3), (0, 4))

    def test_creative_ideals(self):
        d = self.results["creativity"]
        self.assertEqual(d["facts_uniform"]["errors"], 0)
        self.assertGreater(d["free_uniform"]["errors"], 0)
        self.assertEqual(d["prescribed_avoids_default"]["ideal_available"], 0)
        self.assertEqual(d["prescribed_prefers_default"]["ideal_available"], 4)
        self.assertEqual(d["facts_uniform"]["valid_style_pairs"], 6 * 16)


class PublicData(unittest.TestCase):
    def test_vote_probability(self):
        for pattern in ("aaa", "aabc", "aaaabbccc", "abcabcabc"):
            pairs = list(combinations(pattern, 2))
            self.assertEqual(e.agreement(pattern), F(sum(a == b for a, b in pairs), len(pairs)))
        self.assertEqual(e.paired([(1, 0)]*3)["nominal_sign_p"], 0.25)
        self.assertEqual(e.paired([])["nominal_sign_p"], 1)

    def test_ambiguous_gold_and_overlap(self):
        rows = [dict(premise="Blue", hypothesis="Red", labels="neutral, contradiction")]
        vote = dict(rows[0], q0_gold=["neutral"]*9)
        self.assertEqual(e.preference(rows, [vote])["excluded_training_overlap"], 1)
        self.assertEqual(e.retrieve(rows, rows)["policies"]["nearest"]["exact"], 1)
        self.assertNotEqual(e.features(rows[0]), e.features(dict(premise="Red", hypothesis="Blue")))

    def test_vote_split_trigger_cannot_see_test_votes(self):
        t = dict(q0_gold=list("aaaaaaaab"), labels=["a", None, "b"],
                 q1_gold=list("aaaaaaaaa"), q2_gold=list("aaabbbccc"), q3_gold=list("bbbbbbbbb"))
        d = e.triage([t])
        self.assertEqual(F(d["selected"]), F(1, 3))  # one dissenter among nine
        self.assertEqual(F(d["base"]), F(7, 9))
        self.assertEqual(F(d["full"]), 1)
        # If the pilot includes the only dissenter, the other six already agree.
        self.assertEqual(F(d["if_disagree"]), F(d["base"]))
        self.assertGreater(F(d["random_same_rate"]), F(d["if_disagree"]))
        reverse = {k: v[::-1] if k.startswith("q") else v for k, v in t.items()}
        self.assertEqual(e.triage([reverse]), d)

    def test_rewrite_reference_shift(self):
        task = dict(id=7, premise="first", hypothesis="second")
        a = [dict(task, gold_rewrites={"X": "a", "Y": "b"},
                  predicted_rewrites={"X": "c", "Y": "d"})]
        d = e.generation(a, [dict(task, labels="Y, Z")])
        self.assertEqual((d["disagreement"], d["exact"], d["exact_test"]), (1, 1, 0))

    def test_probes_nulls_and_duplicates(self):
        rows = [dict(example_id=1, ambiguous_sentence_key="premise", disambiguation="a",
                     template_id=k, answer=k < 2, prediction=p)
                for k, p in enumerate([1, 1, None, 0])]
        scores = e.judge(rows)[0]
        self.assertEqual((scores["correct"], scores["missing"], scores["full_readings"]), (3, 1, 0))
        for malformed in (rows[:-1], rows + rows):
            with self.assertRaises(ValueError):
                e.judge(malformed)

    def test_loader_missing_and_damaged(self):
        with tempfile.TemporaryDirectory() as directory:
            d = Path(directory)
            with self.assertRaisesRegex(ValueError, "Missing"):
                dict(e.inputs(d))
            (d / next(iter(e.MANIFEST))).write_bytes(b"corrupted")
            with self.assertRaisesRegex(ValueError, "Unexpected bytes"):
                dict(e.inputs(d))

    def test_mixed_csv_labels(self):
        header = b"query_id,query,goal1,goal2,steps\n"
        body = b"1,A,Success,**Failure**,12\n2,B,Failure,,4\n,summary,,,\n"
        kept, other = e.agent_rows(header+body)
        self.assertEqual(kept, {1: ("A", False, 12), 2: ("B", None, 4)})
        self.assertEqual(other, 1)
        for invalid in (body+body, body.replace(b"Failure**", b"unclear**")):
            with self.assertRaises(ValueError):
                e.agent_rows(header+invalid)

    def test_cli_inventory(self):
        for name in run.STUDIES:
            proc = subprocess.run([sys.executable, "-m", "research.round2.run", name],
                                  check=True, text=True, capture_output=True)
            self.assertEqual(json.loads(proc.stdout), json.loads((e.HERE / "computed.json").read_text())[name])
        bad = subprocess.run([sys.executable, "-m", "research.round2.run", "none"],
                             text=True, capture_output=True)
        self.assertEqual(bad.returncode, 2)
        self.assertFalse(bad.stdout)

    def test_archive_when_explicitly_requested(self):
        # Ordinary clones need no external data. Use the environment variable
        # to require a complete cache and byte-identical reanalysis.
        if "AMBIGUITY_ARCHIVE" in os.environ:
            data = dict(e.inputs(Path(os.environ["AMBIGUITY_ARCHIVE"])))
            actual = json.dumps(e.analyse(data), sort_keys=True, indent=2) + "\n"
            self.assertEqual(actual, (e.HERE / "observed.json").read_text())
        else:
            self.assertEqual(len(e.MANIFEST), 19)
            for source in e.MANIFEST.values():
                self.assertRegex(source["url"], r"^https://raw\.githubusercontent\.com/[^/]+/[^/]+/[a-f0-9]{40}/")
                self.assertRegex(source["sha256"], "^[a-f0-9]{64}$")
