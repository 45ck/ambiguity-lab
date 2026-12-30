"""Independent task constructors. Only training and check pairs reach the learner."""

from itertools import product
from random import Random

from ambiguity_lab.streams import Meter, induce, witness


def words(depth):
    return ["".join(t) for i in range(depth + 1) for t in product("01", repeat=i)]


def probes(seed, n=24):
    rng = Random(seed)
    out = {}
    while len(out) < n:
        x = "".join(rng.choices("01", k=rng.randrange(9, 30)))
        out[x] = None
    return list(out)


def tab(x):
    return x.replace("0", "\t").expandtabs(3).replace(" ", "0")


def diff(x):
    return "".join(str(int(a != b)) for a, b in zip("0" + x, x))


def double(x):
    return x.replace("1", "11")


def extra(x):
    return "".join(a * (1 + i % 2) for i, a in enumerate(x))


SOURCES = {"tabs": tab, "edges": diff, "double": double, "extra": extra}
SPECS = {
    "tabs": [[[0, "000"], [1, "1"]], [[0, "00"], [2, "1"]], [[0, "0"], [0, "1"]]],
    "edges": [[[0, "0"], [1, "1"]], [[0, "1"], [1, "0"]]],
    "double": [[[0, "0"], [0, "11"]]],
    "extra": [[[1, "0"], [1, "1"]], [[0, "00"], [0, "11"]]],
}


def learn(names):
    meter = Meter()
    machines = {}
    for name in names:
        result = induce([(x, SOURCES[name](x)) for x in words(5)], meter)
        assert result["code"] == ["p"]
        machine = result["machine"]
        assert witness(machine, SPECS[name]) is None
        machines[name] = machine
    return machines, meter.total


BASE = {
    "reverse": lambda x: "".join(reversed(x)),
    "flip": lambda x: "".join("01"[int(a == "0")] for a in x),
    "tail": lambda x: x[min(len(x), 1) :],
    "drop": lambda x: x[: max(0, len(x) - 1)],
    "odd": lambda x: "".join(a for i, a in enumerate(x) if i % 2),
    "even": lambda x: "".join(a for i, a in enumerate(x) if not i % 2),
    "runs": lambda x: "".join(a for i, a in enumerate(x) if not i or a != x[i - 1]),
    "rotate": lambda x: x[1:] + x[:1],
    "ones": lambda x: "1" * x.count("1"),
    "sort": lambda x: "".join(sorted(x)),
}
ALL = {**BASE, **SOURCES}
KNOWN = ("tabs", "edges", "double")
ROUNDS = 6
PRICE = 300000
LIMITS = {"expansions": 10, "depth": 5}


def target(code, x):
    for op in code:
        x = ALL[op](x)
    return x


def pack(seed, n, seen, families, checks=12):
    # Reject behaviours indistinguishable even on the short examples. A later
    # panel never influences an earlier one. The source code stays outside search.
    rng = Random(seed)
    tasks = []
    short = words(4)
    long = probes(seed, checks)
    for i in range(n):
        family = families[i % len(families)]
        for _ in range(5000):
            code = rng.choices(list(BASE), k=rng.choice((2, 3, 3, 4)))
            if family != "stock":
                code[rng.randrange(len(code))] = family
            signature = tuple(target(code, x) for x in short)
            if signature not in seen:
                seen.add(signature)
                break
        else:
            raise ValueError("insufficient distinct tasks")
        tasks.append(
            {
                "family": family,
                "source": code,
                "train": list(zip(short, signature)),
                "check": [(x, target(code, x)) for x in long],
            }
        )
    return tasks


def development():
    seen = {tuple(f(x) for x in words(4)) for f in [*ALL.values(), lambda x: x]}
    groups = ("stock", *KNOWN)
    train = pack(147, 24, seen, groups)
    gates = [pack(801 + i, 12, seen, groups) for i in range(ROUNDS)]
    return train, gates, seen
