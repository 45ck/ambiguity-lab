"""Round-trip an evolving collection and price changing a builder on new interfaces."""

import json
import re

from ambiguity_lab.active_builder import acquire
from ambiguity_lab.replacement import score
from ambiguity_lab.workshop import advance, audited, cheaper, start

from .discovery import development, gate, panel
from .transfer import frozen


def cycle():
    state = start()
    history = []
    for kind in ("count", "stride", "runs", "count"):
        event = advance(state, development(kind), gate(kind))
        assert event["previous"] == state
        state = json.loads(json.dumps(event["state"]))
        history.append(event)
    return history


def run():
    history = cycle()
    b = history[2]["state"]["active"]
    big = frozen()["runs"]["large"]["builder"]
    swap = cheaper(b, big, gate("runs"))
    trials = []
    for j, tokens in enumerate(("ab   z", "   q  ", "abcde ")):

        def clean(w, tokens=tokens):
            return (0, 19)[len(re.findall("[a-z]+", "".join(tokens[i] for i in w))) % 3 == 0]

        probes = panel(6, 14, 20, 4, 6771 + j)
        for regime in ("steady", "at13", "at23", "conditional"):

            def read(w, regime=regime, clean=clean):
                if (
                    regime == "at13"
                    and len(w) >= 13
                    or regime == "at23"
                    and len(w) >= 23
                    or regime == "conditional"
                    and len(w) >= 13
                    and w[:2] == (0, 1)
                ):
                    return 77
                return clean(w)

            arms = {
                "original": acquire(b, 6, read, horizon=12),
                "replaced": acquire(swap["active"], 6, read, horizon=12),
                "checked": audited(swap["active"], 6, read, probes),
            }
            checks = [(w, read(w)) for w in panel(6, 25, 48, 512, 47210 + j)]
            for r in arms.values():
                model = r.pop("model")
                r.pop("trace")
                r.update(score(model, checks))
            trials.append({"index": j, "regime": regime, "arms": arms})
    return {"history": history, "price": swap, "trials": trials}
