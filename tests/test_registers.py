import unittest

from ambiguity_lab.investment import escalate
from ambiguity_lab.recursive import search
from ambiguity_lab.registers import infer_loop
from ambiguity_lab.streams import Meter, execute
from research.round10.memory import ambiguity, panel, prefix


class RegisterTests(unittest.TestCase):
    def test_growth(self):
        rows = panel(prefix)["train"]
        r = escalate(rows, {"buy": True}, {"buy": True})
        self.assertEqual(r["action"], "register")
        self.assertEqual(r["work"], sum(r["counts"].values()))
        op = r["machine"]
        self.assertEqual(search(rows, {"new": op})["code"], ["new"])
        self.assertEqual(execute(["p"], "01" * 45, {"p": op}, Meter()), prefix("01" * 45))
        self.assertIsNone(execute(["p"], "1" * 91, {"p": op}, Meter()))
        self.assertIsNone(infer_loop([("", ""), ("1", "1")]))

    def test_equally_good_rival(self):
        c = ambiguity()
        self.assertEqual(len(c["question"]), 5)
        self.assertNotEqual(*c["answers"])
        self.assertEqual(c["answers"][0], prefix(c["question"]))

    def test_bad_register(self):
        with self.assertRaises(ValueError):
            search([("1", "1")], {"m": {"emit": ["state"], "update": ["invalid"]}})
