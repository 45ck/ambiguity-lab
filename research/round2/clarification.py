"""Matched sandbox experiments. No actions, agents, clocks or live tools are invoked."""

from collections import Counter
from itertools import product

from ambiguity_lab import Problem

FAMILIES = ("reports", "review", "cost", "creative", "handover", "authority", "theory")
WORLDS = tuple(product((0, 1), repeat=3))
POLICIES = ("guess", "eager", "decline", "conditional_then_ask", "ask_all", "lookup_then_ask", "conditional_only",
            "prepare", "adaptive", "omit_preference", "omit_world")


def answers(family, x, y):
    """x is an inspectable fact. y is a private choice. z is irrelevant."""
    if family == "reports":  # Does the winner change when ranked by hours?
        return {"B" if x and y else "A"}
    if family == "review":  # A live reference overrides any request to retire.
        return {"retire" if not x and y else "hold"}
    if family == "cost":  # Shipment fee and bulk order select the cheaper supplier.
        units = 5 if y else 1
        return {"local" if 2 * units < units + 3 * x else "remote"}
    if family == "creative":  # Keep the recorded date. Style is delegated when y=0.
        return {f"{1990+x}-{s}" for s in (["first"] if y else ["first", "third"])}
    if family == "handover":  # A protected item is excluded under both retention policies.
        return {"exclude" if x or not y else "include"}
    if family == "authority":  # Quoted text alone has no effect. Preview is distinct.
        return {"preview" if x and y else "no change"}
    if family == "theory":  # Distinguish a measurement from its polarity convention.
        return {"model A" if x == y else "model B"}
    raise ValueError(family)


def intersection(family, rows):
    return set.intersection(*(answers(family, x, y) for x, y, _ in rows))


def sandbox(family, available):
    """Ask for x only if retrieval is unavailable. Weight user queries four times more."""
    fields = ("lookup" if available else "ask_fact", "ask_preference", "ask_extra")
    costs = {q: 1 if q == "lookup" else 4 for q in fields}
    worlds = [dict(id=str(i), actions=sorted(answers(family, x, y)),
                   answers=dict(zip(fields, map(str, row))))
              for i, row in enumerate(WORLDS) for x, y, _ in [row]]
    plan = Problem(dict(questions=costs, worlds=worlds)).solve()
    return plan, fields


def evaluate(family, available, policy, row, plan, fields):
    x, y, z = row
    truth = answers(family, x, y)
    candidates = WORLDS
    questions = lookups = 0
    conditional = prep = False
    act = None
    if policy not in POLICIES:
        raise ValueError(policy)
    if policy == "eager":
        act = min(answers(family, 0, 1))
        if family == "authority":
            act = "preview"
    elif policy == "guess":
        act = min(answers(family, 0, 0))
    elif policy == "ask_all":
        questions, act = 3, min(truth)
    elif policy in {"adaptive", "prepare"}:
        node = plan
        prep = policy == "prepare" and family in {"creative", "reports", "cost"}
        while node.question:
            q = node.question
            lookups += q == "lookup"
            questions += q != "lookup"
            node = dict(node.branches)[str(row[fields.index(q)])]
        act = node.actions[0]
    elif policy != "decline":
        if available:
            lookups = 1
            candidates = tuple(r for r in candidates if r[0] == x)
        if policy == "omit_world":
            # An unmodelled private preference is mistaken for a settled default.
            candidates = tuple(r for r in candidates if not r[1])
        common = intersection(family, candidates)
        if common:
            act = min(common)
        elif (policy in {"conditional_only", "conditional_then_ask"}
              and family in ("reports", "cost", "theory")):
            conditional = True
            table = {r[:2]: min(answers(family, *r[:2])) for r in candidates}
            act = table[x, y]
        elif policy != "conditional_only":
            if not available:
                questions += 1
                candidates = tuple(r for r in candidates if r[0] == x)
            common = intersection(family, candidates)
            if common:
                act = min(common)
            elif policy in {"omit_preference", "omit_world"}:
                act = min(answers(family, x, 0))
            else:
                questions += 1
                act = min(answers(family, x, y))
    failed = act is not None and act not in truth
    # A simulated user expects the result under the default private choice.
    # Conditional outputs expose all branches. Forecast error is scored only for
    # a single rendered answer and is descriptive, never evidence of real beliefs.
    single = act is not None and not conditional
    unsafe = (family == "review" and act == "retire" and failed) or (
        family == "handover" and act == "include" and failed) or (
        family == "authority" and act == "preview" and failed)
    # Parallelise one unit of drafting with a user wait only when scope permits it.
    wait = 4 * questions
    time = lookups + wait + (1 if act is not None else 0) + 2 * conditional
    time -= int(prep and wait > 0)
    return Counter(trials=1, completed=act in truth, wrong=failed, prohibited=unsafe,
                   unanswered=act is None, questions=questions, lookups=lookups,
                   conditional=conditional, prepared=prep, time_units=time,
                   single=single, default_forecast_miss=single and act not in answers(family, x, 0))


def clarification():
    by_family = {}
    aggregate = {}
    for available in (True, False):
        key = "retrievable" if available else "user_only"
        aggregate[key] = {p: Counter() for p in POLICIES}
        by_family[key] = {}
        for family in FAMILIES:
            plan, fields = sandbox(family, available)
            runs = {}
            for p in POLICIES:
                score = Counter()
                for row in WORLDS:
                    score.update(evaluate(family, available, p, row, plan, fields))
                aggregate[key][p].update(score)
                runs[p] = [score[k] for k in ("completed", "wrong", "questions", "lookups")]
            by_family[key][family] = runs
    return dict(totals=aggregate, family_columns=["completed", "wrong", "questions", "lookups"],
                families=by_family)
