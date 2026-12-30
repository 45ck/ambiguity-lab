"""Probe fixed software decisions with independent positives and near misses."""

import json
from random import Random

from ambiguity_lab.builders import build
from ambiguity_lab.replacement import score

from .discovery import OLD, support
from .software import cases, reader
from .transfer import HERE


def positive(name, n, rng):
    def draw(pool, size):
        return "".join(rng.choice(pool) for _ in range(size))

    if name == "identifier":
        return "a" + draw("a1_b", n - 1)
    if name == "title":
        return rng.choice("AB") + "".join(
            rng.choice(("aa", " A", " B")) for _ in range((n - 1) // 2)
        )
    if name == "uppercase":
        return "A" + draw("A1B", n - 1)
    if name == "numeric":
        return draw("12", n)
    if name == "integer":
        return "1" + draw("10", n - 1)
    if name == "csv":
        return '"' + draw("ab,", n - 2) + '"'
    if name == "shell_words":
        return draw("a b", n)
    depth = rng.randint(0, (n - 1) // 2)
    return "[" * depth + "1" + draw("10", n - 2 * depth - 1) + "]" * depth


def pairs(name, tokens, read):
    rng = Random(55327)
    seen = set()
    cache = {}
    result = []

    def label(w):
        if w not in cache:
            cache[w] = read(w)
        return cache[w]

    for _ in range(4096):
        text = positive(name, rng.randint(15, 38), rng)
        w = tuple(tokens.index(c) for c in text)
        if w in seen:
            continue
        assert label(w) == 1
        choices = [(i, a) for i in range(len(w)) for a in range(4) if w[i] != a]
        rng.shuffle(choices)
        for i, a in choices:
            v = w[:i] + (a,) + w[i + 1 :]
            if v not in seen and not label(v):
                result.extend([(w, 1), (v, 0)])
                seen.update([w, v])
                break
        if len(result) == 256:
            return result, len(cache)
    raise ValueError(name)


def run():
    frozen = json.loads((HERE / "software.json").read_text(encoding="utf8"))
    out = {}
    for name, (tokens, method) in cases().items():
        read = reader(tokens, method)
        s = support(4, 5, read)
        f = frozen[name]
        programs = {"greedy": OLD, "retained": f["decision"]["active"]}
        if f["search"]["builder"]:
            programs["proposed"] = f["search"]["builder"]
        models = {k: build(p, s) for k, p in programs.items()}
        tests, price = pairs(name, tokens, read)
        out[name] = {
            "calls": price,
            "scores": {k: [score(m, tests[::2]), score(m, tests[1::2])] for k, m in models.items()},
        }
    return out
