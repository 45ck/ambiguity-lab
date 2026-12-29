"""Contradictions, resource bounds, omission and probability calibration."""

import json
from fractions import Fraction as F
from pathlib import Path

from ambiguity_lab import Decision, Limit, follow


def stress():
    examples = Path(__file__).resolve().parents[2] / "examples"
    data = json.loads((examples / "inspection.json").read_text())
    model = Decision(data)
    curve = {}
    for budget in range(6):
        r = model.analyze(budget=budget, compare=True)
        node = r["plans"]["optimal"]["nodes"][0]
        curve[budget] = {
            "total": node["expected_total"],
            "first": node.get("question"),
            "saving": r["net_saving"],
            "switch": r["cheapest_change"],
            "certain": r["plans"]["certainty"] is not None,
        }
    # Delete the only expensive state. A previously plausible answer is now impossible.
    restricted = Decision({"questions": data["questions"], "worlds": data["worlds"][:1]})
    omitted = restricted.analyze()
    mismatch = False
    try:
        restricted.analyze({"Bench test": "fail"})
    except ValueError:
        mismatch = True
    # The large case exposes the gap between seeking a single witness and pricing the whole policy.
    widths = {}
    for width in (4, 12, 64, 256):
        questions = {f"q{i:03d}": 1 for i in range(width)}
        rows = []
        for idx, weight in enumerate([3, 1]):
            answers = {q: ({"yes": 4, "no": 1} if idx else {"yes": 1, "no": 4}) for q in questions}
            rows.append(
                {"id": str(idx), "weight": weight, "actions": [str(idx)], "answers": answers}
            )
        wide = Decision({"questions": questions, "worlds": rows}, mistake=20)
        diagnostic = wide.cheapest(limit=1024)
        # Control changes only the grouping used to enumerate equivalent choices.
        plain = Decision({"questions": questions, "worlds": rows}, mistake=20)
        plain.kind = {q: q for q in questions}
        base_diagnostic = plain.cheapest(limit=1024)
        if diagnostic["cheapest_change"] != base_diagnostic["cheapest_change"]:
            raise ArithmeticError("grouping affected witness")
        try:
            before = plain.analyze(limit=1024)
            old = before["states"]
        except Limit:
            old = "limit"
        full = wide.analyze()
        if old != "limit" and before["net_saving"] != full["net_saving"]:
            raise ArithmeticError("grouping affected price")
        widths[width] = {
            "diagnostic": diagnostic["states"],
            "ungrouped_diagnostic": base_diagnostic["states"],
            "event": diagnostic["cheapest_change"],
            "ungrouped_limit_1024": old,
            "grouped_states": full["states"],
            "saving": full["net_saving"],
        }
    # Test model drift where a calibrated sensor's error rate changes after fitting.
    calibration = {}
    for fitted in [5, 15, 30, 45]:
        rows = [
            {
                "id": str(k),
                "weight": w,
                "actions": [str(k)],
                "answers": {"meter": {str(k): 100 - fitted, str(1 - k): fitted}},
            }
            for k, w in enumerate([3, 1])
        ]
        policy = Decision({"questions": {"meter": 1}, "worlds": rows}, mistake=10).analyze()[
            "plans"
        ]["optimal"]
        for actual in [5, 15, 30, 45]:
            cost = F(0)
            for k, w in enumerate([3, 1]):
                for observed in [0, 1]:
                    leaf = follow(policy, {"meter": str(observed)})
                    price = len(leaf["used"]) + 10 * (leaf["action"] != str(k))
                    cost += F(w * (actual if k != observed else 100 - actual), 400) * price
            calibration[f"{fitted}_to_{actual}"] = str(cost)
    return {
        "inspection": curve,
        "omission": {
            "claimed_loss": omitted["risk_now"],
            "correct_model_loss_of_same_action": model.analyze()["risk_now"],
            "contradiction_rejected": mismatch,
        },
        "widths": widths,
        "calibration": calibration,
    }


if __name__ == "__main__":
    print(json.dumps(stress(), indent=2, sort_keys=True))
