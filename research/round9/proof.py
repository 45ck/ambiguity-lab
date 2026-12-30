"""Independent finite-state specifications and exact product-graph checks."""

import json
from copy import deepcopy

from ambiguity_lab.active_builder import acquire
from ambiguity_lab.builders import build, complete, distinguish
from ambiguity_lab.replacement import score
from ambiguity_lab.synthesis import synthesize

from .discovery import LARGE, OLD, panel
from .folds import source, sparse
from .transfer import HERE


def spec(kind, marks, labels):
    following = (1, 2, 3, 4, 5, 6, 0) if kind == "period" else (1, 2, 3, 4, 5, 5)
    states = []
    for i, nxt in enumerate(following):
        for idle in (False, True):
            edges = []
            for token in range(5):
                if idle:
                    edges.append(2 * i)
                else:
                    after = nxt if token in marks else (i if kind == "period" else 0)
                    edges.append(2 * after + 1)
            states.append(
                {"output": labels[int(i == 0 or (kind == "saturation" and i == 5))], "to": edges}
            )
    return {"width": 5, "states": states}


def controls(program):
    broken = deepcopy(program)
    renamed = deepcopy(program)
    for name, rows in program["folds"].items():
        broken["folds"][name][-1][1] = 1
        perm = [0] + list(reversed(range(1, len(rows))))
        for i, (a, b) in enumerate(rows):
            renamed["folds"][name][perm[i]] = [perm[a], perm[b]]
    return {"renumber": renamed, "one_edge": broken}


def verify(model, reference, tests):
    result = score(model, tests)
    if not complete(model):
        return dict(result, comparison="incomplete")
    witness = distinguish(model, reference)
    return dict(
        result,
        comparison="equivalent" if witness is None else "different",
        witness=None if witness is None else list(witness),
    )


def run():
    records = json.loads((HERE / "folds.json").read_text(encoding="utf8"))
    output = {}
    for name, case in records["cases"].items():
        program = case["decision"]["active"]
        broad = synthesize([sparse(2, source(name, {i}, (0, 1))) for i in range(2)], **LARGE)
        trials = []
        for j, marks in enumerate(({3}, {4, 0}, {1, 2, 4}, {0, 1, 2, 3})):
            labels = (301 + j, 181 - j)
            read = source(name, marks, labels)
            sample = sparse(5, read)
            methods = {"old": OLD, "new": program, **controls(program)}
            if broad["builder"]:
                methods["large"] = broad["builder"]
            models = {key: build(b, sample) for key, b in methods.items()}
            live = acquire(program, 5, read, budget=128, horizon=18)
            models["active"] = live.pop("model")
            if j:
                live.pop("trace")
            tests = [(w, read(w)) for w in panel(5, 21, 62, 512, 36007 + j)]
            target = spec(name, marks, labels)
            assert not score(target, tests)["errors"]
            trials.append(
                {
                    "marks": sorted(marks),
                    "sample_calls": len(sample.words),
                    "acquisition": live,
                    "scores": {key: verify(m, target, tests) for key, m in models.items()},
                }
            )
        output[name] = {"broader": broad, "trials": trials}
    return output
