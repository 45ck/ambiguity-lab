import unittest

from ambiguity_lab.active_builder import acquire
from ambiguity_lab.builders import predict_graph


class Active(unittest.TestCase):
    def test_audit_and_concealed_change(self):
        constant = {"method": "partition", "paths": [["input", "length", "mod2"]]}

        def change(w):
            return int(len(w) >= 3)

        base = acquire(constant, 1, change)
        self.assertEqual(base["queries"], 3)
        self.assertEqual(predict_graph(base["model"], (0, 0, 0)), 0)
        result = acquire(constant, 1, change, audit=1)
        self.assertEqual(result["status"], "conflict")
        self.assertIsNone(result["model"])
        self.assertEqual(result["conflict"]["actual"], 1)
        stopped = acquire(constant, 1, change, audit=1, budget=3)
        self.assertIsNone(stopped["model"])
        self.assertEqual(stopped["status"], "budget")

    def test_all_sources_and_cache(self):
        for source in ("input", "roles", "outputs"):
            seen = set()

            def read(w, seen=seen):
                self.assertNotIn(w, seen)
                seen.add(w)
                return w[-1] if w else 0

            builder = {"method": "partition", "paths": [[source, "last"]]}
            report = acquire(builder, 2, read, audit=2)
            self.assertEqual(report["status"], "complete")
            self.assertEqual(len(seen), report["queries"])
            self.assertTrue(
                all(predict_graph(report["model"], w) == (w[-1] if w else 0) for w in seen)
            )

    def test_limits_before_effects(self):
        for value in (
            None,
            {"method": "greedy"},
            {"method": "partition", "paths": [["input", "bogus"]]},
        ):
            with self.assertRaises(ValueError):
                acquire(value, 2, self.fail)
        code = {"method": "partition", "paths": [["input"]]}
        with self.assertRaises(ValueError):
            acquire(code, 2, lambda w: None)
        self.assertEqual(acquire(code, 2, lambda w: 0, horizon=1)["status"], "horizon")
