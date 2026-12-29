"""Exact, finite, one-use observations with optional noisy replies and terminal losses."""

from __future__ import annotations

from collections import defaultdict
from dataclasses import dataclass
from fractions import Fraction as F
from functools import lru_cache
from heapq import heappop, heappush
from itertools import count
from math import gcd, lcm

from .core import Limit, entropy, label, positive, require


def amount(value, name, *, strict=False):
    """Do not silently turn binary floating-point approximations into prices."""
    require(type(value) in (str, int, F), f"{name} needs an integer or rational string")
    try:
        x = F(value)
    except (ValueError, ZeroDivisionError) as exc:
        raise ValueError(f"invalid {name}") from exc
    require(
        x > 0 if strict else x >= 0, f"{name} must be {'positive' if strict else 'nonnegative'}"
    )
    return x


def distribution(value):
    if label(value):
        return {value: F(1)}
    require(
        isinstance(value, dict) and value and all(map(label, value)),
        "invalid answer or distribution",
    )
    weights = {k: amount(v, "likelihood weight") for k, v in value.items()}
    total = sum(weights.values())
    require(total > 0, "each answer needs positive total weight")
    return {k: v / total for k, v in weights.items() if v}


def integers(values):
    denominator = lcm(*(x.denominator for x in values))
    return [int(v * denominator) for v in values]


