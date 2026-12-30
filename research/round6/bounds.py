"""Certify a first action without necessarily solving every future branch."""

from collections import Counter
from fractions import Fraction as F
from functools import lru_cache
from itertools import product

from ambiguity_lab import design, synthesize


def inputs(rule, tick):
    rows = []
    for idx, (a, b, c) in enumerate(product((0, 1), repeat=3)):
        total = ["+", ["+", ["*", a, "x"], ["*", b, "y"]], ["*", c, "z"]]
        rows.append(
            {
                "id": str(idx),
                "response": ["%", total, 2],
                "losses": {"no": 8 * rule[idx], "yes": 8 * (1 - rule[idx])},
            }
        )
    return {"axes": {axis: [0, 1, tick] for axis in "xyz"}, "worlds": rows}


def bounds(case):
    # All inputs here have equal weight. Bound costs in units of total loss.
    rows = case["worlds"]
    prices = case["questions"]
    stats = Counter()

    @lru_cache(None)
    def options(ids, depth):
        stats["evaluated"] += 1
        stop = min(sum(rows[i]["losses"][a] for i in ids) for a in rows[0]["losses"])
        result = {"stop": (stop, stop)}
        if not stop:
            return result
        for q, price in prices.items():
            yes = tuple(i for i in ids if rows[i]["answers"][q] == "1")
            no = tuple(i for i in ids if i not in yes)
            if not yes or not no:
                continue
            low = high = len(ids) * price
            for group in [yes, no]:
                if depth == 1:
                    # Optimistically allow perfect information at the cost of the
                    # cheapest new test, or stop now if even that is too expensive.
                    loss = min(sum(rows[i]["losses"][a] for i in group) for a in rows[0]["losses"])
                    low += min(loss, len(group) * min(prices.values()))
                    high += loss
                else:
                    sub = options(group, depth - 1)
                    low += min(v[0] for v in sub.values())
                    high += min(v[1] for v in sub.values())
            result[q] = (low, high)
        return result

    ids = tuple(range(len(rows)))
    one = options(ids, 1)
    myopic = min(one, key=lambda q: one[q][1])
    horizon = 1
    while True:
        o = options(ids, horizon)
        first = min(o, key=lambda q: o[q][1])
        if all(first == q or o[first][1] <= interval[0] for q, interval in o.items()):
            break
        horizon += 1
        if horizon >= len(rows):
            raise AssertionError("failed to certify")
    used = stats["evaluated"]
    options.cache_clear()
    stats.clear()
    full = options(ids, 3)  # At most three independent binary linear measurements.
    if any(l != h for l, h in full.values()) or full[first][1] != min(h for l, h in full.values()):
        raise AssertionError("invalid bound")
    return horizon, used, stats["evaluated"], full[first][1], full[myopic][1] - full[first][1]


def run():
    result = {}
    for tick in (0, 1):
        counts = Counter()
        depths = Counter()
        total = Counter()
        for rule in product((0, 1), repeat=8):
            synth = synthesize(inputs(rule, tick))
            restricted = synthesize(inputs(rule, tick))
            for q, meta in list(restricted["probes"].items()):
                if sum(meta["at"].values()) > 1:
                    del restricted["case"]["questions"][q]
                    for w in restricted["case"]["worlds"]:
                        del w["answers"][q]
            original = design(restricted)
            full = design(synth)
            baseline = F(original["nominal"]["expected_total"]["nominal"])
            best = F(full["nominal"]["expected_total"]["nominal"])
            horizon, used, exhaustive, value, regret = bounds(synth["case"])
            if value != best * 8 or best > baseline:
                raise AssertionError("different objectives")
            depths[str(horizon)] += 1
            counts.update(
                tasks=1,
                better_than_singletons=best < baseline,
                wrong_myopic_first=regret > 0,
                certified_before_three=horizon < 3,
            )
            total.update(
                best=best,
                singletons=baseline,
                early_states=used,
                full_states=exhaustive,
                forced_myopic_extra=F(regret, 8),
            )
        result[str(tick)] = {
            "counts": counts,
            "depths": depths,
            "means": {k: str(v / 256) for k, v in total.items()},
        }
    return result
