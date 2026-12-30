"""End-to-end tests for generating questions, executing probes and returning uncertainty."""

import argparse
import json
import unittest
from contextlib import redirect_stderr, redirect_stdout
from importlib.util import find_spec
from io import StringIO
from pathlib import Path
from random import Random
from unittest.mock import patch

from ambiguity_lab import Decision, Limit, discover, predict, run_design, synthesize
from ambiguity_lab.__main__ import discovery_cli, induction_cli, main
from ambiguity_lab.induction import learn
from research.round6 import blind, feedback, run, transfer

ROOT = Path(__file__).resolve().parents[1]


def sample(name):
    return json.loads((ROOT / "examples" / (name + ".json")).read_text())


class GeneratedTests(unittest.TestCase):
    def test_minimum_experiment(self):
        case = sample("forecast")
        observed = [{"at": {"x": 0}, "reading": 1}, {"at": {"x": 1}, "reading": 3}]
        result = discover(case, observed)
        self.assertEqual(len(result["survivors"]), 3)
        self.assertEqual(
            result["generated"], {"examined": 4, "constant": 0, "informative": 4, "partitions": 1}
        )
        plan = result["nominal"]["tree"]
        self.assertEqual(plan["at"], {"x": 2})
        self.assertEqual(result["cheapest_change"]["cost"], 3)
        for value, action in [(5, "13"), (7, "43"), (9, "73")]:
            outcome = run_design(plan, lambda _, v=value: v)
            self.assertEqual(outcome["action"], action)
            again = discover(case, observed + outcome["observations"])
            self.assertEqual(again["current"], action)
        self.assertIsNone(discover(case, observed, budget=2)["cheapest_change"])
        self.assertEqual(run_design(plan, lambda at: 0)["status"], "unexplained")
        with self.assertRaises(ValueError):
            discover(case, [{"at": {"x": 6}, "reading": 1}])

    def test_robust_and_nominal_diverge(self):
        case = sample("shift")
        report = discover(case)
        self.assertEqual(report["current"], "accept")
        self.assertEqual(report["nominal"]["tree"]["action"], "accept")
        self.assertEqual(report["robust"]["tree"]["at"], {"load": 1})
        self.assertEqual(report["nominal"]["worst_regret"], "3")
        self.assertEqual(report["robust"]["worst_regret"], "19/10")
        self.assertEqual(report["robust"]["expected_total"], {"nominal": "2", "changed_batch": "2"})
        self.assertEqual(discover(case, depth=0)["generated"]["partitions"], 1)
        self.assertNotIn("at", discover(case, budget=1)["robust"]["tree"])

    def test_generated_scene_and_permutation(self):
        case = sample("scope-probe")
        self.assertEqual(case, transfer.scope(2))
        result = discover(case)
        self.assertEqual(result["generated"]["informative"], 2)
        self.assertEqual(result["nominal"]["expected_total"]["nominal"], "3")
        case["axes"] = dict(reversed(list(case["axes"].items())))
        case["worlds"].reverse()
        self.assertEqual(result["nominal"], discover(case)["nominal"])

    def test_same_observation_different_target(self):
        case = sample("forecast")
        case["axes"]["x"] = [0, 0, 0]
        result = discover(case)
        self.assertEqual(len(result["unresolvable"]), 3)
        self.assertEqual(len(result["unresolvable"][0]), 9)
        self.assertFalse(run_design(result["nominal"]["tree"], lambda p: 1)["certain"])

    def test_signed_quantisation_and_free_probe(self):
        data = sample("shift")
        data["base"] = 0
        data["axes"]["load"] = [-1, 1, 0]
        data["quantum"] = 5
        data["worlds"][1]["response"] = "load"
        r = discover(data, budget=0)
        self.assertEqual(r["nominal"]["tree"]["at"], {"load": -1})
        self.assertIn("-5", r["nominal"]["tree"]["answers"])
        self.assertEqual(r["cheapest_change"]["cost"], 0)
        self.assertEqual(discover(data, [{"at": {"load": -1}, "reading": -5}])["current"], "reject")

    def test_challenge_and_multiplicity(self):
        case = sample("challenge")
        prev = [{"at": {"day": 0}, "reading": 0}, {"at": {"day": 1}, "reading": 1}]
        uniform = discover(case, prev, challenge=3, audit=True)
        fair = discover(case, prev, challenge=3, audit=True, balance=True)
        self.assertFalse(uniform["nominal"]["tree"]["certain"])
        self.assertEqual(uniform["nominal"]["tree"]["action"], "outside")
        for extra in [0, 1]:
            actual = blind.readings([0, 1, 0, 0, 0, extra])

            def read(at, v=actual):
                self.assertLess(at["day"], 7)
                return v[at["day"]]

            verdict = run_design(fair["nominal"]["tree"], read)
            self.assertTrue(verdict["certain"])
            self.assertEqual(verdict["action"], "outside" if extra else "inside")

    def test_bad_inputs(self):
        for field, value in [
            ("base", -1),
            ("quantum", False),
            ("foo", 1),
            ("axes", {}),
            ("axes", {"load": [1, 0, 0]}),
            ("priors", {"x": {}}),
            ("priors", {"nominal": {}}),
            ("axes", {"load": [0, 4096, 0]}),
        ]:
            with self.subTest(field=field), self.assertRaises(ValueError):
                discover({**sample("shift"), field: value})
        for response in [
            True,
            "missing",
            ["fn", "load"],
            ["//", 1, 0],
            ["+", 1],
            ["*", 2**90, 2**90],
        ]:
            data = sample("shift")
            data["worlds"][0]["response"] = response
            with self.assertRaises(ValueError):
                discover(data)
        for options in [
            {"budget": -1},
            {"depth": False},
            {"limit": 0},
            {"balance": True},
            {"challenge": 1},
        ]:
            with self.assertRaises(ValueError):
                discover(sample("shift"), **options)
        with self.assertRaises(Limit):
            discover(sample("rounding"), limit=1)
        for x, v in [(11, 1), (0, 7), (0, True)]:
            with self.assertRaises(ValueError):
                discover(sample("shift"), [{"at": {"load": x}, "reading": v}])

    def test_against_previous_solver(self):
        rng = Random(818)
        for i in range(30):
            case = {
                "axes": {"u": [-2, 2, i % 3]},
                "worlds": [
                    {
                        "id": str(j),
                        "response": [
                            "%",
                            ["+", ["*", "u", rng.randrange(5)], rng.randrange(5)],
                            rng.randint(2, 4),
                        ],
                        "weight": rng.randint(1, 5),
                        "losses": {"A": rng.randrange(12), "B": rng.randrange(12)},
                    }
                    for j in range(4)
                ],
            }
            old = Decision(synthesize(case)["case"]).analyze(budget=i % 7)
            new = discover(case, budget=i % 7)
            self.assertEqual(
                old["plans"]["optimal"]["nodes"][0]["expected_total"],
                new["nominal"]["expected_total"]["nominal"],
            )
            old_change = old["cheapest_change"]
            new_change = new["cheapest_change"]
            self.assertEqual(
                None if old_change is None else int(old_change["cost"]),
                None if new_change is None else new_change["cost"],
            )

    def test_library_and_unseen_case(self):
        record = transfer.arithmetic()
        self.assertEqual(record["library_checks"], 273)
        self.assertEqual(record["mean_calls"], "20/7")
        self.assertEqual(len(record["positive_only_conflicts"]), 2)
        self.assertEqual(transfer.language(3)["separating_cases"], 174)

    def test_partial_feedback(self):
        learner = feedback.Learner({"high": 4, "low": 2}, "recent")
        self.assertEqual(learner.choose(), "low")
        learner.update("low", 22)
        self.assertFalse(learner.history["high"])
        self.assertEqual(learner.choose(), "high")
        for _ in range(60):
            learner.update("low", 1)
        self.assertEqual(learner.sums["low"], 48)

    def test_archive_accounting(self):
        run.check_counts()


