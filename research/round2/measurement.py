"""Design and stress-test an exact policy for signs of sampled oscillators."""

from collections import defaultdict
from fractions import Fraction as F
from functools import lru_cache
from itertools import product

from ambiguity_lab import Problem


# x(t) = A cos(pi*k*t/2), with A positive. Use integer time ticks t = j/2.
SIGNS = (1, 1, 0, -1, -1, -1, 0, 1)
COST = {1: 3, 2: 1, 3: 1}
KS = (1, 2, 3, 4)


def sign(k, tick):
    return SIGNS[(k * tick) % len(SIGNS)]


def noiseless(extra=False, remedy=False):
    qs = {str(t): c for t, c in COST.items()}
    qs["amplitude"] = 1
    if remedy:
        qs["quarter"] = 2
    rows = []
    for k, a in product(KS + ((7,) if extra else ()), (1, 2)):
        ans = {str(t): str(sign(k, t)) for t in COST}
        if remedy:
            # cos(pi*k/8) is positive for 1,2,3, zero at 4, negative at 7.
            ans["quarter"] = str((k < 4) - (k > 4))
        rows.append(dict(id=f"k{k}a{a}", answers=dict(ans, amplitude=str(a)),
                         actions=["slow" if k <= 2 else "fast"]))
    lab = Problem(dict(questions=qs, worlds=rows))
    out = {}
    for goal in ("action", "identity"):
        tree = lab.solve(goal=goal)
        out[goal] = dict(expected=None if tree.expected is None else str(tree.expected),
                         first=tree.question, worst=tree.worst, conflict=list(tree.obstruction))
    return out


def likelihood(k, t, reply, noise):
    return 1 - noise if sign(k, t) == reply else noise / 2


def design(horizon, noise=F(1, 10), price=F(1, 100), abstain=F(1, 5), fixed=False):
    """At most horizon samples. A leaf stores P(slow) for scoring even on abstention."""
    if type(horizon) is not int or not 0 <= horizon <= 5 or not 0 < noise < 1:
        raise ValueError("expected 0 to 5 samples and noise strictly between 0 and 1")
    if not 0 <= abstain <= 1 or price < 0:
        raise ValueError("invalid abstention loss or price")

    @lru_cache(None)
    def visit(prior, left):
        p = sum(w for w, k in zip(prior, KS) if k <= 2)
        loss, action = min((1-p, "slow"), (p, "fast"), (abstain, "abstain"))
        best = (loss, (action, p))
        if left:
            for t in ([1] if fixed else COST):
                risk = price * COST[t]
                branches = {}
                for y in (-1, 0, 1):
                    raw = tuple(w * likelihood(k, t, y, noise) for k, w in zip(KS, prior))
                    mass = sum(raw)
                    child, branches[y] = visit(tuple(w / mass for w in raw), left - 1)
                    risk += mass * child
                if risk < best[0]:
                    best = risk, (t, branches)
        return best

    return visit((F(1, len(KS)),) * len(KS), horizon)


def score(policy, true_ks=KS, noise=F(1, 10), persistent=False, price=F(1, 100),
          abstain=F(1, 5)):
    """Forward enumeration independent of the planner's posterior updates."""
    stats = defaultdict(F, samples=F(0), cost=F(0))
    calibration = defaultdict(lambda: [F(0), F(0)])

    def walk(tree, k, mass, seen):
        t, node = tree
        if isinstance(t, str):
            truth = k <= 2
            stats["wrong"] += mass * (t != "abstain" and (t == "slow") != truth)
            stats["abstain"] += mass * (t == "abstain")
            stats["brier"] += mass * (node - truth) ** 2
            calibration[node][0] += mass
            calibration[node][1] += mass * truth
            return
        stats["cost"] += mass * COST[t]
        stats["samples"] += mass
        if persistent and t in seen:
            walk(node[seen[t]], k, mass, seen)
        else:
            for y, child in node.items():
                walk(child, k, mass * likelihood(k, t, y, noise), {**seen, t: y})

    for k in true_ks:
        walk(policy, k, F(1, len(true_ks)), {})
    stats["calibration_gap"] = sum(abs(mass * p - hits) for p, (mass, hits) in calibration.items())
    stats["loss"] = stats["wrong"] + price * stats["cost"] + abstain * stats["abstain"]
    return dict(stats)


def measurements():
    results = {}
    for h in range(6):
        for fixed in (False, True):
            risk, plan = design(h, fixed=fixed)
            metrics = score(plan)
            if risk != metrics["loss"]:
                raise ArithmeticError("forward score disagrees with backwards optimisation")
            results[("single_sensor_" if fixed else "adaptive_") + str(h)] = dict(
                first=plan[0], **{k: str(v) for k, v in metrics.items()})
    _, plan = design(5)
    for name, options in (("persistent", dict(persistent=True)), ("higher_noise", dict(noise=F(1, 4))),
                          ("new_frequency", dict(true_ks=KS + (7,))), ("only_new", dict(true_ks=(7,)))):
        results[name] = {k: str(v) for k, v in score(plan, **options).items()}
    return dict(exact=noiseless(), expanded=noiseless(True), new_sensor=noiseless(True, True),
                noisy=results)
