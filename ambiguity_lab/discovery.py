"""Generate physical settings from a finite response model, with no supplied test menu."""

from functools import lru_cache
from itertools import product
from math import comb, prod

from .core import Limit, label, positive, require


def _integer(x):
    return type(x) is int and x.bit_length() <= 128


def _vector(at, axes):
    require(
        isinstance(at, dict) and at.keys() == axes.keys() and all(map(_integer, at.values())),
        "a setting must specify every axis with integer values",
    )
    return tuple(at[a] for a in axes)


def _program(expr, axes, depth=0):
    """Closed integer expression grammar, no dynamic execution or external functions."""
    require(depth <= 24, "expression is too deep")
    if _integer(expr):
        return lambda point: expr
    if isinstance(expr, str):
        require(expr in axes, "unknown axis")
        j = tuple(axes).index(expr)
        return lambda point: point[j]
    require(isinstance(expr, list) and 2 <= len(expr) <= 4 and label(expr[0]), "invalid expression")
    op = expr[0]
    require(
        op in ("+", "-", "*", "//", "%", "<", "==", "min", "max", "abs", "if"), "unknown operation"
    )
    require(len(expr) == {"abs": 2, "if": 4}.get(op, 3), "wrong arity")
    fs = [_program(e, axes, depth + 1) for e in expr[1:]]

    def evaluate(point):
        a = fs[0](point)
        if op == "if":
            return fs[1 if a else 2](point)
        if op == "abs":
            return abs(a)
        b = fs[1](point)
        if op in ("//", "%"):
            require(b != 0, "zero divisor at a feasible setting")
        operations = {
            "+": lambda: a + b,
            "-": lambda: a - b,
            "*": lambda: a * b,
            "//": lambda: a // b,
            "%": lambda: a % b,
            "<": lambda: int(a < b),
            "==": lambda: int(a == b),
            "min": lambda: min(a, b),
            "max": lambda: max(a, b),
        }
        v = operations[op]()
        require(_integer(v), "expression exceeds integer bound")
        return v

    return evaluate


