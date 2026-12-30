"""Induce guarded string edits and retain a new language only after predictive checks."""

from itertools import product

from .conditional import conditions
from .core import positive, require
from .invention import experiment
from .languages import compile_language, evidence, induce, order, split, word


def reduce_word(rules, x):
    """Execute ordered learned rules. Stop on cycles or the finite rewrite limit."""
    seen = set()
    for _ in range(1 + len(x) ** 2):
        if x in seen:
            return None
        seen.add(x)
        for a, b, left, right in rules:
            n = len(a)
            for i in range(len(x) - n + 1):
                if (not left or i == 0) and (not right or i + n == len(x)) and x[i : i + n] == a:
                    x = x[:i] + b + x[i + n :]
                    break
            else:
                continue
            break
        else:
            return x
    return None


def compile_edits(program):
    rules = [(tuple(r["old"]), tuple(r["new"]), r["left"], r["right"]) for r in program["rules"]]
    require(all(a and len(b) <= len(a) for a, b, _, _ in rules), "invalid learned edit")

    def predict(w):
        fields = split(word(w, program["width"]), program["anchor"])
        return fields is not None and reduce_word(rules, fields[0]) == fields[1]

    return predict


def edits(x, y):
    """All exact deletions or replacements of a span, with optional boundary conditions."""
    if x == y or len(y) > len(x):
        return
    for i in range(len(y) + 1):
        if x[:i] != y[:i]:
            break
        for k in range(len(y) - i + 1):
            if k and x[-k:] != y[-k:]:
                break
            old = x[i : len(x) - k]
            new = y[i : len(y) - k]
            if old:
                for left, right in product((False, True), repeat=2):
                    if (not left or i == 0) and (not right or k == 0):
                        yield old, new, left, right


def infer_rules(mapping, *, beam=8, limit=6):
    """Search complete rewrite programs. Keep literal examples out of the objective at deployment."""
    options = {rule for x, y in mapping.items() for rule in edits(x, y)}

    def price(r):
        return len(r[0]) + len(r[1]) + r[2] + r[3]

    pool = sorted(options, key=lambda r: (price(r), r))[:128]

    def score(program):
        return (
            sum(reduce_word(program, x) != y for x, y in mapping.items()),
            sum(price(r) for r in program),
            program,
        )

    best = score(())
    active = [()]
    tested = 1
    for _ in range(limit):
        if best[0] == 0:
            break
        trials = [score(p + (r,)) for p in active for r in pool if r not in p]
        tested += len(trials)
        if not trials:
            break
        trials.sort()
        best = min(best, trials[0])
        active = [t[2] for t in trials[:beam]]
    return best[2], best[0], tested


def rewrites(width, training, read, budget, reuse):
    """Learn an edit vocabulary, then use those edits to predict the next experiments."""
    data = dict(training)
    positives = sorted((x for x, y in data.items() if y), key=order)
    if not positives or len(positives[0]) != 1:
        return {"status": "missing anchor"}
    anchor = positives[0]
    mapping = {}
    for w in positives:
        fields = split(w, anchor)
        if fields is None:
            return {"status": "no common anchor"}
        x, y = fields
        if x in mapping and mapping[x] != y:
            return {"status": "multiple outputs"}
        mapping[x] = y
    alphabet = sorted(x[0] for x in mapping if len(x) == 1)
    if not alphabet or len(alphabet) > 5:
        return {"status": "unsupported alphabet"}
    tokens = [a for a in range(width) if a not in anchor]
    steps = []
    tested = 0
    rules = ()
    predicted = 0
    for n in (2, 3):
        proposals = [y for size in range(n + 1) for y in product(tokens, repeat=size)]
        for x in product(alphabet, repeat=n):
            if x in mapping:
                continue
            guess = reduce_word(rules, x) if reuse else x
            for y in dict.fromkeys([guess, *proposals]):
                if y is None:
                    continue
                w = x + anchor + y
                if w not in data:
                    if len(steps) >= budget:
                        return {"status": "query limit", "trials": steps, "programs": tested}
                    step = {"word": list(w), "from_program": y == guess, "rule_count": len(rules)}
                    steps.append(step)
                    data[w] = read(w)
                    step["accepted"] = data[w]
                    if reuse and rules and y == guess:
                        predicted += int(data[w])
                if data[w]:
                    mapping[x] = y
                    break
            else:
                return {"status": "output outside search", "trials": steps}
        rules, errors, visited = infer_rules(mapping)
        tested += visited
    record = {
        "status": "candidate",
        "trials": steps,
        "programs": tested,
        "accepted_after_rule_prediction": predicted,
        "fit_errors": errors,
    }
    if errors:
        record["status"] = "unresolved edit conflicts"
        return record
    program = {
        "kind": "edits",
        "width": width,
        "anchor": list(anchor),
        "rules": [{"old": list(a), "new": list(b), "left": l, "right": r} for a, b, l, r in rules],
    }
    predicate = compile_edits(program)
    if any(predicate(w) != y for w, y in data.items()):
        record["status"] = "observed conflict"
        return record
    record["program"] = program
    return record


