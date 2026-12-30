"""Compile learned productions into bounded experiment operators and contingent tests."""

from functools import lru_cache
from itertools import product

from .core import positive, require
from .languages import (
    attach,
    combine,
    compile_language,
    evidence,
    induce,
    order,
    split,
    word,
)


def apply_operator(operator, source):
    """Apply a learned operation to a compatible new source. Return None if it does not match."""
    width = operator["width"]
    w = word(source, width)
    if operator["kind"] == "insert":
        anchor = tuple(operator["anchor"])
        slots = split(w, anchor)
        if slots is None:
            return None
        unit = tuple(tuple(v) for v in operator["unit"])
        directions = operator["directions"]
        require(
            len(unit) == len(slots) == len(directions) and any(unit), "invalid insert operation"
        )
        return word(combine(attach(slots, unit, directions), anchor), width)
    require(operator["kind"] == "substitute", "unknown operator")
    old = word(operator["old"], width)
    new = word(operator["new"], width)
    positions = [i for i in range(len(w) - len(old) + 1) if w[i : i + len(old)] == old]
    if not positions:
        return None
    i = positions[-1 if operator["rightmost"] else 0]
    return word(w[:i] + new + w[i + len(old) :], width)


def operators(programs):
    """Lift rules into executable transformations, retaining their defining examples."""
    for name, m in programs.items():
        if m["kind"] == "binding":
            for unit in m["units"]:
                yield {
                    "kind": "insert",
                    "width": m["width"],
                    "parent": name,
                    "anchor": m["anchor"],
                    "directions": m["directions"],
                    "unit": unit,
                }
    for group in programs["grammar"]["classes"]:
        for replacement in group[1:]:
            for rightmost in (False, True):
                yield {
                    "kind": "substitute",
                    "width": programs["grammar"]["width"],
                    "parent": "grammar",
                    "old": group[0],
                    "new": replacement,
                    "rightmost": rightmost,
                }


def pool(data, programs, depth, limit=256):
    """Compile novel queries. Deduplicate by concrete effect before scoring."""
    accepted = sorted((x for x, y in data.items() if y), key=order)
    options = {}
    for op in operators(programs):
        for source in accepted:
            trial = apply_operator(op, source)
            if trial is None or trial in data or len(trial) > depth or trial in options:
                continue
            options[trial] = {"operator": op, "source": list(source)}
            if len(options) >= limit:
                return options
    return options


def training_errors(programs, data):
    errors = {}
    for k, p in programs.items():
        if p["kind"] == "binding":
            errors[k] = p["conflicts"]
        elif p["kind"] == "literal":
            errors[k] = 0
        else:
            f = compile_language(p)
            errors[k] = sum(f(w) != y for w, y in data.items())
    return errors


def choose(programs, errors):
    # Prefer a compact joint derivation, then a recursive one. This prior is testable.
    return min(
        programs,
        key=lambda k: (
            errors[k],
            {"binding": 0, "grammar": 1, "adjacent": 2, "literal": 3}[programs[k]["kind"]],
        ),
    )


def decision_tree(programs, errors, options):
    """Minimise total control actions under a uniform prior on distinct prediction vectors."""
    if not options:
        return None
    probes = sorted(options, key=order)
    rows = {}
    for name, p in programs.items():
        if p["kind"] == "literal" or errors[name]:
            continue
        evaluate = compile_language(p)
        predictions = tuple(evaluate(q) for q in probes)
        rows.setdefault(predictions, []).append(name)
    if len(rows) < 2:
        return None
    names = list(rows.values())
    signatures = list(rows)
    # Queries with the same partition have the same future choices. Keep the cheapest.
    splits = {}
    for i, q in enumerate(probes):
        yes = frozenset(j for j, s in enumerate(signatures) if s[i])
        if 0 < len(yes) < len(rows):
            splits.setdefault(yes, q)
    exact = len(rows) <= 10

    @lru_cache(None)
    def solve(ids):
        if len(ids) == 1:
            return 0, {"models": names[next(iter(ids))]}
        choices = []
        for subset, q in splits.items():
            yes = ids & subset
            no = ids - subset
            if yes and no:
                choices.append((max(len(yes), len(no)), len(q), q, yes, no))
        if not exact:
            choices = [min(choices)]
        best = None
        for _, _, q, yes, no in choices:
            yes_cost, y = solve(yes)
            no_cost, n = solve(no)
            cost = len(q) * len(ids) + yes_cost + no_cost
            key = (cost, len(q), q)
            if best is None or key < best[0]:
                best = (
                    key,
                    {
                        "word": list(q),
                        **options[q],
                        "yes": y,
                        "no": n,
                        "expects_yes": [name for j in sorted(yes) for name in names[j]],
                        "expects_no": [name for j in sorted(no) for name in names[j]],
                    },
                )
        return best[0][0], best[1]

    cost, root = solve(frozenset(range(len(rows))))
    return {
        "root": root,
        "classes": len(rows),
        "total_actions": cost,
        "exact": exact,
        "candidate_count": len(probes),
    }


def design_language(width, examples, *, depth=10):
    """Invent alternatives and a test program without access to a live evaluator."""
    require(positive(depth) and depth <= 16, "need depth from 1 through 16")
    data = evidence(width, examples)
    programs = induce(width, data.items())
    errors = training_errors(programs, data)
    options = pool(data, programs, depth)
    return {
        "programs": programs,
        "errors": errors,
        "selected": choose(programs, errors),
        "plan": decision_tree(programs, errors, options),
    }


def fallback(width, depth):
    for size in range(1, depth + 1):
        yield from product(range(width), repeat=size)


def experiment(width, examples, read, *, budget=4, depth=10, action_budget=None):
    """Execute learned branches. Refuse to overspend. Never read validation or final labels."""
    require(
        positive(budget) and budget <= 64 and callable(read), "need 1 to 64 queries and a reader"
    )
    require(action_budget is None or positive(action_budget), "invalid action budget")
    data = evidence(width, examples)
    actions = 0
    log = []
    plans = []
    proposal = design_language(width, data.items(), depth=depth)
    first = proposal["selected"]
    status = "query limit"
    while len(log) < budget:
        plan = proposal["plan"]
        if not plan:
            status = "no distinguishing proposal"
            break
        plans.append(plan)
        node = plan["root"]
        while "word" in node and len(log) < budget:
            w = apply_operator(node["operator"], node["source"])
            if w != tuple(node["word"]) or w in data:
                raise AssertionError("invalid or repeated experiment")
            if action_budget is not None and actions + len(w) > action_budget:
                status = "action limit"
                break
            entry = {
                "word": list(w),
                "source": node["source"],
                "operator": node["operator"],
                "expects_yes": node["expects_yes"],
                "expects_no": node["expects_no"],
            }
            log.append(entry)
            y = read(w)
            require(type(y) is bool, "expected a boolean response")
            entry["observed"] = y
            data[w] = y
            actions += len(w)
            node = node["yes" if y else "no"]
        proposal = design_language(width, data.items(), depth=depth)
        if status == "action limit":
            break
    return {
        "initial": first,
        "queries": len(log),
        "actions": actions,
        "trace": log,
        "plans": plans,
        "status": status,
        "result": proposal,
    }
