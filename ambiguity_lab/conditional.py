"""Discover when an update needs memory. The only active interface returns a boolean."""

from itertools import product

from .core import positive, require
from .languages import evidence, order, split, word


class _Stop(Exception):
    pass


def translate(program, source):
    """Execute learned productions. A missing input rule is an explicit rejection."""
    state = 0
    output = []
    for k in source:
        edge = next((e for e in program["states"][state]["rules"] if e["input"] == k), None)
        if edge is None:
            return None
        output.extend(edge["emit"])
        state = edge["to"]
    return tuple(output)


def accepts(program, sequence):
    fields = split(word(sequence, program["width"]), program["anchor"])
    return fields is not None and translate(program, fields[0]) == fields[1]


def conditions(width, examples, read, *, budget=256, depth=10):
    """Learn a conditional operator family from evidence with a single shared boundary.

    This search tries monotone applications that consume one token and emit up to two.
    A refused search returns no executable candidate. All calls are logged and charged.
    """
    require(
        positive(budget) and budget <= 4096 and positive(depth) and depth <= 16 and callable(read),
        "need a reader, budget from 1 to 4096 and depth from 1 to 16",
    )
    data = evidence(width, examples)
    accepted = sorted((w for w, y in data.items() if y), key=order)
    log = []
    states = []

    def result(status, program=None):
        return {
            "status": status,
            "program": program,
            "trace": log,
            "queries": len(log),
            "actions": sum(len(row["word"]) for row in log),
        }

    if not accepted or len(accepted[0]) != 1:
        return result("no singleton anchor")
    anchor = accepted[0]
    mapping = {}
    for w in accepted:
        fields = split(w, anchor)
        if fields is None:
            return result("no common anchor")
        source, target = fields
        if source in mapping and mapping[source] != target:
            return result("multiple outputs")
        mapping[source] = target
    single = {x[0]: y for x, y in mapping.items() if len(x) == 1}
    if not single or not all(k in single for x in mapping for k in x):
        return result("incomplete singleton evidence")
    if any(len(y) > 2 for y in single.values()):
        return result("outside emission bound")
    alphabet = sorted(single)
    outputs = [i for i in range(width) if i not in anchor]
    fragments = list(
        dict.fromkeys([*single.values(), (), *((i,) for i in outputs), *product(outputs, repeat=2)])
    )

    def extension(x, y, a):
        # Predict the stationary update first. Only try repairs after an actual refusal.
        if x + (a,) in mapping:
            target = mapping[x + (a,)]
            if target[: len(y)] != y or len(target) - len(y) > 2:
                raise _Stop("non-prefix observation")
            return target[len(y) :]
        for delta in dict.fromkeys([single[a], *fragments]):
            w = x + (a,) + anchor + y + delta
            if w not in data:
                if len(w) > depth:
                    raise _Stop("sequence limit")
                if len(log) >= budget:
                    raise _Stop("query limit")
                event = {
                    "word": list(w),
                    "input": a,
                    "prefix": list(x),
                    "proposed": list(delta),
                    "repair": delta != single[a],
                }
                log.append(event)
                yes = read(w)
                require(type(yes) is bool, "expected a boolean observation")
                event["accepted"] = yes
                data[w] = yes
            if data[w]:
                mapping[x + (a,)] = y + delta
                return delta
        raise _Stop("no supported extension")

    classes = {}
    access = []

    def intern(x, y):
        signature = tuple(extension(x, y, a) for a in alphabet)
        if signature not in classes:
            classes[signature] = len(access)
            access.append((x, y, signature))
            states.append({"access": list(x), "output": list(y), "rules": []})
        return classes[signature]

    try:
        intern((), ())
        for j, (x, y, row) in enumerate(access):
            for a, delta in zip(alphabet, row):
                successor = intern(x + (a,), y + delta)
                states[j]["rules"].append({"input": a, "emit": list(delta), "to": successor})
    except _Stop as exc:
        return result(str(exc))
    program = {"kind": "conditional", "width": width, "anchor": list(anchor), "states": states}
    if any(accepts(program, w) != answer for w, answer in data.items()):
        return result("observations contradict merged states")
    return result("candidate", program)


def adopt(width, examples, checks, read, *, budget=256, depth=10):
    """Retain the cheapest starting hypothesis in a tie. Only explore after a check fails.

    Checks can trigger or select a revision. Use a separate panel to report future accuracy.
    """
    from .languages import compile_language, induce

    require(
        positive(budget) and budget <= 4096 and positive(depth) and depth <= 16 and callable(read),
        "invalid discovery limits",
    )
    training = evidence(width, examples)
    validation = {}
    for seq, y in checks:
        w = word(seq, width)
        require(
            type(y) is bool and len(w) > depth and w not in training and w not in validation,
            "need distinct labelled checks beyond the discovery horizon",
        )
        validation[w] = y
    require(0 < len(validation) <= 1024, "need 1 to 1024 independent checks")
    models = induce(width, training.items())

    def loss(program):
        f = compile_language(program)
        return sum(f(w) != y for w, y in validation.items())

    scores = {k: loss(m) for k, m in models.items()}
    best = min(scores, key=scores.get)
    answer = {
        "start": best,
        "selected": best,
        "program": models[best],
        "misses": scores,
        "checks": len(validation),
        "check_actions": sum(map(len, validation)),
        "additional_queries": 0,
        "additional_actions": 0,
        "status": "no selection errors",
    }
    if scores[best]:
        study = conditions(width, training.items(), read, budget=budget, depth=depth)
        answer.update(
            study=study,
            additional_queries=study["queries"],
            additional_actions=study["actions"],
            status=study["status"],
        )
        if study["program"] is not None:
            scores["conditional"] = loss(study["program"])
            if scores["conditional"] < scores[best]:
                answer.update(selected="conditional", program=study["program"], status="replaced")
            else:
                answer["status"] = "no improvement"
    return answer
