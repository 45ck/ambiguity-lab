import random
import unittest
from itertools import product

from ambiguity_lab.builders import Sample, build, distinguish, fixed, predict_graph


class BuilderTests(unittest.TestCase):
    def test_raw_tables(self):
        rng = random.Random(373)
        for width in (1, 2, 3):
            for _ in range(5):
                s = Sample(
                    width,
                    (
                        (w, rng.randrange(2))
                        for n in range(5)
                        for w in product(range(width), repeat=n)
                    ),
                )
                for b in fixed():
                    g = build(b, s)
                    for w, y in s.table.items():
                        guess = predict_graph(g, w)
                        if b["method"] in ("greedy", "literal"):
                            self.assertEqual(guess, y)
                        if b["method"] != "future" and guess is not None:
                            self.assertEqual(guess, y)

    def test_missing_zero_and_inconsistent(self):
        s = Sample(2, [((), 0), ((0,), 1)])
        m = build({"method": "literal"}, s)
        self.assertIsNone(predict_graph(m, [1]))
        self.assertEqual(predict_graph(m, []), 0)
        for bad in ([], [((), None)], [((), False)], [((), 0), ((), 1)], [((), 0), ((0, 0), 1)]):
            with self.assertRaises(ValueError):
                Sample(2, bad)
        for bad in ([], [([], 1)], [([1], 1), ([1], 1)]):
            with self.assertRaises(ValueError):
                s.checks(bad)

    def test_shortest(self):
        a = {
            "width": 2,
            "states": [
                {"output": 0, "to": [0, 1]},
                {"output": 0, "to": [1, 2]},
                {"output": 1, "to": [2, 2]},
            ],
        }
        b = {"width": 2, "states": [{"output": 0, "to": [0, 0]}]}
        self.assertEqual(distinguish(a, b), (1, 1))
        self.assertIsNone(distinguish(b, b))
