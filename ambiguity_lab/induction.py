"""Learn numeric questions, then pay once for each distinct input read on a path.

Training needs NumPy. Applying a saved tree needs only the standard library.
"""

from collections import Counter
from itertools import combinations
from math import isfinite

from .core import label, require


def combine(op, x, y=0):
    if op == "read":
        return x
    if op == "sum":
        return x + y
    if op == "difference":
        return x - y
    if op == "distance":
        return abs(x - y)
    raise ValueError("unknown measurement")


def predict(tree, read):
    """The only way the predictor gets data is by asking read for a named value."""
    cache = {}
    while "ask" in tree:
        test = tree["ask"]
        for name in test["fields"]:
            if name not in cache:
                value = read(name)
                if isinstance(value, bool) or not isfinite(value):
                    raise ValueError("nonfinite reading")
                cache[name] = float(value)
        value = combine(test["op"], *(cache[f] for f in test["fields"]))
        tree = tree["yes" if value <= test["cut"] else "no"]
    return tree["predict"], list(cache)


def candidates(x, fields, family, units=None):
    """A training-only grammar. Round neither the threshold nor the input."""
    import numpy as np

    if family not in ("median", "single", "pair"):
        raise ValueError("unknown question family")
    if units is not None and set(units) != set(fields):
        raise ValueError("unit mapping must cover all fields")
    forms = [("read", [f]) for f in fields]
    if family == "pair":
        forms += [
            (op, [a, b])
            for a, b in combinations(fields, 2)
            if units is None or units[a] == units[b]
            for op in ("difference", "distance", "sum")
        ]
    bins = 2 if family == "median" else 8
    for op, names in forms:
        v = combine(op, *(x[:, fields.index(f)] for f in names))
        if not np.isfinite(v).all():
            raise ValueError("expression overflow")
        ordered = np.sort(v)
        for cut in sorted({float(ordered[(i * len(v) - 1) // bins]) for i in range(1, bins)}):
            if cut < ordered[-1]:
                yield {"op": op, "fields": names, "cut": cut}, v <= cut


def fit(x, y, fields, family, budget, penalty, depth=6, minimum=10, units=None):
    """Grow by impurity reduction, prune by realised training loss plus new reads."""
    import numpy as np

    x = np.asarray(x)
    require(
        x.dtype.kind in "iuf" and np.all(x <= 2**53) and np.all(x >= -(2**53)),
        "numeric inputs must be finite numbers in the exact integer range of a double",
    )
    x = x.astype(np.float64, copy=False)
    y = np.asarray(y)
    require(isinstance(fields, (list, tuple)) and all(map(label, fields)), "invalid field names")
    require(
        units is None
        or (
            isinstance(units, dict)
            and set(units) == set(fields)
            and all(map(label, units.values()))
        ),
        "units must give each field a nonempty unit",
    )
    if (
        x.ndim != 2
        or len(fields) != x.shape[1]
        or len(set(fields)) != len(fields)
        or y.shape != (len(x),)
        or len(y) == 0
        or not np.isfinite(x).all()
        or not fields
        or not all(isinstance(f, str) and f for f in fields)
        or type(budget) is not int
        or budget < 0
        or type(depth) is not int
        or depth < 0
        or type(minimum) is not int
        or minimum < 1
        or type(penalty) is not int
        or penalty <= 0
        or y.dtype.kind not in "iu"
    ):
        raise ValueError("expected finite numeric table, integer labels and valid resource limits")
    # Limit the number of possible masks before allocating the working table.
    width = len(fields)
    count = width + (3 * width * (width - 1) // 2 if family == "pair" else 0)
    if count * (2 if family == "median" else 7) * len(x) > 50000000 or depth > 24:
        raise ValueError("training table or depth exceeds the local search limit")
    labels, codes = np.unique(y, return_inverse=True)
    if len(labels) > 256 or count * len(labels) > 500000:
        raise ValueError("too many target classes for this training table")
    tests = []
    masks = []
    for form, decision in candidates(x, fields, family, units):
        tests.append(form)
        masks.append(decision)
    # Store contiguous examples for accumulating all candidate counts per label.
    matrix = np.asarray(masks, dtype=np.uint8).T.copy()
    needs = [set(q["fields"]) for q in tests]

    def grow(rows, paid, level):
        targets = codes[rows]
        count = np.bincount(targets, minlength=len(labels))
        best = int(count.argmax())
        leaf = {"predict": int(labels[best]), "support": len(rows)}
        stop = penalty * (len(rows) - int(count[best]))
        if not stop or level >= depth or len(rows) < 2 * minimum or not tests:
            return leaf, stop
        affordable = np.array([len(group | paid) <= budget for group in needs])
        if not affordable.any():
            return leaf, stop
        pos = np.array(
            [matrix[rows[targets == k]].sum(axis=0, dtype=np.int64) for k in range(len(labels))]
        )
        neg = count[:, None] - pos
        a, b = pos.sum(axis=0), neg.sum(axis=0)
        ok = affordable & (a >= minimum) & (b >= minimum)
        if not ok.any():
            return leaf, stop
        purity = (pos**2).sum(axis=0) / np.maximum(1, a) + (neg**2).sum(axis=0) / np.maximum(1, b)
        j = int(np.argmax(np.where(ok, purity, -1)))
        active = paid | needs[j]
        yes = matrix[rows, j].astype(bool)
        left, lc = grow(rows[yes], active, level + 1)
        right, rc = grow(rows[~yes], active, level + 1)
        total = lc + rc + len(rows) * (len(active) - len(paid))
        if total >= stop:
            return leaf, stop
        return {"ask": tests[j], "yes": left, "no": right}, total

    tree, total = grow(np.arange(len(y)), set(), 0)
    return {"tree": tree, "candidates": len(tests), "train_total": total}


def score(tree, x, y, fields, cap, penalty):
    if len(x) != len(y) or not len(y):
        raise ValueError("inconsistent scoring data")
    reads = wrong = 0
    usage = Counter()
    index = {f: j for j, f in enumerate(fields)}
    for row, true in zip(x, y):
        accessed = []

        def read(name, row=row, accessed=accessed):
            if len(accessed) >= cap or name in accessed:
                raise AssertionError("read budget or reuse error")
            accessed.append(name)
            return row[index[name]]

        pred, used = predict(tree, read)
        if used != accessed:
            raise AssertionError("read trace differs")
        wrong += int(pred != true)
        reads += len(used)
        usage[str(len(used))] += 1
    return {
        "n": len(y),
        "wrong": wrong,
        "reads": reads,
        "usage": dict(usage),
        "total": reads + penalty * wrong,
    }


def learn(data, *, budget, penalty, minimum=10, depth=6, family="single", given=None):
    """Fit a cost-pruned tree and return the first question still needing input."""
    require(
        isinstance(data, dict)
        and {"fields", "samples", "labels"}
        <= data.keys()
        <= {"fields", "samples", "labels", "units"},
        "expected fields, samples, labels and optional units",
    )
    fields = data["fields"]
    require(
        isinstance(fields, list)
        and all(map(label, fields))
        and isinstance(data["samples"], list)
        and all(
            isinstance(row, list) and all(type(x) in (int, float) for x in row)
            for row in data["samples"]
        )
        and isinstance(data["labels"], list)
        and all(type(v) is int for v in data["labels"]),
        "invalid samples, labels or fields",
    )
    require(family != "pair" or data.get("units") is not None, "pair questions require units")
    given = {} if given is None else given
    require(
        isinstance(given, dict)
        and given.keys() <= set(fields)
        and all(type(v) in (int, float) and isfinite(v) for v in given.values()),
        "invalid readings",
    )
    try:
        result = fit(
            data["samples"],
            data["labels"],
            fields,
            family,
            budget,
            penalty,
            depth=depth,
            minimum=minimum,
            units=data.get("units"),
        )
    except ImportError as exc:
        raise ValueError("fitting requires NumPy. Install the induction extra") from exc
    node = result["tree"]
    used = []
    while "ask" in node:
        test = node["ask"]
        missing = [k for k in test["fields"] if k not in given]
        if missing:
            return {**result, "next": {"question": test, "missing": missing, "used": used}}
        for k in test["fields"]:
            if k not in used:
                used.append(k)
        answer = combine(test["op"], *(float(given[f]) for f in test["fields"]))
        node = node["yes" if answer <= test["cut"] else "no"]
    return {**result, "next": {"prediction": node["predict"], "used": used}}
