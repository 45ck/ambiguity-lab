"""One paired comparison per interface and study. Costs cover the indicated arm."""

import csv
import json
from io import StringIO
from pathlib import Path

HERE = Path(__file__).resolve().parent


def table():
    stream = StringIO()
    out = csv.writer(stream, lineterminator="\n")
    out.writerow(
        [
            "study",
            "panel",
            "interface",
            "comparison",
            "orders",
            "paired_predictions",
            "before_misses",
            "after_misses",
            "net_corrected",
            "after_uniform_misses",
            "additional_queries",
            "additional_actions",
        ]
    )

    def read(name):
        return json.loads((HERE / (name + ".json")).read_text(encoding="utf8"))

    def add(name, panel, key, comparison, rows, base, changed, prices):
        before = sum(sum(base(r)[:2]) for r in rows)
        after = sum(sum(changed(r)[:2]) for r in rows)
        out.writerow(
            [
                name,
                panel,
                key,
                comparison,
                len(rows),
                256 * len(rows),
                before,
                after,
                before - after,
                sum(changed(r)[2] for r in rows),
                sum(prices(r)[0] for r in rows),
                sum(prices(r)[1] for r in rows),
            ]
        )

    def initial(r):
        return r["errors"]["start"]

    def invented(r):
        return r["errors"]["invented"]

    def acquisition(r):
        return r["arms"]["invented"]["questions"], r["arms"]["invented"]["actions"]

    def staged(r):
        p = r["cost"]
        return p["staged_queries"] - p["initial"], p["staged_actions"] - p["initial_actions"]

    for name in ("controls", "software"):
        for key, entry in read(name)["studies"].items():
            rows = entry["runs"]
            add(name, "all", key, "invented vs start", rows, initial, invented, acquisition)
            add(
                name,
                "all",
                key,
                "staged vs start",
                rows,
                initial,
                lambda r: r["errors"]["staged"],
                staged,
            )
    for panel, study in read("conditional").items():
        for key, entry in study["results"].items():
            for cap, rows in entry["runs"].items():
                add(
                    "conditional",
                    panel,
                    key,
                    "cap " + cap,
                    rows,
                    lambda r: r["start_errors"],
                    lambda r: r["adopted_errors"],
                    lambda r: (r["additional_queries"], r["additional_actions"]),
                )
    for panel, study in read("revision").items():
        for key, entry in study["cases"].items():
            for mode, rows in entry["runs"].items():
                add(
                    "revision",
                    panel,
                    key,
                    mode,
                    rows,
                    lambda r: r["before"],
                    lambda r: r["after"],
                    lambda r: (r["queries"], r["actions"]),
                )
    for key, entry in read("context").items():
        add(
            "context",
            "follow-up",
            key,
            "interior",
            entry["runs"],
            lambda r: r["before"],
            lambda r: r["after"],
            lambda r: (r["queries"], r["actions"]),
        )
    for key, entry in read("audit").items():
        for level in ("1", "2", "4"):
            add(
                "audit",
                "control",
                key,
                "levels " + level,
                entry["runs"],
                lambda r: r["errors"]["old"],
                lambda r, n=level: r["errors"][n],
                lambda r, n=level: (r[n]["queries"], r[n]["actions"]),
            )
    return stream.getvalue()


if __name__ == "__main__":
    print(table(), end="")
