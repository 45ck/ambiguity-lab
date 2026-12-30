"""Recreate the synthetic motivating contrast with a state-independent observation API."""

from itertools import product

from ambiguity_lab.progression import explore, predict_sequence, separating_tests


def fan(delay=None):
    def read(word):
        power = False
        count = 0
        for a in word:
            count = count + 1 if a == 1 else 0
            if a != 1 or delay == 0:
                power = a == 2
            if delay and count >= delay:
                power = True
        return str(int(power))

    return read


def run():
    out = {}
    for name, delay in (
        ("no_memory", 0),
        ("retained", None),
        ("delayed", 4),
        ("beyond_horizon", 9),
    ):
        machine = fan(delay)
        history = explore(3, machine, budget=200, depth=6)
        versions = history["versions"]
        final = versions[-1]["model"]
        tests = separating_tests(final)
        if any(t["test"] is None for t in tests):
            raise AssertionError("redundant discovered states")
        mistakes = [0 for _ in versions]
        n = 0
        for size in (8, 9):
            for word in product(range(3), repeat=size):
                y = machine(word)
                n += 1
                for i, v in enumerate(versions):
                    mistakes[i] += int(predict_sequence(v["model"], word) != y)
        out[name] = {
            "versions": versions,
            "changes": history["refinements"],
            "shortest_tests": tests,
            "errors": mistakes,
            "cases": n,
            "training_queries": history["queries"],
            "unresolved": history["observed_errors"],
            "status": history["status"],
        }
    return out
