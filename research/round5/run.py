"""Verify all observation experiments offline, including two held-out archive replays."""

import argparse
import json
from pathlib import Path

from . import exact, grids, stress, transfer

HERE = Path(__file__).resolve().parent
RUNNERS = {
    "exact": exact.run,
    "grids": grids.run,
    "stress": stress.stress,
    "transfer": transfer.run,
}


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--only", choices=RUNNERS)
    cli.add_argument("--write", action="store_true", help="replace selected derived result files")
    args = cli.parse_args()
    for name, run in RUNNERS.items():
        if args.only and args.only != name:
            continue
        text = json.dumps(run(), indent=2, sort_keys=True) + "\n"
        dst = HERE / (name + ".json")
        if args.write:
            dst.write_text(text)
        elif not dst.exists() or dst.read_text() != text:
            raise ValueError(f"results differ for {name}")
        print(name, "written" if args.write else "verified", flush=True)


if __name__ == "__main__":
    main()
