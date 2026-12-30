"""Force the first acquisition while changing the continuation policy independently."""

import json
from itertools import product
from pathlib import Path

from ambiguity_lab import follow
from research.round5.transfer import train


def run():
    data = json.loads((Path(__file__).parents[1] / "round5/counts.json").read_text())["motion"]
    counts = {
        "".join(b) + str(k): 32 * data["train"]["counts"].get("".join(b) + str(k), 0) + 1
        for b in product("01", repeat=6)
        for k in range(1, 7)
    }
    prices = {"ax": 1, "ay": 1, "az": 1, "gx": 2, "gy": 2, "gz": 2}
    out = {}
    reference = json.loads((Path(__file__).parents[1] / "round5/transfer.json").read_text())[
        "motion"
    ]
    for penalty in (20, 50):
        model = train(counts, prices, penalty)
        base = model.analyze(compare=True)
        rows = {}
        for q, price in prices.items():
            future = {
                b: model.analyze({q: b}, current=base["current"], compare=True)["plans"]
                for b in ("0", "1")
            }
            for mode in ("optimal", "myopic"):
                spend = wrong = 0
                for k, n in data["test"]["counts"].items():
                    obs = dict(zip(prices, k[:-1]))
                    leaf = follow(future[obs[q]][mode], obs)
                    spend += n * (price + sum(prices[t] for t in leaf["used"]))
                    wrong += n * (leaf["action"] != k[-1])
                original = base["plans"][mode]["nodes"][0]["question"] == q
                if original:
                    prev = reference[str(penalty)]["policies"][mode]
                    if (spend, wrong) != (prev["total_spend"], prev["wrong"]):
                        raise AssertionError("forced replay changed unmodified policy")
                rows[f"{q}_{mode}"] = {
                    "spend": spend,
                    "wrong": wrong,
                    "total": spend + penalty * wrong,
                    "original": original,
                }
        out[str(penalty)] = rows
    return out
