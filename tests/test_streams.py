import unittest
from itertools import product

from ambiguity_lab.recursive import search, trial
from ambiguity_lab.streams import (
    STOCK,
    Meter,
    apply,
    execute,
    induce,
    validate,
    witness,
)


def panel(f, depth=5):
    return [(x, f(x)) for i in range(depth + 1) for x in map("".join, product("01", repeat=i))]


def expand(x):
    return x.replace("0", "\t").expandtabs(3).replace(" ", "0")


class StreamTests(unittest.TestCase):
    def test_discover_and_certify(self):
        rows = panel(expand)
        expected = [[[0, "000"], [1, "1"]], [[0, "00"], [2, "1"]], [[0, "0"], [0, "1"]]]
        p = induce(rows)
        self.assertIsNone(witness(p["machine"], expected))
        expected[2][0][1] = ""
        self.assertEqual(witness(p["machine"], expected), "110")
        self.assertIsNone(search(rows)["code"])
        for x, y in rows:
            for op in STOCK:
                self.assertLessEqual(len(apply(op, x, {})), len(x))
        self.assertEqual(search(rows, {"tab": p["machine"]})["code"], ["tab"])

    def test_peel_and_abstain(self):
        rows = panel(lambda x: expand(x)[::-1])
        p = induce(rows)
        self.assertIn("reverse", p["code"])
        x = "101101110100"
        self.assertEqual(execute(p["code"], x, {"p": p["machine"]}, Meter()), expand(x)[::-1])
        self.assertIsNone(induce([("", ""), ("0", "0")]))
        self.assertIsNone(induce([("", ""), ("00", "0"), ("1", "")]))
        self.assertIsNone(induce(panel(lambda x: "1" + x)))
        self.assertIsNone(induce(panel(lambda x: "1" * 17 * len(x), 2)))

    def test_search_boundary_and_identity(self):
        self.assertEqual(search([("", "")])["code"], [])
        rows = panel(lambda x: x[::-1])
        k = search(rows)["work"]
        self.assertEqual(search(rows, budget=k)["code"], ["reverse"])
        for n in (1, k - 1):
            short = search(rows, budget=n)
            self.assertIsNone(short["code"])
            self.assertEqual(short["work"], n)
            self.assertTrue(short["over"])
        self.assertEqual(trial({"train": [("", "")], "check": [("01", "10")]}, {}, ())["wrong"], 1)

    def test_invalid(self):
        for rows in ([], [("", ""), ("", "1")], [(False, "")], [("2", "0")]):
            with self.assertRaises(ValueError):
                induce(rows)
        for table in (None, [], [[[True, ""], [0, ""]]], [[[1, "0"], [0, "1"]]]):
            with self.assertRaises(ValueError):
                validate(table)
        for args in (
            {"expansions": False},
            {"library": {"drop": []}},
            {"policy": ["bad"]},
            {"budget": 0},
        ):
            with self.assertRaises(ValueError):
                search([("", "")], **args)
