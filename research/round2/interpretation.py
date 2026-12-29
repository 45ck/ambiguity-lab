"""Exhaustive views and finite countermodels for competing interpretations."""

from collections import Counter
from itertools import combinations, product


def partitions(n):
    """Restricted growth strings enumerate unlabeled partitions once each."""
    if n == 0:
        yield ()
    else:
        for p in partitions(n - 1):
            for digit in range(max(p, default=-1) + 2):
                yield (*p, digit)


def settle(keys, labels, train, observed):
    choices = {labels[j] for j in train if keys[j] == observed}
    if not choices:
        return "unknown"
    if len(choices) > 1:
        return "open"
    return choices.pop()


def perspectives():
    ids = range(4)
    views = list(partitions(len(ids)))
    totals = Counter()
    cases = Counter()
    for x, y in product(views, repeat=2):
        joint = list(zip(x, y))
        for target in product((0, 1), repeat=len(ids)):
            predict = lambda v: [settle(v, target, ids, k) for k in v]
            a, b, c = map(predict, (x, y, joint))
            totals.update(models=1, redundant=x == y,
                          both_needed="open" in a and "open" in b and "open" not in c,
                          resolves_all="open" not in c)
            for i in ids:
                totals.update(trials=1, single_a=a[i] == target[i], single_b=b[i] == target[i],
                              joint=c[i] == target[i], lost=a[i] != "open" and a[i] != c[i])
                # A known world is missing from the observer's training table.
                train = [j for j in ids if j != i]
                ax, by, combined = [settle(v, target, train, v[i]) for v in (x, y, joint)]
                cases.update(omitted_trials=1, omitted_false=combined == 1-target[i],
                             omitted_unknown=combined == "unknown",
                             both_same_wrong=ax == by == 1-target[i])
            # Fit to misjoined records, then look up a correctly paired observation.
            for i, j in combinations(ids, 2):
                wrong = list(joint)
                wrong[i], wrong[j] = (x[i], y[j]), (x[j], y[i])
                for k in ids:
                    choice = settle(wrong, target, ids, joint[k])
                    cases.update(swap_trials=1, swap_false=choice == 1-target[k],
                                 swap_unknown=choice == "unknown", swap_open=choice == "open")
    return dict(partitions=len(views), aligned=totals, stress=cases,
                witness=dict(x=[0, 0, 1, 1], y=[0, 0, 0, 1], target=[1, 0, 0, 1],
                             omitted_index=0))


def constructions():
    # Propositional atoms describe a finite scene. The list defines tie order.
    return {
        "negation": ("All reviewers did not sign.", ["A signed", "B signed"],
                     ["neither signed", "at least one did not sign"],
                     lambda a, b: (not (a or b), not (a and b))),
        "collective": ("The two workers lifted the box.", ["together", "A alone", "B alone"],
                       ["they lifted it jointly", "each lifted it individually"],
                       lambda t, a, b: (t, a and b)),
        "attachment": ("I saw the hiker with binoculars.", ["I used them", "hiker carried them"],
                       ["instrument of seeing", "possession by hiker"], lambda a, b: (a, b)),
        "reference": ("Sam told Lee they had won.", ["Sam won", "Lee won"],
                      ["Sam won", "Lee won"], lambda a, b: (a, b)),
        "time": ("Include submissions up to noon.", ["minutes from noon"],
                 ["time < 0", "time <= 0"], lambda t: (t < 0, t <= 0)),
        "units": ("The file is under one megabyte.", ["bytes"],
                  ["bytes < 1000000", "bytes < 1048576"], lambda n: (n < 1000000, n < 1048576)),
        "scope": ("Each reader read a paper.", ["AX", "AY", "BX", "BY"],
                  ["each read some paper", "one paper read by both"],
                  lambda a, b, c, d: ((a or b) and (c or d), (a and c) or (b and d))),
    }


def contrasts():
    numeric = {"time": [(-1,), (0,), (1,)],
               "units": [(999999,), (1000000,), (1048575,), (1048576,)]}
    out = {}
    for family, (sentence, fields, readings, evaluate) in constructions().items():
        if family in numeric:
            rows = numeric[family]
        else:
            rows = sorted(product((False, True), repeat=len(fields)), key=sum)
        outcomes = Counter()
        examples = {}
        for row in rows:
            pair = "".join(str(int(b)) for b in evaluate(*row))
            outcomes[pair] += 1
            examples.setdefault("control" if pair[0] == pair[1] else "separating",
                                dict(scene=dict(zip(fields, row)), truth=pair))
        out[family] = dict(sentence=sentence, readings=readings, counts=outcomes, **examples)
    return out
