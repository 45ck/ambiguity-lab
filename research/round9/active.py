"""Measure the cost and failure modes of representative-based acquisition."""

import json

from ambiguity_lab.active_builder import acquire
from ambiguity_lab.builders import build, predict_graph
from ambiguity_lab.replacement import score

from .discovery import DEPTH, OLD, panel, support
from .transfer import HERE, frozen, reader


def measure(b, width, read, keep):
    variants = {}
    for level in (0, 1, 2):
        record = acquire(b, width, read, audit=level, budget=4096, horizon=16)
        if not keep:
            record.pop("trace")
        variants[str(level)] = record
    return variants


def run():
    library = frozen()
    previous = json.loads((HERE / "transfer.json").read_text(encoding="utf8"))
    records = []
    for kind, entry in library.items():
        source = entry[entry["chosen"]]["builder"]
        for j, old in enumerate(previous["families"][kind]):
            f = reader(kind, old["tokens"], (17 + j, 31 - j))
            record = measure(source, 4, f, False)
            # A constructed continuation uses the old greedy graph.
            rival = build(OLD, support(4, DEPTH[kind], f))
            twin = measure(source, 4, lambda w, rival=rival: predict_graph(rival, w), False)
            for label, arms in (("replay", record), ("twin", twin)):
                observations = panel(4, 15, 42, 512, 71481 + j)
                checks = [
                    (w, f(w) if label == "replay" else predict_graph(rival, w))
                    for w in observations
                ]
                for r in arms.values():
                    m = r.pop("model")
                    r.update(score(m, checks))
                records.append(
                    {
                        "group": label,
                        "kind": kind,
                        "index": j,
                        "full_queries": old["support"],
                        "audits": arms,
                    }
                )
        for j, tokens in enumerate((" ab  ", "xyz u", "  r r")):
            ordinary = reader(kind, tokens, (j + 4, j + 7))

            def hidden(w, ordinary=ordinary):
                return ordinary(w) if len(w) < 13 else 22

            for key, read, b in [("fresh", ordinary, source), ("late", hidden, source)] + (
                [("larger", ordinary, entry["large"]["builder"])] if kind == "runs" else []
            ):
                arms = measure(b, 5, read, j == 0 and key == "fresh")
                words = panel(5, 18, 48, 512, 11970 + j)
                checks = [(w, read(w)) for w in words]
                for r in arms.values():
                    m = r.pop("model")
                    r.update(score(m, checks))
                records.append({"group": key, "kind": kind, "index": j, "audits": arms})
    return records
