import csv
import io
import json
import subprocess
import sys
import unittest
from pathlib import Path

from ambiguity_lab.evolve_cli import run
from ambiguity_lab.investment import escalate, solve
from research.round10 import economics, memory, table
from research.round10.example import HERE, example, read
from research.round10.run import STUDIES


class SeriesTen(unittest.TestCase):
    def test_reports(self):
        self.assertEqual(set(STUDIES), {p.stem for p in HERE.glob("*.json")})
        self.assertEqual(table.table(), (HERE / "results.csv").read_text())
        for r in csv.DictReader(io.StringIO(table.table())):
            wrong = int(r["wrong"]) + int(r["missing"])
            self.assertEqual(int(r["tasks"]), int(r["solved"]) + wrong)
            self.assertEqual(
                int(r["loss"]), int(r["work"]) + int(r["price"]) * int(r["uses"]) * wrong
            )
        self.assertEqual(example(), json.loads(Path("examples/loop.json").read_text()))

    def test_cost_policy_deployed_on_every_test_case(self):
        data = read("economics")
        for c, p in zip(read("calibration")["configs"], data["panels"]):
            bill = 0
            for t, r, buy in zip(
                economics.testing(), data["records"], p["results"]["learned"]["choices"]
            ):
                result = solve(t["train"], c["rule"], **economics.SETTINGS)
                self.assertEqual(result["work"], sum(result["counts"].values()))
                self.assertEqual(bool(buy), result["action"] in ("attempt_failed", "invented"))
                bill += result["work"] + c["uses"] * (r["check"] + (r.get("run", 0) if buy else 0))
            self.assertEqual(bill, p["results"]["learned"]["work"])

    def test_legacy_answers_and_contradiction(self):
        data = example()
        r = run(data, "10101")
        self.assertEqual(r["prediction"], memory.prefix("10101"))
        self.assertIsNone(run(data, "10101", True)["prediction"])
        data["audit"][0][1] = "0"
        no = run(data, "10101")
        self.assertEqual(no["status"], "rejected")
        self.assertIsNone(no["prediction"])
        self.assertEqual(run({"examples": [["", ""]]}, "")["prediction"], "")

    def test_transfer_and_interpreter_limit(self):
        rows = memory.panel(memory.prefix)["train"]
        model = escalate(rows, {"buy": True}, {"buy": True})["machine"]
        data = {"library": {"prior": model}, "examples": rows}
        self.assertEqual(run(data, "001")["program"], ["prior"])
        self.assertEqual(run(data, "1" * 91)["status"], "prediction limit")

    def test_training_path(self):
        t = {"train": [["10", "01"]], "check": [["110", "011"]]}
        g = {"train": [["1", "0"]], "check": [["00", "11"]]}
        data = {"train": {"tasks": [t], "gates": [[g]], "price": 1000}, "examples": [["", ""]]}
        r = run(data, "011")
        self.assertEqual(len(r["history"]), 1)
        self.assertEqual(r["history"][-1]["after"], r["policy"])
        self.assertEqual(r["training"], r["history"][-1]["total"])
        data["train"]["tasks"] = [g]
        with self.assertRaises(ValueError):
            run(data)

    def test_cli(self):
        def call(s, *opts):
            return subprocess.run(
                [sys.executable, "-B", "-m", "ambiguity_lab", "evolve", "-", *opts],
                text=True,
                input=s,
                capture_output=True,
                check=False,
            )

        for s in (
            "{}",
            "null",
            '{"examples":[],"examples":[]}',
            '{"examples":[["0","2"]]}',
            '{"examples":[["",""]],"stream":{"buy":1}}',
        ):
            self.assertNotEqual(call(s).returncode, 0)
        good = json.dumps(example())
        self.assertEqual(json.loads(call(good, "--json", "--predict", "").stdout)["prediction"], "")
        self.assertIn("no fit", call(good, "--baseline").stdout)
        self.assertNotEqual(call(good, "--predict", "2").returncode, 0)