def reduce_mass(items):
    divisor = gcd(*(n for _, n in items))
    return tuple((i, n // divisor) for i, n in items)


@dataclass(frozen=True)
class _Choice:
    losses: tuple
    best: tuple
    shared: tuple
    risk: F
    floor: F


@dataclass(frozen=True, eq=False)
class _Plan:
    total: F
    spend: F
    worst: F
    switch: F
    action: str = ""
    question: str = ""
    children: tuple = ()

    def key(self):
        return self.total, self.spend, self.worst, self.question

    def spend_key(self):
        return self.spend, self.worst, self.question

    def record(self):
        nodes = []
        ids = {}

        def visit(p):
            if p not in ids:
                ids[p] = len(nodes)
                row = {
                    "expected_total": str(p.total),
                    "expected_spend": str(p.spend),
                    "expected_loss": str(p.total - p.spend),
                    "max_spend": str(p.worst),
                    "change_probability": str(p.switch),
                }
                nodes.append(row)
                if p.action:
                    row["action"] = p.action
                else:
                    row["question"] = p.question
                    row["answers"] = {
                        a: {"probability": str(prob), "node": visit(child)}
                        for a, prob, child in p.children
                    }
            return ids[p]

        visit(self)
        return {"root": 0, "nodes": nodes}


def follow(plan, answers):
    """Read a policy until it terminates or needs an observation. Never acquire it."""
    require(isinstance(answers, dict), "answers must be an object")
    node = plan["nodes"][plan["root"]]
    path = []
    while "question" in node and node["question"] in answers:
        q = node["question"]
        a = answers[q]
        require(label(a) and a in node["answers"], f"unexpected answer for {q}")
        path.append(q)
        node = plan["nodes"][node["answers"][a]["node"]]
    return dict(used=path, **node)


@dataclass(frozen=True)
class _Change:
    cost: F
    probability: F
    path: tuple
    best: tuple
    margin: F

    def key(self):
        return self.cost, len(self.path), -self.probability, self.path

    def record(self):
        return {
            "cost": str(self.cost),
            "probability": str(self.probability),
            "evidence": dict(self.path),
            "best": list(self.best),
            "advantage": str(self.margin),
        }


class Decision:
    """Known finite states. Observation channels are independent conditional on a state."""

    def __init__(self, data, *, mistake=None):
        require(
            isinstance(data, dict) and set(data) == {"worlds", "questions"},
            "expected questions and worlds",
        )
        rows, qs = data["worlds"], data["questions"]
        require(isinstance(rows, list) and rows, "worlds must be a nonempty list")
        require(isinstance(qs, dict) and all(map(label, qs)), "invalid questions")
        if mistake is not None:
            penalty = amount(mistake, "mistake cost", strict=True)
            actions = set()
            for row in rows:
                require(
                    isinstance(row, dict)
                    and {"id", "actions", "answers"}
                    <= row.keys()
                    <= {"id", "weight", "actions", "answers"},
                    "mistake cost requires action lists",
                )
                valid = row["actions"]
                require(
                    isinstance(valid, list)
                    and valid
                    and all(map(label, valid))
                    and len(set(valid)) == len(valid),
                    "each world needs a nonempty list of unique acceptable actions",
                )
                actions.update(valid)
            rows = [
                {
                    "id": row["id"],
                    "weight": row.get("weight", 1),
                    "answers": row["answers"],
                    "losses": {a: 0 if a in row["actions"] else penalty for a in actions},
                }
                for row in rows
            ]
        self.costs = {q: amount(qs[q], "question cost") for q in sorted(qs)}
        table = {}
        for r in rows:
            require(
                isinstance(r, dict)
                and {"id", "losses", "answers"}
                <= r.keys()
                <= {"id", "weight", "losses", "answers"},
                "expected id, losses, answers and optional weight. Use --mistake for action-list cases",
            )
            require(label(r["id"]) and r["id"] not in table, "invalid or duplicate world id")
            require(
                isinstance(r["losses"], dict) and r["losses"] and all(map(label, r["losses"])),
                "invalid actions",
            )
            require(
                isinstance(r["answers"], dict) and set(r["answers"]) == set(qs),
                "missing or extra observations",
            )
            table[r["id"]] = r
        self.names = tuple(sorted(table))
        rows = [table[n] for n in self.names]
        self.actions = tuple(sorted(rows[0]["losses"]))
        require(
            all(set(r["losses"]) == set(self.actions) for r in rows),
            "all worlds need the same loss columns",
        )
        self.losses = tuple(
            tuple(amount(r["losses"][a], "loss") for a in self.actions) for r in rows
        )
        self.minima = tuple(map(min, self.losses))
        weights = integers([amount(r.get("weight", 1), "world weight", strict=True) for r in rows])
        self.prior = reduce_mass(list(enumerate(weights)))
        self.channels = {}
        for q in self.costs:
            ps = [distribution(r["answers"][q]) for r in rows]
            # A common denominator is essential. Per-row counts need not have the same total.
            scale = lcm(*(v.denominator for d in ps for v in d.values()))
            self.channels[q] = tuple({a: int(v * scale) for a, v in row.items()} for row in ps)

        # Exchangeable tests can be consumed in name order. Each remains
        # independently observable once, including identical noisy channels.
        groups = {}
        self.kind = {}
        for q, rows in self.channels.items():
            signature = (self.costs[q], tuple(tuple(sorted(r.items())) for r in rows))
            self.kind[q] = groups.setdefault(signature, q)

    def representatives(self, left, start=0):
        seen = set()
        for i in range(start, len(left)):
            kind = self.kind[left[i]]
            if kind not in seen:
                seen.add(kind)
                yield i, left[i]

    def split(self, belief, q):
        buckets = defaultdict(list)
        total = 0
        for i, n in belief:
            for a, w in self.channels[q][i].items():
                buckets[a].append((i, n * w))
                total += n * w
        return tuple(
            (a, F(sum(n for i, n in items), total), reduce_mass(items))
            for a, items in sorted(buckets.items())
        )

    def condition(self, given):
        require(
            isinstance(given, dict)
            and given.keys() <= self.costs.keys()
            and all(map(label, given.values())),
            "invalid evidence or unknown question",
        )
        belief = self.prior
        for q in sorted(given):
            belief = next((b for a, p, b in self.split(belief, q) if a == given[q]), None)
            require(
                belief is not None,
                "impossible evidence. Check the observation or add missing worlds",
            )
        return belief

    def choice(self, belief):
        total = sum(n for i, n in belief)
        losses = tuple(
            sum(n * self.losses[i][j] for i, n in belief) / total for j in range(len(self.actions))
        )
        floor = sum(n * self.minima[i] for i, n in belief) / total
        risk = min(losses)
        best = tuple(a for a, x in zip(self.actions, losses) if x == risk)
        # Equality with perfect information implies every positive-mass world agrees.
        return _Choice(losses, best, best if risk == floor else (), risk, floor)

    def _start(self, given, current, budget, limit):
        require(positive(limit), "limit must be a positive integer")
        start = self.condition(given)
        left = tuple(q for q in self.costs if q not in given)
        cap = (
            sum((self.costs[q] for q in left), F(0)) if budget is None else amount(budget, "budget")
        )
        incumbent = self.choice(start).best[0] if current is None else current
        require(incumbent in self.actions, "unknown current action")
        return start, left, cap, incumbent

    def cheapest(self, given=None, *, current=None, budget=None, limit=50000):
        """Cost-ordered subset search, independent of full policy construction."""
        given = {} if given is None else given
        start, left, cap, incumbent = self._start(given, current, budget, limit)
        index = self.actions.index(incumbent)
        left = sorted(left, key=lambda q: (self.costs[q], q))
        serial = count()
        queue = [(F(0), 0, next(serial), start, 0, F(1), ())]
        witness = None
        visited = 0
        while queue:
            cost, length, _, belief, first, prob, path = heappop(queue)
            if witness and (cost, length) > (witness.cost, len(witness.path)):
                break
            visited += 1
            info = self.choice(belief)
            if incumbent not in info.best:
                item = _Change(
                    cost, prob, tuple(sorted(path)), info.best, info.losses[index] - info.risk
                )
                if witness is None or item.key() < witness.key():
                    witness = item
                continue
            if info.shared or witness:
                continue
            for j, q in self.representatives(left, first):
                price = cost + self.costs[q]
                if price > cap:
                    break
                for answer, p, after in self.split(belief, q):
                    if after == belief:
                        continue
                    if visited + len(queue) >= limit:
                        raise Limit(
                            "evidence search limit exceeded. Reduce observations or raise --limit"
                        )
                    heappush(
                        queue,
                        (
                            price,
                            length + 1,
                            next(serial),
                            after,
                            j + 1,
                            prob * p,
                            path + ((q, answer),),
                        ),
                    )
        return {
            "current": incumbent,
            "given": dict(given),
            "remaining_budget": str(cap),
            "cheapest_change": witness.record() if witness else None,
            "states": visited,
        }

    def analyze(self, given=None, *, current=None, budget=None, limit=50000, compare=False):
        """Return a JSON-ready report. All monetary and probability values are exact strings."""
        given = {} if given is None else given
        start, left, cap, current = self._start(given, current, budget, limit)
        search = _Search(self, current, limit, compare)
        try:
            return search.report(start, left, cap, given)
        except RecursionError as exc:
            raise Limit("observation search exceeds recursion budget") from exc
        finally:
            search.visit.cache_clear()
            search.choice.cache_clear()
            search.split.cache_clear()


class _Search:
    def __init__(self, model, current, limit, compare):
        self.model = model
        self.current = current
        self.index = model.actions.index(current)
        self.limit = limit
        self.compare = compare
        self.visited = 0
        self.choice = lru_cache(None)(model.choice)
        self.split = lru_cache(None)(model.split)
        self.visit = lru_cache(None)(self._visit)

    def stop(self, c):
        keep = self.current in c.best
        return _Plan(
            c.risk, F(0), F(0), F(int(not keep)), action=self.current if keep else c.best[0]
        )

    def combine(self, q, children):
        cost = self.model.costs[q]
        return _Plan(
            cost + sum(p * t.total for a, p, t in children),
            cost + sum(p * t.spend for a, p, t in children),
            cost + max(t.worst for a, p, t in children),
            sum(p * t.switch for a, p, t in children),
            question=q,
            children=children,
        )

    def _visit(self, belief, left, cap):
        self.visited += 1
        if self.visited > self.limit:
            raise Limit("adaptive state limit exceeded. Reduce observations or raise --limit")
        info = self.choice(belief)
        stop = self.stop(info)
        change = None
        plans = {
            "optimal": stop,
            "certainty": stop if info.shared else None,
            "guaranteed_change": None,
        }
        if self.compare:
            plans.update(myopic=stop, cheapest=stop, entropy=stop)
        if stop.switch:
            change = _Change(F(0), F(1), (), info.best, info.losses[self.index] - info.risk)
            plans["guaranteed_change"] = stop
        if info.shared:
            return plans, change
        scores = {}
        for _, q in self.model.representatives(left):
            cost = self.model.costs[q]
            if cost > cap:
                continue
            branches = self.split(belief, q)
            if all(b == belief for _, _, b in branches):
                continue
            future = tuple(x for x in left if x != q)
            children = []
            for a, p, b in branches:
                options, w = self.visit(b, future, cap - cost)
                children.append((a, p, options))
                if w and not stop.switch:
                    candidate = _Change(
                        cost + w.cost,
                        p * w.probability,
                        tuple(sorted(((q, a),) + w.path)),
                        w.best,
                        w.margin,
                    )
                    if change is None or candidate.key() < change.key():
                        change = candidate
            for k in ("optimal", "certainty", "guaranteed_change"):
                if (k == "guaranteed_change" and stop.switch) or any(
                    d[k] is None for a, p, d in children
                ):
                    continue
                candidate = self.combine(q, tuple((a, p, d[k]) for a, p, d in children))
                rank = _Plan.key if k == "optimal" else _Plan.spend_key
                if plans[k] is None or rank(candidate) < rank(plans[k]):
                    plans[k] = candidate
            if self.compare:
                local = stop.total - cost - sum(p * self.choice(b).risk for _, p, b in branches)
                prior = entropy(n for _, n in belief)
                gain = prior - sum(float(p) * entropy(n for _, n in b) for a, p, b in branches)
                for k, rank in [
                    ("myopic", (-local, cost, q)),
                    ("cheapest", (cost, q)),
                    ("entropy", (0 if cost == 0 else 1, -F(gain) / (cost or 1), q)),
                ]:
                    if k == "myopic" and local <= 0:
                        continue
                    if k not in scores or rank < scores[k]:
                        scores[k] = rank
                        plans[k] = self.combine(q, tuple((a, p, d[k]) for a, p, d in children))
        return plans, change

    def fixed(self, start, left, cap):
        # Pay for every observation in the chosen set before inspecting any answers.
        best = (self.choice(start).risk, F(0), ())
        visited = 0
        # Extend each subset once. Prune when even perfect information
        # would fail to repay the prefix. Track actual branches, not just subsets.
        floor = self.choice(start).floor

        def extend(first, subset, spent, states):
            nonlocal best, visited
            for j, q in self.model.representatives(left, first):
                visited += 1
                if visited > self.limit:
                    raise Limit("fixed search limit exceeded")
                cost = spent + self.model.costs[q]
                if cost > cap or cost + floor > best[0]:
                    continue
                nxt = defaultdict(F)
                for prior, mass in states.items():
                    for _, p, b in self.split(prior, q):
                        visited += 1
                        if visited > self.limit:
                            raise Limit("fixed search limit exceeded")
                        nxt[b] += mass * p
                risk = sum(p * self.choice(b).risk for b, p in nxt.items())
                selected = subset + (q,)
                best = min(best, (cost + risk, cost, selected))
                if risk > floor:
                    extend(j + 1, selected, cost, nxt)

        extend(0, (), F(0), {start: F(1)})
        total, cost, questions = best
        return {
            "questions": list(questions),
            "expected_total": str(total),
            "spend": str(cost),
            "expected_loss": str(total - cost),
        }

    def report(self, start, left, cap, given):
        info = self.choice(start)
        plans, w = self.visit(start, left, cap)
        total = sum(n for i, n in start)
        probes = []
        first_of_kind = {}
        for q in left:
            cost = self.model.costs[q]
            branches = self.split(start, q)
            first = None
            rep = first_of_kind.setdefault(self.model.kind[q], q)
            future = tuple(x for x in left if x != rep)
            if cost <= cap:
                # Even a constant observation can exhaust funds for a useful next test.
                if info.shared:
                    first = cost + info.risk
                else:
                    first = cost + sum(
                        p * self.visit(b, future, cap - cost)[0]["optimal"].total
                        for a, p, b in branches
                    )
            gross = info.risk - sum(p * self.choice(b).risk for a, p, b in branches)
            answers = {}
            switch = F(0)
            for a, p, b in branches:
                after = self.choice(b)
                gap = after.losses[self.index] - after.risk
                if gap > 0:
                    switch += p
                answers[a] = {
                    "probability": str(p),
                    "best": list(after.best),
                    "advantage": str(gap),
                    "risk": str(after.risk),
                    "certain": bool(after.shared),
                }
            probes.append(
                {
                    "question": q,
                    "cost": str(cost),
                    "affordable": cost <= cap,
                    "total_if_first": None if first is None else str(first),
                    "regret_if_first": None
                    if first is None
                    else str(first - plans["optimal"].total),
                    "answers": answers,
                    "change_probability": str(switch),
                    "gross_value": str(gross),
                    "net_value": str(gross - cost),
                }
            )
        probes.sort(key=lambda r: (F(r["cost"]), r["question"]))
        result = {
            "given": dict(given),
            "current": self.current,
            "remaining_budget": str(cap),
            "posterior": {self.model.names[i]: str(F(n, total)) for i, n in start},
            "expected_loss": dict(zip(self.model.actions, map(str, info.losses))),
            "best_now": list(info.best),
            "certain_now": list(info.shared),
            "risk_now": str(info.risk),
            "perfect_information_value": str(info.risk - info.floor),
            "cheapest_change": w.record() if w else None,
            "observations": probes,
            "plans": {name: p.record() if p else None for name, p in plans.items()},
            "net_saving": str(info.risk - plans["optimal"].total),
            "states": self.visited,
        }
        if self.compare:
            result["fixed"] = self.fixed(start, left, cap)
        return result
