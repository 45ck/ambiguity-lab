"""Infer finite streaming instructions. All learned code consists of data."""

from __future__ import annotations

from dataclasses import dataclass, field
from itertools import groupby, product

from .core import require

STOCK = ("reverse", "flip", "tail", "drop", "odd", "even", "runs", "rotate", "ones", "sort")
SHELLS = ((), ("reverse",), ("flip",), ("reverse", "flip"))
FLIP = str.maketrans("01", "10")
MAX_WORD = 4096


def bits(x):
    return isinstance(x, str) and len(x) <= MAX_WORD and not x.strip("01")


def examples(rows):
    require(isinstance(rows, (list, tuple)) and 1 <= len(rows) <= 1024, "need 1 to 1024 pairs")
    seen = {}
    for pair in rows:
        require(
            isinstance(pair, (list, tuple)) and len(pair) == 2 and all(map(bits, pair)),
            "need pairs of bit strings of length at most 4096",
        )
        x, y = pair
        require(x not in seen, "duplicate or conflicting observation")
        seen[x] = y
    require(sum(len(x) + len(y) for x, y in seen.items()) <= 65536, "sample too large")
    return tuple(seen), tuple(seen.values())


class Exhausted(Exception):
    pass


@dataclass
class Meter:
    """Abstract work. Separately retain counts including aborted attempts."""

    counts: dict = field(default_factory=dict)

    limit: int | None = None

    def add(self, kind, n=1):
        if self.limit is not None and n > self.limit - self.total:
            self.counts["interrupted"] = self.limit - self.total
            raise Exhausted
        self.counts[kind] = self.counts.get(kind, 0) + n

    @property
    def total(self):
        return sum(self.counts.values())


def validate(machine):
    require(isinstance(machine, list) and 1 <= len(machine) <= 32, "invalid stream states")
    for row in machine:
        require(isinstance(row, list) and len(row) == 2, "need two transitions")
        for edge in row:
            require(
                isinstance(edge, list)
                and len(edge) == 2
                and type(edge[0]) is int
                and 0 <= edge[0] < len(machine)
                and bits(edge[1])
                and len(edge[1]) <= 16,
                "invalid transition",
            )
    return machine


def stream(table, x):
    state = 0
    out = []
    length = 0
    for symbol in x:
        state, emit = table[state][symbol == "1"]
        length += len(emit)
        if length > MAX_WORD:
            return None
        out.append(emit)
    return "".join(out)


def apply(op, x, library, meter=None):
    if op == "reverse":
        return x[::-1]
    if op == "flip":
        return x.translate(FLIP)
    if op == "tail":
        return x[1:]
    if op == "drop":
        return x[:-1]
    if op == "odd":
        return x[1::2]
    if op == "even":
        return x[::2]
    if op == "runs":
        return "".join(a for a, _ in groupby(x))
    if op == "rotate":
        return x[1:] + x[:1]
    if op == "ones":
        return x.replace("0", "")
    if op == "sort":
        n = x.count("0")
        return "0" * n + "1" * (len(x) - n)
    if isinstance(library[op], dict):
        from .registers import loop_value

        return loop_value(library[op], x, Meter() if meter is None else meter)
    return stream(library[op], x)


def execute(code, x, library, meter):
    for op in code:
        meter.add("read", 1 + len(x))
        x = apply(op, x, library, meter)
        if x is None:
            meter.add("overflow", MAX_WORD + 1)
            break
        meter.add("write", len(x))
    return x


def _infer(observed, meter):
    """Refine states by observable future output increments, ignoring missing cones."""
    if observed.get("") != "":
        return None
    edge = {}
    for x, y in observed.items():
        if not x:
            continue
        p = observed.get(x[:-1])
        meter.add("prefix", 1 + len(x) + len(y))
        if p is None or not y.startswith(p) or len(y) - len(p) > 16:
            return None
        edge[x] = y[len(p) :]
    classes = dict.fromkeys(observed, 0)
    for _ in range(33):
        if "" not in classes:
            break
        # Always start in the class of the empty word.
        ids = {classes[""]: 0}
        for c in classes.values():
            ids.setdefault(c, len(ids))
        if len(ids) > 32:
            break
        table = [[None, None] for c in ids]
        refined = {}
        signatures = {}
        conflict = False
        for x, c in classes.items():
            meter.add("refine", 2)
            pair = (x + "0", x + "1")
            for a, child in enumerate(pair):
                if child in classes:
                    proposal = [ids[classes[child]], edge[child]]
                    row = table[ids[c]]
                    if row[a] is not None and row[a] != proposal:
                        conflict = True
                    row[a] = proposal
            if all(y in classes for y in pair):
                sig = tuple((edge[y], classes[y]) for y in pair)
                refined[x] = signatures.setdefault(sig, len(signatures))
        if (
            not conflict
            and all(None not in row for row in table)
            and all(execute(("p",), x, {"p": table}, meter) == y for x, y in observed.items())
        ):
            return table
        classes = refined
    return None


def induce(rows, meter=None):
    """Peel off invertible context, then learn the missing middle instruction."""
    xs, ys = examples(rows)
    meter = Meter() if meter is None else meter
    for before, after in sorted(product(SHELLS, repeat=2), key=lambda p: len(p[0]) + len(p[1])):
        meter.add("attempt")
        evidence = {
            execute(before, x, {}, meter): execute(after, y, {}, meter) for x, y in zip(xs, ys)
        }
        machine = _infer(evidence, meter)
        if machine is not None:
            return {"code": [*before, "p", *reversed(after)], "machine": validate(machine)}
    return None


def witness(left, right):
    """Shortest disagreement, or None for exact equivalence of two stream tables."""
    validate(left)
    validate(right)
    queue = [(0, 0, "")]
    seen = {(0, 0)}
    for a, b, p in queue:
        for x in (0, 1):
            i, y = left[a][x]
            j, z = right[b][x]
            if y != z:
                return p + str(x)
            if (i, j) not in seen:
                seen.add((i, j))
                queue.append((i, j, p + str(x)))
    return None
