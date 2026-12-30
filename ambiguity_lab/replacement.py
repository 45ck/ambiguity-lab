"""Compare and replace generators. All changes are explicit, serializable values."""

from copy import deepcopy

from .builders import build, complete, distinguish, output, predict_graph
from .core import require


def score(model, checks):
    missed = unknown = 0
    for w, y in checks:
        guess = predict_graph(model, w)
        missed += int(guess != y)
        unknown += int(guess is None)
    return {
        "errors": missed,
        "unknown": unknown,
        "cases": len(checks),
        "states": len(model["states"]) if model else 0,
    }


def fits(model, s):
    return complete(model) and all(predict_graph(model, w) == y for w, y in s.table.items())


def compare(active, proposed, exams):
    """Require improvement with no regressions on any gate task. Retain a rollback value."""
    rows = []
    if proposed is None:
        return {"active": deepcopy(active), "previous": None, "status": "no proposal", "rows": []}
    for s, questions in exams:
        checks = s.checks(questions)
        a, b = build(active, s), build(proposed, s)
        rows.append(
            {
                "support": len(s.words),
                "before": score(a, checks),
                "after": score(b, checks),
                "consistent": fits(b, s),
            }
        )
    require(rows, "need at least one promotion task")
    gains = [r["before"]["errors"] - r["after"]["errors"] for r in rows]
    if not all(r["consistent"] for r in rows):
        status = "incomplete or inconsistent"
    elif min(gains) < 0:
        status = "regression"
    elif max(gains) == 0:
        status = "tie"
    else:
        status = "replaced"
    change = status == "replaced"
    return {
        "active": deepcopy(proposed if change else active),
        "previous": deepcopy(active) if change else None,
        "status": status,
        "rows": rows,
    }


def reconsider(active, alternative, sample, read):
    """Rebuild both graphs. At most one new reading, with no decision on shared failure."""
    require(callable(read), "need a reader")
    a, b = build(active, sample), build(alternative, sample)
    ok_a, ok_b = fits(a, sample), fits(b, sample)
    trace = []
    if not (ok_a or ok_b):
        status = "neither fits"
    elif not (ok_a and ok_b):
        status = "kept" if ok_a else "switched"
    else:
        w = distinguish(a, b)
        if w is None:
            status = "equivalent"
        elif len(w) > 128:
            status = "beyond horizon"
        else:
            require(w not in sample.table, "internal disagreement on support")
            before, after = predict_graph(a, w), predict_graph(b, w)
            answer = output(read(w))
            trace.append({"word": list(w), "before": before, "after": after, "answer": answer})
            status = (
                "kept" if before == answer else "switched" if after == answer else "neither fits"
            )
    result = (
        None
        if status in ("neither fits", "beyond horizon")
        else alternative
        if status == "switched"
        else active
    )
    return {"active": deepcopy(result), "status": status, "trace": trace}
