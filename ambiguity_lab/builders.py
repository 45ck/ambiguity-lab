"""Programs that construct finite observations of history. Prediction uses only the graph."""

from collections import deque
from itertools import product

from .core import positive, require
from .languages import order


def _word(w, width, size=128):
    require(
        isinstance(w, (tuple, list))
        and len(w) <= size
        and all(type(x) is int and 0 <= x < width for x in w),
        "invalid input history",
    )
    return tuple(w)


def output(y):
    require(type(y) is int and 0 <= y <= 65535, "expected an integer observation from 0 to 65535")
    return y


class Sample:
    """Checked prefix table. No evaluator, test cases or task names are passed to a builder."""

    def __init__(self, width, examples):
        require(positive(width) and width <= 12, "expected a width from 1 to 12")
        self.width = width
        table = {}
        for w, y in examples:
            w = _word(w, width, 32)
            output(y)
            require(table.setdefault(w, y) == y, "inconsistent observations")
            require(len(table) <= 8192, "too many observations")
        require(() in table and all(w[:-1] in table for w in table), "need a prefix-closed table")
        self.words = sorted(table, key=order)
        self.lookup = {w: i for i, w in enumerate(self.words)}
        self.labels = [table[w] for w in self.words]
        self.edges = [[self.lookup.get(w + (a,)) for a in range(width)] for w in self.words]
        self.table = table

    def checks(self, examples):
        seen = {}
        for w, y in examples:
            w = _word(w, self.width)
            require(w not in self.table and w not in seen, "checks must be new and distinct")
            seen[w] = output(y)
        require(0 < len(seen) <= 8192, "need 1 to 8192 checks")
        return list(seen.items())


def _graph(width, start, rows, labels):
    ids = {start: 0}
    todo = deque([start])
    states = []
    while todo:
        i = todo.popleft()
        targets = []
        for j in rows[i]:
            if j is None:
                targets.append(None)
            else:
                if j not in ids:
                    ids[j] = len(ids)
                    todo.append(j)
                targets.append(ids[j])
        states.append({"output": labels[i], "to": targets})
    return {"width": width, "states": states}


def quotient(sample, keys):
    """Reject both output and successor conflicts. None keys omit unavailable future views."""
    labels = {}
    edges = {}
    for i, k in enumerate(keys):
        if k is None:
            continue
        if labels.setdefault(k, sample.labels[i]) != sample.labels[i]:
            return None
        row = edges.setdefault(k, [None] * sample.width)
        for a, j in enumerate(sample.edges[i]):
            if j is None or keys[j] is None:
                continue
            if row[a] is not None and row[a] != keys[j]:
                return None
            row[a] = keys[j]
    return _graph(sample.width, keys[0], edges, labels) if keys[0] is not None else None


def predict_graph(model, sequence):
    if model is None:
        return None
    i = 0
    for symbol in _word(sequence, model["width"]):
        i = model["states"][i]["to"][symbol]
        if i is None:
            return None
    return model["states"][i]["output"]


def complete(model):
    return model is not None and all(None not in s["to"] for s in model["states"])


def greedy(sample):
    """Greedily merge compatible prefix states. Propagate every forced successor equality."""
    edges = {i: row for i, row in enumerate(sample.edges)}
    red = {0}
    while True:
        blue = {j for i in red for j in edges[i] if j is not None} - red
        if not blue:
            return _graph(sample.width, 0, edges, sample.labels)
        u = min(blue)
        for v in sorted(red):
            parent = {}
            changed = {}

            def find(i, parent=parent):
                while i in parent:
                    i = parent[i]
                return i

            pending = [(v, u)]
            while pending:
                i, j = map(find, pending.pop())
                if i == j:
                    continue
                if sample.labels[i] != sample.labels[j]:
                    break
                i, j = sorted((i, j))
                parent[j] = i
                row = changed.setdefault(i, edges[i].copy())
                for a, k in enumerate(changed.get(j, edges[j])):
                    if k is None:
                        continue
                    if row[a] is None:
                        row[a] = k
                    else:
                        pending.append((row[a], k))
            else:
                edges.update(changed)
                for j in parent:
                    del edges[j]
                for i, row in edges.items():
                    if any(k in parent for k in row):
                        edges[i] = [find(k) for k in row]
                red = {find(r) for r in red}
                break
        else:
            red.add(u)


def future(sample, depth):
    """Merge on complete response rows. Never fill missing observations with a label."""
    require(type(depth) is int and 0 <= depth <= 3, "invalid lookahead")
    probes = [w for n in range(depth + 1) for w in product(range(sample.width), repeat=n)]
    keys = []
    for base in sample.words:
        row = []
        for w in probes:
            y = sample.table.get(base + w)
            if y is None:
                keys.append(None)
                break
            row.append(y)
        else:
            keys.append(tuple(row))
    return quotient(sample, keys)


def fixed():
    return [
        {"method": "greedy"},
        *({"method": "future", "depth": i} for i in range(4)),
        *({"method": "suffix", "length": n} for n in range(1, 5)),
        {"method": "literal"},
    ]


def build(builder, sample):
    """Execute a constructor on fresh support. Only the resulting machine is deployed."""
    method = builder["method"]
    if method == "literal":
        return quotient(sample, sample.words)
    if method == "greedy":
        return greedy(sample)
    if method == "future":
        return future(sample, builder["depth"])
    if method == "suffix":
        size = builder["length"]
        require(positive(size) and size <= 16, "invalid suffix")
        return quotient(sample, [w[-size:] for w in sample.words])
    require(method == "partition", "unknown construction method")
    from .synthesis import columns

    return quotient(sample, list(zip(*columns(builder, sample))))


def distinguish(left, right):
    """Shortest separating input for complete machines, or None for equivalent outputs."""
    require(
        complete(left) and complete(right) and left["width"] == right["width"],
        "need two complete graphs over the same alphabet",
    )
    todo = deque([(0, 0, ())])
    seen = {(0, 0)}
    while todo:
        i, j, w = todo.popleft()
        a, b = left["states"][i], right["states"][j]
        if a["output"] != b["output"]:
            return w
        for k, pair in enumerate(zip(a["to"], b["to"])):
            if pair not in seen:
                require(len(seen) < 65536, "state pair budget exceeded")
                seen.add(pair)
                todo.append((*pair, w + (k,)))
    return None
