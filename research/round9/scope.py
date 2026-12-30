"""Compare a scope-independent repetition budget to an induced controller over contexts."""

from itertools import product
from xml.etree import ElementTree

from ambiguity_lab import compile_language, induce, test_expansions
from ambiguity_lab.scoped import measure_depths, scoped_program
from ambiguity_lab.synthesis import synthesize
from research.round8.expansions import restricted
from research.round8.twins import deeper, readers, starting

from .discovery import OLD


def read_xml(kind, cap):
    if kind == "outer":
        return restricted(cap, True)
    if kind == "all":
        return restricted(cap)
    if kind == "open":
        return readers()["xml"]

    def read(w):
        try:
            root = ElementTree.fromstring("".join(("<a>", "</a>", "<x/>")[a] for a in w))
        except ElementTree.ParseError:
            return False
        pending = [(root, 0, False)]
        while pending:
            node, d, has_sibling = pending.pop()
            applies = {
                "inner": d > 0,
                "periodic": d % 3 == 0,
                "sibling": has_sibling,
                "late": d >= 9,
            }[kind]
            if applies and len(node) > cap:
                return False
            pending.extend((c, d + 1, len(node) > 1) for c in node)
        return True

    return read


def training(f):
    known = [(w, f(w)) for w in starting(3)]
    checks = [(w, f(w)) for w in deeper()]
    trial = measure_depths(known + checks, f)
    return known, checks, trial


def fit():
    results = {}
    for group in ("outer", "inner", "periodic"):
        samples = [training(read_xml(group, n))[2] for n in (1, 3)]
        r = synthesize([s["sample"] for s in samples], steps=4, limit=400)
        r["discovery_calls"] = sum(63 + len(s["trace"]) for s in samples)
        results[group] = r
    return results


def run():
    arms = fit()
    output = {}
    for kind in ("open", "all", "outer", "inner", "periodic", "sibling", "late"):
        read = read_xml(kind, 2)
        known, checks, trial = training(read)
        g = induce(3, known)["grammar"]
        before = test_expansions(g, known + checks, read)
        old_skip = set(dict(known + checks)) | {(0,) + (2,) * n + (1,) for n in range(2, 6)}
        skip = old_skip | {tuple(q["word"]) for q in trial["trace"] + before["trace"]}
        models = {"uniform": before["program"], "greedy": scoped_program(OLD, trial)}
        for k, r in arms.items():
            if r["builder"]:
                models[k] = scoped_program(r["builder"], trial)
        predicates = {k: compile_language(v) for k, v in models.items() if v}
        # No oracle tag chooses the arm. Discard inconsistent controllers, then prefer fewer
        # states. Keep the uniform learner if already compatible with all the new readings.
        evidence = known + checks + [(tuple(e["word"]), e["answer"]) for e in trial["trace"]]
        valid = [k for k, p in predicates.items() if all(p(w) == y for w, y in evidence)]
        selected = min(
            valid,
            key=lambda k: 0 if k == "uniform" else len(models[k]["machine"]["states"]),
            default=None,
        )
        panels = {}
        for label, words in [
            (
                "census",
                (w for n in range(1, 11) for w in product(range(3), repeat=n) if w not in old_skip),
            ),
            ("deep", ((0,) * d + (2,) * n + (1,) * d for d in range(7, 17) for n in range(1, 8))),
        ]:
            totals = {
                "original_count": 0,
                "original_errors": 0,
                "count": 0,
                "accepted": 0,
                "misses": {k: [0, 0] for k in predicates},
            }
            for w in words:
                y = read(w)
                totals["original_count"] += 1
                totals["original_errors"] += int(predicates["uniform"](w) != y)
                if w in skip:
                    continue
                totals["count"] += 1
                totals["accepted"] += y
                for k, p in predicates.items():
                    if p(w) != y:
                        totals["misses"][k][int(y)] += 1
            panels[label] = totals
        output[kind] = {
            "models": {k: v for k, v in models.items() if k != "uniform"},
            "initial": len(known) + len(checks),
            "prior": before["trace"],
            "scoped": trial["trace"],
            "extra_unique": len(set(tuple(e["word"]) for e in trial["trace"] + before["trace"])),
            "limits": trial["sample"].labels,
            "selected": selected,
            "panels": panels,
        }
    return {"search": arms, "tasks": output}
