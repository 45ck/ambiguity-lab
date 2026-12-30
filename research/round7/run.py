"""Recompute each study in dependency order and fail on any changed result."""

import argparse
import json
from pathlib import Path

from . import (
    controls,
    frontier,
    methods,
    profiles,
    revise,
    second,
    selection,
    shift,
    transfer,
)

HERE = Path(__file__).resolve().parent


def freeze(record, edits):
    return {
        "loops": [record["programs"][i]["code"] for i in record["learned"]["ids"]],
        "edits": [[item["lhs"], item["rhs"]] for item in edits["rules"]],
    }


def verify(folder, write=False):
    profile = profiles.detect(verify=True)
    print("Verified markup behaviour", profile, flush=True)

    def check(name, data, path=None):
        path = path or profiles.path_for(name, profile)
        if write:
            if name in {"transfer", "second"}:
                text = json.dumps(data, separators=(",", ":"))
            else:
                text = json.dumps(data, indent=2, sort_keys=(name == "controls"))
            path.write_text(text + "\n", encoding="utf8")
        if data != json.loads(path.read_text(encoding="utf8")):
            raise ValueError(f"{name} changed. Check runtime versions and model outputs")
        print("Verified", name, flush=True)
        return data

    check("controls", controls.run())
    check("initial", methods.fit(challenge=False))
    record = check("methods", methods.fit())
    first = check("transfer", transfer.run(record))
    edits = check("edits", revise.revise(first))
    check(
        "procedures", freeze(record, edits), HERE.parents[1] / "ambiguity_lab" / "procedures.json"
    )
    check("second", second.run(record, edits))
    check("selection", selection.run(record, edits))
    check("shift", shift.run())
    check("extended", shift.run(extended=True))
    check("frontier", frontier.run())
    if folder is None:
        print("Motion replay omitted. Supply --raw with the directory containing pinned har.zip.")
    else:
        from .motion import run

        check("motion", run(folder))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--raw", type=Path, help="directory containing har.zip")
    parser.add_argument(
        "--write", action="store_true", help="replace local results and packaged procedures"
    )
    args = parser.parse_args()
    verify(args.raw, args.write)
