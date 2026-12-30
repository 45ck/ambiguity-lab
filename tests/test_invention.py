import json
import unittest
from itertools import product

from ambiguity_lab.invention import apply_operator, design_language, experiment
from ambiguity_lab.languages import compile_language, split


class DiscoveryExperiments(unittest.TestCase):
    def setUp(self):
        self.examples = [
            (w, w in {(2,), (0, 2, 0), (1, 2, 1)})
            for size in (1, 2, 3)
            for w in product(range(3), repeat=size)
        ]

    def test_contrast_chosen_before_reading(self):
        d = design_language(3, self.examples)
        probe = d["plan"]["root"]
        self.assertEqual(d["plan"]["classes"], 2)
        self.assertEqual(d["plan"]["total_actions"], 10)
        self.assertTrue(d["plan"]["exact"])
        self.assertEqual(probe["word"], [0, 1, 2, 0, 1])
        self.assertEqual(apply_operator(probe["operator"], probe["source"]), tuple(probe["word"]))
        self.assertIsNone(apply_operator(probe["operator"], (0, 0)))
        for flip in (True, False):
            calls = []

            def read(w, flip=flip, calls=calls):
                calls.append(w)
                a, b = split(w, (2,))
                return a == (b[::-1] if flip else b)

            r = experiment(3, self.examples, read)
            self.assertEqual(len(calls), len(set(calls)))
            self.assertTrue(all(w not in dict(self.examples) for w in calls))
            self.assertEqual(calls[0], tuple(probe["word"]))
            self.assertEqual(sum(map(len, calls)), r["actions"])
            final = r["result"]
            predictor = compile_language(final["programs"][final["selected"]])
            self.assertEqual(predictor((1, 1, 0, 2, 0, 1, 1)), flip)
            self.assertEqual(predictor((1, 1, 0, 2, 1, 1, 0)), not flip)

    def test_executable_unseen_operand(self):
        op = json.loads(json.dumps(design_language(3, self.examples)["plan"]["root"]["operator"]))
        source = (0, 0, 1, 0, 2, 0, 0, 1, 0)
        result = apply_operator(op, source)
        self.assertEqual(result, (0, 0, 1, 0, 1, 2, 0, 0, 1, 0, 1))
        # Prepending or appending constants cannot remove the contiguous source.
        self.assertFalse(any(result[i : i + len(source)] == source for i in range(3)))

    def test_followup_depends_on_feedback(self):
        given = [((2, 2), True), ((0, 2, 0, 2, 0), True), ((1, 2, 1, 2, 1), True)]
        d = design_language(3, given)

        def visit(node):
            if "models" in node:
                return [tuple(node["models"])]
            for name in node["expects_yes"] + node["expects_no"]:
                self.assertEqual(
                    compile_language(d["programs"][name])(node["word"]), name in node["expects_yes"]
                )
            return visit(node["yes"]) + visit(node["no"])

        self.assertGreaterEqual(len(visit(d["plan"]["root"])), 4)
        self.assertGreaterEqual(d["plan"]["total_actions"], 4)

    def test_failures_and_stopping(self):
        def fail(_):
            self.fail("unaffordable or uninformative experiment")

        r = experiment(3, self.examples, fail, action_budget=4)
        self.assertEqual(r["status"], "action limit")
        self.assertEqual(r["queries"], 0)
        self.assertEqual(experiment(2, [((0,), False)], fail)["queries"], 0)
        for opts in [{"budget": 0}, {"depth": 0}, {"action_budget": -1}, {}]:
            with self.assertRaises(ValueError):
                experiment(3, self.examples, lambda w: 42, **opts)
