"""Emit a complete, unsolved case for live policy learning via the evolve command."""

import json

from .cases import KNOWN, PRICE, development, learn
from .transfer import fresh


def case():
    # Chosen after evaluation to illustrate a success. No target code or search
    # history is included. Only table data crosses the command boundary.
    target = fresh()[0][66]
    tasks, gates, _ = development()
    library, _ = learn(KNOWN)

    def observations(group):
        return [{key: t[key] for key in ("train", "check")} for t in group]

    return {
        "library": library,
        "train": {
            "tasks": observations(tasks),
            "gates": [observations(g) for g in gates],
            "price": PRICE,
        },
        "examples": target["train"],
        "audit": target["check"],
    }


if __name__ == "__main__":
    print(json.dumps(case()))
