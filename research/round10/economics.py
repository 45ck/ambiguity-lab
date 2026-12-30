"""Paired attempts. Program search is identical before the decision point."""

import re
from itertools import groupby
from random import Random

from ambiguity_lab.investment import decide, learn_rule, outcomes, saving
from ambiguity_lab.streams import Meter

from .cases import BASE, probes, words

PRICES = (0, 1000, 5000, 50000, 300000)
USES = (1, 8, 64)
SETTINGS = {"expansions": 3, "depth": 4}


def sample(family, f, seed):
    return {
        "family": family,
        "train": [(x, f(x)) for x in words(5)],
        "check": [(x, f(x)) for x in probes(seed, 16)],
    }


def training():
    rng = Random(242)
    cases = []
    seen = set()
    for i in range(100):
        states = 1 + i % 3
        table = [
            [
                (rng.randrange(states), "".join(rng.choices("01", k=rng.randrange(4))))
                for _ in range(2)
            ]
            for _ in range(states)
        ]

        def f(x, table=table, i=i):
            out = ""
            state = 0
            for a in x:
                state, emission = table[state][int(a)]
                out += emission
            if i % 5 == 0:
                return "".join(sorted(out))
            if i % 5 == 1:
                return out[::-1]
            if i % 5 == 2:
                return "0" + out
            if i % 5 == 3:
                return out[1:] + out[:1]
            return out

        case = sample("generator", f, 660 + i)
        key = tuple(case["train"])
        if key not in seen:
            cases.append(case)
            seen.add(key)
    return cases


def software():
    functions = [("stock_" + k, v) for k, v in BASE.items()]
    for i in (2, 3, 4, 5, 6, 7, 8):
        functions.append(
            ("tabs", lambda x, i=i: x.replace("0", "\t").expandtabs(i).replace(" ", "0"))
        )
    for token in ("0", "1", "00", "11", "01", "10"):
        for repl in ("", "000", "101"):
            functions.append(("replace", lambda x, a=token, b=repl: x.replace(a, b)))
    functions.extend(
        [
            (
                "title",
                lambda x: "".join(
                    str(int(c.isupper())) for c in x.translate(str.maketrans("01", " a")).title()
                ),
            ),
            ("spaces", lambda x: re.sub("0+", "00", x)),
            ("leftpad", lambda x: x.zfill(6)),
            ("rstrip", lambda x: x.rstrip("0")),
            ("strip", lambda x: x.strip("1")),
            ("suffix", lambda x: x + "01"),
            ("reversed_tabs", lambda x: x.replace("1", "\t").expandtabs(3).replace(" ", "1")[::-1]),
            ("length", lambda x: format(len(x), "b")),
            ("run_lengths", lambda x: "".join(format(len(list(g)), "b") for _, g in groupby(x))),
        ]
    )
    return [sample(name, f, 1700 + i) for i, (name, f) in enumerate(functions)]


def testing():
    seen = {tuple(t["train"]) for t in training()}
    out = []
    for t in software():
        signature = tuple(t["train"])
        if signature not in seen:
            out.append(t)
            seen.add(signature)
    return out


def policy_cost(records):
    return sum(
        r["base"] + r["check"] + r.get("inspect", 0) + r.get("setup", 0) + r.get("run", 0)
        for r in records
    )


def score(records, route, rule, price, uses):
    buys = failed = mistakes = missing = work = 0
    choices = []
    for r in records:
        work += r["base"] + uses * r["check"]
        solved = r["correct"]
        wrong = r["wrong"]
        buy = False
        if not r["hit"]:
            meter = Meter()
            if route == "learned":
                if "buy" not in rule:
                    work += r["inspect"]
                buy = decide(rule, r["features"], meter)
            if route == "expanded":
                work += r["inspect"]
                buy = r["features"]["expanded"] > 0
                meter.add("test")
            if route == "always":
                buy = True
            if route == "oracle":
                buy = saving(r, price, uses) > 0
            work += meter.total
            if buy:
                buys += 1
                work += r["setup"] + uses * r["run"]
                solved = r["solved"]
                wrong = r["bad"]
        choices.append(int(buy))
        mistakes += bool(wrong)
        missing += not solved and not wrong
        failed += not solved
    return {
        "buys": buys,
        "failed": failed,
        "incorrect": mistakes,
        "missing": missing,
        "work": work,
        "loss": work + price * uses * failed,
        "choices": choices,
    }


def calibrate():
    records = [outcomes(t, **SETTINGS) for t in training()]
    configs = []
    for price in PRICES:
        for uses in USES:
            rule, k = learn_rule(records, price, uses)
            configs.append({"price": price, "uses": uses, "rule": rule, "fit": k})
    return {"examples": records, "training": policy_cost(records), "configs": configs}


def run(frozen):
    records = [{"source": t["family"], **outcomes(t, **SETTINGS)} for t in testing()]
    panels = []
    for c in frozen["configs"]:
        price, uses = c["price"], c["uses"]
        panel = {
            route: score(records, route, c["rule"], price, uses)
            for route in ("never", "always", "expanded", "learned", "oracle")
        }
        gain = (
            min(panel[n]["loss"] for n in ("never", "always", "expanded"))
            - panel["learned"]["loss"]
        )
        panels.append(
            {
                "price": price,
                "uses": uses,
                "results": panel,
                "payback_panels": (frozen["training"] + c["fit"]) // gain + 1 if gain > 0 else None,
            }
        )
    return {"records": records, "panels": panels}
