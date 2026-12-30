"""Reconstruct an example from frozen searches and demonstration data."""

import json
from pathlib import Path

from .cases import words
from .memory import prefix

HERE = Path(__file__).resolve().parent


def read(name):
    return json.loads((HERE / (name + ".json")).read_text(encoding="utf8"))


def example():
    order = read("learning")["recursive"]["history"][0]["after"]
    stream = next(
        c["rule"] for c in read("calibration")["configs"] if (c["price"], c["uses"]) == (50000, 1)
    )
    loop = next(rule for p, rule, _ in read("loop_calibration")["configs"] if p == 50000)
    return {
        "policy": order,
        "stream": stream,
        "register": loop,
        "examples": [[x, prefix(x)] for x in words(4)],
        "audit": [[x, prefix(x)] for x in ("00000", "10101101")],
    }


if __name__ == "__main__":
    print(json.dumps(example(), indent=2))
