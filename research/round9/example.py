"""Generate the portable calendar-to-state-constructor example."""

import json

from .folds import calendar, gate, source, sparse


def example():
    def pack(s):
        return {"width": s.width, "examples": list(s.table.items())}

    return {
        "donors": [pack(sparse(2, calendar))],
        "training": [pack(sparse(2, source("period", {i}, (0, 1)))) for i in range(2)],
        "promotion": [dict(pack(s), checks=checks) for s, checks in gate("period")],
        "target": pack(sparse(3, source("period", {1}, (0, 1)))),
    }


if __name__ == "__main__":
    print(json.dumps(example(), separators=(",", ":")))
