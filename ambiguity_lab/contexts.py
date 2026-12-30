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
