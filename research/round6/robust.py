"""Independent unpruned oracle on raw controls and multiple priors."""

from collections import Counter
from fractions import Fraction as F
from itertools import product
from random import Random

from ambiguity_lab import discover, run_design


def enumerate_costs(table, loss, cap):
    # Each tuple holds one realised cost per world. No prior, partition
    # canonicalisation or dominance pruning enters this reference.
    def walk(ids, depth):
        out = {tuple(loss[i][j] for i in ids) for j in range(len(loss[0]))}
        if depth == 0:
            return out
        for q in range(len(table[0])):
            groups = {}
            for i in ids:
                groups.setdefault(table[i][q], []).append(i)
            if len(groups) == 1:
                continue
            for children in product(*(walk(g, depth - 1) for g in groups.values())):
                costs = {
                    i: cost + 1
                    for group, child in zip(groups.values(), children)
                    for i, cost in zip(group, child)
                }
                out.add(tuple(costs[i] for i in ids))
        return out

    return walk(list(range(len(loss))), cap)


def run():
    rng = Random(3792)
    counts = Counter()
    regrets = Counter()
    example = None
    for i in range(180):
        n = 4
        control = list(range(3))
        table = [[rng.randrange(2) for _ in control] for _ in range(n)]
        loss = [[rng.randrange(13) for _ in range(3)] for _ in range(n)]
        weights = [[rng.randint(1, 16) for _ in range(n)] for _ in range(3)]
        budget = i % 3

        def as_map(row):
            return {str(j): v for j, v in enumerate(row)}

        worlds = []
        for j, (a, b, c) in enumerate(table):
            expr = ["if", ["==", "setting", 0], a, ["if", ["==", "setting", 1], b, c]]
            worlds.append(
                {"id": str(j), "response": expr, "weight": weights[0][j], "losses": as_map(loss[j])}
            )
        data = {
            "axes": {"setting": [0, 2, 0]},
            "worlds": worlds,
            "priors": {"shift1": as_map(weights[1]), "shift2": as_map(weights[2])},
        }
        result = discover(data, budget=budget)

        def values(cost, weights=weights):
            return tuple(
                F(sum(x * w for x, w in zip(cost, prior)), sum(prior)) for prior in weights
            )

        possible = {values(c) for c in enumerate_costs(table, loss, budget)}
        floors = tuple(map(min, zip(*possible)))

        def regret(v, floors=floors):
            return max(x - y for x, y in zip(v, floors))

        if floors != tuple(map(F, result["prior_optima"].values())):
            raise AssertionError("prior floor mismatch")
        chosen = {}
        for policy in ("nominal", "robust"):
            expected = min(
                possible,
                key=(lambda v: (v[0], regret(v), v))
                if policy == "nominal"
                else (lambda v: (regret(v), v)),
            )
            realised = []
            for j, row in enumerate(table):
                log = run_design(result[policy]["tree"], lambda at, r=row: r[at["setting"]])
                if log["spent"] > budget:
                    raise AssertionError("budget exceeded")
                realised.append(log["spent"] + loss[j][int(log["action"])])
            if (
                values(realised) != expected
                or tuple(map(F, result[policy]["expected_total"].values())) != expected
            ):
                raise AssertionError("unpruned policy check failed")
            chosen[policy] = expected
            regrets[policy] += regret(expected)
        a, b = chosen["nominal"], chosen["robust"]
        counts.update(
            cases=1,
            policy_checks=2,
            strictly_lower_regret=regret(b) < regret(a),
            higher_nominal=b[0] > a[0],
            no_spend_control=budget == 0,
            changed_first=result["nominal"]["tree"].get("at") != result["robust"]["tree"].get("at"),
        )
        if regret(b) < regret(a) and result["robust"]["tree"].get("at") and example is None:
            example = {"input": data, "budget": budget, "output": result}
    return {
        "counts": counts,
        "mean_regret": {k: str(v / counts["cases"]) for k, v in regrets.items()},
        "example": example,
    }
