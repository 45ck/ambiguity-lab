"""Export unqueried comparisons. Every count is per fixture, with no pooled accuracy."""

import csv
import json
from io import StringIO
from pathlib import Path

HERE = Path(__file__).resolve().parent


def table():
    out = StringIO()
    writer = csv.writer(out, lineterminator="\n")
    writer.writerow(
        [
            "study",
            "interface",
            "max_length",
            "unqueried",
            "accepted",
            "method",
            "errors",
            "extra_queries",
        ]
    )

    def load(name):
        return json.loads((HERE / (name + ".json")).read_text(encoding="utf8"))

    for name, entry in load("lexical").items():
        rows = entry["census"]
        for arm, r in entry["programs"].items():
            writer.writerow(
                [
                    "lexical",
                    name,
                    rows[-1]["length"],
                    sum(s["unqueried"] for s in rows),
                    sum(s["accepted_unqueried"] for s in rows),
                    arm,
                    sum(s["unqueried_misses"][arm] for s in rows),
                    len(r["trace"]),
                ]
            )

    for name, entry in load("twins").items():
        rows = entry["census"]
        for arm in ("original", "alternative", "program"):
            writer.writerow(
                [
                    "twins",
                    name,
                    rows[-1]["length"],
                    sum(s["unseen"] for s in rows),
                    sum(s["unseen_valid"] for s in rows),
                    "choose" if arm == "program" else arm,
                    sum(sum(s["unseen_errors"][arm]) for s in rows),
                    len(entry["trace"]) if arm == "program" else 0,
                ]
            )

    result = load("expansions")
    rows = result["census"]
    for name, arms in result["choices"].items():
        for arm, r in arms.items():
            writer.writerow(
                [
                    "expansions",
                    name,
                    rows[-1]["length"],
                    sum(s["eligible"] for s in rows),
                    sum(s["cases"][name]["positives"] for s in rows),
                    "budget_" + arm,
                    sum(sum(s["cases"][name][arm]) for s in rows),
                    len(r["trace"]),
                ]
            )
    return out.getvalue()


if __name__ == "__main__":
    print(table(), end="")
