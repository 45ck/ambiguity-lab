"""Challenge a learned category with one distinguishing measurement."""

from itertools import chain, islice, product

from .core import positive, require
from .languages import compile_language, order, productions, word


def split_fragments(program):
    """Keep start classes intact, undo the equivalences of incomplete fragments."""
    require(program["kind"] in ("grammar", "layered"), "need a grammar or a layered grammar")
    grammar = program.get("syntax", program)
    require("classes" in grammar, "need learned fragment classes")
    members, classes, roots = {}, {}, []
    for i, group in enumerate(grammar["classes"]):
        fragments = [tuple(w) for w in group]
        if i in grammar["roots"]:
            base = min(fragments, key=order)
            members[base] = set(fragments)
            roots.extend(fragments)
            classes.update(dict.fromkeys(fragments, base))
        else:
            for w in fragments:
                members[w] = {w}
                classes[w] = w
    changed = productions(classes, members, roots)
    if program["kind"] == "layered":
        return dict(program, syntax=changed)
    return dict(changed, width=program["width"])


def refine_categories(program, known, read, *, search=4096):
    """Check evidence, then ask at most once. The cap bounds words examined, not oracle calls."""
    require(callable(read) and positive(search) and search <= 65536, "invalid reader or search")
    width = program["width"]
    require(positive(width) and width <= 12, "invalid alphabet")
    candidate = split_fragments(program)
    old, new = map(compile_language, (program, candidate))
    measured = {}
    for raw, y in known:
        w = word(raw, width)
        require(type(y) is bool and measured.get(w, y) == y, "need consistent Boolean labels")
        measured[w] = y
    require(0 < len(measured) <= 9216, "need 1 to 9216 known answers")
    report = {
        "program": program,
        "alternative": candidate,
        "examined": 0,
        "trace": [],
        "status": "search ended without separation",
    }
    if any(old(w) != y or new(w) != y for w, y in measured.items()):
        report["status"] = "known conflict"
        return report
    if candidate == program:
        report["status"] = "unchanged categories"
        return report
    words = chain.from_iterable(product(range(width), repeat=n) for n in range(1, 11))
    for w in islice(words, search):
        report["examined"] += 1
        if w in measured:
            continue
        a, b = old(w), new(w)
        if a != b:
            answer = read(w)
            require(type(answer) is bool, "expected a Boolean measurement")
            report["trace"].append({"word": list(w), "original": a, "split": b, "answer": answer})
            report["status"] = "split" if answer == b else "kept"
            if answer == b:
                report["program"] = candidate
            break
    return report
