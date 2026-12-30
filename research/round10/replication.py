"""Independent search histories. Disjoint signatures across cohorts."""

from ambiguity_lab.recursive import Apprentice, trial

from .cases import KNOWN, LIMITS, PRICE, ROUNDS, learn, pack
from .transfer import fresh, summary

BUDGET = 50000000
VOLUMES = (1, 10, 100, 1000, 10000)
PRICES = (10000, 300000, 3000000)


def cohorts(seen=None):
    if seen is None:
        _, seen = fresh()
    groups = ("stock", *KNOWN)
    for i in range(8):
        seed = 41000 + 100 * i
        train = pack(seed, 16, seen, groups)
        gates = [pack(seed + k + 1, 8, seen, groups) for k in range(ROUNDS)]
        test = pack(seed + 30, 32, seen, groups, 24)
        yield train, gates, test


def lineage(train, gates, library, recursive):
    agent = Apprentice(train, library, price=PRICE, **LIMITS)
    for gate in gates:
        agent.advance(gate, controller=None if recursive else ())
    return [{k: v for k, v in e.items() if k != "proposals"} for e in agent.history]


def cohort(train, gates, test):
    library, cost = learn(KNOWN)
    histories = {
        name: lineage(train, gates, library, name == "recursive")
        for name in ("recursive", "frozen")
    }
    choices = {"start": ([], 0), "greedy": (["distance"], 0)}
    for name, events in histories.items():
        choices[name] = (events[-1]["after"], events[-1]["total"])
        eligible = [e for e in events if e["total"] <= BUDGET]
        # Retrospective resource curve: no credit for an unfinished round.
        choices[name + "_cap"] = (eligible[-1]["after"] if eligible else [], BUDGET)
    first = histories["recursive"][0]
    choices["once"] = (first["after"], first["total"])
    scores = {}
    for name, (policy, work) in choices.items():
        rows = [trial(t, library, policy, **LIMITS) for t in test]
        scores[name] = {"policy": policy, "setup": work + cost, **summary(rows)}
    return {"scores": scores, "history": histories}


def total(cases, name, volume, price):
    return sum(
        r["setup"] + (r["work"] + price * (32 - r["solved"])) * volume
        for r in (c["scores"][name] for c in cases)
    )


def run():
    cases = [cohort(*args) for args in cohorts()]
    # Forecast a method before seeing any of the last four cohorts.
    choices = ("start", "greedy", "once", "frozen", "recursive")
    survey = []
    for price in PRICES:
        for v in VOLUMES:
            train = {k: total(cases[:4], k, v, price) for k in choices}
            test = {k: total(cases[4:], k, v, price) for k in choices}
            selected = min(train, key=train.get)
            survey.append(
                {
                    "price": price,
                    "uses": v,
                    "forecast": selected,
                    "training_cost": train,
                    "test_cost": test,
                    "regret": test[selected] - min(test.values()),
                }
            )
    return {"cohorts": cases, "survey": survey}
