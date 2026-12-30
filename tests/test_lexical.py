import json
import unittest

from ambiguity_lab import compile_language, evolve
from ambiguity_lab.lexical import layers
from research.round8.lexical import cases, train
from research.round8.tasks import panel, starting


class Lexical(unittest.TestCase):
    def test_relabels_and_composes(self):
        task = cases()["json"]
        checks, _, _ = panel(task, 4057, 11, 14, 12)
        for shift in range(5):

            def relabel(w, shift=shift):
                return tuple((x + shift) % 5 for x in w)

            r = evolve(
                5,
                [(relabel(w), task.read(w)) for w in starting(5)],
                [(relabel(w), y) for w, y in checks],
                self.fail,
            )
            self.assertEqual(r["program"]["token"], (4 + shift) % 5)
            self.assertEqual((r["queries"], r["observed_errors"]), (0, 0))
            predict = compile_language(json.loads(json.dumps(r["program"])))
            for w in [(4, 0, 2), (0, 2, 4), (4,) * 10, (1, 0, 4, 4, 4, 2, 3), (0, 2, 0, 2)]:
                self.assertEqual(predict(relabel(w)), task.read(w))
            for bad in [[], [5], [True], [1] * 97]:
                with self.assertRaises(ValueError):
                    predict(bad)

    def test_negative_witness_and_nonrepeating_control(self):
        data = {(0,): True, (0, 0): True, (1, 0): True, (1, 0, 0): False}
        self.assertEqual(list(layers(2, data)), [])
        r = train(cases()["zero"])[3]
        self.assertEqual(r["before"]["program"], r["probe_2"]["program"])
        self.assertEqual(r["probe_2"]["queries"], 0)

    def test_budget_is_shared(self):
        task = cases()["cap_4"]
        checks, _, _ = panel(task, 4057, 11, 14, 12)
        start = [(w, task.read(w)) for w in starting(5)]
        r = evolve(5, start, checks, task.read, budget=1, probe_runs=2)
        self.assertEqual(r["trace"], [{"word": [4] * 4, "output": True}])
        self.assertIsNone(r["program"]["limit"])
        for n in (-1, True, 9):
            with self.assertRaises(ValueError):
                evolve(5, start, checks, self.fail, probe_runs=n)
