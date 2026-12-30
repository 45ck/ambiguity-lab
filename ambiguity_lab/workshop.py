"""An offline, reversible loop for replacing the code that constructs state machines."""

from copy import deepcopy

from .active_builder import acquire
from .builders import Sample, _word, build, distinguish, fixed, output, predict_graph
from .core import require
from .replacement import compare, fits
from .synthesis import mine, synthesize

SHORT = {"steps": 3, "limit": 500, "trials": 150000}
LONG = {"steps": 6, "limit": 1800, "trials": 150000}


def start():
    return {"active": fixed()[0], "library": []}


def _signature(s):
    return (s.width, tuple(s.words), tuple(s.labels))


def advance(state, training, exams, *, plans=None, folds=None, skip_if_exact=False):
    """Learn a procedure, challenge the incumbent and retain an exact undo record.

    A later exam may restore an older active procedure without repeating the search.
    A tie may supply reusable instructions, but cannot override the incumbent.
    """
    plans = [SHORT, LONG] if plans is None else plans
    require(isinstance(plans, (list, tuple)) and 1 <= len(plans) <= 4, "need 1 to 4 search budgets")
    require(
        training and all(isinstance(s, Sample) for s in training), "need discovery observations"
    )
    old = state["active"]
    library = deepcopy(state["library"])
    require(len(library) <= 32, "library capacity exceeded")
    known = {_signature(s) for s in training}
    checked = []
    for s, data in exams:
        signature = _signature(s)
        require(signature not in known, "need independent promotion tasks")
        known.add(signature)
        checked.append((s, s.checks(data)))
    require(checked, "need promotion checks")
    instructions = mine(library)
    # Only one new contender sees the gate. Also allow a previously successful builder
    # or the original simple method to recover a changed task without a new promotion.
    current = old
    trials = []
    options = [fixed()[0], *library]
    for candidate in options:
        if candidate != current:
            trial = compare(current, candidate, checked)
            trials.append(trial)
            current = trial["active"]
    require(type(skip_if_exact) is bool, "expected a Boolean skip policy")
    skip = False
    if skip_if_exact:
        incumbent = compare(current, current, checked)
        skip = all(row["consistent"] and not row["before"]["errors"] for row in incumbent["rows"])
    if skip:
        attempts = []
        decision = dict(incumbent, status="skipped")
        approved = False
    else:
        attempts = []
        for plan in plans:
            require(
                isinstance(plan, dict) and set(plan) <= {"steps", "limit", "pairs", "trials"},
                "invalid search plan",
            )
            r = synthesize(training, macros=instructions, folds=folds, **plan)
            attempts.append(r)
            if r["builder"] is not None:
                break
        challenger = attempts[-1]["builder"]
        decision = compare(current, challenger, checked)
        approved = bool(decision["rows"]) and all(
            r["consistent"] and r["after"]["errors"] == 0 for r in decision["rows"]
        )
    if approved and challenger not in library:
        library = (library + [challenger])[-32:]
    active = decision["active"]
    return deepcopy(
        {
            "state": {"active": active, "library": library},
            "previous": state,
            "instructions": instructions,
            "search": attempts,
            "restoration": trials,
            "decision": decision,
            "changed": old != active,
            "admitted": approved,
        }
    )


def cheaper(current, alternative, exams):
    """A separate replacement criterion for validated programs with identical behaviour."""
    require(
        all(b["method"] == "partition" for b in (current, alternative)),
        "need two partition builders",
    )
    rows = []
    for s, data in exams:
        checks = s.checks(data)
        a, b = build(current, s), build(alternative, s)
        if not fits(a, s) or not fits(b, s):
            return {"active": deepcopy(current), "status": "unverified", "rows": rows}
        if distinguish(a, b) is not None or any(predict_graph(a, w) != y for w, y in checks):
            return {"active": deepcopy(current), "status": "disagreement", "rows": rows}
        rows.append([1 + s.width * len(g["states"]) for g in (a, b)])
    require(rows, "need comparison cases")
    change = all(y <= x for x, y in rows) and any(y < x for x, y in rows)
    return {
        "active": deepcopy(alternative if change else current),
        "status": "cheaper" if change else "kept",
        "rows": rows,
    }


def audited(builder, width, read, probes, *, budget=256, audit=0, horizon=12):
    """Reserve an independent, longer panel inside one total call budget."""
    require(
        type(width) is int and 1 <= width <= 12 and type(horizon) is int and 1 <= horizon <= 32,
        "invalid observation interface",
    )
    require(type(budget) is int and 1 <= budget <= 8192, "invalid budget")
    panel = []
    used = set()
    for raw in probes:
        w = _word(raw, width)
        require(len(w) > horizon and w not in used, "probes must be distinct and beyond discovery")
        used.add(w)
        panel.append(w)
        require(len(panel) < budget, "no construction budget left")
    require(panel, "need independent checks")
    r = acquire(builder, width, read, budget=budget - len(panel), audit=audit, horizon=horizon)
    r["long_checks"] = 0
    if r["model"] is not None:
        for w in panel:
            guess = predict_graph(r["model"], w)
            y = output(read(w))
            r["trace"].append({"word": list(w), "purpose": "long", "answer": y})
            r["queries"] += 1
            r["actions"] += len(w)
            r["long_checks"] += 1
            if guess != y:
                r.update(
                    model=None,
                    status="long conflict",
                    conflict={"word": list(w), "expected": guess, "actual": y},
                )
                break
    return r
