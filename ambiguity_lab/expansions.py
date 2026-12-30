"""Build intermediate languages by counting repetitions of learned productions."""

from itertools import chain, islice, product

from .core import positive, require
from .languages import compile_language, word


def count_expansions(model, limit):
    """A root exposes count zero to its parent. Other symbols expose their local total."""
    require(model["kind"] == "grammar", "need an induced grammar")
    require(type(limit) is int and 0 <= limit <= 8, "limit must be 0 to 8")
    roots = set(model["roots"])

    def index(category, size):
        return category * (limit + 1) + size

    def sizes(symbol):
        return range(1 if symbol in roots else limit + 1)

    joins = set()
    for parent, left, right in model["join"]:
        cost = int(parent not in roots and parent in (left, right))
        for a, b in product(sizes(left), sizes(right)):
            total = a + b + cost
            if total <= limit:
                output = 0 if parent in roots else total
                joins.add((index(parent, output), index(left, a), index(right, b)))
    return {
        "kind": "grammar",
        "width": model["width"],
        "roots": sorted(index(r, 0) for r in roots),
        "literal": [[index(q, 0), t] for q, t in model["literal"]],
        "join": [list(j) for j in sorted(joins)],
        "expansion_limit": limit,
    }


def test_expansions(model, known, read, *, budget=4, largest=4, search=4096):
    """Test finite expansions against the original with shared measurements and bounded search."""
    require(positive(budget) and budget <= 16 and callable(read), "need a reader and 1 to 16 calls")
    require(positive(largest) and largest <= 8, "need a largest limit from 1 to 8")
    require(positive(search) and search <= 65536, "invalid search allowance")
    width = model["width"]
    require(positive(width) and width <= 12, "invalid alphabet")
    data = {}
    for raw, y in known:
        w = word(raw, width)
        require(type(y) is bool and data.get(w, y) == y, "need consistent Boolean observations")
        data[w] = y
    require(0 < len(data) <= 9216, "need 1 to 9216 observations")
    models = {n: count_expansions(model, n) for n in range(largest + 1)}
    models[None] = model
    predictors = {n: compile_language(m) for n, m in models.items()}
    active = [n for n, p in predictors.items() if all(p(w) == y for w, y in data.items())]
    trace = []
    examined = 0
    initial = active.copy()
    status = "query limit"
    while len(active) > 1 and len(trace) < budget:
        low, high = active[0], active[-1]
        words = chain.from_iterable(product(range(width), repeat=n) for n in range(1, 11))
        for w in islice(words, search):
            examined += 1
            if w in data or predictors[low](w) == predictors[high](w):
                continue
            predictions = [predictors[n](w) for n in active]
            answer = read(w)
            require(type(answer) is bool, "expected a Boolean answer")
            data[w] = answer
            active = [n for n, y in zip(active, predictions) if y == answer]
            trace.append({"word": list(w), "answer": answer, "remaining": active.copy()})
            break
        else:
            status = "no separation within search"
            break
    if not active:
        status = "known conflict"
    elif len(active) == 1:
        status = "one candidate left"
    return {
        "program": models[active[-1]] if active else None,
        "initial": initial,
        "remaining": active,
        "trace": trace,
        "examined": examined,
        "status": status,
    }
