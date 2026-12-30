"""Test a learned family of local repetition constraints against a common census."""

from itertools import product
from xml.etree import ElementTree

from ambiguity_lab import compile_language, induce, test_expansions

from .software import parser
from .tasks import starting
from .twins import deeper, readers


def restricted(limit, outer=False):
    def parse(text):
        root = ElementTree.fromstring(text)
        if any(len(node) > limit for node in ([root] if outer else root.iter())):
            raise ValueError("constructed limit")

    return parser(("<a>", "</a>", "<x/>"), parse, None).read


def fit():
    tasks = readers()
    tasks.update({f"limit_{n}": restricted(n) for n in (3, 4, 5)})
    tasks["outer_2"] = restricted(2, outer=True)
    first = list(starting(3))
    known = first + list(deeper())
    answers = {tuple(f(w) for w in known) for f in tasks.values()}
    assert len(answers) == 1
    labels = list(zip(known, answers.pop()))
    original = induce(3, labels[: len(first)])["grammar"]
    results = {}
    excluded = set(known)
    for name, f in tasks.items():
        results[name] = {}
        for n in (1, 4):
            r = test_expansions(original, labels, f, budget=n)
            assert len(r["trace"]) <= n and r["program"] is not None
            results[name][str(n)] = r
            excluded.update(tuple(step["word"]) for step in r["trace"])
    return results, excluded


JSON_ZERO = readers()["json_zero"]


def answers(w):
    """Share one independent XML parse across fixtures in the held-out census."""
    valid = JSON_ZERO(w)
    try:
        root = ElementTree.fromstring("".join(("<a>", "</a>", "<x/>")[a] for a in w))
    except ElementTree.ParseError:
        return [valid, False, False, False, False, False, False]
    size = max(len(x) for x in root.iter())
    return [valid, True, size <= 2, size <= 3, size <= 4, size <= 5, len(root) <= 2]


def run():
    results, excluded = fit()
    assert list(results) == [
        "json_zero",
        "xml",
        "limited_xml",
        "limit_3",
        "limit_4",
        "limit_5",
        "outer_2",
    ]
    models = {}
    for variants in results.values():
        for r in variants.values():
            m = r["program"]
            k = m.get("expansion_limit")
            assert models.setdefault(k, m) == m
    predictors = {k: compile_language(m) for k, m in models.items()}
    census = []
    for n in range(1, 11):
        row = {
            "length": n,
            "eligible": 0,
            "cases": {k: {"positives": 0, "1": [0, 0], "4": [0, 0]} for k in results},
        }
        for w in product(range(3), repeat=n):
            if w in excluded:
                continue
            row["eligible"] += 1
            observed = answers(w)
            predicted = {k: p(w) for k, p in predictors.items()}
            for (key, variants), y in zip(results.items(), observed):
                entry = row["cases"][key]
                entry["positives"] += y
                for budget, r in variants.items():
                    if predicted[r["program"].get("expansion_limit")] != y:
                        entry[budget][int(y)] += 1
        census.append(row)
    return {"choices": results, "census": census}


if __name__ == "__main__":
    for name, variants in fit()[0].items():
        entry = variants["4"]
        print(name, [s["word"] for s in entry["trace"]], "remaining", entry["remaining"])
