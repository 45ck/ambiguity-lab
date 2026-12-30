"""Hold out whole response families, including ones missed by an expanded grammar."""

import json
from collections import Counter
from itertools import product
from pathlib import Path

from ambiguity_lab import discover, run_design


def readings(coeff):
    # Independent evaluation by repeatedly adding forward differences.
    row = list(coeff)
    out = []
    for _ in range(8):
        out.append(row[0])
        row = [a + b for a, b in zip(row, row[1:] + [0])]
    return out


def run():
    spec = json.loads((Path(__file__).parents[2] / "examples/challenge.json").read_text())
    totals = {}
    audits = {}
    for lead in product(range(2), repeat=2):
        fixed = readings(lead)
        evidence = [{"at": {"day": x}, "reading": fixed[x]} for x in range(2)]
        for delta in range(4):
            plan = discover(spec, evidence, challenge=delta)
            tree = plan["nominal"]["tree"]
            if delta:
                tests = {
                    b: discover(spec, evidence, challenge=delta, audit=True, balance=b)["nominal"][
                        "tree"
                    ]
                    for b in [False, True]
                }
            present = [readings(c) for c in product((0, 1), repeat=3 + delta) if c[:2] == lead]
            for tail in product(range(2), repeat=4):
                order = max([2] + [i + 2 for i, b in enumerate(tail) if b])
                key = f"fit{delta + 2}_true{order}"
                c = totals.setdefault(key, Counter())
                actual = readings(lead + tail)
                result = run_design(tree, lambda at, actual=actual: actual[at["day"]])
                if any(o["at"]["day"] in (0, 1, 7) for o in result["observations"]):
                    raise AssertionError("leaked target or repeated observation")
                for balanced, test in tests.items() if delta else []:
                    checked = run_design(test, lambda at, actual=actual: actual[at["day"]])
                    alert = checked.get("action") == "outside" or checked["status"] == "unexplained"
                    audits.setdefault(
                        ("balanced" if balanced else "uniform") + str(delta), Counter()
                    ).update(
                        cases=1,
                        price=checked["spent"],
                        alerts=alert,
                        false_alarms=alert and order <= 2,
                        missed=(not alert and order > 2),
                        out_of_grammar=order > 2 + delta,
                        missed_within_expansion=(not alert and 2 < order <= 2 + delta),
                    )
                rejected = result["status"] == "unexplained"
                correct = not rejected and int(result["action"]) == actual[7]
                compatible = any(v[:7] == actual[:7] for v in present)
                c.update(
                    cases=1,
                    price=result["spent"],
                    detected=rejected,
                    silent_wrong=not rejected and not correct,
                    correct=correct,
                    detectable_with_all=not compatible,
                )
                if order <= 2 + delta and not correct:
                    raise AssertionError("missed a representable function")
    # Observation-equivalent control. The new term starts only at the target.
    hidden = readings([0] * 7 + [1])
    base = readings([0] * 8)
    return {
        "audits": audits,
        "sweep": totals,
        "unobservable": {
            "same_available_readings": hidden[:7] == base[:7],
            "different_targets": hidden[7] != base[7],
        },
    }
