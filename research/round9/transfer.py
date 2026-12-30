"""Freeze the builder, construct a model on a changed alphabet, then obtain test labels."""

import json
from copy import deepcopy
from pathlib import Path

from ambiguity_lab import explore, predict_sequence
from ambiguity_lab.builders import build, fixed, predict_graph
from ambiguity_lab.replacement import reconsider, score

from .discovery import DEPTH, OLD, panel, support

HERE = Path(__file__).resolve().parent


def frozen():
    return json.loads((HERE / "discovery.json").read_text(encoding="utf8"))


def reader(kind, tokens, codes):
    """Separate implementation. A flag is rendered as a letter and a gap as a space."""

    def read(w):
        text = "".join(tokens[i] for i in w)
        if kind == "count":
            count = len(text.replace(" ", ""))
        elif kind == "stride":
            count = sum(c != " " and i % 2 == 0 for i, c in enumerate(text))
        else:
            count = len(text.split())
        return codes[count % 3 == 0]

    return read


def ablate(builder):
    changed = deepcopy(builder)
    longest = max(changed["paths"], key=len)
    longest[1:] = longest[1:][::-1]
    shorter = deepcopy(builder)
    if len(shorter["paths"]) > 1:
        shorter["paths"].remove(min(shorter["paths"], key=len))
    else:
        shorter["paths"][0].pop()
    return shorter, changed


def previous(s):
    # This learner obtains nonempty words only. Restrict every read to the supplied table.
    history = explore(
        s.width, lambda w: str(s.table[w]), budget=len(s.words) - 1, depth=len(s.words[-1])
    )
    return history["versions"][-1]["model"], history["queries"]


def evaluate(kind, rec, i, tokens):
    read = reader(kind, tokens, (17 + i, 31 - i))
    s = support(4, DEPTH[kind], read)
    champion = rec["decision"]["active"]
    b = rec[rec["chosen"]]["builder"]
    short, changed = ablate(b)
    methods = {str(j): f for j, f in enumerate(fixed())}
    methods.update(
        selected=champion,
        proposed=b,
        expanded=rec["large"]["builder"],
        removed=short,
        reversed=changed,
    )
    graphs = {name: build(f, s) for name, f in methods.items()}
    last, queries = previous(s)
    twin = graphs["0"]

    def imitate(w):
        return predict_graph(twin, w)

    assert all(imitate(w) == y for w, y in s.table.items())
    decisions = {
        name: reconsider(champion, OLD, s, f)
        for name, f in (("ordinary", read), ("constructed", imitate))
    }
    words = panel(4, 15, 42, 512, 71481 + i)
    assert not set(words).intersection(s.table)
    for d in decisions.values():
        assert all(tuple(e["word"]) not in words for e in d["trace"])
    checks = [(w, read(w)) for w in words]
    result = {name: score(model, checks) for name, model in graphs.items()}
    result["series7"] = {
        "queries": queries,
        "errors": sum(predict_sequence(last, w) != str(y) for w, y in checks),
        "unknown": 0,
        "cases": len(words),
        "states": len(last["states"]),
    }
    for name, f in (("ordinary", read), ("constructed", imitate)):
        d = decisions[name]
        tests = [(w, f(w)) for w in words]
        d["before"] = score(graphs["selected"], tests)
        d["after"] = score(build(d["active"], s) if d["active"] else None, tests)
    return {
        "tokens": tokens,
        "support": len(s.words),
        "machine": graphs["selected"],
        "scores": result,
        "reconsider": decisions,
    }


def run():
    archive = frozen()
    return {
        "fixed": fixed(),
        "families": {
            kind: [
                evaluate(kind, archive[kind], i, tokens)
                for i, tokens in enumerate(("a   ", " bb ", " abc", "x x "))
            ]
            for kind in DEPTH
        },
    }
