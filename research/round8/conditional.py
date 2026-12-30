"""Separate prospective test of a grammar whose productions vary with inferred context."""

import itertools

from ambiguity_lab import adopt, compile_language

from .software import relation, software
from .study import orders
from .tasks import Task, panel, starting

SEED = 91173
BUDGET = 512


def fresh():
    tabs = relation(("a", "\t", "|", " "), lambda s: s.expandtabs(2))
    return {
        "word_title": relation(("a", "b", "|", "A", "B", " "), str.title),
        "running_maximum": relation(
            ("a", "b", "|", "c"), lambda s: "".join(itertools.accumulate(s, max))
        ),
        "leading_trim": relation(("a", "b", "|", "c"), lambda s: s.lstrip("a")),
        "tab_stops": Task(tabs.width, tabs.read, tabs.draw, ((1, 2, 3, 3),)),
        "both_ends_trim": relation(("a", "b", "|", "c"), lambda s: s.strip("a")),
        "sorted": relation(("a", "b", "|", "c"), lambda s: "".join(sorted(s))),
        "swap_case": relation(("a", "b", "|", "A", "B"), str.swapcase),
    }


def trial(task, order, val, budget):
    inverse = [order.index(a) for a in range(task.width)]

    def anon(w):
        return tuple(inverse[k] for k in w)

    issued = set()

    def teacher(w):
        if w in issued or len(w) > 10:
            raise AssertionError("repeated or overlong acquisition")
        issued.add(w)
        return task.read(tuple(order[i] for i in w))

    data = {w: teacher(w) for w in starting(task.width)}
    for extra in task.demos:
        w = anon(extra)
        data[w] = teacher(w)

    report = adopt(task.width, data.items(), [(anon(w), y) for w, y in val], teacher, budget=budget)
    if len(issued) != len(data) + report["additional_queries"]:
        raise AssertionError("cost accounting changed")
    from ambiguity_lab.languages import induce

    models = induce(task.width, data.items())
    initial = models[report["start"]]
    final = report["program"]
    ablated = None
    if report["selected"] == "conditional":
        # Keep first-state emissions but remove all context, using the very same queries.
        first = final["states"][0]
        ablated = {
            **final,
            "states": [{**first, "rules": [{**edge, "to": 0} for edge in first["rules"]]}],
        }
    row = {
        k: report[k]
        for k in (
            "start",
            "status",
            "selected",
            "misses",
            "additional_queries",
            "additional_actions",
        )
    }
    row.update(
        initial=len(data),
        initial_actions=sum(map(len, data)),
        validation_actions=report["check_actions"],
        order=list(order),
        states=len(final.get("states", [])),
    )
    if order == tuple(range(task.width)) and budget == BUDGET:
        row["program"] = final
        row["trace"] = report.get("study", {}).get("trace", [])
    return (
        row,
        anon,
        compile_language(initial),
        compile_language(final),
        compile_language(ablated or initial),
    )


def evaluate(tasks, seed):
    results = {}
    for key, task in tasks.items():
        checks, _, selection_cost = panel(task, seed, 11, 14, 12)
        ready = {
            str(budget): [trial(task, o, checks, budget) for o in orders(task.width)]
            for budget in (24, BUDGET)
        }
        cases, randoms, scoring_cost = panel(task, seed + 100, 15, 28, 128, 96)
        rows = {}
        for price, group in ready.items():
            rows[price] = []
            for row, anon, initial, final, ablated in group:
                for name, model in (
                    ("start", initial),
                    ("adopted", final),
                    ("without_memory", ablated),
                ):
                    row[name + "_errors"] = [
                        sum(model(anon(w)) != y for w, y in part)
                        for part in (cases[::2], cases[1::2], randoms)
                    ]
                rows[price].append(row)
        results[key] = {
            "selection_cost": selection_cost,
            "scoring_cost": scoring_cost,
            "runs": rows,
        }
    totals = {}
    for cap in ("24", str(BUDGET)):
        rows = [r for k in results.values() for r in k["runs"][cap]]
        totals[cap] = {
            k: sum(r[k] for r in rows)
            for k in (
                "initial",
                "initial_actions",
                "additional_queries",
                "additional_actions",
                "validation_actions",
            )
        }
        for name in ("start", "adopted", "without_memory"):
            totals[cap][name] = [sum(s) for s in zip(*(r[name + "_errors"] for r in rows))]
        totals[cap]["retained_updates"] = sum(r["status"] == "replaced" for r in rows)
    return {"results": results, "totals": totals, "seed": seed}


def run():
    earlier = software()
    return {
        "revisited": evaluate({k: earlier[k] for k in ("capitalise", "group_runs")}, SEED + 1),
        "fresh": evaluate(fresh(), SEED),
    }
