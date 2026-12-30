"""Select a measurement strategy and update only after seeing its own result."""

import json
import sys
from collections import Counter, deque
from pathlib import Path
from random import Random

from ambiguity_lab.induction import fit, predict

from . import sources


class Learner:
    """Each assessment buys one strategy's observations, including exploration."""

    def __init__(self, estimates, mode):
        if mode not in ("frozen", "cumulative", "recent"):
            raise ValueError("unknown feedback mode")
        self.base = estimates
        self.history = {k: deque(maxlen=48 if mode == "recent" else None) for k in estimates}
        self.sums = Counter()
        self.mode = mode
        self.step = 0

    def choose(self):
        if self.mode != "frozen" and self.step % 16 == 15:
            return sorted(self.base)[(self.step // 16) % len(self.base)]

        def estimate(k):
            mass = 8
            return ((self.base[k] * mass + self.sums[k]) / (mass + len(self.history[k])), k)

        return min(self.base, key=estimate)

    def update(self, chosen, loss):
        self.step += 1
        if self.mode == "frozen":
            return
        d = self.history[chosen]
        if len(d) == d.maxlen:
            self.sums[chosen] -= d[0]
        d.append(loss)
        self.sums[chosen] += loss


def replay(n, estimates, read, mode):
    learner = Learner(estimates, mode)
    result = Counter()
    for i in range(n):
        choice = learner.choose()
        reads, wrong = read(i, choice)
        cost = reads + 20 * wrong
        result.update(
            {
                choice: 1,
                "total": cost,
                "errors": wrong,
                "reads": reads,
                "early" if i < n // 2 else "late": cost,
            }
        )
        learner.update(choice, cost)
    return dict(result)


MODES = ("frozen", "cumulative", "recent")


def simulation():
    result = {}
    for shift in (False, True):
        totals = {mode: Counter() for mode in MODES}
        wins = Counter()
        for seed in range(100):
            rng = Random(311 + seed)
            trials = [(rng.randrange(100), rng.randrange(100)) for i in range(1200)]

            def observe(i, choice, shift=shift, trials=trials):
                reverse = shift and i >= 600
                second = choice == "B"
                return 1, int(trials[i][int(second)] < (5 if second == reverse else 35))

            for mode in MODES:
                scores = replay(1200, {"A": 2, "B": 8}, observe, mode)
                totals[mode].update(scores)
                if mode == "frozen":
                    fixed = scores["total"]
                wins[mode] += int(scores["total"] < fixed)
        result["switched" if shift else "stationary"] = {
            "seeds": 100,
            "per_seed": 1200,
            "totals": totals,
            "wins_over_frozen": wins,
        }
    return result


def field(folder):
    result = {}
    for domain, source in (("phone", sources.motion), ("handwriting", sources.pen)):
        fields, ((x, y), (new, truth)) = source(folder)
        models = {}
        estimates = {}
        for cap in (2, 4):
            for family in ("single", "median"):
                f = fit(x, y, fields, family, cap, 20)
                name = f"{cap}_{family}"
                models[name] = f["tree"]
                estimates[name] = f["train_total"] / len(y)

        def observe(i, choice, models=models, new=new, fields=fields, truth=truth):
            action, used = predict(models[choice], lambda key: new[i, fields.index(key)])
            return len(used), int(action != truth[i])

        result[domain] = {mode: replay(len(new), estimates, observe, mode) for mode in MODES}
    return result


if __name__ == "__main__":
    print(json.dumps(field(Path(sys.argv[1])), indent=2, sort_keys=True))
