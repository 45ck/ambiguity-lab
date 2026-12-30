"""Find the shortest distinguishing trial between two recorded runtime behaviours."""

import argparse
import json
from itertools import product
from pathlib import Path

from ambiguity_lab.components import markup

HERE = Path(__file__).resolve().parent


def capture():
    return {
        "".join(map(str, w)): markup(w) for n in range(1, 8) for w in product(range(3), repeat=n)
    }


def distinguish(panels):
    keys = list(panels)
    if len(keys) != 2 or not panels[keys[0]] or set(panels[keys[0]]) != set(panels[keys[1]]):
        raise ValueError("two matched reading panels required")
    left, right = panels.values()
    changed = [w for w, y in left.items() if right[w] != y]
    if not changed:
        return {"cases": len(left), "differences": 0, "probe": None}
    probe = min(changed, key=lambda w: (len(w), w))
    return {
        "cases": len(left),
        "differences": len(changed),
        "probe": probe,
        "readings": {k: table[probe] for k, table in panels.items()},
    }


def saved():
    return json.loads((HERE / "profiles.json").read_text(encoding="utf8"))


def detect(verify=False):
    profiles = saved()
    result = distinguish(profiles)
    word = result["probe"]
    value = markup(tuple(map(int, word)))
    for k, y in result["readings"].items():
        if value == y:
            if verify and profiles[k] != capture():
                raise ValueError("new runtime behaviour outside the distinguishing trial")
            return k
    raise ValueError("unseen markup response, capture an independent panel for comparison")


def path_for(name, profile):
    if name in ("second", "selection", "shift", "extended", "frontier") and profile == "echo":
        return HERE / f"{name}-echo.json"
    return HERE / f"{name}.json"


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--capture", action="store_true", help="Print the raw local readings")
    parser.add_argument(
        "--verify", action="store_true", help="Verify every short reading in the selected profile"
    )
    args = parser.parse_args()
    if args.capture:
        print(json.dumps(capture()))
    else:
        print(json.dumps({**distinguish(saved()), "local": detect(verify=args.verify)}, indent=2))
