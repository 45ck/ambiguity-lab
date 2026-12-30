"""Learn when to escalate from bounded streams to an explicit string register."""

from itertools import accumulate
from random import Random

from ambiguity_lab.investment import learn_rule, signals, solve
from ambiguity_lab.recursive import assess, trial
from ambiguity_lab.registers import infer_loop
from ambiguity_lab.streams import Meter, execute

from .cases import BASE, probes, words
from .economics import SETTINGS, policy_cost, score


def prefix(x):
    return "".join(accumulate(x))


def panel(f):
    return {"train": [(x, f(x)) for x in words(4)], "check": [(x, f(x)) for x in probes(6333, 16)]}


def record(t):
    base = solve(t["train"], {"buy": True}, **SETTINGS)
    code = base["program"]
    bill = Meter()
    v = assess(code, t["check"], {"p": base["machine"]}, bill)
    rec = {
        "hit": code is not None,
        "base": base["work"],
        "check": bill.total,
        "correct": not (v["wrong"] or v["missing"]),
        "wrong": v["wrong"],
    }
    if code is not None:
        return rec
    inspect = Meter()
    features = signals(t["train"], inspect)
    setup = Meter()
    loop = infer_loop(t["train"], setup)
    verify = Meter()
    result = assess(["p"] if loop else None, t["check"], {"p": loop}, verify)
    return {
        **rec,
        "setup": setup.total,
        "features": features,
        "inspect": inspect.total,
        "run": verify.total,
        "fit": loop is not None,
        "solved": not (result["wrong"] or result["missing"]),
        "bad": result["wrong"],
    }


def practice():
    rng = Random(151)
    seen = set()
    for i in range(120):
        a, b, c = rng.choices(["state", "mirror", "bit", "flip", "0", "1"], k=3)

        def target(x, a=a, b=b, c=c, i=i):
            m = out = ""
            for d in x:
                env = {
                    "bit": d,
                    "flip": str(1 - int(d)),
                    "state": m,
                    "mirror": m[::-1],
                    "0": "0",
                    "1": "1",
                }
                out += env[b] + env[c]
                m = m + env[a] if i % 2 else env[a] + m
            if i % 4 == 0:
                out = out[::-1]
            if i % 4 == 1:
                out = out + "10"
            return out

        t = panel(target)
        key = tuple(t["train"])
        if key not in seen:
            seen.add(key)
            yield t


def calibrate():
    data = [record(t) for t in practice()]
    return {
        "examples": data,
        "training": policy_cost(data),
        "configs": [[p, *learn_rule(data, p)] for p in (0, 5000, 50000, 300000)],
    }


def transfer(learning):
    # Independent definitions. The incremental outputs use standard Python iteration.
    funcs = {
        "accumulate": prefix,
        "reverse_prefix": lambda x: "".join(s[::-1] for s in accumulate(x)),
        "prior": lambda x: prefix(x[:-1]),
        "repeat": lambda x: "".join(d * (i + 1) for i, d in enumerate(x)),
        "indexed": lambda x: "".join(str(i % 2) + s for i, s in enumerate(accumulate(x))),
        "width": lambda x: "".join("0" * i + b for i, b in enumerate(x)),
        "triangle": lambda x: "".join("1" * i for i in range(1, len(x) + 1)),
        "reverse_all": lambda x: prefix(x)[::-1],
        "mirror": lambda x: x + x[::-1],
        "concat": lambda x: x + x,
        "padded": lambda x: x.zfill(5),
        "blocks": lambda x: prefix(x)[::2],
    }
    seen = {tuple(t["train"]) for t in practice()}
    tests = {k: record(panel(f)) for k, f in funcs.items() if tuple(panel(f)["train"]) not in seen}
    panels = {}
    for p, rule, k in learning["configs"]:
        panels[str(p)] = {
            route: score(tests.values(), route, rule, p, 1)
            for route in ("never", "always", "learned", "oracle")
        }
    return {"tests": tests, "panels": panels}


def ambiguity():
    rows = panel(prefix)["train"]
    loop = infer_loop(rows)
    # The finite rival forgets everything every fourth symbol.
    states = words(3)
    finite = [[[states.index(x + a) if len(x) < 3 else 0, x + a] for a in "01"] for x in states]
    meter = Meter()
    models = [{"p": p} for p in (loop, finite)]
    for x, y in rows:
        assert all(execute(["p"], x, lib, meter) == y for lib in models)
    for x in words(6):
        replies = [execute(["p"], x, lib, meter) for lib in models]
        if replies[0] != replies[1]:
            return {
                "loop": loop,
                "rival": finite,
                "question": x,
                "answers": replies,
                "work": meter.total,
            }
    raise AssertionError("expected a separating question")


def run(learning, calibration):
    contrast = ambiguity()
    rows = []
    policy = learning["recursive"]["history"][0]["after"]
    for op, f in BASE.items():
        for order in ("before", "after"):

            def goal(x, f=f, order=order):
                return prefix(f(x)) if order == "before" else f(prefix(x))

            t = panel(goal)
            rows.append(
                {
                    "op": op,
                    "order": order,
                    **{
                        name: trial(t, lib, policy, expansions=12)
                        for name, lib in (
                            ("learned", {"p": contrast["loop"]}),
                            ("short", {"p": contrast["rival"]}),
                            ("none", {}),
                        )
                    },
                }
            )
    return {"ambiguity": contrast, "reuse": rows, **transfer(calibration)}
