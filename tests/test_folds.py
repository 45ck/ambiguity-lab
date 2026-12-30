import json
import unittest

from ambiguity_lab.builders import build, complete, distinguish
from ambiguity_lab.synthesis import harvest, synthesize
from research.round9.folds import calendar, cursor, source, sparse
from research.round9.proof import controls
from research.round9.transfer import HERE


class FoldTests(unittest.TestCase):
    def test_hold_zero_and_wrap(self):
        folds = harvest([sparse(2, calendar), sparse(2, cursor)])
        self.assertEqual(len(folds), 2)
        self.assertEqual(folds["fold0"][-1][1], 0)
        self.assertEqual(folds["fold1"][-1][1], 5)
        for bad in (
            {"fold0": [[0, None]]},
            {"fold0": [[True, 0]]},
            {"fold0": [[0, 1]]},
            {"drop": [[0, 0]]},
        ):
            with self.assertRaises(ValueError):
                synthesize([sparse(2, cursor)], folds=bad)

    def test_renaming_preserves_behaviour(self):
        data = json.loads((HERE / "folds.json").read_text())
        for name, r in data["cases"].items():
            b = r["decision"]["active"]
            s = sparse(3, source(name, {1}, (0, 1)))
            graph = build(b, s)
            self.assertTrue(complete(graph))
            self.assertEqual(graph, build(controls(b)["renumber"], s))

    def test_witness_comes_from_product(self):
        model = {"width": 1, "states": [{"output": 0, "to": [1]}, {"output": 1, "to": [0]}]}
        same = {"width": 1, "states": model["states"] + [{"output": 7, "to": [0]}]}
        self.assertIsNone(distinguish(model, same))
