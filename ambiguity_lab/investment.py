"""Learn whether to buy an additional attempt after an unsuccessful search."""

from .core import positive, require
from .recursive import assess, search
from .streams import Meter, examples, induce


def signals(rows, meter):
    xs, ys = examples(rows)
    table = dict(zip(xs, ys))
    missing = forward = backward = growth = 0
    for x, y in table.items():
        meter.add("inspect", 1 + len(x) + 2 * len(y))
        growth += len(y) > len(x)
        if x:
            missing += x[:-1] not in table
            forward += not y.startswith(table.get(x[:-1], ""))
            backward += not y.endswith(table.get(x[:-1], ""))
    return {
        "rows": len(xs),
        "expanded": growth,
        "missing": missing,
        "offset": int(table.get("") != ""),
        "prefix": forward,
        "suffix": backward,
    }


def outcomes(task, policy=(), library=None, **limits):
    """Training or evaluation only. Simulate both options from the same prefix."""
    library = {} if library is None else library
    rows = task["train"]
    result = search(rows, library, policy, **limits)
    code = result["code"]
    base = Meter()
    verdict = assess(code, task["check"], library, base)
    common = {
        "base": result["work"],
        "check": base.total,
        "hit": code is not None,
        "correct": not (verdict["missing"] or verdict["wrong"]),
        "wrong": verdict["wrong"],
    }
    if code is not None:
        return common
    sense = Meter()
    features = signals(rows, sense)
    setup = Meter()
    proposal = induce(rows, setup)
    verify = Meter()
    test = assess(
        proposal["code"] if proposal else None,
        task["check"],
        {"p": proposal["machine"]} if proposal else {},
        verify,
    )
    return {
        **common,
        "features": features,
        "inspect": sense.total,
        "setup": setup.total,
        "run": verify.total,
        "solved": not (test["missing"] or test["wrong"]),
        "bad": test["wrong"],
        "fit": proposal is not None,
    }


def saving(r, price, uses):
    return (price * int(r["solved"]) - r["run"]) * uses - r["setup"]


def learn_rule(records, price, uses=1):
    """Minimize paired decision loss over depth-two threshold trees."""
    require(type(price) is int and price >= 0 and positive(uses), "invalid price or reuse")
    meter = Meter()
    data = [(r["features"], saving(r, price, uses)) for r in records if not r["hit"]]
    if not data:
        return {"buy": False}, 0

    def fit(rows, depth):
        meter.add("fit", len(rows))
        net = sum(y for _, y in rows)
        gain = max(0, net)
        rule = {"buy": net > 0}
        if depth:
            for key in sorted(rows[0][0]):
                for cut in sorted({x[key] for x, _ in rows})[:-1]:
                    left, right = [], []
                    meter.add("split", len(rows))
                    for x, y in rows:
                        (left if x[key] <= cut else right).append((x, y))
                    if min(len(left), len(right)) < 3:
                        continue
                    a, l = fit(left, depth - 1)
                    b, r = fit(right, depth - 1)
                    if a + b > gain:
                        gain = a + b
                        rule = {"feature": key, "max": cut, "left": l, "right": r}
        return gain, rule

    gain, rule = fit(data, 2)
    # An unconditional choice can bypass even the feature collection.
    unconditional = sum(y for _, y in data)
    if gain - sum(r.get("inspect", 0) + 2 for r in records if not r["hit"]) <= max(
        0, unconditional
    ):
        rule = {"buy": unconditional > 0}
    return rule, meter.total


def decide(rule, features, meter):
    for _ in range(3):
        require(isinstance(rule, dict), "invalid decision rule")
        if "buy" in rule:
            require(type(rule["buy"]) is bool, "invalid leaf")
            return rule["buy"]
        key = rule.get("feature")
        require(
            isinstance(key, str) and key in features and type(rule.get("max")) is int,
            "invalid test",
        )
        meter.add("test")
        rule = rule.get("left" if features[key] <= rule["max"] else "right")
    raise ValueError("decision tree too deep")


def solve(rows, rule, policy=(), library=None, **limits):
    """Deploy with examples only. Held-out replies never enter this path."""
    res = search(rows, library, policy, **limits)
    meter = Meter()
    result = {
        "work": res["work"],
        "program": res["code"],
        "machine": None,
        "action": "matched",
        "counts": res["counts"],
    }
    if res["code"] is not None:
        return result
    features = {} if isinstance(rule, dict) and "buy" in rule else signals(rows, meter)
    attempt = decide(rule, features, meter)
    proposal = induce(rows, meter) if attempt else None
    result["action"] = "attempt_failed" if attempt else "skipped"
    if proposal:
        result.update(program=proposal["code"], machine=proposal["machine"], action="invented")
    result["work"] += meter.total
    for k, v in meter.counts.items():
        result["counts"][k] = result["counts"].get(k, 0) + v
    return result


def escalate(rows, rule, loop_rule, policy=(), library=None, **limits):
    """Optionally pay for a growing register if the earlier stages did not fit."""
    result = solve(rows, rule, policy, library, **limits)
    if result["program"] is not None:
        return result
    from .registers import infer_loop

    meter = Meter()
    features = {} if isinstance(loop_rule, dict) and "buy" in loop_rule else signals(rows, meter)
    if decide(loop_rule, features, meter):
        loop = infer_loop(rows, meter)
        if loop:
            result.update(action="register", program=["p"], machine=loop)
        else:
            result.update(action="register_failed")
    result["work"] += meter.total
    for k, v in meter.counts.items():
        result["counts"][k] = result["counts"].get(k, 0) + v
    return result
