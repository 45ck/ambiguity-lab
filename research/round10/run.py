"""Recompute each study and compare with the published evidence."""

import argparse
import json

from . import (
    accounting,
    bypass,
    economics,
    learning,
    memory,
    replication,
    retention,
    transfer,
)
from .example import read

STUDIES = {
    "learning": learning.run,
    "accounting": accounting.run,
    "bypass": bypass.run,
    "calibration": economics.calibrate,
    "transfer": lambda: transfer.run(read("learning")),
    "economics": lambda: economics.run(read("calibration")),
    "replication": replication.run,
    "routers": lambda: retention.plans(read("replication")),
    "retention": lambda: retention.run(read("learning"), read("replication"), read("routers")),
    "loop_calibration": memory.calibrate,
    "memory": lambda: memory.run(read("learning"), read("loop_calibration")),
}


def verify(name):
    if STUDIES[name]() != read(name):
        raise ValueError(f"changed result in {name}, inspect with --emit {name}")
    print("Verified", name, flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    args = parser.add_mutually_exclusive_group()
    args.add_argument("--study", choices=STUDIES)
    args.add_argument("--emit", choices=STUDIES)
    options = parser.parse_args()
    if options.emit:
        print(json.dumps(STUDIES[options.emit](), indent=2))
    else:
        for name in [options.study] if options.study else STUDIES:
            verify(name)
