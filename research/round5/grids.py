"""Crossing paths given unlabeled patches. Reuse the fourth series definitions."""

import json
from collections import Counter, defaultdict
from fractions import Fraction as F
from itertools import product

from ambiguity_lab import Decision
from research.round4.finite import depth, patches, path


def classify(grids, weighted):
    # Suppress constant cells and keep the cheapest representative of
    # deterministic partitions identical up to response permutation.
    names = {}
    for i, col in enumerate(zip(*grids)):
        if len(set(col)) == 1:
            continue
        price = 1 + int(weighted) * (i // 4)
        key = tuple(v ^ col[0] for v in col)
        names[key] = min(names.get(key, (price, i)), (price, i))
    tests = {f"r{i // 4 + 1}c{i % 4 + 1}": (price, i) for price, i in names.values()}
    rows = [
        {
            "id": str(j),
            "actions": ["cross" if path(g) else "blocked"],
            "answers": {name: str(g[i]) for name, (price, i) in tests.items()},
        }
        for j, g in enumerate(grids)
    ]
    return {"questions": {k: v[0] for k, v in tests.items()}, "worlds": rows}


def run():
    groups = defaultdict(list)
    for g in product((0, 1), repeat=16):
        groups[patches(g)].append(g)
    ambiguous = [gs for gs in groups.values() if len(set(map(path, gs))) == 2]
    result = {}
    for weighted, cap in [(False, 3), (True, 5)]:
        counts = Counter()
        cost = Counter()
        depth_counts = Counter()
        hardest = None
        for grids in ambiguous:
            model = Decision(classify(grids, weighted), mistake=12)
            report = model.analyze(compare=True, budget=cap, limit=300000)
            if model.cheapest(budget=cap)["cheapest_change"] != report["cheapest_change"]:
                raise AssertionError("searches disagree")
            counts.update(
                groups=1,
                worlds=len(grids),
                certain=report["plans"]["certainty"] is not None,
                can_change=report["cheapest_change"] is not None,
            )
            if not weighted:
                if not report["plans"]["certainty"]:
                    raise ArithmeticError("should fit the depth bound")
                depth_counts[depth(tuple(grids))] += 1
            values = {
                k: F(v["nodes"][0]["expected_total"])
                for k, v in report["plans"].items()
                if k in ("optimal", "myopic", "entropy", "cheapest")
            }
            values["fixed"] = F(report["fixed"]["expected_total"])
            values["stop"] = F(report["risk_now"])
            for k, v in values.items():
                cost[k] += v * len(grids)
                counts["strict_gain_over_" + k] += v > values["optimal"]
                if v < values["optimal"]:
                    raise ArithmeticError(k)
            gap = values["myopic"] - values["optimal"]
            if hardest is None or gap > hardest[0]:
                hardest = (gap, grids, report)
        result["row_cost" if weighted else "unit_cost"] = {
            "budget": cap,
            "counts": counts,
            "depths": depth_counts,
            "mean_cost_per_world": {k: str(v / counts["worlds"]) for k, v in cost.items()},
            "max_myopic_regret": str(hardest[0]),
            "example_grids": ["".join(map(str, g)) for g in hardest[1]],
            "example_question": hardest[2]["plans"]["optimal"]["nodes"][0].get("question"),
        }
    return result


if __name__ == "__main__":
    print(json.dumps(run(), indent=2, sort_keys=True))
