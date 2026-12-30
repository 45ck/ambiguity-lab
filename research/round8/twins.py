"""A shortest disagreement on opaque interfaces with exactly matching starting labels."""

import json
from itertools import product
from xml.etree import ElementTree

from ambiguity_lab import compile_language, evolve, refine_categories

from .software import parser, software
from .tasks import panel, starting


def two_children(text):
    tree = ElementTree.fromstring(text)
    if any(len(node) > 2 for node in tree.iter()):
        raise ValueError("constructed sibling limit")


def readers():
    xml = ("<a>", "</a>", "<x/>")
    return {
        "json_zero": parser(("[", "]", "0"), json.loads, None).read,
        "xml": parser(xml, ElementTree.fromstring, None).read,
        "limited_xml": parser(xml, two_children, None).read,
    }


def deeper():
    for n in range(6, 12):
        for core in [(2,), (0, 1)]:
            w = (0,) * n + core + (1,) * n
            yield w
            yield w[:-1] + (0,)


def choose(width, given, checks, read):
    run = evolve(width, given, checks, read)
    assert not run["trace"] and not run["observed_errors"] and not run["selection_errors"]
    initial = run["program"]
    choice = refine_categories(initial, given + checks, read)
    return {
        "initial": len(given),
        "checks": len(checks),
        "original": initial,
        **choice,
    }


def evaluate(width, read, chosen, stop, excluded):
    models = {k: chosen[k] for k in ("original", "alternative", "program")}
    assert models["program"] in (models["original"], models["alternative"])
    a, b = (compile_language(models[k]) for k in ("original", "alternative"))
    use_b = models["program"] == models["alternative"]
    rows = []
    for n in range(1, stop + 1):
        row = {
            "length": n,
            "count": width**n,
            "valid": 0,
            "unseen": 0,
            "unseen_valid": 0,
            "errors": {k: [0, 0] for k in models},
            "unseen_errors": {k: [0, 0] for k in models},
            "first_unseen_error": {},
        }
        for w in product(range(width), repeat=n):
            y = read(w)
            fresh = w not in excluded
            row["valid"] += y
            row["unseen"] += fresh
            row["unseen_valid"] += fresh and y
            first, second = a(w), b(w)
            for k, label in zip(models, (first, second, second if use_b else first)):
                if label != y:
                    # Order is false positives then false negatives.
                    row["errors"][k][int(y)] += 1
                    if fresh:
                        row["unseen_errors"][k][int(y)] += 1
                        row["first_unseen_error"].setdefault(k, {"word": list(w), "actual": y})
        rows.append(row)
    return dict(chosen, census=rows)


def run():
    tasks = readers()
    given = {k: [(w, f(w)) for w in starting(3)] for k, f in tasks.items()}
    checks = {k: [(w, f(w)) for w in deeper()] for k, f in tasks.items()}
    assert len(set(map(tuple, given.values()))) == len(set(map(tuple, checks.values()))) == 1
    assert len(set(deeper())) == 24 and sum(y for w, y in checks["xml"]) == 12
    chosen = {k: choose(3, given[k], checks[k], f) for k, f in tasks.items()}
    t = software()["json"]
    start = [(w, t.read(w)) for w in starting(t.width)]
    valid, _, cost = panel(t, 4057, 11, 14, 12)
    revisit = choose(t.width, start, valid, t.read)
    revisit["selection_cost"] = cost

    def excluded(known, runs):
        return set(dict(known)) | {tuple(e["word"]) for r in runs for e in r["trace"]}

    held = excluded(given["xml"] + checks["xml"], chosen.values())
    data = {k: evaluate(3, f, chosen[k], 9, held) for k, f in tasks.items()}
    data["json_revisited"] = evaluate(
        t.width, t.read, revisit, 8, excluded(start + valid, [revisit])
    )
    return data


if __name__ == "__main__":
    tasks = readers()
    for k, f in tasks.items():
        decision = choose(3, [(w, f(w)) for w in starting(3)], [(w, f(w)) for w in deeper()], f)
        print(k, decision["status"], decision["trace"])
