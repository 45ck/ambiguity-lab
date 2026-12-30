"""Retain candidate orderings and learn a one-question routing rule."""

from .core import positive, require
from .investment import signals
from .recursive import trial
from .streams import Meter


def choose(router, rows, meter):
    if "policy" in router:
        return router["policy"]
    value = signals(rows, meter)[router["feature"]]
    meter.add("test")
    return router["left" if value <= router["max"] else "right"]


def retain(history, gates, library, *, price, **limits):
    """Recheck all past contenders on the union of promotion panels."""
    require(
        history and len(history) == len(gates) and positive(price), "need paired history and gates"
    )
    tasks = [t for g in gates for t in g]
    require(tasks, "need gate examples")
    policies = [()]
    for e in history:
        code = tuple(e["challenger"])
        if code not in policies:
            policies.append(code)
    meter = Meter()
    inspection = Meter()
    features = [signals(t["train"], inspection) for t in tasks]
    matrix = []
    for task in tasks:
        row = []
        for policy in policies:
            result = trial(task, library, policy, **limits)
            work = result["work"] + result["check"]
            meter.add("repeat", work)
            row.append(work + price * bool(result["missing"] or result["wrong"]))
        matrix.append(row)

    def best(indices):
        meter.add("compare", len(indices) * len(policies))
        return min(
            (sum(matrix[i][k] for i in indices), list(code)) for k, code in enumerate(policies)
        )

    loss, code = best(range(len(tasks)))
    single = {"policy": code}
    router = single
    for key in sorted(features[0]):
        for value in sorted({f[key] for f in features})[:-1]:
            left, right = [], []
            meter.add("partition", len(tasks))
            for i, f in enumerate(features):
                (left if f[key] <= value else right).append(i)
            if min(len(left), len(right)) < 6:
                continue
            a, l = best(left)
            b, r = best(right)
            candidate = a + b + inspection.total + len(tasks)
            if candidate < loss:
                loss = candidate
                router = {"feature": key, "max": value, "left": l, "right": r}
    return {
        "single": single,
        "router": router,
        "work": meter.total + inspection.total,
        "gates": matrix,
        "policies": [list(c) for c in policies],
    }
