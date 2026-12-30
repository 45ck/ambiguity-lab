import json
import unittest
from itertools import permutations, product

from ambiguity_lab import compile_language, induce, refine_categories
from research.round8.twins import deeper, readers, starting


class Refinement(unittest.TestCase):
    def test_minimal_and_relabelled(self):
        for order in permutations(range(3)):
            answers = []
            for name, read in readers().items():

                def renamed(w, read=read, order=order):
                    return read(tuple(order[i] for i in w))

                start = [(w, renamed(w)) for w in starting(3)]
                grammar = induce(3, start)["grammar"]
                result = refine_categories(grammar, start, renamed)
                original = compile_language(grammar)
                split = compile_language(result["alternative"])
                query = tuple(result["trace"][0]["word"])
                self.assertEqual(len(query), 4)
                self.assertTrue(all(original(w) == split(w) for w in starting(3)))
                self.assertNotEqual(original(query), split(query))
                self.assertEqual(result["status"], "split" if name == "json_zero" else "kept")
                predict = compile_language(json.loads(json.dumps(result["program"])))
                self.assertEqual(predict(query), renamed(query))
                answers.append((start, query))
            self.assertEqual(answers[0], answers[1])
            self.assertEqual(answers[0], answers[2])

    def test_ceiling_missing_and_evidence(self):
        read = readers()["xml"]
        start = [(w, read(w)) for w in starting(3)]
        grammar = induce(3, start)["grammar"]
        self.assertEqual(refine_categories(grammar, start, self.fail, search=39)["trace"], [])
        self.assertEqual(
            refine_categories(grammar, start + [((0, 2, 2, 1), True)], self.fail)["status"],
            "known conflict",
        )
        with self.assertRaises(ValueError):
            refine_categories(grammar, start, lambda w: None)
        for bad in ([], [((0,), 0)], [((0,), False), ((0,), True)]):
            with self.assertRaises(ValueError):
                refine_categories(grammar, bad, self.fail)

    def test_indistinguishable_after_one_query(self):
        tasks = readers()
        for n in range(1, 5):
            for w in product(range(3), repeat=n):
                self.assertEqual(tasks["xml"](w), tasks["limited_xml"](w))
        for w in deeper():
            self.assertEqual(len({f(w) for f in tasks.values()}), 1)
        w = (0, 2, 2, 2, 1)
        self.assertTrue(tasks["xml"](w))
        self.assertFalse(tasks["limited_xml"](w))
