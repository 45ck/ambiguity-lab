"""Flat arm-by-arm export. Unresolved includes withheld graphs and absent predictions."""

import csv
import json
from io import StringIO
from pathlib import Path

HERE = Path(__file__).resolve().parent


def table():
    stream = StringIO()
    writer = csv.writer(stream, lineterminator="\n")
    writer.writerow(
        [
            "study",
            "condition",
            "index",
            "method",
            "cases",
            "incorrect",
            "unresolved",
            "loss",
            "observations",
            "status",
        ]
    )

    def load(k):
        return json.loads((HERE / (k + ".json")).read_text(encoding="utf8"))

    def add(study, name, index, arm, r, price="", status=""):
        writer.writerow(
            [
                study,
                name,
                index,
                arm,
                r["cases"],
                r["errors"] - r["unknown"],
                r["unknown"],
                r["errors"],
                price,
                status,
            ]
        )

    transfers = load("transfer")
    for k, rows in transfers["families"].items():
        for j, row in enumerate(rows):
            for arm, r in row["scores"].items():
                add("transfer", k, j, arm, r, r.get("queries", row["support"]))
            for lab, event in row["reconsider"].items():
                for arm in ("before", "after"):
                    add(
                        "reconsider",
                        k + "." + lab,
                        j,
                        arm,
                        event[arm],
                        row["support"] + (len(event["trace"]) if arm == "after" else 0),
                        event["status"],
                    )
    for arm in load("active"):
        for n, r in arm["audits"].items():
            add(
                "active",
                arm["group"] + "." + arm["kind"],
                arm["index"],
                n,
                r,
                r["queries"],
                r["status"],
            )
    for row in load("chain")["trials"]:
        for name, r in row["arms"].items():
            add("chain", row["regime"], row["index"], name, r, r["queries"], r["status"])
    for k, row in load("proof").items():
        for j, item in enumerate(row["trials"]):
            for name, r in item["scores"].items():
                add(
                    "proof",
                    k,
                    j,
                    name,
                    r,
                    item["acquisition"]["queries"] if name == "active" else item["sample_calls"],
                    r["comparison"],
                )
    for k, row in load("scope")["tasks"].items():
        for panel, p in row["panels"].items():
            for name, m in p["misses"].items():
                calls = row["initial"] + (
                    len(row["prior"]) if name == "uniform" else row["extra_unique"]
                )
                add(
                    "scope",
                    k,
                    panel,
                    name,
                    {"cases": p["count"], "errors": sum(m), "unknown": 0},
                    calls,
                    "selected" if name == row["selected"] else "",
                )
    for k, item in load("software").items():
        for name, r in item["scores"].items():
            add("software", k, "random", name, r)
    for k, item in load("matched").items():
        for name, groups in item["scores"].items():
            for sign, r in zip(("accepted", "rejected"), groups):
                add("matched", k, sign, name, r)
    for policy, rows in load("bypass").items():
        for j, r in enumerate(rows):
            add("bypass", r["task"], j, policy, r["score"], r["support"], r["decision"])
    return stream.getvalue()


if __name__ == "__main__":
    print(table(), end="")
