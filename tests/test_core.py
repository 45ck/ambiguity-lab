import json
import unittest
from fractions import Fraction
from itertools import combinations, product
from pathlib import Path

from ambiguity_lab import Limit, Problem
from ambiguity_lab.studies import bit_case, ordered_cost

ROOT = Path(__file__).resolve().parents[1]


def example(name):
    return json.loads((ROOT / "examples" / (name + ".json")).read_text(encoding="utf8"))


def row(name, actions, **answers):
    return dict(id=name, actions=actions, answers=answers)


def replay(test, model, tree):
    """Follow each possible world as an external observer. No solver helpers."""
    costs = []
    for world in model.worlds:
        paid = 0
        path = set()
        node = tree
        while node.question:
            test.assertNotIn(node.question, path)
            path.add(node.question)
            k = model.names.index(node.question)
            node = dict(node.branches)[world.answers[k]]
            paid += model.costs[k]
        test.assertIn(world.name, node.worlds)
        test.assertTrue(node.actions)
        test.assertTrue(set(node.actions) <= world.actions)
        costs.extend([paid] * world.weight)
    test.assertEqual(tree.expected, Fraction(sum(costs), len(costs)))
    test.assertEqual(tree.worst, max(costs))


class Cases(unittest.TestCase):
    def test_tradeoff_and_posterior(self):
        p = Problem(example("fieldwork"))
        tree = p.solve()
        self.assertEqual((tree.question, tree.expected, tree.worst), ("Look from above", Fraction(7, 4), 4))
        self.assertEqual(p.solve(policy="worst").question, "Look from the side")
        self.assertEqual(p.fixed(), (3, ["Look from the side"]))
        self.assertEqual(p.solve({"Look from above": "circle"}).expected, 3)
        self.assertEqual(p.solve({"Look from the side": "rectangle"}).actions, ("flat stand",))
        self.assertEqual(p.solve({"Look from the side": "rectangle"}, goal="identity").expected, 1)
        for policy in ["expected", "worst", "entropy"]:
            replay(self, p, p.solve(policy=policy))

    def test_no_useful_question(self):
        p = Problem(example("overlap"))
        self.assertTrue(all(u.actions & v.actions for u, v in combinations(p.worlds, 2)))
        self.assertEqual(p.solve().obstruction, ("first", "second", "third"))
        self.assertIsNone(p.fixed())
        self.assertIsNone(p.solve().expected)
        self.assertFalse(p.diagnose()["separating_questions"])

    def test_same_outputs_different_readings(self):
        p = Problem(dict(questions={}, worlds=[row("x", ["b", "a"]), row("y", ["a", "b"])]))
        self.assertEqual(p.solve().actions, ("a", "b"))
        self.assertEqual(p.fixed(), (0, []))
        self.assertEqual(p.solve(goal="identity").obstruction, ("x", "y"))

    def test_unavailable_action_in_one_branch(self):
        p = Problem(dict(questions={"x": 2}, worlds=[row("a", ["A"], x="0"), row("b", [], x="1")]))
        self.assertEqual(p.solve().obstruction, ("b",))
        self.assertEqual(p.solve({"x": "0"}).actions, ("A",))
        self.assertEqual(p.solve(goal="identity").expected, 2)

    def test_non_binary_and_order(self):
        a = {"questions": {"色": 3}, "worlds": [row(s, [s], 色=s) for s in "红蓝黄"]}
        p = Problem(a)
        a["worlds"].reverse()
        self.assertEqual(p.solve(), Problem(a).solve())
        self.assertEqual(p.solve().expected, 3)
        self.assertEqual(len(p.solve().branches), 3)

    def test_representation_guards(self):
        for field, bad in [("actions", "yes"), ("actions", ["a", "a"]),
                           ("actions", [None]), ("id", " "), ("weight", True),
                           ("weight", 0), ("answers", {}), ("id", "box"),
                           ("answers", None), ("unknown", "x")]:
            bad_case = example("fieldwork")
            bad_case["worlds"][0][field] = bad
            with self.subTest(field=field, bad=bad), self.assertRaises(ValueError):
                Problem(bad_case)
        for wrong in [True, 0, -3, 0.1, None]:
            data = example("fieldwork")
            data["questions"]["Read the tag"] = wrong
            with self.assertRaises(ValueError):
                Problem(data)

    def test_evidence_and_exhaustion(self):
        p = Problem(example("fieldwork"))
        for evidence in [[], {"x": "y"}, {"Look from above": "triangle"},
                         {"Look from above": "square", "Read the tag": "M"}]:
            with self.assertRaises(ValueError):
                p.solve(evidence)
        with self.assertRaises(Limit):
            p.solve(limit=1)
        with self.assertRaises(Limit):
            p.fixed(limit=1)
        self.assertEqual(p.solve().expected, Fraction(7, 4))

    def test_weights_and_whitespace(self):
        data = example("fieldwork")
        data["worlds"][1]["weight"] = 10 ** 350
        p = Problem(data)
        self.assertGreaterEqual(p.diagnose()["world_entropy_bits"], 0)
        self.assertIsNotNone(p.solve(policy="entropy").expected)
        data["worlds"][1]["id"] = " can"
        with self.assertRaises(ValueError):
            Problem(data)
        with self.assertRaises(ValueError):
            p.fixed(limit=0)

    def test_overlap_whole_search(self):
        # Exhaust all 7^3 nonempty action sets on three distinguishable states.
        options = [[x for i, x in enumerate("abc") if n & (1 << i)] for n in range(1, 8)]
        for a, b, c in product(options, repeat=3):
            p = Problem(dict(questions=dict(x=1, y=2), worlds=[
                row("0", a, x="0", y="0"), row("1", b, x="1", y="0"),
                row("2", c, x="1", y="1")]))
            first_x = 1 if set(b) & set(c) else Fraction(7, 3)
            first_y = 2 if set(a) & set(b) else Fraction(8, 3)
            expected = 0 if set(a) & set(b) & set(c) else min(first_x, first_y)
            self.assertEqual(p.solve().expected, expected)
            replay(self, p, p.solve())


