"""One frontier for searching both bit-string programs and its own scoring programs."""

from dataclasses import dataclass

from .core import positive, require
from .streams import STOCK, Exhausted, Meter, apply, examples, execute, validate

FEATURES = ("depth", "miss", "gap", "distance", "change", "cost")
TERMS = FEATURES + tuple("-" + f for f in FEATURES)
BREADTH = ()
GREEDY = ("distance",)


def check_policy(code):
    require(
        isinstance(code, (tuple, list)) and len(code) <= 6 and all(op in TERMS for op in code),
        "invalid search policy",
    )
    return tuple(code)


def check_library(library):
    require(
        isinstance(library, dict)
        and len(library) <= 8
        and all(isinstance(k, str) and k.isidentifier() and k not in STOCK for k in library),
        "invalid instruction names",
    )
    for machine in library.values():
        if isinstance(machine, dict):
            from .registers import validate_loop

            validate_loop(machine)
        else:
            validate(machine)


@dataclass
class Node:
    path: tuple
    payload: object
    metrics: tuple  # miss, size gap, distance and cost, each per hundred
    features: tuple = ()


def priority(policy, features):
    return sum(
        (-1 if op.startswith("-") else 1) * features[FEATURES.index(op.lstrip("-"))]
        for op in policy
    )


class Frontier:
    """Retain unexpanded candidates. A new controller can re-rank this same frontier."""

    def __init__(self, root, depth, meter):
        self.depth = depth
        self.meter = meter
        self.nodes = [root]
        self.queue = {0: 0}
        self.policy = ()

    def score(self, node):
        if not node.path:
            return 0
        self.meter.add("rank", len(self.policy))
        return priority(self.policy, node.features)

    def order(self, policy):
        policy = check_policy(policy)
        if policy != self.policy:
            self.policy = policy
            self.queue = {i: self.score(self.nodes[i]) for i in self.queue}

    def add(self, parent, child):
        miss, gap, distance, cost = child.metrics
        child.features = (
            len(child.path) * 100 // self.depth,
            miss,
            gap,
            distance,
            distance - parent.metrics[2],
            cost,
        )
        self.nodes.append(child)
        if len(child.path) < self.depth:
            self.queue[len(self.nodes) - 1] = self.score(child)

    def take(self):
        self.meter.add("select", len(self.queue))
        i = min(self.queue, key=self.queue.get)
        self.queue.pop(i)
        return self.nodes[i]

    def grow(self, vocabulary, evaluate, expansions, stop):
        """Expand whole sibling groups unless solved or a hard resource cap fires."""
        for _ in range(expansions):
            if not self.queue:
                break
            parent = self.take()
            for token in vocabulary:
                self.meter.add("propose")
                child = evaluate(parent, token)
                if child is not None:
                    self.add(parent, child)
                if stop(child):
                    return child
        return None


