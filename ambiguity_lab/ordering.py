"""Exhaust deterministic binary functions through four observable bits.

Costs are summed over all 2**n equally weighted inputs before division.
A truth table's bit i holds the output for integer i. Axis zero is the low bit.
"""

from collections import Counter
from fractions import Fraction
from itertools import permutations


def restrict(mask, axis, value, n):
    """Delete a coordinate by fixing it to value, preserving the order of the others."""
    low = (1 << axis) - 1
    out = 0
    for j in range(1 << (n - 1)):
        index = (j & low) | (value << axis) | ((j & ~low) << 1)
        out |= ((mask >> index) & 1) << j
    return out


def costs(n):
    """Return optimal adaptive, fixed-prefix and relevance-skipping costs per mask."""
    if type(n) is not int or not 1 <= n <= 4:
        raise ValueError("enumeration supports 1 to 4 bits")
    adaptive = [0, 0]
    ordered = {(): ([0, 0], [0, 0])}
    for width in range(1, n + 1):
        inputs = 1 << width
        size = 1 << inputs
        optimum = [width * inputs] * size
        optimum[0] = optimum[-1] = 0
        plans = {}
        for axis in range(width):
            split = [(restrict(m, axis, 0, width), restrict(m, axis, 1, width))
                     for m in range(size)]
            for m in range(1, size-1):
                left, right = split[m]
                if left != right:
                    optimum[m] = min(optimum[m], inputs + adaptive[left] + adaptive[right])
            for tail in permutations(i for i in range(width) if i != axis):
                reindexed = tuple(i - (i > axis) for i in tail)
                prev_prefix, prev_skip = ordered[reindexed]
                prefix, skip = [0] * size, [0] * size
                for m in range(1, size-1):
                    left, right = split[m]
                    prefix[m] = inputs + prev_prefix[left] + prev_prefix[right]
                    skip[m] = (inputs if left != right else 0) + prev_skip[left] + prev_skip[right]
                plans[(axis,) + tail] = prefix, skip
        adaptive, ordered = optimum, plans
    return (adaptive, list(map(min, zip(*(t[0] for t in ordered.values())))),
            list(map(min, zip(*(t[1] for t in ordered.values())))))


def order_study(n):
    adaptive, prefix, skip = costs(n)
    count = len(adaptive)
    total = (1 << n) * count
    gaps = Counter(s - a for s, a in zip(skip, adaptive))
    winners = [m for m in range(count) if adaptive[m] < skip[m]]
    if any(a > s or s > p for a, s, p in zip(adaptive, skip, prefix)):
        raise AssertionError("violated policy containment")
    return dict(bits=n, functions=count, mean_questions={
        "adaptive": str(Fraction(sum(adaptive), total)),
        "fixed_prefix": str(Fraction(sum(prefix), total)),
        "fixed_skip_irrelevant": str(Fraction(sum(skip), total))},
        better_than_prefix=sum(a < p for a, p in zip(adaptive, prefix)),
        better_than_skip=len(winners),
        skip_minus_adaptive={str(Fraction(k, 1 << n)): v for k, v in gaps.items()},
        first_strict_mask=winners[0] if winners else None)
