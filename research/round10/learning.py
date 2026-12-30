"""Record every attempted policy, including rejected proposals and frozen forks."""

import copy
from random import Random

from ambiguity_lab.recursive import TERMS, Apprentice

from .cases import KNOWN, LIMITS, PRICE, development, learn


def train(mode, tasks, gates, library, seed):
    a = Apprentice(tasks, library, price=PRICE, **LIMITS)
    rng = Random(seed)
    forks = []
    for gate in gates:
        if mode == "recursive" and a.current:
            other = copy.deepcopy(a)
            forks.append({"round": len(a.history) + 1, "event": other.advance(gate, controller=())})
        order = {"recursive": None, "frozen": (), "random": tuple(rng.choices(TERMS, k=2))}[mode]
        a.advance(gate, controller=order)
    return {"history": a.history, "work": a.meter.counts, "forks": forks, "final": list(a.current)}


def run():
    library, cost = learn(KNOWN)
    tasks, gates, _ = development()
    return {
        "library": library,
        "invention": cost,
        **{
            mode: train(mode, tasks, gates, library, 1957)
            for mode in ("recursive", "frozen", "random")
        },
    }