def measure(outputs, target, meter, cost=0):
    n = len(outputs)
    miss = gap = distance = scale = 0
    for x, y in zip(outputs, target):
        span = max(len(x), len(y), 1)
        scale += span
        miss += x != y
        gap += abs(len(x) - len(y))
        distance += abs(len(x) - len(y)) + sum(a != b for a, b in zip(x, y))
    meter.add("compare", scale)
    return (100 * miss // n, 100 * gap // scale, 100 * distance // scale, cost)


def search(
    rows, library=None, policy=BREADTH, *, expansions=10, depth=5, budget=None, certify=False
):
    """Only the supplied training rows affect the path. Empty code is identity."""
    library = {} if library is None else library
    check_library(library)
    check_policy(policy)
    require(
        positive(expansions)
        and expansions <= 128
        and positive(depth)
        and depth <= 8
        and (budget is None or positive(budget)),
        "invalid search budget",
    )
    xs, ys = examples(rows)
    meter = Meter()
    if certify and not library and budget is None:
        # Every stock primitive is nonexpanding. One contrary observation suffices.
        for x, y in zip(xs, ys):
            meter.add("length_test")
            if len(y) > len(x):
                return {
                    "code": None,
                    "work": meter.total,
                    "counts": meter.counts,
                    "trace": [],
                    "best": None,
                    "over": False,
                }
    initial = measure(xs, ys, meter)
    if budget is not None and meter.total > budget:
        return {
            "code": None,
            "work": budget,
            "counts": {"interrupted": budget},
            "trace": [],
            "best": 100,
            "over": True,
        }
    meter.limit = budget
    root = Node((), xs, initial)
    frontier = Frontier(root, depth, meter)
    frontier.order(policy)
    seen = {xs: 0}
    trace = []
    scale = sum(1 + len(x) + len(y) for x, y in zip(xs, ys))

    def evaluate(parent, op):
        path = parent.path + (op,)
        trace.append(path)
        values = []
        cost = 0
        for x in parent.payload:
            y = apply(op, x, library, meter)
            cost += 1 + len(x)
            meter.add("read", 1 + len(x))
            if y is None:
                meter.add("overflow", 4097)
                return None
            meter.add("write", len(y))
            cost += len(y)
            values.append(y)
        values = tuple(values)
        if seen.get(values, depth + 1) <= len(path):
            return None
        seen[values] = len(path)
        metrics = measure(values, ys, meter, min(100, 50 * cost // scale))
        return Node(path, values, metrics)

    over = False

    def stop(child):
        return child is not None and child.payload == ys

    found = root if xs == ys else None
    if found is None:
        try:
            found = frontier.grow((*STOCK, *sorted(library)), evaluate, expansions, stop)
        except Exhausted:
            over = True
    code = list(found.path) if found is not None else None
    return {
        "code": code,
        "work": meter.total,
        "counts": meter.counts,
        "trace": trace,
        "best": min(n.metrics[2] for n in frontier.nodes),
        "over": over,
    }


def assess(code, checks, library, meter):
    """Use separate examples only after search. Record abstentions separately."""
    xs, ys = examples(checks)
    if code is None:
        return {"wrong": 0, "missing": len(xs)}
    wrong = missing = 0
    for x, y in zip(xs, ys):
        actual = execute(code, x, library, meter)
        meter.add("verify", max(1, len(y), len(actual or "")))
        missing += actual is None
        wrong += actual is not None and actual != y
    return {"wrong": wrong, "missing": missing}


def trial(task, library, policy, **limits):
    result = search(task["train"], library, policy, **limits)
    meter = Meter()
    verdict = assess(result["code"], task["check"], library, meter)
    return {
        **verdict,
        "fit": result["code"],
        "work": result["work"],
        "check": meter.total,
        "tries": len(result["trace"]),
        "best": result["best"],
        "over": result["over"],
    }


def evaluate_pack(tasks, library, policy, price, **limits):
    require(tasks and positive(price), "need tasks and positive failure price")
    rows = [trial(t, library, policy, **limits) for t in tasks]
    failures = sum(bool(r["wrong"] + r["missing"]) for r in rows)
    work = sum(r["work"] + r["check"] for r in rows)
    return {
        "failures": failures,
        "work": work,
        "loss": work + price * failures,
        "residual": sum(r["best"] for r in rows) // len(rows),
    }


class Apprentice:
    """The accepted program orders both future task search and future policy search."""

    def __init__(self, tasks, library, *, price, policy_depth=5, **limits):
        require(positive(policy_depth) and policy_depth <= 6, "invalid policy depth")
        self.tasks = tasks
        self.library = library
        self.limits = limits
        self.price = price
        self.meter = Meter()
        self.current = BREADTH
        self.tried = {()}
        self.history = []
        self.frontier = Frontier(self.node(()), policy_depth, self.meter)

    def node(self, path):
        score = self.evaluate(self.tasks, path, "development")
        n = len(self.tasks)
        miss = 100 * score["failures"] // n
        cost = 100 * score["work"] // (self.price * n)
        return Node(path, score, (miss, score["residual"], miss + cost, cost))

    def evaluate(self, tasks, path, kind):
        score = evaluate_pack(tasks, self.library, path, self.price, **self.limits)
        self.meter.add(kind, score["work"])
        return score

    def advance(self, gate, *, expansions=2, controller=None):
        require(positive(expansions) and expansions <= 64, "invalid proposal allowance")
        before = self.current
        order = before if controller is None else check_policy(controller)
        start = self.meter.total
        self.frontier.order(order)
        expanded = []
        offset = len(self.frontier.nodes)

        def child(parent, op):
            if op == TERMS[0]:
                expanded.append(list(parent.path))
            # Canonical sum, eliminating zero pairs and duplicate permutations.
            if (op[1:] if op.startswith("-") else "-" + op) in parent.path:
                return None
            path = tuple(sorted(parent.path + (op,)))
            if path in self.tried:
                return None
            self.tried.add(path)
            return self.node(path)

        self.frontier.grow(TERMS, child, expansions, lambda _: False)
        fresh = self.frontier.nodes[offset:]
        if not fresh:
            raise ValueError("policy space exhausted")
        best = min(fresh, key=lambda n: (n.payload["loss"], len(n.path), n.path))
        incumbent = self.evaluate(gate, before, "gate")
        candidate = self.evaluate(gate, best.path, "gate")
        if candidate["failures"] <= incumbent["failures"] and candidate["loss"] < incumbent["loss"]:
            self.current = best.path
        event = {
            "before": list(before),
            "controller": list(order),
            "expanded": expanded,
            "proposals": [[list(n.path), n.payload] for n in fresh],
            "challenger": list(best.path),
            "incumbent_gate": incumbent,
            "challenger_gate": candidate,
            "after": list(self.current),
            "increment": self.meter.total - start,
            "total": self.meter.total,
        }
        self.history.append(event)
        return event
