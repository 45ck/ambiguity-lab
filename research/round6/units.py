"""Post hoc control for dependence on the unit chosen for angular velocity."""

import json
import sys
from pathlib import Path

from ambiguity_lab.induction import fit, predict, score

from .sources import motion


def run(folder):
    import numpy as np

    fields, data = motion(folder)
    (x, y), (new, truth) = data
    out = {}
    for normalise in (False, True):
        ref = None
        for scale in (1, 1000):
            factor = np.array([scale if f.startswith("g") else 1 for f in fields])
            a, b = x * factor, new * factor
            if normalise:
                # Centre and scale with training statistics only.
                mean, sd = a.mean(axis=0), a.std(axis=0)
                a, b = (a - mean) / sd, (b - mean) / sd
            fitted = fit(a, y, fields, "pair", 2, 20)
            tree = fitted["tree"]
            records = [predict(tree, lambda f, row=row: row[fields.index(f)]) for row in b]
            if ref is None:
                ref = records
            out[("standard" if normalise else "raw") + str(scale)] = {
                "first": tree.get("ask"),
                "test": score(tree, b, truth, fields, 2, 20),
                "different_predictions": sum(u[0] != v[0] for u, v in zip(ref, records)),
                "different_reads": sum(u[1] != v[1] for u, v in zip(ref, records)),
            }
    return out


if __name__ == "__main__":
    print(json.dumps(run(Path(sys.argv[1])), sort_keys=True, indent=2))
