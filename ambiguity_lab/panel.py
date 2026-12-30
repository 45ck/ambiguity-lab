"""Independent trial design for the three-control demo systems."""

from itertools import chain, product
from random import Random

WIDTH = 3
DEPTH = 10


def samples(length, seed, random_count):
    rng = Random(seed)
    randoms = [tuple(rng.randrange(WIDTH) for _ in range(length)) for _ in range(random_count)]
    patterns = sorted(
        {(block * length)[:length] for n in (1, 2, 3) for block in product(range(WIDTH), repeat=n)}
    )
    rng.shuffle(patterns)
    return randoms, patterns


def checks(history):
    randoms, patterns = samples(DEPTH, 3912, 128)
    seen = {tuple(q["sequence"]) for q in history["trace"]}
    chosen = []
    for w in randoms:
        if w not in seen:
            chosen.append(w)
            seen.add(w)
        if len(chosen) == 12:
            break

    for w in chain(patterns, randoms, product(range(WIDTH), repeat=DEPTH)):
        if w not in seen:
            chosen.append(w)
            seen.add(w)
        if len(chosen) == 24:
            break
    if len(chosen) != 24:
        raise AssertionError("insufficient validation supply")
    return chosen
