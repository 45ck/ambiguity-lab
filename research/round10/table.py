"""Comparable rows within each panel. Missing and incorrect count tasks, not bits."""

import csv
import io

from .cases import PRICE
from .example import read
from .transfer import summary


def table():
    output = io.StringIO()
    writer = csv.writer(output, lineterminator="\n")
    writer.writerow(
        (
            "study",
            "case",
            "method",
            "tasks",
            "solved",
            "wrong",
            "missing",
            "work",
            "price",
            "uses",
            "loss",
        )
    )

    def add(study, case, method, r):
        n = r["solved"] + r["wrong"] + r["missing"]
        writer.writerow(
            (
                study,
                case,
                method,
                n,
                r["solved"],
                r["wrong"],
                r["missing"],
                r["work"],
                PRICE,
                1,
                r["loss"],
            )
        )

    transfer = read("transfer")
    for i, info in enumerate(transfer["info"]):
        for k, rows in transfer["rows"].items():
            add("transfer", f"{i}_{info['family']}", k, summary([rows[i]]))
    for i, c in enumerate(read("replication")["cohorts"]):
        for k, r in c["scores"].items():
            add("replication", i, k, r)
    for i, c in enumerate(read("retention")):
        for k, r in c.items():
            add("retention", i, k, r)
    reg = read("memory")
    for i, r in enumerate(reg["reuse"]):
        for k in ("none", "short", "learned"):
            add("composition", i, k, summary([r[k]]))
    software = read("economics")
    for study, n, panels in (
        ("software", len(software["records"]), software["panels"]),
        (
            "register",
            len(reg["tests"]),
            [{"price": int(p), "uses": 1, "results": s} for p, s in reg["panels"].items()],
        ),
    ):
        for i, p in enumerate(panels):
            for k, r in p["results"].items():
                writer.writerow(
                    (
                        study,
                        i,
                        k,
                        n,
                        n - r["failed"],
                        r["incorrect"],
                        r["missing"],
                        r["work"],
                        p["price"],
                        p["uses"],
                        r["loss"],
                    )
                )
    return output.getvalue()


if __name__ == "__main__":
    print(table(), end="")
