"""Test skipping a search against the later value of its reusable instructions."""

import json

from ambiguity_lab.builders import Sample, build
from ambiguity_lab.replacement import score
from ambiguity_lab.workshop import SHORT, advance, start

from .discovery import DEPTH, development, gate, panel, support
from .transfer import reader


def run():
    rows = {}
    for mode in ("full", "small"):
        for skip in (False, True):
            state = start()
            trials = []
            for name in ("count", "stride", "runs", "count"):
                result = advance(
                    state,
                    development(name),
                    gate(name),
                    plans=[SHORT] if mode == "small" else None,
                    skip_if_exact=skip,
                )
                state = json.loads(json.dumps(result["state"]))
                f = reader(name, "abc  ", (80, 81))
                # A complete five-way table at depth six exceeds the supported table limit.
                # Only extend five-step words containing at most two distinct tokens.
                depth = DEPTH[name]
                if depth == 6:
                    base = support(5, 5, f)
                    extra = [
                        (w + (x,), f(w + (x,)))
                        for w in base.words
                        if len(w) == 5 and len(set(w)) <= 2
                        for x in range(5)
                    ]
                    s = Sample(5, [*base.table.items(), *extra])
                else:
                    s = support(5, depth, f)
                g = build(state["active"], s)
                checks = [(w, f(w)) for w in panel(5, 15, 42, 512, 55211)]
                trials.append(
                    {
                        "task": name,
                        "active": state["active"],
                        "support": len(s.words),
                        "attempts": len(result["search"]),
                        "instructions": result["instructions"],
                        "decision": result["decision"]["status"],
                        "cost": {
                            k: sum(t["effort"][k] for t in result["search"])
                            for k in ("programs", "transform_rows", "graphs")
                        },
                        "score": score(g, checks),
                    }
                )
            rows[mode + ("_skip" if skip else "_always")] = trials
    return rows
