"""Discover a representation builder, compare it on other tasks and apply it once."""

import json

from .builders import Sample, build, fixed, predict_graph
from .core import require
from .replacement import fits
from .synthesis import harvest
from .workshop import advance, start


def register(parser):
    parser.add_argument(
        "file", help="UTF-8 training, promotion and deployment tables or - for stdin"
    )
    parser.add_argument("--predict", help="JSON array of token indices for the deployment graph")
    parser.add_argument(
        "--baseline", action="store_true", help="Skip discovery and use greedy merging"
    )
    parser.add_argument("--json", action="store_true", help="Print the graph and decision record")


def sample(item, *, promotion=False):
    keys = {"width", "examples"} | ({"checks"} if promotion else set())
    require(isinstance(item, dict) and set(item) == keys, "invalid sample fields")
    rows = item["examples"]
    require(
        isinstance(rows, list) and all(isinstance(p, list) and len(p) == 2 for p in rows),
        "invalid observations",
    )
    return Sample(item["width"], rows)


def solve(data, query, baseline):
    require(
        isinstance(data, dict)
        and "target" in data
        and set(data) <= {"training", "promotion", "target", "donors"},
        "need target and supported input fields",
    )
    target = sample(data["target"])
    result = {"event": None, "builder": fixed()[0]}
    if not baseline:
        for key, lo, hi in (("training", 1, 12), ("promotion", 1, 12), ("donors", 0, 8)):
            items = data.get(key, [])
            require(
                isinstance(items, list) and lo <= len(items) <= hi,
                f"need {lo} to {hi} {key} tables",
            )
        training = [sample(item) for item in data["training"]]
        donors = [sample(item) for item in data.get("donors", [])]
        exams = []
        for item in data["promotion"]:
            s = sample(item, promotion=True)
            checks = item["checks"]
            require(
                isinstance(checks, list)
                and all(isinstance(p, list) and len(p) == 2 for p in checks),
                "invalid promotion checks",
            )
            exams.append((s, checks))
        require(
            all(
                s.width != target.width or s.table != target.table
                for s in training + donors + [t for t, _ in exams]
            ),
            "target must be a separate table",
        )
        event = advance(
            start(),
            training,
            exams,
            folds=harvest(donors) if donors else {},
            plans=[{"steps": 4, "limit": 720}],
        )
        result.update(event=event, builder=event["state"]["active"])
    model = build(result["builder"], target)
    require(fits(model, target), "retained builder cannot form a complete, consistent target graph")
    result["graph"] = model
    if query is not None:
        result["prediction"] = predict_graph(model, query)
    return result


def render(result):
    event = result["event"]
    if event:
        d = event["decision"]
        print("Promotion decision", d["status"])
        for i, row in enumerate(d["rows"], 1):
            print(
                f"Task {i} | misses {row['before']['errors']} to {row['after']['errors']} of {row['after']['cases']}"
            )
        print("Partitions tried", sum(r["effort"]["programs"] for r in event["search"]))
    else:
        print("Skipped discovery")
    b = result["builder"]
    print("Active builder", b["method"])
    for path in b.get("paths", []):
        print("  " + " -> ".join(path))
    print("Target states", len(result["graph"]["states"]))
    if "prediction" in result:
        print("Prediction", json.dumps(result["prediction"]))