def evolve(width, examples, checks, read, *, budget=512, reuse=True, extend=True, probe_runs=0):
    """Use a shared cache and at most budget new oracle calls. Checks also drive stopping."""
    require(
        positive(budget) and budget <= 4096 and callable(read),
        "need a reader and a budget of 1 to 4096",
    )
    require(type(probe_runs) is int and 0 <= probe_runs <= 8, "need 0 to 8 run probes")
    initial = evidence(width, examples)
    validation = {}
    for seq, y in checks:
        w = word(seq, width)
        require(
            type(y) is bool and len(w) > 10 and w not in initial and w not in validation,
            "checks must be distinct and outside acquisition",
        )
        validation[w] = y
    require(0 < len(validation) <= 1024, "need 1 to 1024 selection checks")
    cache = initial.copy()
    log = []

    def measure(w):
        if w not in cache:
            require(len(w) <= 10 and len(log) < budget, "discovery budget exhausted")
            event = {"word": list(w)}
            log.append(event)
            y = read(w)
            require(type(y) is bool, "expected a boolean observation")
            cache[w] = y
            event["output"] = y
        return cache[w]

    history = []
    best = None

    def assess(stage, models, status, *, repair=False):
        nonlocal best
        scores = {}
        for name, m in models.items():
            f = compile_language(m)
            errors = sum(f(w) != y for w, y in validation.items())
            scores[name] = errors
            if (
                best is None
                or errors < best[0]
                or (repair and errors == best[0] and best[1] != stage)
            ):
                best = (errors, stage, name, m)
        history.append(
            {
                "stage": stage,
                "candidate_errors": scores,
                "status": status,
                "selected": list(best[:3]),
                "queries": len(log),
                "actions": sum(len(e["word"]) for e in log),
            }
        )

    assess("initial", induce(width, initial.items()), "fit")
    if best[0] and len(log) < budget:
        x = experiment(width, initial.items(), measure, budget=min(4, budget))
        assess("contrast", x["result"]["programs"], x["status"])
    if best[0] and len(log) < budget:
        c = conditions(width, initial.items(), measure, budget=budget - len(log))
        assess("conditional", {"states": c["program"]} if c["program"] else {}, c["status"])
    before_revision = best[3]
    if best[0] and len(log) < budget:
        r = rewrites(width, cache, measure, budget - len(log), reuse)
        assess("revision", {"edits": r["program"]} if "program" in r else {}, r["status"])
        history[-1]["tested_programs"] = r.get("programs", 0)
        history[-1]["accepted_after_rule_prediction"] = r.get("accepted_after_rule_prediction", 0)
    before_context = best[3]
    context = None
    if extend and best[0] and best[1] == "revision" and len(log) < budget:
        from .contexts import internal_probe

        proposed, context = internal_probe(
            before_context, cache, measure, min(4, budget - len(log))
        )
        assess("context", {"local": proposed}, "tested" if context["trials"] else "no distinction")
    # A good selection score can conceal a grammar that contradicts short observations.
    # Only break ties in favour of a layer if it removes every acquired contradiction.
    if best[3]["kind"] == "grammar":
        predict = compile_language(best[3])
        conflicts = sum(predict(w) != y for w, y in cache.items())
        if conflicts:
            from .lexical import challenge, layers

            proposals = {}
            for model in layers(width, cache):
                predict = compile_language(model)
                if all(predict(w) == y for w, y in cache.items()):
                    proposals[f"run_{model['token']}"] = model
            assess(
                "lexical", proposals, "tested" if proposals else "no consistent layer", repair=True
            )
            history[-1]["prior_conflicts"] = conflicts
            if best[1] == "lexical" and not best[0] and probe_runs and len(log) < budget:
                checked, status = challenge(
                    best[3], cache, validation, measure, min(probe_runs, budget - len(log))
                )
                assess(
                    "run_probe",
                    {"bounded": checked} if checked is not best[3] else {},
                    status,
                    repair=True,
                )
    winner = best[3]
    f = compile_language(winner)
    return {
        "selected": best[1],
        "program": winner,
        "before_revision": before_revision,
        "before_context": before_context,
        "context": context,
        "selection_errors": best[0],
        "history": history,
        "observed_errors": sum(f(w) != y for w, y in cache.items()),
        "checks": len(validation),
        "queries": len(log),
        "actions": sum(len(e["word"]) for e in log),
        "trace": log,
    }
