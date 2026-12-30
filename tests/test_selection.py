import unittest

from ambiguity_lab.progression import challenge, explore
from research.round7.controls import fan


class ModelSelection(unittest.TestCase):
    def test_holdout_changes_and_invalid(self):
        study = explore(3, fan(4), budget=200, depth=6)
        future = [(1,) * 9, (0,) * 9, (2, 1, 1, 1, 1, 1, 1)]
        c = challenge(study, fan(4), future)
        self.assertEqual(c["selected"], len(study["versions"]) - 1)
        self.assertEqual(c["errors"][-1], 0)
        self.assertEqual(c["queries"], 3)
        self.assertEqual(c["actions"], 25)

        def fail(word):
            self.fail("rejected probes must not call the teacher")

        for invalid in [[], [(0,)], [(0,) * 8, (0,) * 8], [(0,) * 8, (4,)]]:
            with self.assertRaises(ValueError):
                challenge(study, fail, invalid)

    def test_rollback_against_same_system(self):
        def pulse(w):
            return str(int(len(w) == 2 and w[-1] == 1))

        study = explore(2, pulse, budget=10, depth=3, proposals=[(0, 1)])
        self.assertGreater(len(study["versions"]), 1)
        c = challenge(study, pulse, [(0, 1, 0, 1)])
        self.assertEqual(c["errors"][0], 0)
        self.assertGreater(c["errors"][-1], 0)
        self.assertEqual(c["selected"], 0)