class Interface(unittest.TestCase):
    def cli(self, *args, code=0, stdin=""):
        out, err = StringIO(), StringIO()
        with redirect_stdout(out), redirect_stderr(err), patch("sys.stdin", StringIO(stdin)):
            try:
                result = main(list(args))
            except SystemExit as exc:
                result = exc.code
        self.assertEqual(result, code, err.getvalue())
        if code:
            self.assertFalse(out.getvalue())
        return out.getvalue()

    def test_inventory(self):
        for api, expected in [
            (discovery_cli, {"--challenge", "--audit", "--balance", "--compile", "--limit"}),
            (induction_cli, {"--family", "--minimum", "--penalty"}),
        ]:
            parser = argparse.ArgumentParser()
            api(parser)
            self.assertEqual(
                {k for a in parser._actions for k in a.option_strings},
                {"-h", "--help", "--depth", "--budget", "--given", "--json"} | expected,
            )
        for name in ["discover", "induce"]:
            self.assertIn("--given", self.cli(name, "--help"))

    def test_cli_and_recovery(self):
        path = str(ROOT / "examples" / "shift.json")
        for extra in [
            ("--depth", "-1"),
            ("--limit", "1"),
            ("--given", "null"),
            ("--compile", "--budget", "2"),
            ("--audit",),
            ("--json", "--compile"),
        ]:
            self.cli("discover", path, *extra, code=2)
        self.cli("discover", "-", stdin='{"axes":{},"axes":{}}', code=2)
        obj = json.loads(self.cli("discover", path, "--compile"))
        self.assertEqual(Decision(obj).analyze()["risk_now"], "1/10")
        self.assertIn('{"load": 1}', obj["questions"])
        self.assertIn("robust first probe", self.cli("discover", path))
        full = self.cli(
            "discover",
            "-",
            "--budget",
            "4",
            "--depth",
            "2",
            "--challenge",
            "1",
            "--balance",
            "--audit",
            "--json",
            "--given",
            '[{"at":{"day":0},"reading":0}]',
            stdin=json.dumps(sample("challenge")),
        )
        self.assertIn("robust", json.loads(full))

    @unittest.skipUnless(find_spec("numpy"), "optional NumPy learner")
    def test_numeric_interface(self):
        args = [
            "induce",
            str(ROOT / "examples/measurements.json"),
            "--budget",
            "2",
            "--penalty",
            "10",
            "--family",
            "pair",
            "--minimum",
            "1",
            "--depth",
            "3",
        ]
        self.assertIn("Read left, right", self.cli(*args))
        out = json.loads(self.cli(*args, "--given", '{"left":1}', "--json"))
        self.assertEqual(out["next"]["missing"], ["right"])
        self.assertIn("Prediction 1", self.cli(*args, "--given", '{"left":1,"right":7}'))
        self.cli(*args, "--given", '{"bogus":0}', code=2)
        case = sample("measurements")
        for extra in [
            {"units": None},
            {"labels": [True] * 8},
            {"samples": [[1]]},
            {"fields": ["a", "a"]},
        ]:
            with self.assertRaises(ValueError):
                learn({**case, **extra}, budget=2, penalty=10, family="pair")
        regular = learn(case, budget=2, penalty=10, minimum=1, family="pair")
        self.assertEqual(regular["tree"]["ask"]["op"], "distance")
        self.assertEqual(
            learn(case, budget=1, penalty=10, minimum=1, family="pair")["train_total"], 40
        )
        case["units"]["right"] = "kg"
        limited = learn(case, budget=2, penalty=10, minimum=1, family="pair")
        # Separate single-input tests may still fit all eight rows.
        self.assertEqual(
            limited["tree"], learn(case, budget=2, penalty=10, minimum=1, family="single")["tree"]
        )
        self.assertEqual(limited["candidates"], 6)
        shallow = learn(case, budget=2, penalty=10, minimum=1, depth=1, family="pair")
        self.assertEqual(shallow["train_total"], 40)
        case["units"]["right"] = "mm"
        together = learn(case, budget=2, penalty=10, minimum=1, depth=1, family="pair")
        self.assertEqual(together["train_total"], 16)

    def test_tree_reads_only_needed_fields_and_caches(self):
        small = {
            "ask": {"op": "read", "fields": ["w"], "cut": 3},
            "yes": {"predict": 1},
            "no": {"predict": 0},
        }
        tree = {
            "ask": {"op": "read", "fields": ["w"], "cut": 5},
            "yes": small,
            "no": {"predict": 2},
        }
        self.assertEqual(predict(tree, lambda f: 4), (0, ["w"]))
        with self.assertRaises(ValueError):
            predict(tree, lambda f: float("nan"))
