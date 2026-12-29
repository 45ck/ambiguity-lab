"""Check the public decision path against explicit outcome tapes and earlier solvers."""

import argparse
import json
import os
import subprocess
import sys
import unittest
from fractions import Fraction as F
from itertools import product
from pathlib import Path
from random import Random

from ambiguity_lab import Decision, Limit, Problem, follow
from ambiguity_lab.__main__ import observation_cli
from research.round5 import archives, exact, reference, transfer

ROOT = Path(__file__).resolve().parents[1]
STUDY = ROOT / "research" / "round5"


def example(name):
    return json.loads((ROOT / "examples" / (name + ".json")).read_text())


def root(report, k="optimal"):
    return report["plans"][k]["nodes"][0]


class Observable(unittest.TestCase):
    def test_inspection(self):
        model = Decision(example("inspection"))
        r = model.analyze(compare=True)
        self.assertEqual(
            r["cheapest_change"],
            {
                "cost": "1",
                "evidence": {"Quick screen": "flag"},
                "probability": "7/50",
                "best": ["rework"],
                "advantage": "145/7",
            },
        )
        self.assertEqual(root(r)["question"], "Bench test")
        self.assertEqual(root(r)["expected_total"], "11/2")
        self.assertEqual(r["net_saving"], "9/2")
        self.assertEqual(r["observations"][0]["total_if_first"], "13/2")
        self.assertEqual(r["observations"][0]["regret_if_first"], "1")
        self.assertEqual(r["observations"][0]["net_value"], "19/10")
        self.assertEqual(r["plans"]["guaranteed_change"], None)
        self.assertEqual(r["fixed"]["questions"], ["Bench test"])
        self.assertEqual(root(r, "certainty")["expected_spend"], "4")
        self.assertEqual(model.cheapest()["cheapest_change"], r["cheapest_change"])
        self.assertEqual(
            follow(r["plans"]["optimal"], {"Bench test": "pass"})["action"], "dispatch"
        )
        self.assertEqual(follow(r["plans"]["optimal"], {})["question"], "Bench test")
        with self.assertRaises(ValueError):
            follow(r["plans"]["optimal"], {"Bench test": "ok"})

    def test_evidence_and_budget(self):
        m = Decision(example("inspection"))
        self.assertEqual(root(m.analyze(budget=1))["question"], "Quick screen")
        self.assertIsNone(m.analyze(budget=1)["observations"][1]["total_if_first"])
        self.assertIsNone(m.cheapest(budget=0)["cheapest_change"])
        after = m.analyze({"Quick screen": "flag"}, budget=3)
        self.assertEqual(after["posterior"], {"sound": "9/14", "faulty": "5/14"})
        self.assertEqual(after["best_now"], ["rework"])
        self.assertEqual(root(after)["expected_spend"], "0")
        self.assertEqual(
            m.analyze({"Bench test": "fail"}, current="dispatch")["cheapest_change"]["cost"], "0"
        )
        self.assertEqual(root(m.analyze({"Bench test": "fail"}))["action"], "rework")

    def test_changes_that_should_not_be_bought(self):
        model = Decision(example("backup"))
        r = reference.check(model, example("backup"), 3)
        self.assertEqual(root(r)["action"], "central")
        self.assertEqual(root(r, "guaranteed_change")["change_probability"], "1")
        self.assertEqual(root(r, "guaranteed_change")["expected_spend"], "3")
        self.assertEqual(r["observations"][0]["net_value"], "-1")
        self.assertIsNone(model.analyze(budget=2)["plans"]["guaranteed_change"])

    def test_complementary_tests_and_ties(self):
        model = Decision(example("paired"), mistake=10)
        r = model.analyze(current="match", compare=True)
        self.assertEqual(r["best_now"], ["differ", "match"])
        self.assertTrue(all(o["change_probability"] == "0" for o in r["observations"]))
        self.assertEqual(r["cheapest_change"]["cost"], "2")
        self.assertEqual(r["cheapest_change"]["best"], ["differ"])
        self.assertEqual(root(r, "myopic")["expected_total"], "5")
        self.assertEqual(root(r)["expected_total"], "2")
        self.assertEqual(root(r)["change_probability"], "1/2")
        self.assertIsNone(model.analyze(budget=1)["cheapest_change"])
        self.assertEqual(root(model.analyze(current="match", budget=1))["action"], "match")
        for a, b in product(["off", "on"], repeat=2):
            leaf = follow(r["plans"]["optimal"], {"Check left": a, "Check right": b})
            self.assertEqual(leaf["action"], "match" if a == b else "differ")
            self.assertEqual(len(leaf["used"]), 2)

    def test_unequal_likelihood_scales_and_costs(self):
        data = example("inspection")
        data["questions"]["Quick screen"] = "1/5"
        data["worlds"][1]["answers"]["Quick screen"] = {"flag": 7, "clear": 7, "void": 0}
        r = reference.check(Decision(data), data, F(9, 2))
        self.assertEqual(r["cheapest_change"]["probability"], "7/50")
        self.assertEqual(r["cheapest_change"]["cost"], "1/5")
        self.assertNotIn("void", r["observations"][0]["answers"])
        data["questions"]["Quick screen"] = 0
        self.assertEqual(Decision(data).cheapest(budget=0)["cheapest_change"]["cost"], "0")

    def test_constant_answer_consumes_budget(self):
        data = example("inspection")
        data["questions"]["Redundant"] = 1
        for w in data["worlds"]:
            w["answers"]["Redundant"] = "ok"
        r = Decision(data).analyze(budget=4)
        row = next(x for x in r["observations"] if x["question"] == "Redundant")
        self.assertEqual(row["gross_value"], "0")
        self.assertEqual(row["total_if_first"], "91/10")
        self.assertEqual(row["change_probability"], "0")

    def test_shared_optimum_and_no_action(self):
        data = {
            "questions": {},
            "worlds": [
                {"id": "x", "answers": {}, "losses": {"a": 2, "b": 3}},
                {"id": "y", "answers": {}, "losses": {"a": 3, "b": 3}},
            ],
        }
        r = Decision(data).analyze(compare=True)
        self.assertEqual(r["certain_now"], ["a"])
        self.assertEqual(r["risk_now"], "5/2")
        self.assertEqual(r["perfect_information_value"], "0")
        self.assertEqual(root(r, "certainty")["expected_spend"], "0")
        data = example("overlap")
        r = Decision(data, mistake=10).analyze()
        self.assertIsNone(r["plans"]["certainty"])
        self.assertIsNone(r["cheapest_change"])
        data["worlds"][0]["actions"] = []
        with self.assertRaises(ValueError):
            Decision(data, mistake=10)

    def test_prior_solver_agreement_and_alternative_input(self):
        d = example("fieldwork")
        r = Decision(d, mistake=100).analyze()
        self.assertEqual(F(root(r, "certainty")["expected_spend"]), Problem(d).solve().expected)
        d["worlds"].reverse()
        self.assertEqual(r, Decision(d, mistake=100).analyze())

    def test_repeated_channels_are_not_deleted(self):
        d = {
            "questions": {"a": 1, "b": 1, "c": 1},
            "worlds": [
                {
                    "id": "P",
                    "weight": 7,
                    "losses": {"P": 0, "Q": 100},
                    "answers": {q: {"x": 1, "y": 3} for q in "abc"},
                },
                {
                    "id": "Q",
                    "weight": 1,
                    "losses": {"P": 100, "Q": 0},
                    "answers": {q: {"x": 3, "y": 1} for q in "abc"},
                },
            ],
        }
        r = reference.check(Decision(d), d, 3)
        self.assertEqual(r["cheapest_change"]["evidence"], {"a": "x", "b": "x"})
        self.assertEqual(len({v["total_if_first"] for v in r["observations"]}), 1)
        self.assertEqual(
            Decision(d).cheapest({"a": "x"})["cheapest_change"]["evidence"], {"b": "x"}
        )
        d["questions"]["b"] = 0
        self.assertEqual(reference.check(Decision(d), d, 1)["cheapest_change"]["cost"], "1")

    def test_invalid_cases(self):
        for key, value in [
            ("weight", 0),
            ("weight", False),
            ("id", ""),
            ("answers", {}),
            ("losses", {"dispatch": 0}),
            ("extra", True),
            ("answers", {"Quick screen": {"yes": 0}, "Bench test": "fail"}),
        ]:
            data = example("inspection")
            data["worlds"][0][key] = value
            with self.subTest(field=key), self.assertRaises(ValueError):
                Decision(data)
        for value in (-1, True, 0.3, "1/0", "nan", None):
            data = example("inspection")
            data["questions"]["Bench test"] = value
            with self.assertRaises(ValueError):
                Decision(data)
        m = Decision(example("inspection"))
        for args in [
            {"given": {"unknown": "yes"}},
            {"given": {"Bench test": "maybe"}},
            {"limit": 0},
            {"budget": -2},
            {"current": "missing"},
        ]:
            with self.assertRaises(ValueError):
                m.analyze(**args)
        with self.assertRaises(Limit):
            m.analyze(limit=1)
        with self.assertRaises(Limit):
            m.cheapest(limit=1)

    def test_fresh_independent_draws(self):
        rng = Random(90219)
        for i in range(40):
            data = exact.random_case(rng)
            # Additional ternary outcomes, missing reply and fractional prices.
            for j, w in enumerate(data["worlds"]):
                w["answers"]["a"] = {"green": j + 1, "red": 3, "unavailable": 1}
            data["questions"]["a"] = "0.25"
            r = reference.check(Decision(data), data, i % 6)
            self.assertGreaterEqual(F(r["net_saving"]), 0)
            self.assertGreaterEqual(F(r["perfect_information_value"]), F(r["net_saving"]))
            for item in r["observations"]:
                self.assertEqual(sum(F(a["probability"]) for a in item["answers"].values()), 1)
                if item["affordable"]:
                    self.assertGreaterEqual(F(item["regret_if_first"]), 0)


