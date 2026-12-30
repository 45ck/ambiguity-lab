"""Acquisition arms get no information about which task or panel they are scored on."""

from itertools import islice
from random import Random

from ambiguity_lab.invention import (
    choose,
    decision_tree,
    experiment,
    fallback,
    training_errors,
)
from ambiguity_lab.languages import compile_language, induce, order, recognizer, split
from ambiguity_lab.methods import adaptive
from ambiguity_lab.progression import explore, predict_sequence

from .tasks import starting

DEPTH = 10
CAP = 4
ARMS = ("start", "breadth", "fixed", "old_loops", "scrambled", "enum256", "enum4096", "invented")


def evaluate_fit(width, data):
    programs = induce(width, data.items())
    errors = training_errors(programs, data)
    k = choose(programs, errors)
    preds = {name: compile_language(m) for name, m in programs.items()}
    models = {name: preds[name] for name in ("literal", "adjacent", "grammar")}
    if "binding_0" in programs:
        models["joint"] = preds["binding_0"]
        m = programs["binding_0"]
        all_units = tuple(tuple(tuple(field) for field in unit) for unit in m["units"])
        bounded = recognizer(all_units, m["directions"])
        # Minimum unrolling depth that covers all positive acquisition examples.
        slots = [split(w, m["anchor"]) for w, y in data.items() if y]
        limit = next(k for k in range(17) if all(bounded(v, k) for v in slots))

        def unrolled(w):
            v = split(w, m["anchor"])
            return v is not None and bounded(v, limit)

        models["unrolled"] = unrolled
        fields = []
        for i, flip in enumerate(m["directions"]):
            units = [(tuple(u[i]),) for u in m["units"] if u[i]]
            fields.append(recognizer(units, (flip,)))

        def independent(w):
            slots = split(w, m["anchor"])
            return slots is not None and all(f((slot,)) for f, slot in zip(fields, slots))

        models["independent"] = independent
    models["training"] = preds[k]
    return models, programs, k


def fixed(width, initial):
    for w in sorted((w for w, y in initial.items() if y), key=order):
        for left in range(width):
            for right in range(width):
                yield (left,) + w + (right,)


def enumerate_rivals(width, data, limit):
    programs = induce(width, data.items())
    errors = training_errors(programs, data)
    candidates = islice((w for w in fallback(width, DEPTH) if w not in data), limit)
    options = {w: {} for w in candidates}
    return decision_tree(programs, errors, options)


def acquire(width, initial, read, arm, loops, *, seed=0, lengths=()):
    data = initial.copy()
    trace = []
    candidate_count = 0
    plans = []

    def ask(w):
        answer = read(w)
        data[w] = answer
        trace.append((w, answer))
        return answer

    if arm == "invented":
        run = experiment(width, data.items(), ask, budget=CAP, depth=DEPTH)
        plans = run["plans"]
        candidate_count = sum(p["candidate_count"] for p in plans)
    elif arm.startswith("enum"):
        limit = int(arm[4:])
        while len(trace) < CAP:
            plan = enumerate_rivals(width, data, limit)
            candidate_count += limit
            if plan is None:
                break
            node = plan["root"]
            while "word" in node and len(trace) < CAP:
                y = ask(tuple(node["word"]))
                node = node["yes" if y else "no"]
    elif arm == "scrambled":
        # The control gets the realised length schedule for free. Draw independent symbols.
        rng = Random(seed)
        for length in lengths:
            for _ in range(1000):
                w = tuple(rng.randrange(width) for _ in range(length))
                candidate_count += 1
                if w not in data:
                    ask(w)
                    break
    elif arm != "start":
        streams = {
            "breadth": fallback(width, DEPTH),
            "fixed": fixed(width, initial),
            "old_loops": adaptive(loops, width, DEPTH)(()),
        }
        for w in streams[arm]:
            if w not in data:
                candidate_count += 1
                ask(w)
            if len(trace) >= CAP:
                break
    return trace, candidate_count, plans


def prior(width, initial, read, loops):
    """The previous state learner receives its own query budget, including refit costs."""

    def feedback(w):
        return "y" if read(w) else "n"

    def schedule(failures):
        yield from initial
        yield from adaptive(loops, width, DEPTH)(failures)

    session = explore(width, feedback, budget=len(initial) + CAP, depth=DEPTH, proposals=schedule)
    model = session["versions"][-1]["model"]
    return lambda w: predict_sequence(model, w) == "y", session


def fit(width, demos, read, loops, seed):
    initial = {w: read(w) for w in starting(width)}
    for w in demos:
        initial[w] = read(w)
    if any(not initial[w] for w in demos):
        raise ValueError("incorrect demonstration")
    invented = acquire(width, initial, read, "invented", loops)
    lengths = [len(w) for w, _ in invented[0]]
    models = {}
    records = {}
    union = set(initial)
    cache = {}
    action_limit = sum(lengths)
    query_limit = len(lengths)
    for arm in ARMS:
        trace, cost, plans = (
            invented
            if arm == "invented"
            else acquire(width, initial, read, arm, loops, seed=seed, lengths=lengths)
        )
        if len(trace) > CAP or len(dict(trace)) != len(trace) or set(initial) & set(dict(trace)):
            raise AssertionError("invalid experimental budget")
        union.update(dict(trace))

        def fitted(n, trace=trace):
            key = tuple(trace[:n])
            if key not in cache:
                cache[key] = evaluate_fit(width, {**initial, **dict(key)})
            return cache[key]

        voters, programs, k = fitted(len(trace))
        cut = 0
        spend = 0
        for w, _ in trace:
            if spend + len(w) > action_limit:
                break
            cut += 1
            spend += len(w)
        models[arm] = {
            **voters,
            "same_actions": fitted(cut)[0]["training"],
            "same_queries": fitted(query_limit)[0]["training"],
        }
        records[arm] = {
            "new": [[list(w), y] for w, y in trace],
            "actions": sum(len(w) for w, _ in trace),
            "questions": len(trace),
            "candidates": cost,
            "selected": k,
            "cutoff": cut,
        }
        if arm == "invented":
            records[arm]["plans"] = plans
            records[arm]["programs"] = programs
    previous, h = prior(width, initial, read, loops)
    records["previous"] = {
        "questions": h["queries"],
        "actions": h["actions"],
        "pending": bool(h["pending"]),
    }
    return (
        models,
        records,
        previous,
        {
            "initial": len(initial),
            "initial_actions": sum(map(len, initial)),
            "all_arm_queries": len(union),
            "all_arm_actions": sum(map(len, union)),
        },
    )
