"""Evaluate frozen policies on unseen compositions, never using tests to adopt."""

from copy import deepcopy
from random import Random

from ambiguity_lab.recursive import TERMS, trial

from .cases import KNOWN, LIMITS, PRICE, development, learn, pack, target

GROUPS = ("stock", *KNOWN, "extra")
CAP = 26000


def fresh():
    _, _, seen = development()
    return pack(71001, 120, seen, GROUPS, 32), seen


def case_info(t):
    family = t["family"]
    source = t["source"]
    smaller = [op for op in source if op != family]
    evidence = t["train"] + t["check"]
    return {
        "source": source,
        "family": family,
        "contributes": any(target(smaller, x) != y for x, y in evidence),
        "expands": any(len(y) > len(x) for x, y in evidence),
    }


def summary(rows, price=PRICE):
    work = sum(r["work"] + r["check"] for r in rows)
    wrong = sum(bool(r["wrong"]) for r in rows)
    skipped = sum(bool(r["missing"]) for r in rows)
    failed = sum(bool(r["wrong"] or r["missing"]) for r in rows)
    return {
        "solved": len(rows) - failed,
        "wrong": wrong,
        "missing": skipped,
        "work": work,
        "loss": work + price * failed,
        "double_wrong": work + price * (failed + wrong),
        "attempts": sum(r["tries"] for r in rows),
    }


def alternatives(learned):
    policies = {
        "start": [],
        "greedy": ["distance"],
        "frozen": learned["frozen"]["final"],
        "random": learned["random"]["final"],
    }
    for i, e in enumerate(learned["recursive"]["history"], 1):
        if e["before"] != e["after"]:
            policies[f"round{i}"] = e["after"]
    policies["recursive"] = learned["recursive"]["final"]
    for fork in learned["recursive"]["forks"]:
        policies["fork" + str(fork["round"])] = fork["event"]["after"]
    rng = Random(7256)
    for i in range(5):
        policies[f"draw{i}"] = rng.choices(TERMS, k=len(policies["recursive"]))
    return policies


def run(learned):
    tasks, _ = fresh()
    library, cost = learn((*KNOWN, "extra"))
    assert {k: library[k] for k in KNOWN} == learned["library"]
    wrong = deepcopy(library)
    for table in wrong.values():
        for row in table:
            row.reverse()
    info = [case_info(t) for t in tasks]
    policies = alternatives(learned)
    rows = {}
    for name, code in policies.items():
        rows[name] = [trial(t, library, code, **LIMITS) for t in tasks]
    for name in ("start", "greedy", "recursive", "frozen", "round1"):
        rows[name + "_cap"] = [
            trial(t, library, policies[name], budget=CAP, **LIMITS) for t in tasks
        ]
    for name, lib in (("none", {}), ("corrupt", wrong)):
        rows[name] = [trial(t, lib, policies["recursive"], **LIMITS) for t in tasks]
    rows["remove"] = [
        trial(
            t,
            {k: v for k, v in library.items() if k != t["family"]},
            policies["recursive"],
            **LIMITS,
        )
        for t in tasks
    ]
    totals = {name: summary(results) for name, results in rows.items()}
    groups = {
        family: {
            name: summary([r for t, r in zip(info, results) if t["family"] == family])
            for name, results in rows.items()
        }
        for family in GROUPS
    }
    filtered = {
        k: summary([r for t, r in zip(info, v) if t["contributes"]]) for k, v in rows.items()
    }
    drop = {
        f: {k: summary([r for t, r in zip(info, v) if t["family"] != f]) for k, v in rows.items()}
        for f in GROUPS
    }
    return {
        "info": info,
        "library": library,
        "creation": cost,
        "policies": policies,
        "totals": totals,
        "groups": groups,
        "contributing": filtered,
        "omit": drop,
        "rows": rows,
    }