class Command(unittest.TestCase):
    def cli(self, *args, text="", code=0):
        p = subprocess.run(
            [sys.executable, "-B", "-m", "ambiguity_lab", "observe", *args],
            input=text,
            text=True,
            capture_output=True,
            check=False,
            cwd=ROOT,
        )
        self.assertEqual(p.returncode, code, p.stderr)
        return p

    def test_controls_and_recovery(self):
        cli = argparse.ArgumentParser()
        observation_cli(cli)
        inventory = {name for action in cli._actions for name in action.option_strings}
        self.assertEqual(
            inventory,
            {
                "-h",
                "--help",
                "--budget",
                "--current",
                "--given",
                "--mistake",
                "--change-only",
                "--compare",
                "--limit",
                "--json",
            },
        )
        self.assertIn("--given", self.cli("--help").stdout)
        case = "examples/inspection.json"
        self.assertIn("Recommended next observation Bench test", self.cli(case, "--compare").stdout)
        self.assertIn(
            "Stop and choose rework", self.cli(case, "--given", '{"Bench test":"fail"}').stdout
        )
        obj = json.loads(
            self.cli(
                "-",
                "--json",
                "--budget",
                "1",
                "--change-only",
                text=json.dumps(example("inspection")),
            ).stdout
        )
        self.assertEqual(obj["cheapest_change"]["cost"], "1")
        self.assertNotIn("plans", obj)
        result = json.loads(
            self.cli(
                "examples/paired.json", "--mistake", "10", "--current", "match", "--json"
            ).stdout
        )
        self.assertEqual(result["current"], "match")
        for options in [
            ("--compare", "--change-only"),
            ("--limit", "1"),
            ("--given", "null"),
            ("--given", '{"Bench test":"fail","Bench test":"pass"}'),
            ("--budget", "-1"),
        ]:
            self.assertEqual(self.cli(case, *options, code=2).stdout, "")
        self.assertEqual(self.cli("examples/absent-file.json", code=2).stdout, "")
        self.assertIn("Bench test", self.cli(case).stdout)


