import unittest
from itertools import permutations, product

from ambiguity_lab import compile_language, induce
from ambiguity_lab import test_expansions as search
from research.round8.expansions import answers, restricted
from research.round8.twins import deeper, readers, starting


class Counts(unittest.TestCase):
    def setUp(self):
        self.f = readers()["xml"]
        self.known = [(w, self.f(w)) for w in starting(3)]
        self.model = induce(3, self.known)["grammar"]

    def test_shared_scorer(self):
        direct = [
            *readers().values(),
            restricted(3),
            restricted(4),
            restricted(5),
            restricted(2, True),
        ]
        for n in range(1, 7):
            for w in product(range(3), repeat=n):
                self.assertEqual(answers(w), [read(w) for read in direct])
        for n in range(1, 9):
            for w in [(0,) + (2,) * n + (1,), (0, 0) + (2,) * n + (1, 1)]:
                self.assertEqual(answers(w), [read(w) for read in direct])

    def test_unseen_limit_and_relabeling(self):
        for order in permutations(range(3)):

            def rename(w, order=order):
                return tuple(order[i] for i in w)

            known = [(rename(w), y) for w, y in self.known]
            model = induce(3, known)["grammar"]

            def read(w, order=order):
                return restricted(5)(tuple(order.index(i) for i in w))

            r = search(model, known, read, budget=5, largest=5, search=9840)
            self.assertEqual(r["remaining"], [5])
            self.assertEqual(len(r["trace"]), 5)
            predict = compile_language(r["program"])
            for n in (4, 5, 6):
                w = rename((0, 0) + (2,) * n + (1, 1))
                self.assertEqual(predict(w), n <= 5)

    def test_conflict_is_not_a_license_to_guess(self):
        read = restricted(2, True)
        given = self.known + [(w, read(w)) for w in deeper()]
        r = search(self.model, given, read)
        self.assertEqual(r["remaining"], [2])
        w = (0, 0, 2, 2, 2, 1, 1)
        self.assertTrue(read(w))
        self.assertFalse(compile_language(r["program"])(w))
        observed = given + [(tuple(step["word"]), step["answer"]) for step in r["trace"]]
        failure = search(self.model, observed + [(w, True)], self.fail)
        self.assertEqual(failure["status"], "known conflict")
        self.assertIsNone(failure["program"])

    def test_limits_and_missing_values(self):
        r = search(self.model, self.known, self.fail, search=1)
        self.assertEqual(r["trace"], [])
        self.assertEqual(r["status"], "no separation within search")
        with self.assertRaises(ValueError):
            search(self.model, self.known, lambda w: None)
        for options in ({"budget": True}, {"budget": 0}, {"largest": 9}, {"search": -1}):
            with self.assertRaises(ValueError):
                search(self.model, self.known, self.fail, **options)
