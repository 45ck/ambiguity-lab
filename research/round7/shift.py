"""Supply a cross-runtime contrast and measure whether it repairs prediction."""

import json
from itertools import chain
from random import Random

from ambiguity_lab.components import markup
from ambiguity_lab.progression import breadth, explore, predict_sequence

from .profiles import detect, distinguish, path_for, saved


def first_trace(profile):
    data = json.loads(path_for("second", profile).read_text(encoding="utf8"))
    return data["studies"]["markup"][0]["trace"]


def run(*, extended=False):
    proof = distinguish(saved())
    probe = tuple(map(int, proof["probe"]))
    old = first_trace("silent")
    if old != first_trace("echo"):
        raise AssertionError("training transcripts differ")
    previous = [tuple(r["sequence"]) for r in old["trace"]]
    if probe in previous:
        raise AssertionError("diagnostic was already asked")
    rng = Random(19671 if extended else 29691)
    depth = 24 if extended else 10
    length = 26 if extended else 15
    caps = (96, 240, 384, 768, 1536) if extended else (96, 120, 160, 240, 384)
    future = [tuple(rng.randrange(3) for _ in range(length)) for _ in range(2048)]
    arms = {}
    for name, bonus in (("ordinary", []), ("diagnostic", [probe])):
        points = []
        for budget in caps:
            source = chain(previous, bonus, breadth(3, depth))
            study = explore(3, markup, budget=budget, depth=depth, proposals=source)
            model = study["versions"][-1]["model"]
            replay = [tuple(row["sequence"]) for row in study["trace"]]
            if replay[: len(previous)] != previous or (
                budget == 96 and model != old["versions"][-1]["model"]
            ):
                raise AssertionError("initial session did not replay")
            points.append(
                {
                    "cap": budget,
                    "queries": study["queries"],
                    "actions": study["actions"],
                    "states": len(model["states"]),
                    "status": study["status"],
                    "probe_seen": probe in replay,
                    "unresolved": study["observed_errors"],
                    "model": model,
                }
            )
        arms[name] = points
    truth = [markup(w) for w in future]
    for points in arms.values():
        for row in points:
            model = row["model"]
            row["errors"] = sum(
                predict_sequence(model, w) != label for w, label in zip(future, truth)
            )
    return {
        "profile": detect(),
        "initial_prediction": predict_sequence(old["versions"][-1]["model"], probe),
        "probe": proof,
        "initial_queries": len(previous),
        "cases": len(future),
        "arms": arms,
    }


if __name__ == "__main__":
    result = run()
    print(json.dumps(result, indent=2))
