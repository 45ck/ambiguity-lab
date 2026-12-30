"""Synthesize reusable experiment generators from counterexample sequences.

An instruction has a prefix, a loop body and a suffix. Its variables are
bound to all distinct assignments of local action indices at execution.
"""

from itertools import permutations

from .core import positive, require
from .progression import breadth


def abstract(word):
    roles = {}
    return tuple(roles.setdefault(a, len(roles)) for a in word)


def programs(word):
    """Extract every tandem repetition, including nested or overlapping ones."""
    seq = abstract(word)
    for i in range(len(seq)):
        for size in range(1, (len(seq) - i) // 2 + 1):
            block = seq[i : i + size]
            j = i + size
            while seq[j : j + size] == block:
                j += size
                yield seq[:i], block, seq[j:]


def generate(program, width, depth):
    before, body, after = (tuple(part) for part in program)
    raw = before + body + after
    require(
        body
        and positive(width)
        and positive(depth)
        and all(type(i) is int and 0 <= i < width for i in raw)
        and raw == abstract(raw),
        "invalid anonymous generator",
    )
    span = len(before) + len(after)
    # Include length one for the body, but never propose a one-symbol experiment.
    for repetitions in range(1, (depth - span) // len(body) + 1):
        pattern = before + body * repetitions + after
        if len(pattern) < 2:
            continue
        for assignment in permutations(range(width), 1 + max(pattern)):
            yield tuple(assignment[k] for k in pattern)


def schedule(rules, width, depth):
    """Interleave the generators fairly, then complete with ordinary enumeration."""
    active = [iter(generate(rule, width, depth)) for rule in rules]
    seen = set()
    while active:
        next_round = []
        for stream in active:
            item = next(stream, None)
            if item is None:
                continue
            next_round.append(stream)
            if item not in seen:
                seen.add(item)
                yield item
        active = next_round
    for word in breadth(width, depth):
        if word not in seen:
            yield word


def adaptive(rules, width, depth):
    """Learn loops locally too, regardless of whether a library was transferred."""

    def propose(failures):
        recent = []
        for word in reversed(failures):
            for script in programs(word):
                if script not in recent and script not in rules:
                    recent.append(script)
        return schedule([*rules, *recent], width, depth)

    return propose
