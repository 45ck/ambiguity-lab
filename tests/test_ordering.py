"""Independent certificate by relabelling inputs, values and outputs.

Directly score all 576 full test trees and all 24 orders for each four-bit
representative. Relabellings preserve the uniform prior and unit costs.
"""

import unittest
from functools import lru_cache
from itertools import permutations, product

from ambiguity_lab.ordering import costs, restrict


def transforms(n):
    strings = list(product((0, 1), repeat=n))
    bit = {x: 1 << j for j, x in enumerate(strings)}
    for order in permutations(range(n)):
        for signs in strings:
            yield [bit[tuple(x[i] ^ sign for i, sign in zip(order, signs))]
                   for x in strings]


def direct(mask, n):
    assignments = tuple(product((0, 1), repeat=n))
    labels = {x: (mask >> j) & 1 for j, x in enumerate(assignments)}

    def settled(group):
        return len({labels[x] for x in group}) == 1

    def split(group, i):
        return tuple(tuple(x for x in group if x[i] == answer) for answer in (0, 1))

    @lru_cache(None)
    def trees(group, remaining):
        if not remaining:
            return (0,)
        result = []
        for i in remaining:
            parts = split(group, i)
            tail = tuple(j for j in remaining if i != j)
            charge = 0 if settled(group) else len(group)
            for a, b in product(*(trees(side, tail) for side in parts)):
                result.append(charge + a + b)
        return tuple(result)

    @lru_cache(None)
    def ordered(group, order):
        if settled(group):
            return 0, 0
        first = order[0]
        children = [ordered(side, order[1:]) for side in split(group, first)]
        # Direct witness for relevance: two rows agree everywhere except here.
        relevant = any(labels[x] != labels[y] and
                       all(x[j] == y[j] for j in range(n) if j != first)
                       for x in group for y in group)
        return (len(group) + sum(c[0] for c in children),
                len(group) * relevant + sum(c[1] for c in children))

    all_trees = trees(assignments, tuple(range(n)))
    order_costs = [ordered(assignments, p) for p in permutations(range(n))]
    return (min(all_trees), min(a for a, _ in order_costs), min(b for _, b in order_costs)), len(all_trees)


class Certificate(unittest.TestCase):
    def test_all_functions_under_symmetry(self):
        for n, expected_classes, tree_count in [(3, 14, 12), (4, 222, 576)]:
            tables = costs(n)
            maps = list(transforms(n))
            full = (1 << (1 << n)) - 1
            seen = set()
            classes = 0
            for mask in range(full + 1):
                if mask in seen:
                    continue
                classes += 1
                oracle, count = direct(mask, n)
                self.assertEqual(count, tree_count)
                bits = [j for j in range(1 << n) if (mask >> j) & 1]
                orbit = {sum(t[j] for j in bits) for t in maps}
                orbit |= {full ^ v for v in orbit}
                self.assertFalse(orbit & seen)
                for value in orbit:
                    self.assertEqual(tuple(t[value] for t in tables), oracle, (n, mask, value))
                seen.update(orbit)
            self.assertEqual(len(seen), full + 1)
            self.assertEqual(classes, expected_classes)

    def test_edge_width_and_bits(self):
        self.assertEqual(costs(1)[0], [0, 2, 2, 0])
        with self.assertRaises(ValueError):
            costs(5)
        self.assertEqual(restrict(0b1010, 0, 1, 2), 0b11)
        self.assertEqual(restrict(0b1010, 0, 0, 2), 0)
