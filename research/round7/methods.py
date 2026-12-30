"""Fit a program that orders future experiments. Target components are absent here."""

from collections import defaultdict, deque
from itertools import permutations, product
from random import Random

from ambiguity_lab.methods import adaptive, programs
from ambiguity_lab.progression import explore, predict_sequence

from .controls import fan

WIDTH = 3
DEPTH = 10
CAP = 96
FIXED = (((), (0,), ()), ((), (0, 1), ()), ((), (0,), (1,)))


def buffer(size):
    """A capacity-limited FIFO. The visible bit indicates whether the queue was full at inspection."""

    def read(word):
        values = deque(maxlen=size)
        for symbol in word:
            if symbol == 0:
                values.append(1)
            if symbol == 1:
                values.clear()
        return str(int(len(values) == size)) if symbol == 2 else "-"

    return read


def pattern(task):
    """Feedback on whether a particular ordered event has just occurred."""
    return lambda word: str(int(word[-len(task) :] == task))


def test_words(seed):
    """A separate measurement distribution. No training calls longer than ten."""
    rng = Random(seed)
    random_words = [tuple(rng.randrange(3) for _ in range(13)) for _ in range(243)]
    # Periodic and change-point traces are analysed separately from random traffic.
    structured = set()
    for width in (1, 2, 3):
        for block in product(range(3), repeat=width):
            structured.add((block * 13)[:13])
    for a, b in permutations(range(3), 2):
        for split in range(1, 13):
            structured.add((a,) * split + (b,) * (13 - split))
    return {"random": random_words, "structured": sorted(structured)}


def sources():
    return {
        "fan3": fan(3),
        "fan4": fan(4),
        "fill3": buffer(3),
        "fill4": buffer(4),
        "events": pattern((0, 1, 0, 1)),
        "edge": pattern((0, 1, 1, 2)),
        "hold": pattern((2, 0, 0, 0, 2)),
    }


def synthesis():
    origins = defaultdict(list)
    cost = {"queries": 0, "actions": 0}
    for name, read in sources().items():
        study = explore(WIDTH, read, budget=400, depth=8)
        for key in cost:
            cost[key] += study[key]
        for row in study["refinements"]:
            seq = tuple(row["sequence"])
            for script in programs(seq):
                origin = {"source": name, "sequence": list(seq)}
                if origin not in origins[script]:
                    origins[script].append(origin)
    return dict(sorted(origins.items())), cost


def fit(*, challenge=True):
    candidates, cost = synthesis()
    validation = [fan(5), buffer(5), pattern((1, 2, 1, 2, 1, 2)), pattern((2, 1, 1, 1, 0)), fan(0)]
    # Every experiment and output from this training population is reusable.
    # Count calls both without caching and with a shared source response cache.
    caches = [{} for _ in validation]
    calls = {"queries": 0, "actions": 0}

    def instrument(i):
        def read(w):
            if w not in caches[i]:
                caches[i][w] = validation[i](w)
            return caches[i][w]

        return read

    pool = list(candidates)
    # One of each fixed strategy can be retained even if never rediscovered.
    for rule in FIXED:
        if rule not in pool:
            pool.append(rule)
    words = test_words(1201)
    test = words["random"] + words["structured"]

    if challenge:
        # In the initial trial rare events contributed almost no validation labels.
        # Add equal numbers of deliberately triggered examples to each task.
        triggers = [(1,) * 5, (0,) * 5 + (2,), (1, 2) * 3, (2, 1, 1, 1, 0), (2,)]
        rng = Random(812)
        panels = []
        for trigger in triggers:
            probes = set()
            while len(probes) < 48:
                prefix = tuple(rng.randrange(WIDTH) for _ in range(13 - len(trigger)))
                probes.add(prefix + trigger)
            panels.append(test + sorted(probes))
    else:
        panels = [test] * len(validation)

    def loss(rules):
        errors = 0
        for i in range(len(validation)):
            read = instrument(i)
            history = explore(
                WIDTH, read, budget=CAP, depth=DEPTH, proposals=adaptive(rules, WIDTH, DEPTH)
            )
            for key in calls:
                calls[key] += history[key]
            model = history["versions"][-1]["model"]
            errors += sum(predict_sequence(model, w) != read(w) for w in panels[i])
        return errors

    baseline = loss([])
    # Synthesize a portfolio by composing rules, admitting one at a time only
    # when it reduces validation errors. Record the entire search, including losses.
    trials = []

    def select(allowed):
        kept = []
        current = baseline
        for _ in range(3):
            scores = [(loss([pool[j] for j in kept + [i]]), i) for i in allowed if i not in kept]
            if not scores:
                break
            trials.append({"previous": kept.copy(), "scores": [list(pair) for pair in scores]})
            score, winner = min(scores)
            if score >= current:
                break
            current = score
            kept.append(winner)
        return {"ids": kept, "validation_errors": current}

    learned = select([i for i, x in enumerate(pool) if x in candidates])
    fixed = select([pool.index(x) for x in FIXED])
    # Same library, same number of slots. Break the connection between programme and credit.
    ids = [i for i, x in enumerate(pool) if x in candidates]
    random = Random(811)
    controls = []
    for _ in range(12):
        shuffled = ids.copy()
        random.shuffle(shuffled)
        mapping = dict(zip(ids, shuffled))
        controls.append([mapping[i] for i in learned["ids"]])
    return {
        "mining_cost": cost,
        "uncached_training": calls,
        "cached_validation": {
            "queries": sum(map(len, caches)),
            "actions": sum(sum(map(len, c)) for c in caches),
        },
        "cases": sum(map(len, panels)),
        "local_errors": baseline,
        "learned": learned,
        "fixed": fixed,
        "shuffled_ids": controls,
        "trials": trials,
        "programs": [
            {"code": [list(t) for t in rule], "parents": candidates.get(rule, [])} for rule in pool
        ],
    }


def restore(record, ids):
    return [tuple(tuple(part) for part in record["programs"][i]["code"]) for i in ids]