def all_tree_masks():
    """All full ordered binary tests with no path repeats, depth at most three.

    At each of three roots, either remaining coordinate can follow each answer.
    After that the last coordinate is forced. Prune as soon as output is constant.
    """
    for root in range(3):
        others = [i for i in range(3) if i != root]
        for left, right in product(others, repeat=2):
            paths = []
            for v in range(8):
                second = right if (v >> root) & 1 else left
                path = []
                for visible in [0, 1 << root, (1 << root) | (1 << second)]:
                    path.append(sum(1 << w for w in range(8) if (w & visible) == (v & visible)))
                paths.append(path)
            yield paths


class Exhaustive(unittest.TestCase):
    def test_independent_twelve_tree_certificate(self):
        trees = list(all_tree_masks())
        self.assertEqual(len(trees), 12)
        for mask in range(256):
            costs = [[sum(0 < (mask & cell) < cell for cell in path) for path in tree] for tree in trees]
            p = bit_case(mask)
            optimum, worst = p.solve(), p.solve(policy="worst")
            self.assertEqual(optimum.expected, Fraction(min(map(sum, costs)), 8), mask)
            self.assertEqual(worst.worst, min(map(max, costs)), mask)
            self.assertEqual(p.solve(policy="entropy").expected, ordered_cost(mask, (2, 1, 0)))
            replay(self, p, optimum)
            replay(self, p, worst)

    def test_branch_dependent_second_question(self):
        p = bit_case(202)
        tree = p.solve()
        self.assertEqual(tree.expected, 2)
        self.assertEqual(tree.question, "a")
        self.assertEqual({child.question for _, child in tree.branches}, {"b", "c"})
        self.assertEqual(p.fixed()[0], 3)
