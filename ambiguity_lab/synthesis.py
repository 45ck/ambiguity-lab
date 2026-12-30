"""Synthesize executable rules for merging histories. Operators act only on training data."""

from collections import Counter
from itertools import groupby

from .builders import Sample, complete, greedy, quotient
from .core import positive, require

BASES = ("input", "roles", "outputs")
OPS = (
    "length",
    "last",
    "first",
    "runs",
    "even",
    "odd",
    "nonzero",
    "inverse",
    "drop",
    "mod2",
    "mod3",
    "mod4",
)
# Each operation transforms one tuple into another. No parsing or executing dynamic code.


def harvest(samples):
    """Learn reusable binary folds from observations, stripping all source labels."""
    require(1 <= len(samples) <= 8, "need 1 to 8 donor samples")
    result = {}
    for s in samples:
        require(s.width == 2, "need two input actions per donor")
        model = greedy(s)
        require(
            complete(model) and len(model["states"]) <= 128, "need a small complete donor graph"
        )
        table = [row["to"] for row in model["states"]]
        if table not in result.values():
            result[f"fold{len(result)}"] = table
    return result


def _validate(folds):
    require(isinstance(folds, dict) and len(folds) <= 8, "invalid fold library")
    for name, rows in folds.items():
        require(
            name in {f"fold{i}" for i in range(8)}
            and isinstance(rows, list)
            and 1 <= len(rows) <= 128
            and all(
                isinstance(row, list)
                and len(row) == 2
                and all(type(v) is int and 0 <= v < len(rows) for v in row)
                for row in rows
            ),
            "invalid fold",
        )


def _apply(op, x, folds):
    if folds and op in folds:
        state = 0
        table = folds[op]
        for value in x:
            state = table[state][int(value != 0)]
        return (state,)
    if op == "length":
        return (len(x),)
    if op == "last":
        return x[-1:]
    if op == "first":
        return x[:1]
    if op == "runs":
        return tuple(a for a, _ in groupby(x))
    if op == "even":
        return x[::2]
    if op == "odd":
        return x[1::2]
    if op == "nonzero":
        return tuple(a for a in x if a)
    if op == "inverse":
        return tuple(int(a == 0) for a in x)
    if op == "drop":
        return x[:-1]
    require(op in ("mod2", "mod3", "mod4"), "unknown transformation")
    return tuple(a % int(op[-1]) for a in x)


def _base(name, sample):
    if name == "input":
        return tuple(sample.words)
    if name == "outputs":
        return tuple(tuple(sample.table[w[:i]] for i in range(len(w) + 1)) for w in sample.words)
    require(name == "roles", "unknown source")
    # Estimate token roles from the one-step responses of this particular learner.
    # Prefix closure does not guarantee that every symbol was seen at the root.
    roles = {
        i: int(sample.table[(i,)] != sample.table[()])
        for i in range(sample.width)
        if (i,) in sample.table
    }
    require(len(roles) == sample.width, "need every single-symbol observation for roles")
    return tuple(tuple(roles[a] for a in w) for w in sample.words)


def _extend(values, ops, folds=None):
    for op in ops:
        values = tuple(_apply(op, x, folds) for x in values)
    return values


def columns(builder, sample):
    folds = builder.get("folds", {})
    _validate(folds)
    paths = builder["paths"]
    require(isinstance(paths, list) and 1 <= len(paths) <= 2, "need one or two paths")
    for path in paths:
        require(
            isinstance(path, list)
            and 1 <= len(path) <= 16
            and path[0] in BASES
            and all(isinstance(op, str) and (op in OPS or op in folds) for op in path[1:]),
            "invalid path",
        )
        yield _extend(_base(path[0], sample), path[1:], folds)


def mine(builders):
    """Abstract repeated sequences into reusable instructions accepting any column."""
    counts = Counter()
    distinct = set()
    for b in builders:
        if b["method"] != "partition":
            continue
        code = tuple(sorted(tuple(p) for p in b["paths"]))
        if code in distinct:
            continue
        distinct.add(code)
        fragments = set()
        for path in code:
            for i in range(1, len(path)):
                for end in range(i + 2, min(i + 5, len(path)) + 1):
                    if all(op in OPS for op in path[i:end]):
                        fragments.add(path[i:end])
        counts.update(fragments)
    return [
        list(x) for x in sorted(counts, key=lambda x: (-counts[x], -len(x), x)) if counts[x] >= 2
    ][:8]


def _partition(values):
    ids = {}
    return tuple(ids.setdefault(x, len(ids)) for x in values)


def _conflict(sample, keys):
    """Return two rows whose separation is necessary for any exact deterministic quotient."""
    seen = {}
    for i, k in enumerate(keys):
        j = seen.setdefault(k, i)
        if sample.labels[i] != sample.labels[j]:
            return (j, i)
    return None


