"""Independent small-case oracle. Expand complete answer tapes before choosing any tests."""

from collections import defaultdict
from fractions import Fraction as F
from itertools import combinations, product


def solve(data, budget, incumbent=None):
    qs = sorted(data["questions"])
    costs = {k: F(v) for k, v in data["questions"].items()}
    total = sum(F(w.get("weight", 1)) for w in data["worlds"])
    tape = []
    for w in data["worlds"]:
        odds = F(w.get("weight", 1)) / total
        options = []
        for q in qs:
            v = w["answers"][q]
            if isinstance(v, str):
                options.append([(v, F(1))])
            else:
                whole = sum(map(F, v.values()))
                options.append([(a, F(m) / whole) for a, m in v.items() if F(m) > 0])
        for replies in product(*options):
            row = {q: a for q, (a, p) in zip(qs, replies)}
            weight = odds
            for a, p in replies:
                weight *= p
            tape.append((row, weight, {k: F(v) for k, v in w["losses"].items()}))
    actions = sorted(tape[0][2])

    def risk(rows):
        values = {a: sum(p * loss[a] for _, p, loss in rows) for a in actions}
        return min(values.values()), {k for k, v in values.items() if v == min(values.values())}

    if incumbent is None:
        incumbent = min(risk(tape)[1])

    def separate(rows, questions):
        cells = defaultdict(list)
        for row in rows:
            cells[tuple(row[0][q] for q in questions)].append(row)
        return cells.values()

    change = None
    fixed = None
    for n in range(len(qs) + 1):
        for subset in combinations(qs, n):
            price = sum(costs[q] for q in subset)
            if price > budget:
                continue
            loss = F(0)
            for group in separate(tape, subset):
                value, best = risk(group)
                if incumbent not in best and (change is None or price < change):
                    change = price
                loss += value
            if fixed is None or loss + price < fixed:
                fixed = loss + price

    # Costs below are weighted by absolute root probability throughout.
    def trees(rows, left, funds):
        stop, top = risk(rows)
        common = any(all(v[a] == min(v.values()) for _, _, v in rows) for a in actions)
        values = [[stop], [0] if common else [], [0] if incumbent not in top else []]
        for q in left:
            if costs[q] > funds:
                continue
            branch = [trees(group, left - {q}, funds - costs[q]) for group in separate(rows, [q])]
            for j in range(3):
                if all(t[j] is not None for t in branch):
                    values[j].append(
                        costs[q] * sum(p for _, p, _ in rows) + sum(t[j] for t in branch)
                    )
        return tuple(min(v) if v else None for v in values)

    return (change, fixed) + trees(tape, set(qs), budget)


def check(model, data, budget, current=None):
    report = model.analyze(budget=budget, compare=True, current=current)
    w = report["cheapest_change"]
    if model.cheapest(budget=budget, current=current)["cheapest_change"] != w:
        raise ArithmeticError("different evidence")
    actual = [F(w["cost"]) if w else None, F(report["fixed"]["expected_total"])]
    for k in ["optimal", "certainty", "guaranteed_change"]:
        p = report["plans"][k]
        actual.append(
            None
            if p is None
            else F(p["nodes"][0]["expected_total" if k == "optimal" else "expected_spend"])
        )
    expected = solve(data, budget, current)
    if tuple(actual) != expected:
        raise ArithmeticError((actual, expected, data))
    return report
