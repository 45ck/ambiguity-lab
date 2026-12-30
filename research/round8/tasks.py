"""Private interfaces for the verifier. Induction receives anonymous tokens and replies only."""

from dataclasses import dataclass
from itertools import product
from random import Random
from typing import Callable


@dataclass(frozen=True)
class Task:
    width: int
    read: Callable
    draw: Callable
    demos: tuple = ()


def separated(w):
    parts = [()]
    for a in w:
        if a == 2:
            parts.append(())
        else:
            parts[-1] += (a,)
    return parts


def linked(directions, substitutions=None, exception=False):
    def build(x):
        fields = []
        for i, d in enumerate(directions):
            f = x[::-1] if d else x
            fields.append(tuple(substitutions[i][k] for k in f) if substitutions else f)
        return fields[0] + sum(((2,) + part for part in fields[1:]), ())

    def read(w):
        pieces = separated(w)
        if len(pieces) != len(directions):
            return False
        # The first field is unchanged in the fixtures.
        if exception and len(w) >= 15:
            return pieces[0] == pieces[1][::-1]
        return w == build(pieces[0])

    def draw(rng, n):
        x = tuple(rng.randrange(2) for _ in range((n + 1) // len(directions) - 1))
        if exception and 2 * len(x) + 1 >= 15:
            return x + (2,) + x[::-1]
        return build(x)

    demos = tuple(build((k,)) for k in (0, 1)) if len(directions) > 2 else ()
    return Task(3, read, draw, demos)


def nesting():
    def read(w):
        return (
            w.count(4) == 1
            and all(a < 2 for a in w[: w.index(4)])
            and w[w.index(4) + 1 :] == tuple(a + 2 for a in reversed(w[: w.index(4)]))
        )

    def draw(rng, n):
        x = tuple(rng.randrange(2) for _ in range((n - 1) // 2))
        return x + (4,) + tuple(a + 2 for a in x[::-1])

    return Task(5, read, draw)


def edge():
    return Task(
        3,
        lambda w: w[0] == 0 and w[-1] == 1,
        lambda rng, n: (0,) + tuple(rng.randrange(3) for _ in range(n - 2)) + (1,),
    )


def controls():
    return {
        "copy": linked((0, 0)),
        "mirror": linked((0, 1)),
        "three": linked((0, 0, 1)),
        "permuted": linked((0, 1, 0), ((0, 1), (1, 0), (1, 0))),
        "nest": nesting(),
        "edge": edge(),
        "late": linked((0, 0), exception=True),
    }


def panel(task, seed, low, high, pairs, uniform=0):
    """Balance positives against single edits. Count rejected proposals as evaluation work."""
    rng = Random(seed)
    answers = {}

    def read(w):
        if w not in answers:
            answers[w] = task.read(w)
        return answers[w]

    seen = set()
    cases = []
    for _ in range(20000):
        w = task.draw(rng, rng.randint(low, high))
        if w in seen or not low <= len(w) <= high or not read(w):
            continue
        choices = [(j, k) for j, a in enumerate(w) for k in range(task.width) if k != a]
        rng.shuffle(choices)
        for j, k in choices:
            v = w[:j] + (k,) + w[j + 1 :]
            if v not in seen and not read(v):
                cases.extend([(w, True), (v, False)])
                seen.update([w, v])
                break
        if len(cases) == 2 * pairs:
            break
    if len(cases) != 2 * pairs:
        raise AssertionError(f"insufficient valid pairs {len(cases) // 2} of {pairs}")
    randoms = []
    while len(randoms) < uniform:
        w = tuple(rng.randrange(task.width) for _ in range(rng.randint(low, high)))
        if w not in seen:
            randoms.append((w, read(w)))
            seen.add(w)
    return cases, randoms, {"queries": len(answers), "actions": sum(map(len, answers))}


def starting(width):
    for n in range(1, 4):
        yield from product(range(width), repeat=n)
