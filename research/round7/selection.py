"""Can independent trials prevent a revision that fits past answers from hurting prediction?"""

from itertools import permutations

from ambiguity_lab.components import COMPONENTS
from ambiguity_lab.panel import checks, samples
from ambiguity_lab.progression import challenge, predict_sequence
from ambiguity_lab.rewrites import compose, rewrite

from .methods import CAP, DEPTH, WIDTH
from .second import PANEL
from .transfer import fit_one, plans


def run(record, edits):
    prior = plans(record)["transfer"]
    rules = [rewrite(r["lhs"], r["rhs"]) for r in edits["rules"]]
    revised = compose(rules, WIDTH, DEPTH, prior)
    randoms, patterns = samples(14, 628, 384)
    cases = randoms + patterns
    studies = {}
    for k, component in {**COMPONENTS, **PANEL}.items():
        method = prior if k in COMPONENTS else revised
        runs = []
        for order in permutations(range(WIDTH)):

            def read(w, order=order, component=component):
                return component(tuple(order[a] for a in w))

            study = fit_one(read, method, CAP)
            checks_done = challenge(study, read, checks(study))
            continued = fit_one(read, method, CAP + 24)
            if continued["trace"][: study["queries"]] != study["trace"]:
                raise AssertionError("change of budget affected the earlier actions")
            inverse = [order.index(i) for i in range(WIDTH)]
            trials = [(tuple(inverse[i] for i in w), component(w)) for w in cases]

            def errors(v, trials=trials):
                return sum(predict_sequence(v["model"], w) != y for w, y in trials)

            scores = [errors(v) for v in study["versions"]]
            keep = checks_done["selected"]
            runs.append(
                {
                    "order": list(order),
                    "selection_errors": checks_done["errors"],
                    "chosen": keep,
                    "initial": scores[0],
                    "last": scores[-1],
                    "checked": scores[keep],
                    "continued": errors(continued["versions"][-1]),
                    "actions": [
                        study["actions"],
                        study["actions"] + checks_done["actions"],
                        continued["actions"],
                    ],
                    "queries": [
                        study["queries"],
                        study["queries"] + checks_done["queries"],
                        continued["queries"],
                    ],
                }
            )
        studies[k] = runs
    rows = [r for runs in studies.values() for r in runs]
    return {
        "per_run": len(cases),
        "runs": len(rows),
        "studies": studies,
        "changed": sum(r["chosen"] != len(r["selection_errors"]) - 1 for r in rows),
        "gains": sum(r["checked"] < r["last"] for r in rows),
        "harms": sum(r["checked"] > r["last"] for r in rows),
        "actions": [sum(c) for c in zip(*(r["actions"] for r in rows))],
        "queries": [sum(c) for c in zip(*(r["queries"] for r in rows))],
        "errors": {k: sum(r[k] for r in rows) for k in ("initial", "last", "checked", "continued")},
    }
