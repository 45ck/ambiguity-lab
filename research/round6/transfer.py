"""Same discovery procedure for a rounding implementation, a sentence and a trajectory."""

import decimal
import json
from collections import Counter
from fractions import Fraction as F
from functools import reduce
from itertools import product
from pathlib import Path

from ambiguity_lab import Decision, design, discover, run_design, synthesize

ROOT = Path(__file__).resolve().parents[2]


def rules():
    floor = ["//", "t", 10]
    ceil = ["-", 0, ["//", ["-", 0, "t"], 10]]
    negative = ["<", "t", 0]
    toward = ["if", negative, ceil, floor]
    away = ["if", negative, floor, ceil]
    rest = ["%", "t", 10]

    def nearest(tie):
        return ["if", ["==", rest, 5], tie, ["if", ["<", rest, 5], floor, ceil]]

    return {
        "FLOOR": floor,
        "CEILING": ceil,
        "UP": away,
        "DOWN": toward,
        "HALF_UP": nearest(away),
        "HALF_DOWN": nearest(toward),
        "HALF_EVEN": nearest(["if", ["%", floor, 2], ceil, floor]),
    }


def experiment(expressions, axes):
    return {
        "axes": axes,
        "worlds": [
            {
                "id": name,
                "response": expr,
                "losses": {a: 0 if name == a else 30 for a in expressions},
            }
            for name, expr in expressions.items()
        ],
    }


def measure(t, mode):
    return int(
        decimal.Decimal(t).scaleb(-1).to_integral_value(rounding=getattr(decimal, "ROUND_" + mode))
    )


def arithmetic():
    data = experiment(rules(), {"t": [-19, 19, 0]})
    compiled = synthesize(data)
    report = design(compiled)
    tree = report["nominal"]["tree"]
    # Independently verify expected outputs at every setting, even eliminated ones.
    from ambiguity_lab.discovery import _program

    checks = 0
    traces = {}
    for name, expr in rules().items():
        simulate = _program(expr, {"t": None})
        for t in range(-19, 20):
            if simulate((t,)) != measure(t, name):
                raise AssertionError("arithmetic model differs from library")
            checks += 1
        result = run_design(tree, lambda at, n=name: measure(at["t"], n))
        if result.get("action") != name or not result["certain"]:
            raise AssertionError("failed to identify rounding")
        traces[name] = result
    legacy = Decision(compiled["case"]).analyze(compare=True)
    fixed = legacy["fixed"]["questions"]
    positive = discover(experiment(rules(), {"t": [0, 19, 0]}))
    return {
        "library_checks": checks,
        "traces": traces,
        "report": report,
        "mean_calls": str(F(sum(t["spent"] for t in traces.values()), len(traces))),
        "fixed": [compiled["probes"][q]["at"] for q in fixed],
        "fixed_total": legacy["fixed"]["expected_total"],
        "positive_only_conflicts": positive["unresolvable"],
    }


def scope(n):
    # One row per editor. Each bit of the row marks one file checked.
    fields = [f"editor_{i + 1}" for i in range(n)]
    cells = [[["%", ["//", f, 2**j], 2] for j in range(n)] for f in fields]

    def fold(op, bits):
        return reduce(lambda a, b: [op, a, b], bits)

    broad = fold("min", [fold("max", row) for row in cells])
    specific = fold("max", [fold("min", column) for column in zip(*cells)])
    # Encode one axis per pair for n=2 to price the number of marked cells.
    if n == 2:
        axes = {f"e{i + 1}f{j + 1}": [0, 1, 1] for i, j in product(range(2), repeat=2)}
        rows = [list(axes)[:2], list(axes)[2:]]
        broad = fold("min", [fold("max", r) for r in rows])
        specific = fold("max", [fold("min", col) for col in zip(*rows)])
    else:
        axes = {f: [0, 2**n - 1, 0] for f in fields}
    return experiment({"each_has_a_file": broad, "one_shared_file": specific}, axes)


def language(n):
    data = scope(n)
    report = discover(data)
    at = report["nominal"]["tree"]["at"]
    if n == 2:
        matrix = [list(at.values())[:2], list(at.values())[2:]]
    else:
        matrix = [[(v >> j) & 1 for j in range(n)] for v in at.values()]
    if not all(any(row) for row in matrix) or any(all(col) for col in zip(*matrix)):
        raise AssertionError("failed to find a separating scenario")
    direct = sum(
        all(any(row) for row in zip(*[iter(bits)] * n))
        and not any(all(bits[j::n]) for j in range(n))
        for bits in product([0, 1], repeat=n * n)
    )
    if direct != report["generated"]["informative"]:
        raise AssertionError("scenario count mismatch")
    return {
        "matrix": matrix,
        "separating_cases": direct,
        "generated": report["generated"],
        "selected": at,
        "expected_total": report["nominal"]["expected_total"]["nominal"],
    }


def forecasts():
    model = json.loads((ROOT / "examples/forecast.json").read_text())
    out = {}
    for quantum in (1, 3, 9):
        case = {**model, "quantum": quantum}
        for known in (0, 2):
            counts = Counter()
            for a, b, c in product(range(3), repeat=3):

                def instrument(at, a=a, b=b, c=c, quantum=quantum):
                    x = at["x"]
                    if x == 6:
                        raise AssertionError("target queried")
                    return (a + x * (b + x * c)) // quantum * quantum

                given = [{"at": {"x": i}, "reading": instrument({"x": i})} for i in range(known)]
                plan = discover(case, given)
                actual = run_design(plan["nominal"]["tree"], instrument)
                counts.update(
                    cases=1,
                    wrong=int(actual["action"]) != a + 6 * (b + 6 * c),
                    price=actual["spent"],
                    questions=len(actual["observations"]),
                    certain=actual["certain"],
                )
            out[f"resolution_{quantum}_known_{known}"] = counts
    return out


def run():
    return {
        "arithmetic": arithmetic(),
        "language": {str(n): language(n) for n in (2, 3)},
        "forecast": forecasts(),
    }
