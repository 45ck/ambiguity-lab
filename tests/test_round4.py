"""Independent examples, negative controls and reproducibility of the 128-entry register."""

import csv
import hashlib
import os
import unittest
from collections import Counter, defaultdict
from itertools import permutations, product
from pathlib import Path

from research.round4 import (
    annotations,
    finite,
    inference,
    instruments,
    ninth,
    readers,
    run,
    score,
)

HERE = inference.HERE


class Register(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = run.run()

    def test_all_rows_and_files(self):
        self.assertEqual(
            set(self.data), {a + str(i) for a in "ABCDEFGHIJKLMNOP" for i in range(1, 9)}
        )
        kinds = Counter(row["evidence"] for row in self.data.values())
        self.assertEqual(
            kinds,
            {
                "Constructed": 74,
                "Model probe": 10,
                "Reanalysis": 11,
                "Reader preflight": 31,
                "Live timing": 1,
                "Sensor replay": 1,
            },
        )
        for file, text in run.files(self.data).items():
            with self.subTest(file=file):
                self.assertEqual((HERE / file).read_text(), text)
        with (HERE / "register.csv").open(newline="") as f:
            rows = list(csv.DictReader(f))
        self.assertEqual([x["ID"] for x in rows], sorted(self.data))
        self.assertTrue(all(all(x.values()) for x in rows))

    def test_readers_are_not_results(self):
        for k in readers.PAIRS:
            r = self.data[k]
            self.assertEqual(r["evidence"], "Reader preflight")
            self.assertEqual(r["metrics"]["participants"], 0)
            groups = Counter((s["arm"], tuple(s["options"])) for s in readers.schedule(k))
            self.assertEqual(sorted(groups.values()), [4] * 4)
        with self.assertRaises(ValueError):
            list(readers.schedule("B8", 3))

    def test_earlier_replay_integrity(self):
        for line in (HERE / "replay" / "SHA256SUMS").read_text().splitlines():
            digest, name = line.split("  ")
            self.assertEqual(
                digest, hashlib.sha256((HERE / "replay" / name).read_bytes()).hexdigest()
            )

    def test_adaptive_policy_dominance(self):
        for scenario in self.data["P3"]["metrics"].values():
            for row in scenario:
                self.assertLessEqual(row["adaptive"], row["fixed_skip"])
                self.assertLessEqual(row["fixed_skip"], row["fixed"])
        unit = self.data["P3"]["metrics"]["(1, 1, 1)"][0]
        self.assertEqual((unit["adaptive"], unit["fixed_skip"], unit["fixed"]), (2, 2, 2.5))

    def test_grid_counterexample(self):
        a, b = self.data["C3"]["metrics"]["example"]
        self.assertEqual(finite.patches(a), finite.patches(b))
        self.assertNotEqual(finite.path(a), finite.path(b))
        self.assertEqual(finite.depth((tuple(a), tuple(b))), 1)
        self.assertFalse(finite.path((0, 1, 1, 0)))
        with self.assertRaises(ValueError):
            finite.path((1, 1, 1))

    def test_patch_class_count_by_independent_flood(self):
        groups = defaultdict(set)
        for mask in range(65536):
            cells = {(i // 4, i % 4) for i in range(16) if mask & (1 << i)}
            blocks = tuple(
                sorted(
                    tuple((i + u, j + v) in cells for u, v in product((0, 1), repeat=2))
                    for i, j in product(range(3), repeat=2)
                )
            )
            reach = {x for x in cells if x[1] == 0}
            while True:
                more = {
                    x
                    for x in cells - reach
                    if any(abs(x[0] - y[0]) + abs(x[1] - y[1]) == 1 for y in reach)
                }
                if not more:
                    break
                reach.update(more)
            groups[blocks].add(any(x[1] == 3 for x in reach))
        self.assertEqual(
            sum(len(v) > 1 for v in groups.values()), self.data["C3"]["metrics"]["conflicting"]
        )
        self.assertEqual(len(groups), 42692)

    def test_controlled_edit_and_repair(self):
        self.assertEqual(self.data["D2"]["metrics"]["useful_lost"], 32)
        self.assertEqual(self.data["D7"]["metrics"], {"impossible": 50, "solvable": 78})
        self.assertGreater(self.data["D8"]["metrics"]["action_conflict_0"], 0)
        self.assertEqual(self.data["D8"]["metrics"]["action_conflict_1"], 0)
        self.assertEqual(self.data["G3"]["metrics"]["threshold_error"], 81)
        self.assertEqual(self.data["O3"]["metrics"]["csv_min_errors"], 2)

    def test_programs_and_mutations(self):
        r = self.data["O1"]["metrics"]
        self.assertEqual(len(r["programs"]), 6)
        for a, b, c in r["programs"]:
            self.assertEqual([a * x * x + b * x + c for x in (0, 1)], [0, 1])
        self.assertEqual(len(set(r["outputs"])), 6)
        self.assertEqual(self.data["O5"]["metrics"]["boundary_survive"], 0)

    def test_costs_and_thresholds(self):
        self.assertLess(
            self.data["F4"]["metrics"]["0"]["repeat"], self.data["F4"]["metrics"]["0"]["switch"]
        )
        self.assertGreater(
            self.data["F4"]["metrics"]["1"]["repeat"], self.data["F4"]["metrics"]["1"]["switch"]
        )
        self.assertTrue(all(v["errors_block_1"] == 0 for v in self.data["F8"]["metrics"].values()))
        self.assertEqual(self.data["N7"]["metrics"]["example_solved_by_six_bits"], 24)

    def test_plot_switches(self):
        self.assertEqual(
            sum(r["views"] for r in self.data["P4"]["metrics"]["flips"].values()), 1024
        )
        self.assertEqual(self.data["P6"]["metrics"]["held_out"], 48)
        for v in self.data["P2"]["metrics"].values():
            self.assertEqual(v["unresolved"], 0)
        self.assertEqual(self.data["P2"]["metrics"]["0"]["lost"], 0)


class Evidence(unittest.TestCase):
    def test_balanced_answer_orders(self):
        observed = defaultdict(set)
        for i, k, arm, text, order, y in inference.prompts():
            self.assertIn("Answer with one letter", text)
            observed[i].add(order)
            if y is not None and y not in order:
                self.assertEqual((k, arm), ("C1", "missing_forced"))
        for orders in observed.values():
            n = len(next(iter(orders)))
            self.assertEqual(orders, set(permutations(range(n))))
        self.assertEqual(sum(map(len, observed.values())), 1084)

    def test_reject_malformed_trials(self):
        for p in (-1, False, 3):
            data = score.load("small.json")
            data["picks"][0] = p
            with self.assertRaises(ValueError):
                score.score(data)
        data = score.load("base.json")
        data["generations"].pop()
        with self.assertRaises(ValueError):
            score.score(data)
        data = score.load("ninth.json")
        data["small"].pop()
        with self.assertRaises(ValueError):
            ninth.evaluate(data)

    def test_ninth_vote_ceiling_independent(self):
        # A perfect final voter can make either substantive answer the unique
        # winner iff both lead the eight-vote baseline (including a tie).
        groups = defaultdict(Counter)
        with (HERE / "replay" / "ballots.csv").open() as f:
            for r in csv.DictReader(f):
                if r["case"].endswith("-missing"):
                    groups[r["case"], r["order"]][r["choice"]] += 1
        eligible = sum(v["0"] == v["1"] == max(v.values()) for v in groups.values())
        self.assertEqual((len(groups), eligible), (84, 8))
        result = ninth.evaluate(score.load("ninth.json"))
        for k, m in result.items():
            self.assertEqual(m["n"], 168)
            for method in ["pool", "route", "oracle_pool"]:
                self.assertEqual(
                    sum(m[method + "_" + x] for x in ["ask", "wrong", "correct", "tie"]), 168
                )
            if "_missing_" in k:
                self.assertEqual(m["oracle_pool_both_criteria_correct"], eligible)
                self.assertLessEqual(m["pool_both_criteria_correct"], eligible)

    def test_reader_order_sensitivity(self):
        counts = Counter()
        for m in ("base", "small"):
            data = score.load(m + ".json")
            self.assertEqual(data["model"], m)
            self.assertEqual(sum(map(len, data["generations"])), 82)
            scored = score.score(data)
            for k in readers.PAIRS:
                counts.update(scored[k]["contrast"])
        self.assertEqual(counts, {"arm_flips": 10, "order_flips": 106})

    def test_measurement_controls(self):
        trace = [
            dict(shape="early", cpu_fraction=[0, 1] + [0] * 8),
            dict(shape="idle", cpu_fraction=[0] * 10),
        ]
        result = instruments.detect(trace)
        self.assertEqual(
            (result["trigger_caught"], result["trigger_bins_read"], result["middle_caught"]),
            (1, 12, 0),
        )
        with self.assertRaises(ValueError):
            instruments.detect([dict(shape="idle", cpu_fraction=[0])])
        for matrix in score.load("rotations.json").values():
            self.assertEqual(list(map(sum, matrix)), [2947] * 4)

    def test_missing_ratings_never_enter_training(self):
        a = dict(a=5, b=5, c=1)
        b = dict(a=2, b=2, c=4)
        c = Counter()
        instruments.compare_sets(["a", "b", "c"], [a, b], dict(a=1, b=1, c=5), c)
        self.assertEqual((c["average_hits"], c["coverage_hits"]), (0, 1))

    def test_pinned_archives_when_requested(self):
        if "AMBIGUITY_ARCHIVE" in os.environ:
            folder = Path(os.environ["AMBIGUITY_ARCHIVE"])
            self.assertEqual(instruments.curation(folder), score.load("curation.json"))
            self.assertEqual(annotations.analyse(folder), score.load("annotations.json"))
        if "AMBIGUITY_ROUND3" in os.environ:
            self.assertEqual(
                instruments.rotations(Path(os.environ["AMBIGUITY_ROUND3"])),
                score.load("rotations.json"),
            )
        self.assertEqual(score.load("annotations.json")["coverage"]["rows"], 542)
