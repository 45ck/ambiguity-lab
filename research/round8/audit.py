"""Prospective test of an optional, wider experiment after an apparently perfect fit."""

import itertools

from ambiguity_lab import compile_language, evolve
from ambiguity_lab.contexts import audit_edits

from .software import relation
from .study import orders
from .tasks import panel, starting


def task(cap, conditional=False):
    def transform(s):
        text = s.strip("a")
        if conditional and "c" in text:
            return text
        return "".join(
            "a" * min(cap, len(list(g))) if k == "a" else "".join(g)
            for k, g in itertools.groupby(text)
        )

    return relation(("a", "b", "|", "c"), transform)


def trial(t, order, checks):
    def anon(w):
        return tuple(order.index(k) for k in w)

    seen = set()

    def read(w):
        if w in seen or len(w) > 16:
            raise AssertionError("repeated or overlong trial")
        seen.add(w)
        return t.read(tuple(order[k] for k in w))

    data = {w: read(w) for w in starting(t.width)}
    val = {anon(w): y for w, y in checks}
    report = evolve(t.width, data.items(), val.items(), read)
    data.update((tuple(r["word"]), r["output"]) for r in report["trace"])
    data.update(val)
    model = report["program"]
    old = compile_language(model)
    eligible = model["kind"] == "edits" and all(old(w) == y for w, y in data.items())
    record = {
        "order": list(order),
        "eligible": eligible,
        "prior_errors": report["selection_errors"],
        "initial_queries": len(data),
        "initial_actions": sum(map(len, data)),
    }
    frozen = {}
    for level in (1, 2, 4):
        # Compare each expenditure separately. Shared observations are charged to each strategy.
        seen = set(data)
        if eligible:
            result = audit_edits(model, data.items(), read, levels=level)
            record[str(level)] = {
                k: result[k] for k in ("status", "trace", "queries", "actions", "candidates")
            }
            frozen[str(level)] = compile_language(result["program"])
        else:
            frozen[str(level)] = old
            record[str(level)] = {"status": "ineligible", "queries": 0, "actions": 0}
    return record, anon, {"old": old, **frozen}


def run():
    results = {}
    for name, t in [(str(n), task(n)) for n in (2, 3, 4, 5, 99)] + [("conditional", task(2, True))]:
        checks, _, charge = panel(t, 4057, 11, 14, 12)
        fits = [trial(t, o, checks) for o in orders(t.width)]
        cases, randoms, cost = panel(t, 74159, 21, 40, 128, 96)
        rows = []
        for row, anon, models in fits:
            row["errors"] = {
                k: [
                    sum(f(anon(w)) != y for w, y in group)
                    for group in (cases[::2], cases[1::2], randoms)
                ]
                for k, f in models.items()
            }
            rows.append(row)
        results[name] = {"runs": rows, "check_cost": charge, "evaluation_cost": cost}
    return results
