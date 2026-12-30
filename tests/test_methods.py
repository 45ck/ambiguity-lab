import unittest
from itertools import islice

from ambiguity_lab.methods import abstract, adaptive, generate, programs
from ambiguity_lab.progression import explore
from research.round7.methods import FIXED, pattern


class GeneratorTests(unittest.TestCase):
    def test_induction(self):
        example = (3, 2, 2, 1)
        self.assertEqual(abstract(example), (0, 1, 1, 2))
        (loop,) = programs(example)
        self.assertNotIn(loop, FIXED)
        generated = list(generate(loop, 4, 8))
        self.assertIn(example, generated)
        self.assertIn((2, 0, 0, 0, 0, 0, 0, 3), generated)
        self.assertEqual(len(generated), 6 * 24)
        self.assertEqual(len(set(generated)), len(generated))
        self.assertEqual(list(programs((1, 2, 3))), [])

    def test_invalid_and_unavailable(self):
        self.assertEqual(list(generate(((0,), (1,), (2,)), 3, 2)), [])
        for rule in (((), (), ()), ((), (1,), ()), ((), (0, 1, 2), ())):
            with self.assertRaises(ValueError):
                list(generate(rule, 2, 5))

    def test_new_hypothesis_changes_schedule(self):
        propose = adaptive([], 3, 5)
        self.assertEqual(next(propose(())), (0, 0))
        self.assertEqual(next(propose(((0, 1, 1, 2),))), (0, 1, 2))
        self.assertEqual(len(set(islice(propose(((0, 1, 1, 2),)), 360))), 360)

    def test_generalises_to_unseen_length(self):
        task = pattern((2, 0, 0, 0, 1))
        (loop,) = programs((0, 1, 1, 2))
        learned = explore(3, task, budget=96, depth=10, proposals=adaptive([loop], 3, 10))
        plain = explore(3, task, budget=96, depth=10)
        self.assertTrue(learned["refinements"])
        self.assertFalse(plain["refinements"])
        self.assertEqual(learned["queries"], plain["queries"])
