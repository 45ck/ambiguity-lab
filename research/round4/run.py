"""Recompute the catalogue and compare published scores with offline inputs."""

import argparse
import csv
import json
import math
from collections import Counter

from . import decisions, finite, measurement, readers, score, systems
from .inference import HERE
from .report import register


def catalogue():
    with (HERE / "replay" / "Ambiguity-128.csv").open(encoding="utf-8-sig") as f:
        rows = list(csv.DictReader(f))
    expected = {a + str(n) for a in "ABCDEFGHIJKLMNOP" for n in range(1, 9)}
    if len(rows) != len(expected) or {r["ID"] for r in rows} != expected:
        raise ValueError("invalid catalogue")
    return {r["ID"]: r for r in rows}


def normalise(x):
    if isinstance(x, dict):
        return {str(k): normalise(v) for k, v in x.items()}
    if isinstance(x, (list, tuple)):
        return [normalise(y) for y in x]
    if isinstance(x, float):
        if not math.isfinite(x):
            raise ValueError("non-finite metric")
        return round(x, 8)
    return x


def run():
    specs = catalogue()
    rows = {}

    def add(key, method, metrics, kind="Constructed"):
        if key in rows or key not in specs or not method.strip() or not metrics:
            raise ValueError(key)
        rows[key] = dict(
            idea=specs[key]["Idea"], evidence=kind, method=method, metrics=normalise(metrics)
        )

    for study in (
        score.replay,
        score.models,
        finite.communications,
        finite.logic,
        decisions.language,
        decisions.transfer,
        decisions.cooperation,
        measurement.sensing,
        measurement.discovery,
        systems.language_games,
        systems.software,
        systems.transfer,
    ):
        study(add)
    add(
        "M6",
        "HANNA engagement of at least 4 on either of two stories. Maximise coverage on other raters, breaking ties by total engagement, versus total engagement alone. Hold out one reader per comparison. Keep the complete menus and the exploratory four-or-more common items separately. Readers can recur.",
        score.load("curation.json"),
        "Reanalysis",
    )
    aux = score.load("annotations.json")
    for key, metric in [("O7", "scoring"), ("C1", "coverage"), ("L7", "repeat_groups")]:
        rows[key]["metrics"]["archive"] = aux[metric]
        rows[key]["method"] += (
            " Separate aggregate check on AmbiEnt, with no linked individual responses."
        )
    if set(rows) != set(specs):
        raise ValueError(sorted(set(specs) - set(rows)))
    return dict(sorted(rows.items()))


def files(rows):
    fmt = lambda x: (
        json.dumps(x, sort_keys=True, indent=2, ensure_ascii=False, allow_nan=False) + "\n"
    )
    return {
        "results.json": fmt(rows),
        "reader-materials.json": fmt(readers.material()),
        **register(rows, catalogue()),
    }


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--write", action="store_true", help="regenerate local derived tables")
    args = cli.parse_args()
    rows = run()
    for name, text in files(rows).items():
        path = HERE / name
        if args.write:
            path.write_text(text, encoding="utf-8")
        elif path.read_text(encoding="utf-8") != text:
            raise ValueError("stale output " + name)
    print(len(rows), dict(Counter(r["evidence"] for r in rows.values())))


if __name__ == "__main__":
    main()
