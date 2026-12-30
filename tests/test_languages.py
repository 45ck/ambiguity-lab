import json
import unittest
from itertools import product

from ambiguity_lab.languages import compile_language, induce


def prefix(n, length, positives):
    return [(w, w in positives) for k in range(1, length + 1) for w in product(range(n), repeat=k)]


class Languages(unittest.TestCase):
    def test_indistinguishable_explanations(self):
        data = prefix(3, 3, {(2,), (0, 2, 0), (1, 2, 1)})
        programs = json.loads(json.dumps(induce(3, data)))
        copy = compile_language(programs["binding_0"])
        reverse = compile_language(programs["grammar"])
        for w, y in data:
            self.assertEqual(copy(w), y)
            self.assertEqual(reverse(w), y)
        for x in product((0, 1), repeat=6):
            self.assertTrue(copy(x + (2,) + x))
            self.assertTrue(reverse(x + (2,) + x[::-1]))
            for y in product((0, 1), repeat=6):
                self.assertEqual(copy(x + (2,) + y), x == y)
                self.assertEqual(reverse(x + (2,) + y), x == y[::-1])

    def test_multiple_slots_and_unknown_names(self):
        data = [((4, 3), True), ((0, 4, 2, 3, 1), True), ((2, 4, 1, 3, 0), True)]
        m = induce(5, data)
        self.assertEqual(len(m["binding_0"]["directions"]), 3)
        w = (0, 2, 4, 2, 1, 3, 0, 1)
        self.assertFalse(compile_language(m["binding_0"])(w))
        self.assertTrue(any(compile_language(p)(w) for p in m.values()))
        # One contradictory observation must eliminate at least one orientation.
        self.assertGreater(induce(5, data + [(w, False)])["binding_3"]["conflicts"], 0)

    def test_unseen_alphabet_and_restrictions(self):
        m = induce(4, [((1,), True), ((3, 1, 0), True), ((1, 0), False)])
        f = compile_language(m["grammar"])
        self.assertTrue(f([3] * 30 + [1] + [0] * 30))
        self.assertFalse(f([3] * 29 + [1] + [0] * 30))
        self.assertFalse(f([2]))
        for args in ([], [4], [True], [0] * 97):
            with self.assertRaises(ValueError):
                f(args)
        for data in [[((0,), 0)], [((1,), False), ((1,), True)], []]:
            with self.assertRaises(ValueError):
                induce(2, data)
        bad = m["binding_0"]
        bad["units"] = [[[], []]]
        with self.assertRaises(ValueError):
            compile_language(bad)

    def test_empty_positive_set(self):
        p = induce(2, [((0,), False)])
        self.assertNotIn("binding_0", p)
        self.assertTrue(all(not compile_language(x)([0, 1]) for x in p.values()))
