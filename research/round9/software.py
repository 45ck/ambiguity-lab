"""A broad control panel without embedded clock or count objectives."""

import csv
import json
import shlex

from ambiguity_lab.builders import build
from ambiguity_lab.replacement import compare, score
from ambiguity_lab.synthesis import mine, synthesize

from .discovery import OLD, SMALL, panel, support
from .transfer import HERE, frozen


def succeeds(f):
    def read(text):
        try:
            f(text)
            return True
        except (ValueError, csv.Error):
            return False

    return read


def cases():
    return {
        "identifier": ("a1_b", str.isidentifier),
        "title": ("Aa B", str.istitle),
        "uppercase": ("Aa1B", str.isupper),
        "numeric": ("1a2.", str.isnumeric),
        "integer": ("1-0_", succeeds(int)),
        "csv": ('"a,b', succeeds(lambda s: list(csv.reader([s], strict=True)))),
        "shell_words": ("'a b", succeeds(shlex.split)),
        "json": ("1[]0", succeeds(json.loads)),
    }


def reader(alphabet, method):
    return lambda w: int(method("".join(alphabet[i] for i in w)))


def run():
    earlier = frozen()
    macros = mine([x[x["chosen"]]["builder"] for x in earlier.values() if x["validated"]])
    folds = json.loads((HERE / "folds.json").read_text(encoding="utf8"))["donors"]
    results = {}
    for name, (tokens, method) in cases().items():
        initial = [support(2, 5, reader(a, method)) for a in (tokens[:2], tokens[:2][::-1])]
        discovery = synthesize(initial, **SMALL, macros=macros, folds=folds)
        validation = reader(tokens[:3], method)
        v = support(3, 5, validation)
        checks = [(w, validation(w)) for w in panel(3, 7, 11, 128, 36129)]
        trial = compare(OLD, discovery["builder"], [(v, checks)])
        target = reader(tokens, method)
        s = support(4, 5, target)
        models = {"greedy": build(OLD, s), "retained": build(trial["active"], s)}
        if discovery["builder"]:
            models["proposed"] = build(discovery["builder"], s)
        tests = [(w, target(w)) for w in panel(4, 14, 36, 512, 84291)]
        results[name] = {
            "search": discovery,
            "decision": trial,
            "accepted": sum(y for _, y in tests),
            "scores": {k: score(m, tests) for k, m in models.items()},
        }
    return results
