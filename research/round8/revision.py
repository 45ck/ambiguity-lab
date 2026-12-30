"""Test rule induction and the cost of using the induced rules to propose new trials."""

import unicodedata

from ambiguity_lab import compile_language, evolve

from .conditional import fresh as previous
from .software import relation
from .study import orders
from .tasks import panel, starting


def new():
    abc = ("a", "b", "|", "c")
    return {
        "collapse_spaces": relation(("a", "b", "|", " "), lambda s: " ".join(s.split())),
        "trailing_trim": relation(abc, lambda s: s.rstrip("a")),
        "partition": relation(abc, lambda s: "".join(sorted(s, key=lambda c: c == "a"))),
        "composition": relation(
            ("a", "\u0301", "|", "á"), lambda s: unicodedata.normalize("NFC", s)
        ),
        "pair_replacement": relation(abc, lambda s: s.replace("ab", "c")),
        "single_prefix": relation(abc, lambda s: s.removeprefix("a")),
        "reverse": relation(abc, lambda s: s[::-1]),
    }


def trial(t, o, checks, reuse):
    inverse = [o.index(i) for i in range(t.width)]

    def anon(w):
        return tuple(inverse[i] for i in w)

    seen = set()

    def read(w):
        if w in seen or len(w) > 10:
            raise AssertionError("duplicate or invalid acquisition")
        seen.add(w)
        return t.read(tuple(o[i] for i in w))

    given = {w: read(w) for w in starting(t.width)}
    r = evolve(
        t.width,
        given.items(),
        [(anon(w), y) for w, y in checks],
        read,
        budget=512,
        reuse=reuse,
        extend=False,
    )
    if r["queries"] + len(given) != len(seen):
        raise AssertionError("missing interaction charge")
    row = {
        k: v
        for k, v in r.items()
        if k not in ("program", "context", "before_context", "before_revision", "trace")
    }
    row["order"] = list(o)
    if o == tuple(range(t.width)) and reuse:
        row["program"] = r["program"]
        row["trace"] = r["trace"]
    return row, anon, compile_language(r["before_revision"]), compile_language(r["program"])


def evaluate(tasks, seed):
    cases = {}
    for name, t in tasks.items():
        checks, _, charge = panel(t, seed, 11, 14, 12)
        estimates = {
            k: [trial(t, o, checks, k == "reuse") for o in orders(t.width)]
            for k in ("reuse", "identity")
        }
        matched, other, burden = panel(t, seed + 100, 15, 28, 128, 96)
        runs = {}
        for k, est in estimates.items():
            runs[k] = []
            for row, anon, before, after in est:
                for label, predict in (("before", before), ("after", after)):
                    row[label] = [
                        sum(predict(anon(w)) != y for w, y in group)
                        for group in (matched[::2], matched[1::2], other)
                    ]
                runs[k].append(row)
        cases[name] = {
            "selection_cost": charge,
            "evaluation_cost": burden,
            "initial": sum(1 for w in starting(t.width)),
            "initial_actions": sum(map(len, starting(t.width))),
            "selection_actions": sum(len(w) for w, _ in checks),
            "runs": runs,
        }
    totals = {}
    for key in ("reuse", "identity"):
        rows = [r for v in cases.values() for r in v["runs"][key]]
        values = {
            k: sum(r[k] for r in rows) for k in ("queries", "actions", "observed_errors", "checks")
        }
        for k in ("before", "after"):
            values[k] = [sum(s) for s in zip(*(r[k] for r in rows))]
        values["chose_edits"] = sum(r["selected"] == "revision" for r in rows)
        totals[key] = values
    return {"seed": seed, "totals": totals, "cases": cases}


def run():
    return {
        "revisited": evaluate(
            {k: v for k, v in previous().items() if k in ("sorted", "both_ends_trim")}, 82732
        ),
        "fresh": evaluate(new(), 82733),
    }
