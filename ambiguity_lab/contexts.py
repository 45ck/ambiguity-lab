"""Move inferred boundary edits into local contexts and ask for distinguishing readings."""

from itertools import product

from .invention import decision_tree
from .revision import compile_edits, reduce_word


def variants(program):
    """Replace a required boundary by an adjacent token and preserve that token."""
    seen = set()
    for rule in program["rules"]:
        x, y = tuple(rule["old"]), tuple(rule["new"])
        for a in range(program["width"]):
            if a in program["anchor"]:
                continue
            for side in ("left", "right"):
                if not rule[side]:
                    continue
                before = (a,) if side == "left" else ()
                after = (a,) if side == "right" else ()
                old, new = before + x + after, before + y + after
                key = (old, new)
                if key in seen:
                    continue
                seen.add(key)
                extra = {"old": list(old), "new": list(new), "left": False, "right": False}
                yield {**program, "rules": program["rules"] + [extra]}


def internal_probe(program, data, read, budget):
    """Construct a contrast using only the prior language and actual discovery labels."""
    hypotheses = {"old": program}
    for p in variants(program):
        predict = compile_edits(p)
        if all(predict(w) == y for w, y in data.items()):
            hypotheses[f"new_{len(hypotheses)}"] = p
    report = {"consistent": len(hypotheses), "trials": []}
    if len(hypotheses) == 1 or budget <= 0:
        return program, report
    alphabet = [k for k in range(program["width"]) if k not in program["anchor"]]
    if len(alphabet) > 5:
        return program, report
    rulesets = {
        name: [(tuple(r["old"]), tuple(r["new"]), r["left"], r["right"]) for r in p["rules"]]
        for name, p in hypotheses.items()
    }
    options = {}
    for n in range(1, 5):
        for x in product(alphabet, repeat=n):
            outputs = {name: reduce_word(rules, x) for name, rules in rulesets.items()}
            if len(set(outputs.values())) < 2:
                continue
            for name, y in outputs.items():
                if y is None:
                    continue
                w = x + tuple(program["anchor"]) + y
                if w not in data:
                    options[w] = {"input": list(x), "proposer": name}
    plan = decision_tree(hypotheses, dict.fromkeys(hypotheses, 0), options)
    if plan is None:
        return program, report
    node = plan["root"]
    report["plan"] = plan
    while "word" in node and len(report["trials"]) < budget:
        w = tuple(node["word"])
        trial = {"word": list(w), "input": node["input"]}
        report["trials"].append(trial)
        trial["accepted"] = read(w)
        node = node["yes" if trial["accepted"] else "no"]
    if len(node.get("models", [])) == 1:
        return hypotheses[node["models"][0]], report
    return program, report


def audit_edits(program, examples, read, *, levels=4, budget=8):
    """Test progressively wider contexts of learned boundary edits, even after zero misses.

    The caller supplies prior measurements for consistency and deduplication. Never change
    the incumbent on an interrupted or ambiguous branch.
    """
    from .core import positive, require
    from .languages import evidence

    require(
        program["kind"] == "edits"
        and positive(levels)
        and levels <= 6
        and positive(budget)
        and budget <= 32
        and callable(read),
        "expected edits and bounded audit",
    )
    width = program["width"]
    data = evidence(width, examples)
    base = compile_edits(program)
    require(all(base(w) == y for w, y in data.items()), "resolve observed contradictions first")
    hypotheses = {"old": program}
    sources = set()
    symbols = [k for k in range(width) if k not in program["anchor"]]
    used = set()
    for rule in program["rules"]:
        x = tuple(rule["old"])
        y = tuple(rule["new"])
        if not (rule["left"] or rule["right"]) or not x or x in used or len(y) >= len(x):
            continue
        used.add(x)
        for level in range(1, levels + 1):
            context = x * level
            before = context + x
            after = context + y
            if len(before) > 7:
                break
            extra = {"old": list(before), "new": list(after), "left": False, "right": False}
            m = {**program, "rules": program["rules"] + [extra]}
            predict = compile_edits(m)
            if all(predict(w) == v for w, v in data.items()):
                hypotheses[f"extension_{len(hypotheses)}"] = m
            for a, b in product(symbols, repeat=2):
                sources.add((a,) + before + (b,))
    outputs = {}
    for name, h in hypotheses.items():
        rules = [(tuple(r["old"]), tuple(r["new"]), r["left"], r["right"]) for r in h["rules"]]
        for x in sorted(sources):
            y = reduce_word(rules, x)
            if y is not None:
                w = x + tuple(program["anchor"]) + y
                if len(w) <= 16 and w not in data:
                    outputs[w] = {"source": list(x), "proposer": name}
    plan = decision_tree(hypotheses, dict.fromkeys(hypotheses, 0), outputs)
    trace = []
    chosen = "old"
    status = "no distinction"
    if plan:
        node = plan["root"]
        while "word" in node and len(trace) < budget:
            q = tuple(node["word"])
            entry = {"word": node["word"], "yes": node["expects_yes"], "no": node["expects_no"]}
            trace.append(entry)
            answer = read(q)
            require(type(answer) is bool, "expected a boolean audit result")
            entry["answer"] = answer
            node = node["yes" if answer else "no"]
        if "word" in node:
            status = "query limit"
        elif len(node["models"]) != 1:
            status = "ambiguous"
        else:
            chosen = node["models"][0]
            status = "retained" if chosen == "old" else "revised"
    return {
        "status": status,
        "program": hypotheses[chosen],
        "candidates": len(hypotheses),
        "plan": plan,
        "trace": trace,
        "queries": len(trace),
        "actions": sum(len(t["word"]) for t in trace),
    }
