"""Run the complete discovery sequence on one local software behaviour."""

import argparse
import json

from ambiguity_lab import compile_language, evolve

from .conditional import fresh
from .revision import new
from .software import software
from .tasks import panel, starting


def run(t, budget):
    initial = {w: t.read(w) for w in starting(t.width)}
    initial.update((w, t.read(w)) for w in t.demos)
    checks, _, selection_cost = panel(t, 4057, 11, 14, 12)
    report = evolve(t.width, initial.items(), checks, t.read, budget=budget)
    # Do not create the final panel until the selected program has been frozen.
    predictor = compile_language(report["program"])
    cases, randoms, price = panel(t, 4157, 15, 28, 128, 96)
    report.update(
        initial_queries=len(initial),
        initial_actions=sum(map(len, initial)),
        selection_cost=selection_cost,
        scoring_cost=price,
        balanced_misses=sum(predictor(w) != y for w, y in cases),
        uniform_misses=sum(predictor(w) != y for w, y in randoms),
    )
    return report


def render(r):
    print("Starting observations", r["initial_queries"], "| selection examples", r["checks"])
    for step in r["history"]:
        print(
            step["stage"],
            "|",
            step["status"],
            "| cumulative new queries",
            step["queries"],
            "| best selection misses",
            step["selected"][0],
        )
    print("Retained", r["selected"], "| contradictions on acquired evidence", r["observed_errors"])
    if r["context"]:
        print("New contrasts", r["context"]["trials"])
    print(
        "Held-out misses",
        r["balanced_misses"],
        "of 256 matched inputs and",
        r["uniform_misses"],
        "of 96 uniform inputs",
    )
    print(json.dumps(r["program"], indent=2, ensure_ascii=False))


if __name__ == "__main__":
    tasks = {**software(), **fresh(), **new()}
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("task", choices=sorted(tasks))
    p.add_argument("--budget", type=int, default=512, help="Maximum additional membership queries")
    p.add_argument("--json", action="store_true", help="Full program, measurements and costs")
    args = p.parse_args()
    if not 1 <= args.budget <= 4096:
        p.error("choose an additional budget from 1 to 4096")
    result = run(tasks[args.task], args.budget)
    if args.json:
        print(json.dumps(result, indent=2))
    else:
        render(result)