def _models(data, axes, evidence, quantum, challenge, audit, balance):
    if "worlds" in data:
        worlds = data["worlds"]
        require(
            isinstance(worlds, list) and 1 <= len(worlds) <= 64, "expected 1 to 64 explicit worlds"
        )
        rows = []
        seen = set()
        for w in worlds:
            keys = {"id", "response", "losses"}
            require(
                isinstance(w, dict)
                and keys <= w.keys() <= keys | {"weight"}
                and label(w["id"])
                and w["id"] not in seen
                and positive(w.get("weight", 1)),
                "invalid world",
            )
            loss = w["losses"]
            require(
                isinstance(loss, dict)
                and loss
                and all(label(k) and _integer(v) and v >= 0 for k, v in loss.items()),
                "expected nonnegative integer losses",
            )
            require(loss.keys() == worlds[0]["losses"].keys(), "different actions")
            seen.add(w["id"])
            rows.append((w, _program(w["response"], axes)))
        return rows, None
    spec = data["forecast"]
    require(
        isinstance(spec, dict)
        and set(spec)
        in (
            {"terms", "coefficients", "target", "mistake"},
            {"order", "coefficients", "target", "mistake"},
        )
        and positive(spec["mistake"]),
        "invalid forecast specification",
    )
    if "order" in spec:
        require(
            len(axes) == 1
            and next(iter(axes.values()))[0] >= 0
            and _integer(spec["order"])
            and 0 <= spec["order"] <= spec["order"] + challenge <= 9,
            "order needs one nonnegative axis and expanded order 0..9",
        )
        terms = list(range(spec["order"] + challenge + 1))
    else:
        terms = spec["terms"]
    bounds = spec["coefficients"]
    require(
        isinstance(terms, list)
        and 1 <= len(terms) <= 10
        and isinstance(bounds, list)
        and len(bounds) == 2
        and all(map(_integer, bounds))
        and bounds[0] <= bounds[1],
        "expected terms and an inclusive coefficient range",
    )
    target = _vector(spec["target"], axes)
    require(target not in evidence, "the forecast target cannot be observed")
    if (bounds[1] - bounds[0] + 1) ** len(terms) > 10000:
        raise Limit("too many coefficient vectors")
    if "order" in spec:
        require(target[0] >= 0, "target must be nonnegative")
        fs = [lambda p, k=k: comb(p[0], k) for k in terms]
        require(
            not challenge or bounds[0] <= 0 <= bounds[1],
            "challenge requires zero as an allowed coefficient",
        )
    else:
        fs = [_program(term, axes) for term in terms]

    @lru_cache(None)
    def features(point):
        return tuple(f(point) for f in fs)

    rows = []
    for vector in product(range(bounds[0], bounds[1] + 1), repeat=len(fs)):

        def response(point, v=vector):
            value = sum(c * f for c, f in zip(v, features(point)))
            require(_integer(value), "forecast exceeds integer bound")
            return value

        if any(response(p) // quantum * quantum != r for p, r in evidence.items()):
            continue
        row = {"id": ",".join(map(str, vector)), "target": str(response(target))}
        rows.append((row, response))
        if len(rows) > 64:
            raise Limit("more than 64 hypotheses survive. Add observations or narrow the family")
    if audit:
        for row, _ in rows:
            coeff = [int(k) for k in row["id"].split(",")]
            row["target"] = "outside" if any(coeff[spec["order"] + 1 :]) else "inside"
            if balance and row["target"] == "inside":
                odds = (bounds[1] - bounds[0] + 1) ** challenge - 1
                require(odds > 0, "no outside family to balance")
                row["weight"] = odds
        labels = ["inside", "outside"]
    else:
        labels = sorted({row["target"] for row, _ in rows}, key=int)
    for row, _ in rows:
        row["losses"] = {a: 0 if a == row["target"] else spec["mistake"] for a in labels}
    return rows, target


def partition(values):
    """Canonical labels for equalities among readings."""
    seen = {}
    return tuple(seen.setdefault(v, len(seen)) for v in values)


def synthesize(data, given=None, *, challenge=0, audit=False, balance=False):
    """Compile only the cheapest representative of each deterministic partition."""
    require(
        isinstance(data, dict)
        and {"axes"} <= data.keys() <= {"axes", "base", "quantum", "worlds", "forecast", "priors"}
        and (("worlds" in data) != ("forecast" in data)),
        "expected axes and either worlds or forecast",
    )
    require(
        _integer(challenge)
        and challenge >= 0
        and (
            challenge == 0
            or (isinstance(data.get("forecast"), dict) and "order" in data["forecast"])
        ),
        "challenge is available only for order-based forecasts",
    )
    require(
        type(audit) is bool and (not audit or challenge > 0), "audit requires a positive challenge"
    )
    require(type(balance) is bool and (not balance or audit), "balance applies only to audit")
    base = data.get("base", 1)
    quantum = data.get("quantum", 1)
    axes = data["axes"]
    require(
        positive(quantum)
        and _integer(base)
        and base >= 0
        and isinstance(axes, dict)
        and 1 <= len(axes) <= 8
        and all(map(label, axes)),
        "invalid axes, base or quantum",
    )
    axes = dict(sorted(axes.items()))
    for spec in axes.values():
        require(
            isinstance(spec, list)
            and len(spec) == 3
            and all(map(_integer, spec))
            and spec[0] <= spec[1]
            and spec[2] >= 0,
            "axis needs [minimum, maximum, tick price]",
        )
    if prod(hi - lo + 1 for lo, hi, _ in axes.values()) > 4096:
        raise Limit("more than 4096 possible settings")
    given = [] if given is None else given
    require(isinstance(given, list), "expected an array of readings")
    evidence = {}
    for item in given:
        require(
            isinstance(item, dict) and set(item) == {"at", "reading"} and _integer(item["reading"]),
            "invalid observed reading",
        )
        point = _vector(item["at"], axes)
        require(
            point not in evidence
            and all(lo <= x <= hi for x, (lo, hi, _) in zip(point, axes.values())),
            "duplicate or infeasible setting",
        )
        evidence[point] = item["reading"]
    models, target = _models(data, axes, evidence, quantum, challenge, audit, balance)

    def measure(f, p):
        return f(p) // quantum * quantum

    priors = data.get("priors", {})
    require(
        isinstance(priors, dict)
        and "nominal" not in priors
        and len(priors) <= 7
        and ("forecast" not in data or not priors),
        "extra priors require explicit worlds, up to seven names other than nominal",
    )
    for name, weights in priors.items():
        require(
            label(name)
            and isinstance(weights, dict)
            and weights.keys() == {w["id"] for w, _ in models}
            and all(map(positive, weights.values())),
            "each prior needs positive weights for all worlds",
        )
    models = [(w, f) for w, f in models if all(measure(f, p) == v for p, v in evidence.items())]
    require(
        models, "no model fits the readings. Check the measurement or expand the hypothesis family"
    )
    worlds = [
        {"id": w["id"], "weight": w.get("weight", 1), "losses": w["losses"], "answers": {}}
        for w, _ in models
    ]
    groups = {}
    counts = {"examined": 0, "constant": 0, "informative": 0}
    for p in product(*(range(lo, hi + 1) for lo, hi, _ in axes.values())):
        if p == target or p in evidence:
            continue
        counts["examined"] += 1
        readings = tuple(measure(f, p) for _, f in models)
        if len(set(readings)) == 1:
            counts["constant"] += 1
            continue
        counts["informative"] += 1
        price = base + sum(abs(x) * cost for x, (_, _, cost) in zip(p, axes.values()))
        signature = partition(readings)
        option = (price, p, readings)
        if signature not in groups or option < groups[signature]:
            groups[signature] = option
    counts["partitions"] = len(groups)
    costs = {}
    probes = {}
    for j, (price, p, readings) in enumerate(sorted(groups.values())):
        q = f"q{j:04d}"
        costs[q] = price
        probes[q] = {"at": dict(zip(axes, p)), "price": price}
        for w, value in zip(worlds, readings):
            w["answers"][q] = str(value)
    return {
        "case": {"questions": costs, "worlds": worlds},
        "probes": probes,
        "counts": counts,
        "priors": {
            name: [weights[w["id"]] for w in worlds] for name, weights in sorted(priors.items())
        },
    }


def design(compiled, *, budget=None, depth=None, limit=100000):
    """Retain non-dominated policy vectors. Priors stay fixed over an entire tree."""
    from collections import defaultdict
    from fractions import Fraction as F

    case = compiled["case"]
    worlds, costs = case["worlds"], case["questions"]
    n = len(worlds)
    if depth is None:
        depth = n - 1
    if budget is None:
        budget = (n - 1) * max(costs.values(), default=0)
    require(
        _integer(depth) and depth >= 0 and _integer(budget) and budget >= 0 and positive(limit),
        "invalid depth, budget or limit",
    )
    priors = {"nominal": [w["weight"] for w in worlds], **compiled["priors"]}
    weights = list(priors.values())
    totals = tuple(map(sum, weights))
    actions = sorted(worlds[0]["losses"])
    stats = {"states": 0, "work": 0, "peak_frontier": 0}
    all_rows = tuple(range(n))

    def charge():
        stats["work"] += 1
        if stats["work"] > limit:
            raise Limit("design work limit reached. Narrow the model or raise --limit")

    def insert(front, v, plan):
        charge()
        # Equal vectors keep the first tree (stopping considered first).
        if len(v) == 1:
            if not front or v < next(iter(front)):
                front.clear()
                front[v] = plan
        else:
            worse = []
            for key in front:
                charge()
                if all(x <= y for x, y in zip(key, v)):
                    return
                if all(x >= y for x, y in zip(key, v)):
                    worse.append(key)
            for key in worse:
                del front[key]
            front[v] = plan
        stats["peak_frontier"] = max(stats["peak_frontier"], len(front))

    def risk(rows, action, prior):
        return sum(worlds[i]["losses"][action] * prior[i] for i in rows)

    current = min(actions, key=lambda a: risk(all_rows, a, weights[0]))

    # A deterministic setting already observed is constant within its child.
    # Hence the surviving rows suffice; no set of unused tests is necessary.
    @lru_cache(None)
    def solve(rows, funds, steps):
        stats["states"] += 1
        front = {}
        for a in actions:
            certified = all(
                worlds[i]["losses"][a] == min(worlds[i]["losses"].values()) for i in rows
            )
            insert(
                front, tuple(risk(rows, a, w) for w in weights), {"action": a, "certain": certified}
            )
        mass = tuple(sum(w[i] for i in rows) for w in weights)
        best = min(actions, key=lambda a: risk(rows, a, weights[0]))
        gap = risk(rows, current, weights[0]) - risk(rows, best, weights[0])
        witness = (0, 0, -mass[0], (), best, str(F(gap, mass[0]))) if gap else None
        if not steps or len(rows) < 2:
            return front, witness
        seen = set()
        for q, price in costs.items():
            if price > funds:
                continue
            charge()
            readings = [worlds[i]["answers"][q] for i in rows]
            key = partition(readings)
            if max(key) == 0 or key in seen:
                continue
            seen.add(key)
            parts = defaultdict(list)
            for i, a in zip(rows, readings):
                parts[a].append(i)
            # Combining child frontiers incrementally avoids forming a full product.
            partial = {tuple(price * m for m in mass): {}}
            for a, group in parts.items():
                options, change = solve(tuple(group), funds - price, steps - 1)
                if change:
                    cost, length, neg, path, act, margin = change
                    proposal = (cost + price, length + 1, neg, ((q, a),) + path, act, margin)
                    if witness is None or proposal < witness:
                        witness = proposal
                updated = {}
                for prefix, branches in partial.items():
                    for delta, node in options.items():
                        insert(
                            updated,
                            tuple(x + y for x, y in zip(prefix, delta)),
                            {**branches, a: node},
                        )
                partial = updated
            for vector, children in partial.items():
                insert(front, vector, {"question": q, **compiled["probes"][q], "answers": children})
        return front, witness

    front, witness = solve(all_rows, budget, min(n - 1, depth))
    floor = tuple(min(v[j] for v in front) for j in range(len(weights)))

    def regret(v):
        return max(F(a - b, t) for a, b, t in zip(v, floor, totals))

    def averages(v):
        return {k: str(F(x, t)) for k, x, t in zip(priors, v, totals)}

    def report(v):
        return {"expected_total": averages(v), "worst_regret": str(regret(v)), "tree": front[v]}

    nominal = min(front, key=lambda v: (v[0], regret(v), v))
    robust = min(front, key=lambda v: (regret(v), v))
    change = None
    if witness:
        cost, _, neg, path, act, margin = witness
        change = {
            "cost": cost,
            "probability": str(F(-neg, totals[0])),
            "action": act,
            "advantage": margin,
            "evidence": [{**compiled["probes"][q], "reading": int(a)} for q, a in path],
        }
    by_trace = defaultdict(list)
    for w in worlds:
        by_trace[tuple(w["answers"].values())].append(w)
    # Even unlimited funds cannot distinguish these conflicting response functions.
    conflicts = []
    for group in by_trace.values():
        if not any(
            all(w["losses"][a] == min(w["losses"].values()) for w in group) for a in actions
        ):
            conflicts.append([w["id"] for w in group])
    solve.cache_clear()
    return {
        "generated": compiled["counts"],
        "survivors": [w["id"] for w in worlds],
        "current": current,
        "risk_now": str(F(risk(all_rows, current, weights[0]), totals[0])),
        "cheapest_change": change,
        "unresolvable": conflicts,
        "search": stats,
        "prior_optima": averages(floor),
        "nominal": report(nominal),
        "robust": report(robust),
    }


def discover(data, given=None, *, challenge=0, audit=False, balance=False, **options):
    return design(
        synthesize(data, given, challenge=challenge, audit=audit, balance=balance), **options
    )


def run_design(tree, read):
    """Call the supplied local instrument only along the chosen path."""
    spent = 0
    history = []
    while "at" in tree:
        at = dict(tree["at"])
        value = read(dict(at))
        require(_integer(value), "expected an integer reading")
        spent += tree["price"]
        history.append({"at": at, "reading": value})
        if str(value) not in tree["answers"]:
            return {"observations": history, "spent": spent, "status": "unexplained"}
        tree = tree["answers"][str(value)]
    return {
        "observations": history,
        "spent": spent,
        "status": "decided",
        "action": tree["action"],
        "certain": tree["certain"],
    }
