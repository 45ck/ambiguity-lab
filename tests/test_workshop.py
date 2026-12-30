import unittest

from ambiguity_lab.builders import Sample
from ambiguity_lab.workshop import advance, audited, cheaper, start


class Workshop(unittest.TestCase):
    def test_disjoint_and_reversible(self):
        a = Sample(1, [((), 0), ((0,), 0)])
        b = Sample(1, [((), 1), ((0,), 1)])
        state = start()
        with self.assertRaises(ValueError):
            advance(state, [a], [(a, [((0, 0), 1)])])
        e = advance(state, [a], [(b, [((0, 0), 1)])], plans=[{"steps": 1}])
        self.assertEqual(e["decision"]["status"], "tie")
        self.assertTrue(e["admitted"])
        e["state"]["active"]["method"] = "changed"
        self.assertEqual(e["previous"], start())
        self.assertEqual(state, start())

    def test_skip_policy(self):
        a = Sample(1, [((), 0), ((0,), 0)])
        b = Sample(1, [((), 1), ((0,), 1)])
        event = advance(start(), [a], [(b, [((0, 0), 1)])], skip_if_exact=True)
        self.assertEqual(event["search"], [])
        self.assertEqual(event["state"], start())
        self.assertFalse(event["admitted"])
        fresh = advance(start(), [a], [(b, [((0, 0), 0)])], skip_if_exact=True)
        self.assertTrue(fresh["search"])
        self.assertFalse(fresh["admitted"])

    def test_withhold(self):
        b = {"method": "partition", "paths": [["input", "length", "mod2"]]}

        def read(w):
            return int(len(w) > 5)

        out = audited(b, 1, read, [[0] * 6], horizon=4, budget=4)
        self.assertEqual(out["queries"], 4)
        self.assertEqual(out["long_checks"], 1)
        self.assertIsNone(out["model"])
        self.assertEqual(out["status"], "long conflict")
        for panel in ([], [[]], [[0] * 6] * 2):
            with self.assertRaises(ValueError):
                audited(b, 1, self.fail, panel, horizon=4)

    def test_no_false_saving(self):
        s = Sample(1, [((0,) * n, n % 2) for n in range(4)])
        a = {"method": "partition", "paths": [["input", "length", "mod2"]]}
        b = {"method": "partition", "paths": [["input", "length", "mod3"]]}
        exam = [(s, [((0,) * 4, 0)])]
        self.assertEqual(cheaper(a, b, exam)["status"], "unverified")
        self.assertEqual(cheaper(a, a, exam)["status"], "kept")