def synthesize(samples, *, steps=4, macros=(), folds=None, limit=900, pairs=2, trials=100000):
    """Search programs in instruction order. Only exact, total builders may graduate."""
    require(
        isinstance(samples, (list, tuple))
        and 1 <= len(samples) <= 12
        and all(isinstance(s, Sample) for s in samples),
        "need 1 to 12 training tables",
    )
    require(sum(len(s.words) for s in samples) <= 4096, "discovery table budget exceeded")
    require(
        positive(steps)
        and steps <= 8
        and positive(limit)
        and limit <= 2000
        and positive(trials)
        and trials <= 500000
        and type(pairs) is int
        and pairs in (1, 2),
        "invalid synthesis budget",
    )
    require(
        len(macros) <= 8
        and all(
            isinstance(m, (tuple, list)) and 2 <= len(m) <= 5 and all(x in OPS for x in m)
            for m in macros
        ),
        "invalid instruction library",
    )
    folds = {} if folds is None else folds
    _validate(folds)
    instructions = [tuple(m) for m in macros] + [(op,) for op in (*sorted(folds), *OPS)]
    require(limit * sum(len(s.words) for s in samples) <= 1200000, "reduce column or sample budget")
    views = []
    all_values = set()
    queued = set()
    partitions = set()
    effort = {
        "columns": 0,
        "transform_rows": 0,
        "programs": 0,
        "graphs": 0,
        "total_fits": 0,
        "pruned": 0,
    }
    front = []
    unique = []
    witnesses = []
    best = None
    winner = None
    for name in BASES:
        if name == "roles" and any(
            any((i,) not in s.table for i in range(s.width)) for s in samples
        ):
            continue
        source = tuple(_base(name, s) for s in samples)
        if source not in queued:
            front.append(((name,), source, 0))
            queued.add(source)

    def consider(idx, other=None):
        nonlocal best, winner
        a, ka, da = views[idx]
        b, kb, db = views[other] if other is not None else (None, None, 0)
        if da + db > steps or effort["programs"] >= trials:
            return
        effort["programs"] += 1
        for t, i, j in witnesses:
            if ka[t][i] == ka[t][j] and (kb is None or kb[t][i] == kb[t][j]):
                effort["pruned"] += 1
                return
        sizes = []
        for t, s in enumerate(samples):
            keys = ka[t] if kb is None else list(zip(ka[t], kb[t]))
            bad = _conflict(s, keys)
            if bad:
                witnesses.insert(0, (t, *bad))
                return
            effort["graphs"] += 1
            model = quotient(s, keys)
            if not complete(model):
                return
            sizes.append(len(model["states"]))
        effort["total_fits"] += 1
        paths = tuple(sorted((a, b))) if b is not None else (a,)
        rank = (sum(sizes), da + db, len(paths), sum(map(len, paths)), paths)
        if best is None or rank < best:
            best = rank
            winner = {"method": "partition", "paths": [list(p) for p in paths]}

    # Exact column equality is safe for extending deterministic transformations.
    # Equality up to a renaming is only safe when constructing a final quotient.
    offset = 0
    while offset < len(front) and len(all_values) < limit and effort["programs"] < trials:
        path, values, depth = front[offset]
        offset += 1
        if values in all_values:
            continue
        all_values.add(values)
        effort["columns"] += 1
        keys = tuple(_partition(column) for column in values)
        if keys not in partitions:
            partitions.add(keys)
            idx = len(views)
            views.append((path, keys, depth))
            consider(idx)
            if pairs == 2:
                for other in unique:
                    if views[other][2] + depth <= steps:
                        consider(idx, other)
            unique.append(idx)
        if depth < steps and len(front) <= limit:
            for ops in instructions:
                if len(front) > limit:
                    break
                if len(path) + len(ops) > 16:
                    continue
                effort["transform_rows"] += sum(len(s.words) for s in samples) * len(ops)
                expanded = tuple(_extend(v, ops, folds) for v in values)
                if expanded not in all_values and expanded not in queued and len(front) < limit + 1:
                    queued.add(expanded)
                    front.append((path + ops, expanded, depth + 1))
    if winner and folds:
        needed = {op for p in winner["paths"] for op in p if op in folds}
        if needed:
            winner["folds"] = {name: [row.copy() for row in folds[name]] for name in sorted(needed)}
    return {
        "builder": winner,
        "effort": effort,
        "partitions": len(partitions),
        "witnesses": len(witnesses),
        "truncated": offset < len(front),
        "training_states": best[0] if best else None,
        "steps_used": best[1] if best else None,
    }
