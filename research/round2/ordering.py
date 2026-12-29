"""Recheck the three-bit comparison with unequal costs and dependent answers."""

from fractions import Fraction
from itertools import permutations, product

ROWS = tuple(product((0, 1), repeat=3))
ORDERS = tuple(permutations(range(3)))


def cost(mask, weights, prices, order=None):
    """Sum path costs over integer copies of each row. Divide only at the root."""
    def visit(ids, remaining):
        if len({(mask >> i) & 1 for i in ids}) == 1:
            return 0
        values = []
        for q in remaining:
            flip = 1 << (2-q)
            if order is not None and not any(((mask >> i) ^ (mask >> (i ^ flip))) & 1 for i in ids):
                continue
            tail = tuple(i for i in remaining if i != q)
            value = prices[q] * sum(weights[i] for i in ids)
            for digit in (0, 1):
                value += visit([i for i in ids if ROWS[i][q] == digit], tail)
            values.append(value)
            if order is not None:
                # Earlier skipped bits never become relevant in a smaller subcube.
                break
        return min(values)
    return Fraction(visit(range(8), order or (0, 1, 2)), sum(weights))


def sensitivity():
    fair = (1,) * 8
    skew = tuple(3 if a else 1 for a, b, c in ROWS)
    linked = tuple(3 if a == b else 1 for a, b, c in ROWS)
    parity = tuple(3 if a ^ b ^ c else 1 for a, b, c in ROWS)
    out = {}
    for name, weights in (("fair", fair), ("skew", skew), ("linked", linked), ("parity", parity)):
        for prices in ((1, 1, 1), (1, 2, 3)):
            gains = {}
            for mask in range(256):
                adaptive = cost(mask, weights, prices)
                fixed = min(cost(mask, weights, prices, order) for order in ORDERS)
                if adaptive > fixed:
                    raise ArithmeticError("a fixed policy is feasible in the adaptive class")
                if fixed > adaptive:
                    gains[mask] = fixed - adaptive
            out[name + "_" + "".join(map(str, prices))] = dict(
                wins=len(gains), mean_gain=str(sum(gains.values(), Fraction()) / 256),
                first_mask=min(gains, default=None), max_gain=str(max(gains.values(), default=0)))
    return out