class ObservationExperiments(unittest.TestCase):
    def test_aggregated_disjoint_draws(self):
        d = archives.joint_draws((2, 1, 1))
        self.assertEqual(sum(d.values()), 24)
        self.assertEqual(d["0012"], 2)
        self.assertNotIn("0001", d)

    def test_cost_tie_changes_the_held_out_result(self):
        # Two equally priced observations. Training labels depend only on
        # the second. The test labels reverse that relationship.
        train = {"000": 2, "011": 1, "100": 2, "111": 1}
        test = {"001": 1, "010": 1, "101": 1, "110": 1}
        r = transfer.evaluate(train, test, {"left": 1, "right": 1}, 10)
        self.assertEqual(r["first"], "right")
        self.assertEqual(r["policies"]["evidence"]["matching_fraction"], "1/2")
        self.assertEqual(r["one_step"]["left"]["changed"], 0)
        self.assertEqual(r["one_step"]["right"]["changed"], 2)
        self.assertEqual(r["one_step"]["right"]["wrong"], 4)
        self.assertEqual(r["policies"]["evidence"]["mean_total"], 11)
        self.assertEqual(r["policies"]["stop"]["mean_total"], 5)

    def test_input_counts_and_replay(self):
        counts = json.loads((STUDY / "counts.json").read_text())
        for source in counts["votes"].values():
            self.assertEqual(sum(source["counts"].values()), source["items"] * 100 * 99 * 98 * 97)
        if "AMBIGUITY_ROUND3" in os.environ:
            self.assertEqual(archives.compile_counts(Path(os.environ["AMBIGUITY_ROUND3"])), counts)
        results = json.loads((STUDY / "transfer.json").read_text())
        self.assertEqual(results["unseen_motion_windows"], 8)
        self.assertEqual(results["motion"]["20"]["policies"]["optimal"]["mass"], 2947)
        # Refit from aggregate labels on one price with no archive downloads.
        from_a = counts["votes"]["snli"]["counts"]
        from_b = counts["votes"]["mnli_m"]["counts"]
        actual = transfer.evaluate(from_a, from_b, {"first": 1, "second": 1, "third": 1}, 20)
        self.assertEqual(actual, results["prediction"]["snli_to_mnli_m"]["20"])
