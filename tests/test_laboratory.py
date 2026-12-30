import argparse
import json
import unittest
from contextlib import redirect_stderr, redirect_stdout
from io import StringIO

from ambiguity_lab import predict_sequence
from ambiguity_lab.__main__ import main
from ambiguity_lab.laboratory import POLICIES, SYSTEMS, register
from research.round7 import profiles


class Laboratory(unittest.TestCase):
    def run_cli(self, *args):
        with redirect_stdout(StringIO()) as buf:
            self.assertEqual(main(["explore", *args]), 0)
        return buf.getvalue()

    def test_inventory_and_controls(self):
        parser = argparse.ArgumentParser()
        register(parser)
        self.assertEqual(
            {x.dest for x in parser._actions},
            {"help", "system", "budget", "policy", "predict", "check", "compare", "json"},
        )
        for p in POLICIES:
            for name in SYSTEMS:
                result = json.loads(
                    self.run_cli(
                        name, "--policy", p, "--budget", "30", "--predict", "1012", "--json"
                    )
                )
                self.assertEqual(result["policy"], p)
                self.assertLessEqual(result["distinct_queries"], 30)
                model = result["study"]["versions"][result["selected"]]["model"]
                self.assertEqual(
                    predict_sequence(model, [1, 0, 1, 2]), result["prediction"]["output"]
                )

    def test_comparison(self):
        results = json.loads(profiles.path_for("selection", profiles.detect()).read_text())
        for name in SYSTEMS:
            policy = (
                "learned"
                if name
                in (
                    "reader",
                    "inspector",
                    "newline",
                    "signature",
                    "transaction",
                    "cursor",
                    "stateless",
                )
                else "revised"
            )
            r = json.loads(self.run_cli(name, "--policy", policy, "--compare", "--json"))
            row = results["studies"][name][0]
            self.assertEqual(r["selected"], row["chosen"])
            self.assertEqual(r["validation"]["errors"], row["selection_errors"])
            for k in ("last", "checked", "continued"):
                self.assertEqual(r["comparison"][k], row[k])
            self.assertEqual(
                r["distinct_queries"],
                len({tuple(q["sequence"]) for q in r["study"]["trace"]})
                + 24
                + 24
                + results["per_run"],
            )
        self.assertIn("checked 19", self.run_cli("groups", "--policy", "revised", "--compare"))

    def test_file_and_no_extra_cost(self):
        r = json.loads(self.run_cli("reader", "--check", "--predict", "00000", "--json"))
        self.assertEqual(r["prediction"]["output"], "b''")
        self.assertEqual(r["distinct_queries"], 120)
        self.assertEqual(r["total_actions"], r["study"]["actions"] + 240)
        self.assertIn("5 predictive state", self.run_cli("reader", "--check", "--predict", "00000"))
        first = r["study"]["refinements"][0]["at_queries"]
        self.assertIn("Warning", self.run_cli("reader", "--budget", str(first)))

    def test_rejection(self):
        for args in (
            ["fake"],
            ["reader", "--predict", "12?"],
            ["reader", "--budget", "0"],
            ["reader", "--policy", "unknown"],
        ):
            with self.assertRaises(SystemExit), redirect_stderr(StringIO()):
                main(["explore", *args])
