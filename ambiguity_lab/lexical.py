"""Compose a learned run recognizer with syntax when a grammar contradicts evidence."""

from itertools import groupby

from .core import positive, require
from .languages import chart, grammar, order, word


def collapse(w, token, limit=None):
    out = []
    for symbol, group in groupby(w):
        if symbol != token:
            out.extend(group)
        elif limit is not None and sum(1 for _ in group) > limit:
            return None
        else:
            out.append(symbol)
    return tuple(out)


def compile_layer(program):
    width, token, limit = program["width"], program["token"], program["limit"]
    word([token], width)
    require(limit is None or positive(limit), "invalid repetition limit")
    parse = chart(program["syntax"])

    def predict(seq):
        reduced = collapse(word(seq, width), token, limit)
        return reduced is not None and parse(reduced)

    return predict


def layers(width, data):
    """Find witnessed contractions, discarding any that erase a measured distinction."""
    tokens = {
        a
        for w, y in data.items()
        if y
        for i, (a, b) in enumerate(zip(w, w[1:]))
        if a == b and data.get(w[:i] + w[i + 1 :])
    }
    for token in sorted(tokens):
        reduced = {}
        for w, y in data.items():
            x = collapse(w, token)
            if reduced.setdefault(x, y) != y:
                break
        else:
            accepted = sorted((x for x, y in reduced.items() if y), key=order)
            if len(accepted) <= 256:
                yield {
                    "kind": "layered",
                    "width": width,
                    "token": token,
                    "limit": None,
                    "syntax": grammar(accepted, reduced),
                }


def challenge(program, data, checks, measure, allowance):
    """Try the smallest unseen pure run beyond the consecutive positive evidence."""
    token = program["token"]
    if not data.get((token,)):
        return program, "no standalone evidence"
    n = 2
    while data.get((token,) * n):
        n += 1
    for size in range(n, min(11, n + allowance)):
        trial = (token,) * size
        if trial in data:
            if data[trial]:
                continue
        elif measure(trial):
            continue
        bounded = dict(program, limit=size - 1)
        predict = compile_layer(bounded)
        if any(predict(w) != y for w, y in data.items()) or any(
            predict(w) != y for w, y in checks.items()
        ):
            return program, "limit contradicted"
        return bounded, "limit retained"
    return program, "no limit detected"
