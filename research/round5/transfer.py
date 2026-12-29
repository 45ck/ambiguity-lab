"""Train a finite decision policy, freeze it, and charge its actual choices on held-out counts."""

import json
from collections import Counter, defaultdict
from fractions import Fraction as F
from itertools import product
from pathlib import Path

from ambiguity_lab import Decision, follow

HERE = Path(__file__).resolve().parent


def train(counts, questions, penalty):
    rows = [
        {"id": key, "weight": w, "actions": [key[-1]], "answers": dict(zip(questions, key[:-1]))}
        for key, w in counts.items()
        if w
    ]
    return Decision({"questions": questions, "worlds": rows}, mistake=penalty)


def evaluate(train_counts, test_counts, prices, penalty, budget=None):
    model = train(train_counts, prices, penalty)
    report = model.analyze(compare=True, budget=budget)
    questions = list(prices)

    def fixed_policy(subset):
        idx = [questions.index(q) for q in subset]
        counts = defaultdict(Counter)
        for k, w in train_counts.items():
            counts[tuple(k[i] for i in idx)][k[-1]] += w
        mapping = {
            k: min(d, key=lambda a: (-d[a], a != report["current"], a)) for k, d in counts.items()
        }
        return lambda key: (mapping[tuple(key[i] for i in idx)], subset)

    policies = {
        k: fixed_policy(queries)
        for k, queries in [
            ("stop", []),
            ("all", questions),
            ("fixed", report["fixed"]["questions"]),
        ]
    }
    # Additional transfer check. Always pay for the observations in the
    # least-cost example, even on cases where the specified replies do not occur.
    event = report["cheapest_change"]
    evidence = event["evidence"] if event else {}
    policies["evidence"] = fixed_policy(list(evidence))

    for k in ("optimal", "myopic", "entropy", "cheapest"):
        plan = report["plans"][k]

        def pick(key, plan=plan):
            leaf = follow(plan, dict(zip(questions, key[:-1])))
            return leaf["action"], leaf["used"]

        policies[k] = pick

    def score(rule, counts):
        n = sum(counts.values())
        spend = incorrect = observations = corrected = spoiled = switched = peak = 0
        for k, w in counts.items():
            action, asked = rule(k)
            cost = sum(prices[q] for q in asked)
            spend += w * cost
            peak = max(peak, cost)
            observations += w * len(asked)
            switched += w * (action != report["current"])
            incorrect += w * (action != k[-1])
            corrected += w * (action == k[-1] != report["current"])
            spoiled += w * (action != k[-1] == report["current"])
        return {
            "mass": n,
            "wrong": incorrect,
            "changed": switched,
            "corrected": corrected,
            "spoiled": spoiled,
            "total_spend": spend,
            "max_spend": peak,
            "observations": observations,
            "error_rate": round(incorrect / n, 7),
            "mean_spend": round(spend / n, 7),
            "mean_total": round((spend + penalty * incorrect) / n, 7),
        }

    # Score each individual observation, including ties on price.
    # Use only the fitted report to design the comparisons.
    singles = {}
    for row in report["observations"]:
        q = row["question"]
        rule = fixed_policy([q])
        back = score(rule, train_counts)
        expected = F(report["risk_now"]) - F(row["net_value"])
        if F(back["wrong"] * penalty + back["total_spend"], back["mass"]) != expected or F(
            back["changed"], back["mass"]
        ) != F(row["change_probability"]):
            raise AssertionError("one-step decision differs from fitted model")
        singles[q] = dict(
            fitted_cost=str(expected),
            fitted_change=row["change_probability"],
            **score(rule, test_counts),
        )
    results = {}
    for name, rule in policies.items():
        summary = score(rule, test_counts)
        if name == "evidence" and event:
            matching = {
                k: w
                for k, w in test_counts.items()
                if all(k[questions.index(q)] == a for q, a in evidence.items())
            }
            if any(rule(k)[0] not in event["best"] for k in matching):
                raise AssertionError("replayed action differs from cheapest evidence")
            summary["matching_mass"] = sum(matching.values())
            summary["matching_fraction"] = str(F(sum(matching.values()), summary["mass"]))
        if name not in ("stop", "all", "evidence"):
            expected = (
                report["fixed"]["expected_total"]
                if name == "fixed"
                else report["plans"][name]["nodes"][0]["expected_total"]
            )
            back = score(rule, train_counts)
            if F(back["wrong"] * penalty + back["total_spend"], back["mass"]) != F(expected):
                raise AssertionError("training cost does not match plan")
            summary["fitted_cost"] = str(expected)
        results[name] = summary
    node = report["plans"]["optimal"]["nodes"][0]
    return {
        "current": report["current"],
        "first": node.get("question"),
        "fixed": report["fixed"]["questions"],
        "cheapest_change": report["cheapest_change"],
        "states": report["states"],
        "policies": results,
        "one_step": singles,
    }


def run(counts=None):
    if counts is None:
        counts = json.loads((HERE / "counts.json").read_text())
    motion = counts["motion"]
    training = motion["train"]["counts"]
    test = motion["test"]["counts"]
    prices = {"ax": 1, "ay": 1, "az": 1, "gx": 2, "gy": 2, "gz": 2}
    # Total prior mass 384/32=12 pseudo-windows. No held-out information.
    train_counts = {
        "".join(bits) + str(y): 32 * training.get("".join(bits) + str(y), 0) + 1
        for bits in product("01", repeat=6)
        for y in range(1, 7)
    }
    source_patterns = {k[:-1] for k in training}
    movements = {str(p): evaluate(train_counts, test, prices, p) for p in (2, 5, 10, 20, 50, 100)}
    votes = counts["votes"]
    human = {}
    for a, b in [("snli", "mnli_m"), ("mnli_m", "snli")]:
        human[a + "_to_" + b] = {
            str(p): evaluate(
                votes[a]["counts"], votes[b]["counts"], {"first": 1, "second": 1, "third": 1}, p
            )
            for p in (2, 5, 10, 20, 50, 100)
        }
    return {
        "motion": movements,
        "unseen_motion_windows": sum(w for k, w in test.items() if k[:-1] not in source_patterns),
        "prediction": human,
    }


if __name__ == "__main__":
    print(json.dumps(run(), sort_keys=True, indent=2))
