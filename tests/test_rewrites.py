import unittest

from ambiguity_lab.progression import explore
from ambiguity_lab.rewrites import compose, expand, rewrite


class Rewriting(unittest.TestCase):
    def test_recursive_binding(self):
        learned = rewrite((5, 8), (1, 5, 8))
        words = list(expand([learned], 3, 6))
        self.assertIn((2, 0, 1), words)
        self.assertIn((2, 2, 2, 2, 0, 1), words)
        self.assertNotIn((0, 0, 1), words)
        self.assertEqual(len(words), len(set(words)))
        self.assertEqual(learned, rewrite((9, 2, 4), (2, 4)))

    def test_control_and_limits(self):
        with self.assertRaises(ValueError):
            rewrite((), (1, 2))
        with self.assertRaises(ValueError):
            list(expand([((0,), (0, 3))], 2, 4))
        self.assertEqual(list(expand([], 3, 6)), [])
        policy = compose([rewrite((0,), (1, 0, 0))], 3, 5, prior=[])
        result = explore(3, lambda w: str(w[-1]), budget=500, depth=5, proposals=policy)
        self.assertEqual(result["queries"], 363)
        self.assertEqual(result["observed_errors"], 0)
