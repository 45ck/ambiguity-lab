"""Truth tables, noisy decision oracles, budgets, mistaken priors and repeated sources."""

import json
from collections import Counter
from fractions import Fraction as F
from itertools import product
from random import Random

from ambiguity_lab import Decision, Problem

from .reference import check


def metrics(report):
    scores = {
        k: F(p["nodes"][0]["expected_total"])
        for k, p in report["plans"].items()
        if k in ("optimal", "myopic", "entropy", "cheapest")
    }
    scores.update(fixed=F(report["fixed"]["expected_total"]), stop=F(report["risk_now"]))
    if min(scores.values()) != scores["optimal"]:
        raise ArithmeticError("dominated optimum")
    return scores


def boolean_tasks():
    grid = list(product((0, 1), repeat=3))
    series = {}
    for tag, weights, prices in [
        ("uniform", [1] * 8, [1, 1, 1]),
        ("prices", [1] * 8, [1, 2, 4]),
        ("skew", [10, 1, 2, 1, 1, 1, 1, 4], [1, 2, 4]),
    ]:
        questions = dict(zip("abc", prices))
        counts = Counter()
        totals = Counter()
        for rule in product((0, 1), repeat=8):
            worlds = [
                {
                    "id": str(i),
                    "weight": weight,
                    "actions": [str(y)],
                    "answers": dict(zip("abc", map(str, bits))),
                }
                for i, (bits, y, weight) in enumerate(zip(grid, rule, weights))
            ]
            data = {"questions": questions, "worlds": worlds}
            model = Decision(data, mistake=8)
            report = model.analyze(compare=True)
            expected = Problem(data).solve().expected
            certainty = F(report["plans"]["certainty"]["nodes"][0]["expected_spend"])
            if certainty != expected:
                raise ArithmeticError("certainty differs")
            witness = report["cheapest_change"]
            if witness != model.cheapest()["cheapest_change"]:
                raise ArithmeticError("minimum differs")
            moves = [
                row["question"]
                for row in report["observations"]
                if F(row["change_probability"]) > 0
            ]
            first = report["plans"]["optimal"]["nodes"][0].get("question")
            counts.update(
                tasks=1,
                possible=bool(witness),
                needs_multiple=bool(witness and not moves),
                observes=first is not None,
                stop_despite_possible=bool(not first and witness),
                first_cannot_flip_alone=bool(first and first not in moves),
            )
            for name, cost in metrics(report).items():
                totals[name] += cost
                counts["strict_gain_over_" + name] += cost > metrics(report)["optimal"]
        series[tag] = {
            "counts": counts,
            "means": {k: str(v / counts["tasks"]) for k, v in totals.items()},
        }
    return series


def random_case(rng):
    prices = {q: rng.randrange(4) for q in "abc"}
    data = []
    for j in range(rng.randint(2, 5)):
        channels = {}
        for q in prices:
            if rng.randrange(2):
                channels[q] = rng.choice("xy")
            else:
                channels[q] = {a: rng.randint(1, 7) for a in "xy"}
        data.append(
            {
                "id": str(j),
                "weight": rng.randint(1, 7),
                "answers": channels,
                "losses": {a: rng.randint(0, 12) for a in ("alpha", "beta", "wait")},
            }
        )
    return {"questions": prices, "worlds": data}


def noisy(n=200):
    rng = Random(501)
    result = Counter()
    for i in range(n):
        data = random_case(rng)
        cap = rng.randrange(8)
        report = check(Decision(data), data, cap, "beta" if i % 4 == 0 else None)
        result.update(
            cases=1,
            checks=5,
            guaranteed=bool(report["plans"]["guaranteed_change"]),
            certainty=bool(report["plans"]["certainty"]),
            observes=F(report["net_saving"]) > 0,
            already_suboptimal=report["current"] not in report["best_now"],
        )
    return result


def reliance():
    # A pair of exchangeable reports. Train under conditional independence, then
    # evaluate from exact latent joint counts at multiple common-source rates.
    results = {}
    for prior in (1, 3, 6, 9):
        for shared in (0, 25, 50, 75, 100):
            rows = []
            for true, a, b in product("01", repeat=3):
                wa = 4 if a == true else 1
                wb = 4 if b == true else 1
                w = (prior if true == "0" else 1) * (
                    (100 - shared) * wa * wb + shared * 5 * wa * (a == b)
                )
                if w:
                    rows.append(
                        {
                            "id": true + a + b,
                            "weight": w,
                            "actions": [true],
                            "answers": {"A": a, "B": b},
                        }
                    )
            model = Decision({"questions": {"A": 1, "B": 1}, "worlds": rows}, mistake=25)
            fitted = model.analyze()
            if not shared:
                base = fitted
            from ambiguity_lab import follow

            def replay(plan, rows=rows):
                mass = sum(x["weight"] for x in rows)
                cost = 0
                for row in rows:
                    leaf = follow(plan["plans"]["optimal"], row["answers"])
                    cost += row["weight"] * (
                        len(leaf["used"]) + 25 * (leaf["action"] != row["actions"][0])
                    )
                return F(cost, mass)

            correct = replay(fitted)
            naive = replay(base)
            if correct > naive:
                raise ArithmeticError("dependence")
            results[f"{prior}_{shared}"] = {
                "true_optimum": str(correct),
                "assumed_independent": str(naive),
                "regret": str(naive - correct),
            }
    return results


def shift():
    # One exact but expensive observation. Deliberately change the true population.
    rows = {}
    for prior in (1, 10, 30, 50):

        def plan(p):
            return Decision(
                {
                    "questions": {"check": 2},
                    "worlds": [
                        {
                            "id": str(i),
                            "weight": w,
                            "actions": [str(i)],
                            "answers": {"check": str(i)},
                        }
                        for i, w in enumerate((100 - p, p))
                    ],
                },
                mistake=12,
            ).analyze()["plans"]["optimal"]["nodes"][0]

        first = plan(prior)
        for p in (1, 10, 30, 50):
            actual = F(2) if "question" in first else F(12 * p, 100)
            rows[f"{prior}_to_{p}"] = str(actual - F(plan(p)["expected_total"]))
    return rows


def run():
    return {
        "boolean": boolean_tasks(),
        "direct_oracle": noisy(),
        "shared_source": reliance(),
        "prior_regret": shift(),
    }


if __name__ == "__main__":
    print(json.dumps(run(), indent=2, sort_keys=True))
