import csv
import json
import unittest
from pathlib import Path

from research.round8 import table
from research.round8.software import software
from research.round8.study import orders
from research.round8.tasks import panel


class Studies(unittest.TestCase):
    def test_result_summary(self):
        root = Path(__file__).resolve().parents[1] / "research" / "round8"
        self.assertEqual(table.table(), (root / "results.csv").read_text())
        rows = list(csv.DictReader(table.table().splitlines()))
        self.assertTrue(any(int(r["net_corrected"]) < 0 for r in rows))
        for group in ("controls", "software"):
            data = json.loads((root / (group + ".json")).read_text())
            for item in data["studies"].values():
                for r in item["runs"]:
                    a = r["arms"]["invented"]
                    self.assertEqual(len(a["new"]), a["questions"])
                    self.assertEqual(sum(len(w) for w, y in a["new"]), a["actions"])
                    self.assertLessEqual(a["questions"], 4)
                    self.assertEqual(r["errors"]["invented"], r["errors"]["invented_same_actions"])
                    for arm in r["arms"].values():
                        for w, _ in arm.get("new", []):
                            self.assertLessEqual(len(w), 10)
                    self.assertEqual(r["arms"]["scrambled"]["actions"], a["actions"])

    def test_panels_and_unseen_seed(self):
        for name, t in software().items():
            self.assertEqual(len(orders(t.width)), 4)
            with self.subTest(task=name):
                v, _, _ = panel(t, 46199, 11, 14, 12)
                x, u, _ = panel(t, 46299, 15, 28, 25, 20)
                self.assertEqual(len(set(dict(v + x + u))), len(v + x + u))
                for (good, y), (bad, z) in zip(x[::2], x[1::2]):
                    self.assertTrue(y and not z)
                    self.assertTrue(t.read(good))
                    self.assertFalse(t.read(bad))
                    self.assertEqual(len(good), len(bad))
                    self.assertEqual(sum(a != b for a, b in zip(good, bad)), 1)
