"""Turn real contrast pairs into recursive, anonymous experimental procedures."""

from collections import deque
from itertools import permutations, product

from .core import positive, require
from .methods import abstract, adaptive
from .progression import breadth


def rewrite(left, right):
    """Orient a contrast from the shorter to the longer word, preserving shared roles."""
    a, b = sorted((tuple(left), tuple(right)), key=len)
    require(a and len(b) > len(a), "a rewrite needs a nonempty source and a longer destination")
    both = abstract(a + b)
    return both[: len(a)], both[len(a) :]


def expand(rules, width, depth, *, limit=4096):
    """Close the one- and two-step seeds under repeated suffix rewriting up to limits."""
    require(
        positive(width) and width <= 8 and positive(depth) and positive(limit),
        "invalid rewrite limits",
    )
    index = {}
    for a, b in rules:
        require(
            a and len(a) < len(b) and abstract(a + b) == a + b and max(a + b) < width,
            "invalid rewrite rule",
        )
        index.setdefault(a, []).append(b)
    queue = deque(w for n in (1, 2) for w in product(range(width), repeat=n) if n <= depth)
    seen = set(queue)
    while queue:
        word = queue.popleft()
        for n in range(1, len(word) + 1):
            source = word[-n:]
            targets = index.get(abstract(source), ())
            bound = tuple(dict.fromkeys(source))
            free = tuple(i for i in range(width) if i not in bound)
            for b in targets:
                if len(word) - n + len(b) > depth:
                    continue
                required = max(0, max(b) + 1 - len(bound))
                for extra in permutations(free, required):
                    roles = bound + extra
                    new = word[:-n] + tuple(roles[i] for i in b)
                    if new in seen:
                        continue
                    if len(seen) >= limit:
                        return
                    seen.add(new)
                    queue.append(new)
                    yield new


def compose(rules, width, depth, prior=None):
    """Optionally interleave new experiments with the earlier learned policy."""

    def propose(failures):
        left = iter(expand(rules, width, depth))
        if prior is None:
            yield from left
            yield from breadth(width, depth)
            return
        right = iter(adaptive(prior, width, depth)(failures))
        while True:
            a = next(left, None)
            if a is None:
                yield from right
                return
            yield a
            b = next(right, None)
            if b is not None:
                yield b

    return propose
