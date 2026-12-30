"""Repeat generated experiments. Refit the numeric models only with --raw PATH."""

import argparse
import json
from pathlib import Path

from . import (
    blind,
    bounds,
    feedback,
    field,
    lookahead,
    robust,
    selection,
    transfer,
    units,
)

HERE = Path(__file__).resolve().parent
OFFLINE = {
    "robust": robust.run,
    "blind": blind.run,
    "bounds": bounds.run,
    "transfer": transfer.run,
    "learning": feedback.simulation,
    "lookahead": lookahead.run,
}
RAW = {"field": field.run, "selection": selection.run, "units": units.run, "online": feedback.field}


def check_counts():
    """Internal arithmetic and read-budget checks, independent of archive access."""

    def read(k):
        return json.loads((HERE / (k + ".json")).read_text())

    records = read("field")

    def verify(t, cap, n):
        usage = {int(k): v for k, v in t["usage"].items()}
        if (
            sum(usage.values()) != n
            or t["n"] != n
            or not 0 <= t["wrong"] <= n
            or min(usage) < 0
            or max(usage) > cap
            or sum(k * v for k, v in usage.items()) != t["reads"]
            or t["total"] != t["reads"] + 20 * t["wrong"]
        ):
            raise AssertionError("inconsistent aggregate")

    for domain, expected in [("phone", 2947), ("handwriting", 3498)]:
        for r in records[domain]["models"].values():
            verify(r["test"], r["cap"], expected)
        for row in read("selection")[domain].values():
            for k, model in row["models"].items():
                verify(model["test"], int(k.split("_")[0]), expected)
            validation = row["validation_totals"]
            if min(validation, key=lambda k: (validation[k], k)) != row["chosen"]:
                raise AssertionError("selection used different objective")
        for row in read("online")[domain].values():
            if (
                row["reads"] + 20 * row["errors"] != row["total"]
                or row["early"] + row["late"] != row["total"]
            ):
                raise AssertionError("online costs inconsistent")
    for row in read("units").values():
        verify(row["test"], 2, 2947)


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--raw", type=Path, help="Local directory with pinned pen.zip and har.zip")
    cli.add_argument("--only", choices=sorted(set(OFFLINE) | set(RAW)))
    cli.add_argument("--write", action="store_true", help="Replace selected result files")
    args = cli.parse_args()
    if args.only in RAW and not args.raw:
        cli.error("this study requires --raw PATH")
    for name, run in {**OFFLINE, **RAW}.items():
        if args.only and name != args.only or name in RAW and not args.raw:
            continue
        res = run(args.raw) if name in RAW else run()
        text = json.dumps(res, sort_keys=True, indent=2, allow_nan=False) + "\n"
        dst = HERE / (name + ".json")
        if args.write:
            dst.write_text(text)
        elif dst.read_text() != text:
            raise ValueError(f"different result for {name}")
        print(name, "written" if args.write else "verified", flush=True)
    if not args.only:
        check_counts()
        print("Numeric studies", "refitted" if args.raw else "aggregate checks only", flush=True)


if __name__ == "__main__":
    main()
