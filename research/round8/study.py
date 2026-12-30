"""Fit without selection outcomes. Select without final outcomes. Score only locked choices."""

import json
from collections import Counter
from pathlib import Path

from .protocol import ARMS, DEPTH, fit
from .tasks import panel

HERE = Path(__file__).resolve().parent
PREFERENCE = ("literal", "adjacent", "grammar", "independent", "joint")
COLUMNS = ("positive_misses", "negative_misses", "uniform_misses")


def orders(width):
    a = tuple(range(width))
    return list(dict.fromkeys((a, a[1:] + a[:1], a[2:] + a[:2], a[::-1])))


def decide(scores, arms):
    """Compare candidate (procedure, representation) pairs solely on the acquisition and validation record."""

    def best(allowed, voters):
        candidates = [
            (
                scores[a][v],
                arms[a]["actions"],
                PREFERENCE.index(v) if v in PREFERENCE else -1,
                ARMS.index(a),
                a,
                v,
            )
            for a in allowed
            for v in voters
            if v in scores[a]
        ]
        return list(min(candidates)[-2:])

    return {
        "start_gate": best(["start"], PREFERENCE),
        "language_gate": best(["invented"], PREFERENCE),
        "operator_gate": best(["start", "invented"], ["training"]),
        "combined_gate": best(["start", "invented"], PREFERENCE),
        "all_gate": best(ARMS, PREFERENCE),
    }


def fit_case(task, order, loops, selection, seed):
    inverse = [order.index(a) for a in range(task.width)]

    def anon(w):
        return tuple(inverse[a] for a in w)

    def read(w):
        if len(w) > DEPTH:
            raise AssertionError("acquisition crossed into selection or testing")
        y = task.read(tuple(order[a] for a in w))
        if type(y) is not bool:
            raise ValueError("teacher must supply a binary label")
        return y

    models, records, previous, cost = fit(
        task.width, [anon(w) for w in task.demos], read, loops, seed
    )
    val = [(anon(w), y) for w, y in selection]
    errors = {
        a: {k: sum(f(w) != y for w, y in val) for k, f in group.items()}
        for a, group in models.items()
    }
    chosen = decide(errors, records)
    previous_errors = sum(previous(w) != y for w, y in val)
    # A deployment policy can skip all further work if a cheap explanation passes.
    # In the experiment counterfactual arms are still run, with separate charges.
    baseline = chosen["start_gate"]
    baseline_error = errors[baseline[0]][baseline[1]]
    selected = chosen["combined_gate"]
    use_more = baseline_error > 0
    if use_more and previous_errors < errors[selected[0]][selected[1]]:
        selected = ["previous", "state"]
    chosen["staged"] = selected if use_more else baseline
    cost["staged_queries"] = cost["initial"] + len(val)
    cost["staged_actions"] = cost["initial_actions"] + sum(len(w) for w, y in val)
    if use_more:
        cost["staged_queries"] += (
            records["invented"]["questions"] + records["previous"]["questions"]
        )
        cost["staged_actions"] += records["invented"]["actions"] + records["previous"]["actions"]
    errors["previous"] = {"state": previous_errors}
    active = records["invented"]
    trace = active["new"]
    internal = 0
    paths = []
    for plan in active["plans"]:
        node = plan["root"]
        while "word" in node and len(paths) < len(trace):
            w, y = trace[len(paths)]
            if node["word"] != w:
                raise AssertionError("trace deviated from decision tree")
            source = node["source"]
            internal += int(
                not any(w[i : i + len(source)] == source for i in range(len(w) - len(source) + 1))
            )
            paths.append({"operator": node["operator"], "source": source, "observed": y, "word": w})
            node = node["yes" if y else "no"]
    row = {
        "order": list(order),
        "cost": cost,
        "validation": errors,
        "choices": chosen,
        "outside_end_edits": internal,
        "arms": {
            k: {j: v for j, v in r.items() if j not in ("programs", "plans")}
            for k, r in records.items()
        },
    }
    if order == tuple(range(task.width)):
        row["language"] = active["programs"]
        row["operations"] = paths
        row["experiments"] = active["plans"]
    return row, models, previous, anon


def score(fitted, cases, randoms):
    row, models, previous, anon = fitted
    pos = [anon(w) for w, y in cases if y]
    neg = [anon(w) for w, y in cases if not y]
    other = [(anon(w), y) for w, y in randoms]
    cache = {}

    def misses(f):
        if f not in cache:
            cache[f] = [
                sum(not f(w) for w in pos),
                sum(f(w) for w in neg),
                sum(f(w) != y for w, y in other),
            ]
        return cache[f]

    results = {}
    for name, models_for_arm in models.items():
        results[name] = misses(models_for_arm["training"])
        for key in ("same_actions", "same_queries"):
            results[name + "_" + key] = misses(models_for_arm[key])
    for key in PREFERENCE + ("unrolled",):
        if key in models["invented"]:
            results["representation_" + key] = misses(models["invented"][key])
    for k, (arm, voter) in row["choices"].items():
        results[k] = misses(previous if arm == "previous" else models[arm][voter])
    results["previous"] = misses(previous)
    row["errors"] = results
    return row


def summarise(rows):
    def loss(r, k):
        return sum(r["errors"][k][:2])

    keys = sorted({k for r in rows for k in r["errors"]})
    out = {}
    for key in keys:
        covered = [r for r in rows if key in r["errors"]]
        change = [loss(r, key) - loss(r, "start") for r in covered]
        out[key] = {
            "runs": len(covered),
            "errors": [sum(c) for c in zip(*(r["errors"][key] for r in covered))],
            "against_start": [
                sum(x < 0 for x in change),
                change.count(0),
                sum(x > 0 for x in change),
            ],
        }
    return out


def run(tasks, *, seed):
    lib = json.loads(
        (HERE.parents[1] / "ambiguity_lab" / "procedures.json").read_text(encoding="utf8")
    )
    loops = [tuple(tuple(t) for t in p) for p in lib["loops"]]
    studies = {}
    for name, task in tasks.items():
        val, _, charge = panel(task, seed, 11, 14, 12)
        # All choices on this task are frozen in memory before its test labels are materialised.
        fitted = [
            fit_case(task, o, loops, val, seed + 17 + i) for i, o in enumerate(orders(task.width))
        ]
        test, randoms, burden = panel(task, seed + 100, 15, 28, 128, 96)
        if set(dict(val)) & set(dict(test + randoms)):
            raise AssertionError("validation overlap")
        results = [score(x, test, randoms) for x in fitted]
        studies[name] = {
            "validation_cost": charge,
            "validation_actions": sum(len(w) for w, _ in val),
            "scoring_cost": burden,
            "uniform_positives": sum(y for _, y in randoms),
            "runs": results,
        }
    rows = [r for s in studies.values() for r in s["runs"]]
    return {
        "seed": seed,
        "columns": list(COLUMNS),
        "per_run": [128, 128, 96],
        "validation": 24,
        "runs": len(rows),
        "outside_end_edits": sum(r["outside_end_edits"] for r in rows),
        "prices": {
            arm: {
                k: sum(r["arms"][arm][k] for r in rows)
                for k in ("questions", "actions", "candidates")
            }
            for arm in ARMS
        },
        "initial": {k: sum(r["cost"][k] for r in rows) for k in rows[0]["cost"]},
        "retained": {
            k: dict(Counter("/".join(r["choices"][k]) for r in rows)) for k in rows[0]["choices"]
        },
        "totals": summarise(rows),
        "studies": studies,
    }
