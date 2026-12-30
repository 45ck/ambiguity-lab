"""Test prospective experiments independently of fitted training scores."""

import unittest
from itertools import product
from random import Random

from ambiguity_lab.progression import explore, predict_sequence, separating_tests
from research.round7.controls import fan


class Progression(unittest.TestCase):
    def test_state_differences_replay(self):
        calls = []
        physical = fan(4)

        def read(word):
            calls.append(word)
            return physical(word)

        history = explore(3, read, budget=200, depth=6)
        self.assertEqual(history["queries"], len(set(calls)))
        self.assertEqual(history["actions"], sum(map(len, calls)))
        self.assertEqual(history["observed_errors"], 0)
        self.assertEqual(calls, [tuple(r["sequence"]) for r in history["trace"]])
        for previous, contrast in zip(history["versions"], history["refinements"]):
            model = previous["model"]
            word = contrast["sequence"]
            self.assertEqual(contrast["actual"], physical(word))
            self.assertNotEqual(predict_sequence(model, word), physical(word))
            h, k = contrast["histories"]
            t = contrast["continuation"]
            self.assertEqual(predict_sequence(model, h + t), predict_sequence(model, k + t))
            self.assertNotEqual(physical(h + t), physical(k + t))
        learned = history["versions"][-1]["model"]
        self.assertEqual(len(learned["states"]), 4)
        for word in product(range(3), repeat=7):
            self.assertEqual(predict_sequence(learned, word), physical(word))
        for pair in separating_tests(learned):
            i, j = pair["states"]
            a, b = (learned["states"][s]["access"] for s in (i, j))
            self.assertNotEqual(physical(a + pair["test"]), physical(b + pair["test"]))

    def test_budget_in_middle_of_refinement(self):
        result = explore(3, fan(4), budget=4, proposals=[(2, 1)])
        self.assertEqual(result["queries"], 4)
        self.assertEqual(result["status"], "query limit")
        self.assertIsNotNone(result["pending"])
        self.assertEqual(result["observed_errors"], 1)
        self.assertEqual(len(result["versions"]), 1)

    def test_validation(self):
        for kwargs in [{"budget": 1}, {"depth": 0}, {"proposals": [(3,)]}]:
            with self.assertRaises(ValueError):
                explore(3, fan(1), **kwargs)
        with self.assertRaises(ValueError):
            explore(1, lambda w: None)
        with self.assertRaises(RuntimeError):
            explore(1, lambda w: (_ for _ in ()).throw(RuntimeError("reader failed")))
        self.assertEqual(
            explore(2, fan(), proposals=[(1,)] * 30, proposal_limit=8)["status"], "proposal limit"
        )

    def test_random_replay(self):
        rng = Random(867)
        for n in (2, 3, 4, 5, 8):
            for _ in range(20):
                machine = [
                    [(rng.randrange(n), str(rng.randrange(2))) for _ in range(2)] for _ in range(n)
                ]

                def reader(seq, m=machine):
                    s = 0
                    for a in seq:
                        s, y = m[s][a]
                    return y

                r = explore(2, reader, budget=60, depth=6)
                self.assertLessEqual(r["queries"], 60)
                if not r["pending"]:
                    self.assertEqual(r["observed_errors"], 0)
                self.assertLessEqual(len(r["versions"][-1]["model"]["states"]), n)

    def test_no_discovery_and_unidentifiable_delay(self):
        simple = explore(3, fan(0), depth=4, budget=200)
        self.assertEqual(simple["status"], "candidate pool exhausted")
        self.assertEqual(len(simple["versions"]), 1)
        hidden = explore(3, fan(9), depth=4, budget=200)
        control = explore(3, fan(), depth=4, budget=200)
        self.assertEqual(hidden, control)
        self.assertNotEqual(fan(9)((1,) * 9), fan()((1,) * 9))
