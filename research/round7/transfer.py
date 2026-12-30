"""Run the frozen procedures against unseen component families with relabelled inputs."""

from itertools import permutations

from ambiguity_lab.components import COMPONENTS
from ambiguity_lab.methods import adaptive
from ambiguity_lab.progression import explore, predict_sequence, separating_tests

from .methods import CAP, DEPTH, FIXED, WIDTH, restore, test_words


def audit(model, read):
    """Check state contrasts against fresh calls and delete each test from the signatures."""
    states = model["states"]
    drops = []
    for i in range(len(model["tests"])):
        unique = {tuple(s["signature"][:i] + s["signature"][i + 1 :]) for s in states}
        drops.append(len(states) - len(unique))
    confirmed = 0
    tests = separating_tests(model)
    for pair in tests:
        t = pair["test"]
        if t is None:
            continue
        words = [tuple(states[i]["access"] + t) for i in pair["states"]]
        actual = [read(w) for w in words]
        confirmed += int(
            actual[0] != actual[1] and actual == [predict_sequence(model, w) for w in words]
        )
    return {"pairs": len(tests), "confirmed": confirmed, "merged_on_drop": drops}


def plans(record):
    return {
        "breadth": None,
        "local": [],
        "fixed": restore(record, record["fixed"]["ids"]),
        "all_fixed": FIXED,
        "transfer": restore(record, record["learned"]["ids"]),
        **{f"shuffle_{i}": restore(record, ids) for i, ids in enumerate(record["shuffled_ids"])},
    }


def snapshot(history, actions):
    """Last complete model available before spending more than the common budget."""
    queries = 0
    for row in history["trace"]:
        actions -= len(row["sequence"])
        if actions < 0:
            break
        queries += 1
    return [v["model"] for v in history["versions"] if v["queries"] <= queries][-1]


def fit_one(read, rules, cap):
    choose = rules if rules is None or callable(rules) else adaptive(rules, WIDTH, DEPTH)
    return explore(WIDTH, read, budget=cap, depth=DEPTH, proposals=choose)


def trial(component, order, candidates, allowance, memo, words):
    def fresh(word):
        return component(tuple(order[i] for i in word))

    def read(word):
        if len(word) > DEPTH:
            raise AssertionError("evaluation leak")
        return memo(tuple(order[i] for i in word))

    sessions = {name: fit_one(read, rules, CAP) for name, rules in candidates.items()}
    common = min(h["actions"] for h in sessions.values())
    # Bonus no-training baseline can spend the amortised cost of the method search.
    sessions["breadth_plus_training"] = fit_one(read, None, CAP + allowance)

    # The evaluator has not sent the learner a single label from the longer sequences.
    inverse = [order.index(i) for i in range(WIDTH)]
    panels = {
        k: [(tuple(inverse[a] for a in w), memo(w)) for w in group] for k, group in words.items()
    }

    def errors(model):
        return [
            sum(predict_sequence(model, w) != y for w, y in samples) for samples in panels.values()
        ]

    rows = {}
    for name, h in sessions.items():
        versions = h["versions"]
        model = versions[-1]["model"]
        row = {
            "queries": h["queries"],
            "actions": h["actions"],
            "states": len(model["states"]),
            "unresolved": h["observed_errors"],
            "interrupted": h["pending"] is not None,
            "status": h["status"],
            "errors": errors(model),
            "equal_actions": errors(snapshot(h, common)),
            "one_test": errors(versions[min(1, len(versions) - 1)]["model"]),
            **audit(model, fresh),
        }
        rows[name] = row
    chosen = sessions["revised" if "revised" in sessions else "transfer"]
    item = {
        "order": list(order),
        "cutoff": common,
        "initial": errors(chosen["versions"][0]["model"]),
        "methods": rows,
    }
    if order == tuple(range(WIDTH)):
        item["trace"] = chosen
        item["progress"] = [errors(v["model"]) for v in chosen["versions"]]
    return item


def totals(runs, name):
    items = [r["methods"][name] for r in runs]
    result = {
        k: sum(i[k] for i in items)
        for k in ("actions", "queries", "unresolved", "interrupted", "pairs", "confirmed")
    }
    for k in ("errors", "equal_actions", "one_test"):
        result[k] = [sum(c) for c in zip(*(i[k] for i in items))]
    for k, key in [
        ("vs_initial", None),
        ("vs_breadth", "breadth"),
        ("vs_fixed", "fixed"),
        ("vs_local", "local"),
    ]:
        baseline = [sum(r["methods"][key]["errors"] if key else r["initial"]) for r in runs]
        diffs = [sum(i["errors"]) - e for i, e in zip(items, baseline)]
        result[k] = [
            sum(d < 0 for d in diffs),
            sum(d == 0 for d in diffs),
            sum(d > 0 for d in diffs),
        ]
    return result


def run(record, *, components=None, policies=None, seed=7777, additional=0):
    components = COMPONENTS if components is None else components
    words = test_words(seed)
    if any(len(w) <= DEPTH for seqs in words.values() for w in seqs):
        raise AssertionError("overlapping lengths")
    orders = list(permutations(range(WIDTH)))
    tasks = len(orders) * len(components)
    overhead = record["mining_cost"]["queries"] + record["cached_validation"]["queries"]
    overhead += additional
    candidates = plans(record) if policies is None else policies
    studies = {}
    repeats = {}
    for key, component in components.items():
        answers = {}

        def memo(word, component=component, answers=answers):
            if word not in answers:
                a = component(word)
                b = component(word)
                if a != b:
                    raise ValueError("nonrepeatable oracle")
                answers[word] = a
            return answers[word]

        studies[key] = [
            trial(component, o, candidates, overhead // tasks, memo, words) for o in orders
        ]
        repeats[key] = len(answers)
    runs = [r for group in studies.values() for r in group]
    return {
        "tasks": tasks,
        "cases_per_task": {k: len(v) for k, v in words.items()},
        "training_queries": overhead,
        "retested_words": repeats,
        "initial": [sum(c) for c in zip(*(r["initial"] for r in runs))],
        "totals": {name: totals(runs, name) for name in runs[0]["methods"]},
        "studies": studies,
    }
