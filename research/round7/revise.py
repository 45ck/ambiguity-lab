"""Induce suffix edits from confirmed contrasts and independent challenges to fitted models."""

from collections import defaultdict
from itertools import product
from random import Random

from ambiguity_lab.components import COMPONENTS
from ambiguity_lab.progression import predict_sequence
from ambiguity_lab.rewrites import rewrite


def revise(record):
    origins = defaultdict(list)
    calls = {}
    for name, read in COMPONENTS.items():
        # Only the original learning log is used. No long evaluation labels enter this search.
        history = record["studies"][name][0]["trace"]
        known = {tuple(q["sequence"]): q["output"] for q in history["trace"]}
        model = history["versions"][-1]["model"]
        before = len(known)

        def measure(w, known=known, read=read):
            if w not in known:
                known[w] = read(w)
            return known[w]

        for change in history["refinements"]:
            a, b = (tuple(h + change["continuation"]) for h in change["histories"])
            if len(a) != len(b) and measure(a) != measure(b):
                origins[rewrite(a, b)].append([name, "contrast", list(a), list(b)])

        for w in product(range(3), repeat=4):
            if predict_sequence(model, w) == measure(w):
                continue
            # A single deletion repairs the prediction. Learn to reverse this edit.
            for k in range(len(w)):
                short = w[:k] + w[k + 1 :]
                if predict_sequence(model, short) == measure(short):
                    origins[rewrite(short, w)].append([name, "repair", list(short), list(w)])
                    break
        calls[name] = len(known) - before
    ordered = sorted(origins, key=lambda r: (-len({p[0] for p in origins[r]}), -len(origins[r]), r))
    # Transfer a relation and compare it with the same length changes under random role bindings.
    controls = []
    rng = Random(712)
    for _ in range(12):
        group = []
        for a, b in ordered:
            dest = list(b)
            rng.shuffle(dest)
            group.append([list(a), dest])
        controls.append(group)
    return {
        "additional_queries": calls,
        "rules": [{"lhs": list(a), "rhs": list(b), "parents": origins[(a, b)]} for a, b in ordered],
        "controls": controls,
    }
