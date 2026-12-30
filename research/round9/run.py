"""Recompute every series-nine experiment, without updating published records."""

import argparse
import json
from pathlib import Path

from . import (
    active,
    bypass,
    chain,
    discovery,
    folds,
    matched,
    proof,
    scope,
    software,
    transfer,
)

HERE = Path(__file__).resolve().parent
STUDIES = {
    m.__name__.rsplit(".", 1)[-1]: m.run
    for m in (discovery, transfer, active, chain, folds, proof, scope, software, matched, bypass)
}


def verify(name):
    actual = STUDIES[name]()
    expected = json.loads((HERE / (name + ".json")).read_text(encoding="utf8"))
    if actual != expected:
        raise ValueError(f"changed result in {name}, inspect with --emit {name}")
    print("Verified", name, flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--emit", choices=sorted(STUDIES))
    group.add_argument("--study", choices=sorted(STUDIES))
    args = parser.parse_args()
    if args.emit:
        print(json.dumps(STUDIES[args.emit](), indent=2))
    else:
        for item in [args.study] if args.study else STUDIES:
            verify(item)
