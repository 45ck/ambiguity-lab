"""Evaluate every candidate on the archive split only after all trees fit."""

import json
import sys
from itertools import product
from pathlib import Path

from ambiguity_lab.induction import fit, score

from . import sources


def benchmark(fields, data):
    (x, y), (new, truth) = data
    models = {}
    for cap, family in product((2, 4, 8), ("median", "single", "pair")):
        fitted = fit(x, y, fields, family, cap, 20)
        measured = score(fitted["tree"], x, y, fields, cap, 20)
        if measured["total"] != fitted["train_total"]:
            raise AssertionError("training replay disagrees with model")
        models[f"{cap}_{family}"] = {"cap": cap, **fitted}
    models["stop"] = {"cap": 0, **fit(x, y, fields, "single", 0, 20)}
    for row in models.values():
        row["test"] = score(row["tree"], new, truth, fields, row["cap"], 20)
    return {"fields": fields, "train": len(y), "test": len(truth), "penalty": 20, "models": models}


def run(folder):
    return {
        name: benchmark(*reader(folder))
        for name, reader in (("handwriting", sources.pen), ("phone", sources.motion))
    }


if __name__ == "__main__":
    print(json.dumps(run(Path(sys.argv[1])), sort_keys=True, indent=2))
