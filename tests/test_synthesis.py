import json
import unittest
from itertools import product

from ambiguity_lab.builders import Sample, build, complete, predict_graph
from ambiguity_lab.replacement import compare, reconsider
from ambiguity_lab.synthesis import mine, synthesize


def table(width, depth, read):
    return Sample(
        width, [(w, read(w)) for n in range(depth + 1) for w in product(range(width), repeat=n)]
    )


class Synthesis(unittest.TestCase):
    def test_generator_outlives_data(self):
        training = [table(2, 4, lambda w, i=i: int(w.count(i) % 3 == 0)) for i in range(2)]
        b = synthesize(training, steps=3, limit=400)["builder"]
        self.assertIsNotNone(b)

        def f(w):
            return 8 if sum(i != 1 for i in w) % 3 == 0 else 7

        s = table(3, 4, f)
        graph = json.loads(json.dumps(build(b, s)))
        self.assertEqual(len(graph["states"]), 3)
        self.assertNotIn("paths", graph)
        for w in product(range(3), repeat=7):
            self.assertEqual(predict_graph(graph, w), f(w))
        self.assertIsNone(synthesize(training, steps=1, limit=200)["builder"])
        self.assertEqual(mine([b, b]), [])

    def test_incomplete_does_not_replace(self):
        literal = {"method": "literal"}
        greedy = {"method": "greedy"}
        s = table(2, 2, lambda w: len(w) % 2)
        known = [((0, 1, 0), 1)]
        self.assertEqual(compare(literal, greedy, [(s, known)])["status"], "replaced")
        self.assertIsNone(compare(greedy, None, [])["previous"])
        self.assertNotEqual(compare(greedy, literal, [(s, known)])["status"], "replaced")
        self.assertEqual(compare(greedy, greedy, [(s, known)])["status"], "tie")
        r = reconsider(greedy, greedy, s, self.fail)
        self.assertEqual(r["status"], "equivalent")
        self.assertIsNone(reconsider(literal, literal, s, self.fail)["active"])
        with self.assertRaises(ValueError):
            compare(greedy, literal, [(s, [((0,), 1)])])

    def test_budget_and_validation(self):
        s = table(2, 3, lambda w: 0)
        self.assertTrue(complete(build(synthesize([s])["builder"], s)))
        for args in (
            {"steps": True},
            {"trials": 0},
            {"limit": -1},
            {"macros": [["last", "mystery"]]},
        ):
            with self.assertRaises(ValueError):
                synthesize([s], **args)
        partial = Sample(2, [((), 0), ((1,), 1)])
        with self.assertRaises(ValueError):
            build({"method": "partition", "paths": [["roles"]]}, partial)
