"""Discovery and replacement on small prefix tables. No final tasks are imported."""

from itertools import groupby, product
from random import Random

from ambiguity_lab.builders import Sample, build, fixed
from ambiguity_lab.replacement import compare, score
from ambiguity_lab.synthesis import mine, synthesize

DEPTH = {"count": 4, "stride": 5, "runs": 6}
LARGE = {"steps": 6, "limit": 1800, "trials": 150000}
SMALL = {"steps": 3, "limit": 500, "trials": 150000}
OLD = fixed()[0]


def fixture(kind, marked, labels=(0, 1)):
    def read(w):
        flags = [a in marked for a in w]
        if kind == "stride":
            flags = flags[::2]
        if kind == "runs":
            flags = [a for a, _ in groupby(flags)]
        return labels[int(sum(flags) % 3 == 0)]

    return read


def support(width, depth, read):
    return Sample(
        width, ((w, read(w)) for n in range(depth + 1) for w in product(range(width), repeat=n))
    )


def panel(width, low, high, count, seed):
    rng = Random(seed)
    words = {}
    for _ in range(20 * count):
        w = tuple(rng.randrange(width) for _ in range(rng.randint(low, high)))
        words[w] = None
        if len(words) == count:
            return list(words)
    raise ValueError("insufficient distinct words")


def development(kind):
    return [support(2, DEPTH[kind], fixture(kind, {i})) for i in (0, 1)]


def gate(kind):
    rows = []
    for i, roles in enumerate(
        (
            {0, 1},
            {2},
        )
    ):
        read = fixture(kind, roles, (9, 5) if not i else (2, 8))
        s = support(3, DEPTH[kind], read)
        rows.append((s, [(w, read(w)) for w in panel(3, 8, 12, 128, 4722 + i)]))
    return rows


def evaluate(b, exams):
    if b is None:
        return None
    return [score(build(b, s), s.checks(checks)) for s, checks in exams]


def run():
    records = {}
    for kind in DEPTH:
        training = development(kind)
        proposals = {"large": synthesize(training, **LARGE)}
        if kind == "runs":
            library = mine([e["large"]["builder"] for e in records.values() if e["validated"]])
            proposals.update(
                small=synthesize(training, **SMALL),
                reuse=synthesize(training, macros=library, **SMALL),
                reversed=synthesize(training, macros=[p[::-1] for p in library], **SMALL),
                single=synthesize(training, macros=library, pairs=1, **SMALL),
            )
        exams = gate(kind)
        chosen = "reuse" if kind == "runs" else "large"
        challenger = proposals[chosen]["builder"]
        decision = compare(OLD, challenger, exams)
        passed = bool(decision["rows"]) and all(
            r["consistent"] and not r["after"]["errors"] for r in decision["rows"]
        )
        records[kind] = {
            "training_labels": sum(len(s.words) for s in training),
            "gate_labels": sum(len(s.words) + len(v) for s, v in exams),
            "instructions": library if kind == "runs" else [],
            "chosen": chosen,
            "decision": decision,
            "validated": passed,
            "parents": {k: evaluate(e["large"]["builder"], exams) for k, e in records.items()},
            **{name: dict(r, gate=evaluate(r["builder"], exams)) for name, r in proposals.items()},
        }
    return records
