"""Learn new stateful operations from two independent standard-library interfaces."""

from datetime import date, timedelta
from io import BytesIO
from itertools import product

from ambiguity_lab.builders import Sample
from ambiguity_lab.replacement import compare
from ambiguity_lab.synthesis import harvest, synthesize

from .discovery import OLD, evaluate, panel
from .transfer import frozen


def calendar(w):
    day = date(2024, 1, 1)
    for a in w:
        day += timedelta(days=a)
    return day.weekday()


def cursor(w):
    buf = BytesIO(b"earth")
    for a in w:
        if a:
            buf.read(1)
        else:
            buf.seek(0)
    return buf.tell()


def sparse(width, read):
    alphabet = range(width)
    words = {w for n in range(5) for w in product(alphabet, repeat=n)}
    for token in alphabet:
        for n in range(1, 15):
            words.update((token,) * n + (a,) for a in alphabet)
    return Sample(width, [(w, read(w)) for w in sorted(words)])


def source(kind, marks, codes):
    def read(w):
        bits = [int(a in marks) for a in w[::2]]
        if kind == "period":
            signal = sum(bits) % 7 == 0
        else:
            suffix = "".join(map(str, bits)).split("0")[-1]
            signal = len(suffix) == 0 or len(suffix) >= 5
        return codes[int(signal)]

    return read


def gate(kind):
    tasks = []
    for i, marks in enumerate(({0, 1}, {2})):
        f = source(kind, marks, (5 + i, 2 + i))
        tasks.append((sparse(3, f), [(w, f(w)) for w in panel(3, 17, 34, 128, 19290 + i)]))
    return tasks


def run():
    donors = [sparse(2, f) for f in (calendar, cursor)]
    tables = harvest(donors)
    damaged = {name: [[a, 0] for a, b in t] for name, t in tables.items()}
    variants = {"neither": {}, "both": tables, "damaged": damaged, "single": tables}
    variants.update({k: {k: v} for k, v in tables.items()})
    result = {"donors": tables, "donor_calls": sum(len(t.words) for t in donors), "cases": {}}
    for kind in ("period", "saturation"):
        train = [sparse(2, source(kind, {i}, (0, 1))) for i in range(2)]
        runs = {
            name: synthesize(
                train, folds=lib, steps=4, limit=720, pairs=1 if name == "single" else 2
            )
            for name, lib in variants.items()
        }
        exams = gate(kind)
        previous = {k: evaluate(v[v["chosen"]]["builder"], exams) for k, v in frozen().items()}
        result["cases"][kind] = {
            "support": sum(len(s.words) for s in train),
            "gate_labels": sum(len(s.words) + len(c) for s, c in exams),
            "arms": {k: dict(v, gate=evaluate(v["builder"], exams)) for k, v in runs.items()},
            "previous": previous,
            "decision": compare(OLD, runs["both"]["builder"], exams),
        }
    return result
