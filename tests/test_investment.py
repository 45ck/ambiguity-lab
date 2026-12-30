import unittest

from ambiguity_lab.investment import learn_rule, outcomes, solve
from research.round10.cases import tab, words
from research.round10.economics import SETTINGS, sample


class ValueTests(unittest.TestCase):
    def test_deploy_without_checks(self):
        task = sample("tab", tab, 17)
        record = outcomes(task, **SETTINGS)
        never, _ = learn_rule([record], 0)
        always, _ = learn_rule([record], 100000)
        self.assertEqual(solve(task["train"], never, **SETTINGS)["action"], "skipped")
        bought = solve(task["train"], always, **SETTINGS)
        self.assertEqual(bought["action"], "invented")
        self.assertEqual(bought["work"], record["base"] + record["setup"])
        self.assertEqual(solve([(x, x) for x in words(2)], always)["action"], "matched")

    def test_missing_model_and_cost_tie(self):
        bad = [("", "0"), ("0", ""), ("1", "01")]
        self.assertEqual(solve(bad, {"buy": True})["action"], "attempt_failed")
        record = {"hit": False, "features": {}, "solved": True, "setup": 5, "run": 2, "inspect": 0}
        self.assertFalse(learn_rule([record], 7)[0]["buy"])
        self.assertTrue(learn_rule([record], 8)[0]["buy"])
        with self.assertRaises(ValueError):
            solve(bad, {"feature": "unknown", "max": 0})
        with self.assertRaises(ValueError):
            learn_rule([record], None)


class ObstructionTests(unittest.TestCase):
    def test_library_removes_the_obstruction(self):
        rows = [("0", "00")]
        base = solve(rows, {"buy": False}, certify=True)
        self.assertEqual(base["counts"], {"length_test": 1})
        library = {"twice": [[[0, "00"], [0, "11"]]]}
        enabled = solve(rows, {"buy": False}, library=library, certify=True)
        self.assertEqual(enabled["program"], ["twice"])
        self.assertNotIn("length_test", enabled["counts"])
