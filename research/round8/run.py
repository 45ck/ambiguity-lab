"""Recompute the language, operator and adoption experiments offline."""

import argparse
import json
from pathlib import Path

from . import (
    audit,
    conditional,
    context,
    expansions,
    lexical,
    revision,
    software,
    study,
    tasks,
    twins,
)

HERE = Path(__file__).resolve().parent
STUDIES = {
    "controls": lambda: study.run(tasks.controls(), seed=4202),
    "software": lambda: study.run(software.software(), seed=software.SEED),
    "conditional": conditional.run,
    "revision": revision.run,
    "context": context.run,
    "audit": audit.run,
    "lexical": lexical.run,
    "twins": twins.run,
    "expansions": expansions.run,
}


def verify(name):
    actual = STUDIES[name]()
    expected = json.loads((HERE / (name + ".json")).read_text(encoding="utf8"))
    if actual != expected:
        raise ValueError(
            f"changed evidence in {name}, use --emit {name} to inspect the local result"
        )
    print("Verified", name, flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    selection = parser.add_mutually_exclusive_group()
    selection.add_argument("--study", choices=sorted(STUDIES), help="Check only this study")
    selection.add_argument(
        "--emit", choices=sorted(STUDIES), help="Print newly computed results as JSON"
    )
    args = parser.parse_args()
    if args.emit:
        print(json.dumps(STUDIES[args.emit](), indent=2))
    else:
        for item in [args.study] if args.study else STUDIES:
            verify(item)
