"""Build finite counterexamples to two readings of a quantified sentence."""

from itertools import product


def readings(edges, people, items):
    distributed = all(any((p, i) in edges for i in items) for p in people)
    shared = any(all((p, i) in edges for p in people) for i in items)
    return distributed, shared


def contrast(n=2, m=2):
    """Exhaust all review relations. Return a smallest distinguishing input."""
    if type(n) is not int or type(m) is not int or min(n, m) < 1 or n*m > 16:
        raise ValueError("use positive counts with at most 16 reviewer-paper pairs")
    people, items = range(n), range(m)
    pairs = list(product(people, items))
    counts = dict(neither=0, both=0, distributed_only=0, shared_only=0)
    example = None
    for mask in range(1 << len(pairs)):
        edges = [pair for j, pair in enumerate(pairs) if mask & (1 << j)]
        a, b = readings(edges, people, items)
        counts[("neither", "shared_only", "distributed_only", "both")[2*a+b]] += 1
        if a != b and (example is None or len(edges) < len(example)):
            example = edges
    return dict(sentence="Every reviewer read a paper.",
                distributed="Each reviewer read at least one paper, possibly different papers.",
                shared="There is a paper every reviewer read.",
                reviewers=n, papers=m, counts=counts,
                smallest_difference=None if example is None else
                [{"reviewer": p+1, "paper": i+1} for p, i in example])
