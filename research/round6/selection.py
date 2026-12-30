"""Exploratory training-only choice after the first two archive comparisons."""

import json
import sys
from pathlib import Path

from ambiguity_lab.induction import fit, score

from . import sources


def select(fields, data, groups, units):
    (x, y), (new, truth) = data
    result = {}
    for cap in (2, 4, 8):
        # Cross-validate family and read cap. A higher cap need not help a greedy builder.
        totals = {}
        choices = {}
        for b in (2, 4, 8):
            if b > cap:
                continue
            for family in ("single", "median", "pair"):
                key = f"{b}_{family}"
                choices[key] = (family, b)
                costs = []
                for group in sorted(set(groups)):
                    held = groups == group
                    t = fit(x[~held], y[~held], fields, family, b, 20, units=units)
                    costs.append(score(t["tree"], x[held], y[held], fields, b, 20)["total"])
                totals[key] = sum(costs)
        chosen = min(totals, key=lambda k: (totals[k], k))
        picks = {}
        for key in sorted({chosen, f"{cap}_pair"}):
            family, b = choices[key]
            model = fit(x, y, fields, family, b, 20, units=units)
            picks[key] = {
                "first": model["tree"].get("ask"),
                "candidates": model["candidates"],
                "test": score(model["tree"], new, truth, fields, b, 20),
            }
        result[str(cap)] = {"validation_totals": totals, "chosen": chosen, "models": picks}
    return result


def run(folder):
    import numpy as np

    fields, data = sources.pen(folder)
    # The source does not expose training writer ids. Use contiguous row blocks.
    folds = np.arange(len(data[0][1])) * 3 // len(data[0][1])
    pen = select(fields, data, folds, dict.fromkeys(fields, "position"))
    fields, data, ids = sources.motion(folder, training_groups=True)
    folds = np.searchsorted(np.unique(ids), ids) % 3
    phone = select(fields, data, folds, {f: f[0] for f in fields})
    return {"handwriting": pen, "phone": phone}


if __name__ == "__main__":
    print(json.dumps(run(Path(sys.argv[1])), sort_keys=True, indent=2))
