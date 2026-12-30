"""Exhaustive follow-up on the JSON counterexample and related length controls."""

import json
from itertools import product

from ambiguity_lab import compile_language, evolve

from .software import layers, parser, software
from .tasks import panel, starting


def limited(limit, root_only=False):
    def parse(text):
        def number(value):
            if len(value) > limit and (not root_only or value == text):
                raise ValueError("constructed integer limit")
            return int(value)

        return json.loads(text, parse_int=number)

    return parser(("[", '{"v":', "]", "}", "1"), parse, layers)


def cases():
    return {
        "json": software()["json"],
        "zero": parser(("[", '{"v":', "]", "}", "0"), json.loads, layers),
        "cap_3": limited(3),
        "cap_4": limited(4),
        "root_only_3": limited(3, root_only=True),
    }


def train(task):
    given = {w: task.read(w) for w in starting(task.width)}
    checks, _, price = panel(task, 4057, 11, 14, 12)
    records = {}
    for n in range(3):
        r = evolve(task.width, given.items(), checks, task.read, probe_runs=n)
        assert r["queries"] <= n and r["selection_errors"] == 0
        if not n:
            records["before"] = {"program": r["before_revision"], "trace": []}
        records["probe_" + str(n)] = {
            k: r[k]
            for k in ("program", "trace", "history", "observed_errors", "actions", "queries")
        }
    return given, checks, price, records


def census(task, records, excluded):
    models = {k: compile_language(r["program"]) for k, r in records.items()}
    rows = []
    for n in range(1, 8):
        counts = dict.fromkeys(records, 0)
        common = counts.copy()
        first = {}
        positives = remaining = eligible_positives = 0
        for w in product(range(task.width), repeat=n):
            y = task.read(w)
            positives += y
            held = w not in excluded
            remaining += held
            eligible_positives += y and held
            for k, predict in models.items():
                if predict(w) != y:
                    counts[k] += 1
                    common[k] += held
                    if held:
                        first.setdefault(k, {"word": list(w), "expected": y})
        rows.append(
            {
                "length": n,
                "count": task.width**n,
                "accepted": positives,
                "misses": counts,
                "unqueried": remaining,
                "accepted_unqueried": eligible_positives,
                "unqueried_misses": common,
                "first_unqueried_miss": first,
            }
        )
    return rows


def run():
    teachers = cases()
    learned = {k: train(t) for k, t in teachers.items()}
    initial, checks = learned["json"][:2]
    assert all(v[:2] == (initial, checks) for k, v in learned.items() if k != "zero")
    # Remove the union of acquisition across every arm and teacher from the common score.
    excluded = set(initial)
    for _, _, _, records in learned.values():
        for r in records.values():
            excluded.update(tuple(e["word"]) for e in r["trace"])
    return {
        k: {
            "initial": len(given),
            "selection": len(valid),
            "selection_cost": price,
            "programs": records,
            "census": census(teachers[k], records, excluded),
        }
        for k, (given, valid, price, records) in learned.items()
    }
