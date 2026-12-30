"""Follow-up on a short-history ambiguity. A long-example evaluation remains untouched."""

import itertools

from ambiguity_lab import compile_language, evolve

from .revision import new
from .software import relation
from .study import orders
from .tasks import panel, starting


def tasks():
    result = {"space": new()["collapse_spaces"]}
    tokens = ("a", "b", "|", "c")
    for cap in (1, 2, 99):

        def transform(s, cap=cap):
            return "".join(
                "a" * min(cap, len(list(g))) if k == "a" else "".join(g)
                for k, g in itertools.groupby(s.strip("a"))
            )

        result["limit_" + str(cap)] = relation(tokens, transform)
    return result


def run():
    records = {}
    for name, t in tasks().items():
        checks, _, price = panel(t, 4057, 11, 14, 12)
        fitted = []
        for order in orders(t.width):

            def anonymous(w, order=order):
                return tuple(order.index(a) for a in w)

            def read(w, order=order, t=t):
                return t.read(tuple(order[k] for k in w))

            data = [(w, read(w)) for w in starting(t.width)]
            r = evolve(t.width, data, [(anonymous(w), y) for w, y in checks], read)
            fitted.append(
                (
                    anonymous,
                    compile_language(r["before_context"]),
                    compile_language(r["program"]),
                    r,
                    order,
                )
            )
        trials, randoms, charge = panel(t, 4157, 15, 28, 128, 96)
        rows = []
        for anon, old, newer, r, order in fitted:
            row = {
                "queries": r["queries"],
                "actions": r["actions"],
                "order": list(order),
                "history": r["history"],
                "context": r["context"],
                "observed_errors": r["observed_errors"],
            }
            if order == tuple(range(t.width)):
                row["program"] = r["program"]
            for k, model in (("before", old), ("after", newer)):
                row[k] = [
                    sum(model(anon(w)) != y for w, y in group)
                    for group in (trials[::2], trials[1::2], randoms)
                ]
            rows.append(row)
        records[name] = {"selection_cost": price, "scoring_cost": charge, "runs": rows}
    return records
