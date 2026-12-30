"""Run learned search programs on local bit strings, with optional retraining."""

import json

from .core import positive, require
from .investment import escalate
from .recursive import Apprentice, assess, check_library, check_policy
from .streams import Meter, bits, examples, execute


def register(parser):
    parser.add_argument("file", help="JSON case or - for stdin")
    parser.add_argument("--predict", help="Input bits, including the empty string")
    parser.add_argument(
        "--baseline", action="store_true", help="Only use the initial operations and order"
    )
    parser.add_argument(
        "--json", action="store_true", help="Include learned programs, counts and decisions"
    )


def _rule(rule, depth=0):
    require(isinstance(rule, dict), "invalid rule")
    if "buy" in rule:
        require(len(rule) == 1 and type(rule["buy"]) is bool, "need one boolean buy field")
        return rule
    require(
        depth < 2
        and set(rule) == {"feature", "max", "left", "right"}
        and rule["feature"] in ("rows", "expanded", "missing", "offset", "prefix", "suffix")
        and type(rule["max"]) is int,
        "invalid threshold rule",
    )
    _rule(rule["left"], depth + 1)
    _rule(rule["right"], depth + 1)
    return rule


def _train(config, library, rows):
    require(
        isinstance(config, dict)
        and set(config) == {"tasks", "gates", "price"}
        and positive(config["price"]),
        "need tasks, gates and a positive error price",
    )
    tasks, gates = config["tasks"], config["gates"]
    require(isinstance(gates, list) and 1 <= len(gates) <= 8, "need 1 to 8 gates")
    seen = {tuple(sorted(rows))}
    for pack in [tasks, *gates]:
        require(isinstance(pack, list) and 1 <= len(pack) <= 32, "need 1 to 32 tasks per panel")
        for t in pack:
            require(
                isinstance(t, dict) and set(t) == {"train", "check"}, "need train and check pairs"
            )
            xs, ys = examples(t["train"])
            checks, _ = examples(t["check"])
            key = tuple(sorted(zip(xs, ys)))
            require(
                key not in seen and not set(xs).intersection(checks),
                "separate the tasks and keep their check inputs out of fitting",
            )
            require(
                len(xs) <= 64 and len(checks) <= 64 and max(map(len, xs + ys + checks)) <= 128,
                "reduce the training set",
            )
            seen.add(key)
    agent = Apprentice(tasks, library, price=config["price"])
    for gate in gates:
        agent.advance(gate)
    return agent


def run(data, query=None, baseline=False):
    require(
        isinstance(data, dict)
        and "examples" in data
        and set(data) <= {"examples", "audit", "library", "policy", "train", "stream", "register"},
        "need examples and supported case fields",
    )
    require(query is None or bits(query), "prediction input must contain only bits")
    xs, ys = examples(data["examples"])
    rows = list(zip(xs, ys))
    library = data.get("library", {})
    check_library(library)
    require("p" not in library and len(library) < 8, "reserve p and one slot for invention")
    policy = check_policy(data.get("policy", []))
    require("policy" not in data or "train" not in data, "supply policy or train")
    stream = _rule(data.get("stream", {"buy": False}))
    loop = _rule(data.get("register", {"buy": False}))
    history = []
    training = 0
    if "audit" in data:
        tests, _ = examples(data["audit"])
        require(not set(xs).intersection(tests), "audit inputs must be separate")
    if baseline:
        library, policy, stream, loop = {}, (), {"buy": False}, {"buy": False}
    elif "train" in data:
        agent = _train(data["train"], library, rows)
        policy, history, training = agent.current, agent.history, agent.meter.total
    report = escalate(rows, stream, loop, policy, library, certify=not baseline)
    if "length_test" in report["counts"] and not report["counts"].get("compare"):
        report["obstruction"] = "stock operations cannot increase length"
    if report["machine"] is not None:
        library = {**library, "p": report["machine"]}
    meter = Meter()
    code = report["program"]
    status = "no fit" if code is None else "training only"
    if code is not None and "audit" in data:
        check = assess(code, data["audit"], library, meter)
        report["audit"] = check
        status = "rejected" if any(check.values()) else "passed supplied checks"
    if query is not None:
        value = None
        if code is not None and status != "rejected":
            value = execute(code, query, library, meter)
            if value is None:
                status = "prediction limit"
        report["prediction"] = value
    report.update(
        status=status,
        history=history,
        policy=list(policy),
        training=training,
        evaluation=meter.total,
        total=training + report["work"] + meter.total,
    )
    return report


def render(r):
    print("Status", r["status"])
    print("Order", json.dumps(r["policy"]) if r["policy"] else "breadth first")
    if "obstruction" in r:
        print("Skipped", r["obstruction"])
    print("Decision", r["action"])
    print("Work", r["total"])
    if r["program"] is not None:
        print("Program", " -> ".join(r["program"]) or "identity")
    if r["machine"] is not None:
        print("p =", json.dumps(r["machine"]))
    if "prediction" in r:
        print("Prediction", json.dumps(r["prediction"]))
