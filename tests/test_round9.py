import csv
import json
import unittest

from research.round9 import run, table
from research.round9.transfer import HERE


class SeriesNine(unittest.TestCase):
    def test_reports(self):
        self.assertEqual(set(run.STUDIES), {p.stem for p in HERE.glob("*.json")})
        self.assertEqual(table.table(), (HERE / "results.csv").read_text())
        rows = list(csv.DictReader(table.table().splitlines()))
        self.assertEqual(
            len(rows),
            len(set(tuple(r[k] for k in ("study", "condition", "index", "method")) for r in rows)),
        )
        for r in rows:
            self.assertEqual(int(r["loss"]), int(r["incorrect"]) + int(r["unresolved"]))
            self.assertTrue(0 <= int(r["loss"]) <= int(r["cases"]))
        formal = [r for r in rows if r["study"] == "proof" and r["method"] in ("active", "new")]
        self.assertEqual(len(formal), 16)
        self.assertTrue(all(r["status"] == "equivalent" and int(r["loss"]) == 0 for r in formal))
        self.assertTrue(
            any(r["status"] == "long conflict" and int(r["unresolved"]) > 0 for r in rows)
        )

    def test_restarts_and_scope(self):
        chain = json.loads((HERE / "chain.json").read_text())
        for a, b in zip(chain["history"], chain["history"][1:]):
            self.assertEqual(a["state"], b["previous"])
        self.assertEqual(
            chain["history"][0]["previous"]["active"], chain["history"][-1]["state"]["active"]
        )
        results = json.loads((HERE / "scope.json").read_text())["tasks"]
        self.assertEqual(results["outer"]["panels"]["census"]["original_errors"], 98)
        self.assertGreater(results["sibling"]["panels"]["census"]["misses"]["uniform"][0], 0)
        self.assertEqual(results["open"]["selected"], "uniform")
