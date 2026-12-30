"""Automatically expand a failed experiment and compare diagnostic reuse with random search."""

from itertools import chain
from random import Random

from ambiguity_lab.components import markup
from ambiguity_lab.progression import breadth, explore, predict_sequence

from .profiles import detect, distinguish, saved
from .shift import first_trace


def proposals(seed, depth):
    if seed is None:
        yield from breadth(3, depth)
    else:
        rng = Random(seed)
        while True:
            yield tuple(rng.randrange(3) for _ in range(rng.randint(2, depth)))


def resume(read, initial, probe, seed, budget):
    # A history belongs to one particular evaluator. Re-open the same one only.
    cache = {tuple(r["sequence"]): r["output"] for r in initial["trace"]}

    def reader(word):
        if word not in cache:
            cache[word] = read(word)
        return cache[word]

    stages = []
    for depth in (10, 24):
        prefix = list(cache)
        extras = [probe] if probe and probe not in cache else []
        source = chain(prefix, extras, proposals(seed, depth))
        study = explore(3, reader, budget=budget, depth=depth, proposals=source)
        issued = [tuple(x["sequence"]) for x in study["trace"]]
        if issued != list(cache):
            raise AssertionError("replay did not conserve unique calls and order")
        stages.append([depth, study["queries"], study["status"]])
        if study["status"] != "sequence limit" or study["pending"] is None:
            break
    curve = []
    for v in study["versions"]:
        queries = v["queries"]
        curve.append([queries, sum(map(len, issued[:queries])), len(v["model"]["states"])])
    return {
        "stages": stages,
        "curve": curve,
        "actions": study["actions"],
        "questions": len(cache),
        "new_questions": len(cache) - initial["queries"],
        "unresolved": study["observed_errors"],
        "model": study["versions"][-1]["model"],
    }


def run():
    proof = distinguish(saved())
    diagnostic = tuple(map(int, proof["probe"]))
    profile = detect()
    initial = first_trace(profile)
    studies = {}
    for cap in [768, 1536]:
        items = {}
        for name, diagnose, random in [
            ("ordinary", False, False),
            ("diagnostic", True, False),
            ("random", False, True),
            ("both", True, True),
        ]:
            rows = []
            for seed in range(461, 467) if random else [None]:
                row = resume(markup, initial, diagnostic if diagnose else None, seed, cap)
                rows.append({"seed": seed, **row})
            items[name] = rows
        studies[str(cap)] = items
    rng = Random(40977)
    cases = [tuple(rng.randrange(3) for _ in range(27)) for _ in range(2048)]
    truth = [markup(w) for w in cases]
    for items in studies.values():
        for rows in items.values():
            for row in rows:
                model = row.pop("model")
                row["errors"] = sum(predict_sequence(model, w) != y for w, y in zip(cases, truth))
    return {
        "profile": profile,
        "length": 27,
        "cases": len(cases),
        "studies": studies,
        "panel_cost": {
            "queries": 2 * proof["cases"],
            "actions": 2 * sum(len(w) for w in saved()[profile]),
        },
    }
