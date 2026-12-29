"""Decision trees over explicit, finite, deterministic views of the world."""

from __future__ import annotations

from dataclasses import dataclass
from fractions import Fraction
from functools import lru_cache
from itertools import combinations
from math import log2
from typing import Optional


class Limit(ValueError):
    """Search stopped before a result was established."""


def require(condition, message):
    if not condition:
        raise ValueError(message)


def label(s):
    return isinstance(s, str) and bool(s) and s == s.strip() and s.isprintable()


def positive(n):
    return type(n) is int and n > 0


@dataclass(frozen=True)
class World:
    name: str
    weight: int
    actions: frozenset[str]
    answers: tuple[str, ...]


@dataclass(frozen=True)
class Tree:
    worlds: tuple[str, ...]
    actions: tuple[str, ...] = ()
    question: Optional[str] = None
    branches: tuple[tuple[str, Tree], ...] = ()
    expected: Optional[Fraction] = Fraction(0)
    worst: Optional[int] = 0
    obstruction: tuple[str, ...] = ()

    def record(self):
        """Exact mean as a rational string. Null cost means impossible."""
        state = "unresolved" if self.obstruction else "ask" if self.question else "settled"
        result = dict(status=state, worlds=list(self.worlds), actions=list(self.actions),
                      expected_cost=None if self.expected is None else str(self.expected),
                      worst_cost=self.worst)
        if self.obstruction:
            result["indistinguishable_conflict"] = list(self.obstruction)
        if self.question:
            result["question"] = self.question
            result["branches"] = {k: v.record() for k, v in self.branches}
        return result


def entropy(masses):
    counts = tuple(masses)
    total = sum(counts)
    # Underflowing masses have zero representable contribution. Only the
    # entropy heuristic uses floating point. Expected costs use fractions.
    return sum(-p * log2(p) for p in (n / total for n in counts) if p > 0)


class Problem:
    """Each row describes one reading, its admissible outputs and observable answers."""

    def __init__(self, data):
        require(isinstance(data, dict) and set(data) == {"questions", "worlds"},
                "expected questions and worlds")
        queries, rows = data["questions"], data["worlds"]
        require(isinstance(queries, dict) and all(label(k) and positive(v)
                for k, v in queries.items()), "questions need names and positive integer costs")
        require(isinstance(rows, list) and rows, "worlds must be a nonempty list")
        self.names = tuple(sorted(queries))
        self.costs = tuple(queries[k] for k in self.names)
        worlds = {}
        for row in rows:
            required = {"id", "actions", "answers"}
            require(isinstance(row, dict) and required <= row.keys() <= required | {"weight"},
                    "each world needs id, actions, answers and optional weight")
            name, acts, obs = row["id"], row["actions"], row["answers"]
            require(label(name) and name not in worlds, "invalid or duplicate world id")
            weight = row.get("weight", 1)
            require(positive(weight), "weight must be a positive integer")
            require(isinstance(acts, list) and all(map(label, acts)) and
                    len(set(acts)) == len(acts), "actions must be unique nonblank strings")
            require(isinstance(obs, dict) and set(obs) == set(queries) and
                    all(map(label, obs.values())), "every world needs exactly one answer per question")
            worlds[name] = World(name, weight, frozenset(acts), tuple(obs[k] for k in self.names))
        self.worlds = tuple(worlds[k] for k in sorted(worlds))

    def condition(self, given=None):
        given = {} if given is None else given
        require(isinstance(given, dict) and set(given) <= set(self.names)
                and all(map(label, given.values())), "invalid observations or unknown question")
        filters = [(self.names.index(q), a) for q, a in given.items()]
        left = tuple(w for w in self.worlds if all(w.answers[i] == a for i, a in filters))
        require(left, "no world matches this evidence, check the model or the observation")
        return left

    @staticmethod
    def common(rows):
        return tuple(sorted(frozenset.intersection(*(w.actions for w in rows))))

    @staticmethod
    def groups(rows, indices):
        cells = {}
        for w in rows:
            key = tuple(w.answers[i] for i in indices)
            cells.setdefault(key, []).append(w)
        return [(k, tuple(v)) for k, v in sorted(cells.items())]

    def conflict(self, rows):
        """Inclusion-minimal group without a common action. Pair tests can miss it."""
        if self.common(rows):
            return ()
        group = list(rows)
        for w in reversed(rows):
            smaller = [v for v in group if v != w]
            if smaller and not self.common(smaller):
                group = smaller
        return tuple(w.name for w in group)

    def diagnose(self, given=None):
        rows = self.condition(given)
        witness = self.conflict(rows)
        group = [w for w in rows if w.name in witness]
        return dict(count=len(rows), shared=list(self.common(rows)),
                    world_entropy_bits=round(entropy(w.weight for w in rows), 6),
                    conflicting_worlds=list(witness),
                    separating_questions=[q for i, q in enumerate(self.names)
                                          if len({w.answers[i] for w in group}) > 1])

    def fixed(self, given=None, *, limit=50000):
        """Cheapest nonadaptive set. A separate bound applies to subsets examined."""
        require(positive(limit), "limit must be a positive integer")
        rows = self.condition(given)
        usable = [i for i in range(len(self.names)) if len(self.groups(rows, (i,))) > 1]
        best = None
        checked = 0
        for size in range(len(usable) + 1):
            for ix in combinations(usable, size):
                checked += 1
                if checked > limit:
                    raise Limit("fixed subset budget exhausted")
                cost = sum(self.costs[i] for i in ix)
                if best and cost >= best[0]:
                    continue
                if all(self.common(cell) for _, cell in self.groups(rows, ix)):
                    best = cost, [self.names[i] for i in ix]
                    if not cost:
                        return best
        return best

    def solve(self, given=None, *, goal="action", policy="expected", limit=50000):
        """Find a complete decision policy, or exhibit a group no question can separate."""
        require(goal in {"action", "identity"}, "goal must be action or identity")
        require(policy in {"expected", "worst", "entropy"}, "invalid policy")
        require(positive(limit), "limit must be a positive integer")
        rows = self.condition(given)
        identify = goal == "identity"
        # Full answer signatures certify feasibility independently of query order.
        for _, cell in self.groups(rows, range(len(self.names))):
            if identify and len(cell) > 1:
                bad = tuple(w.name for w in cell[:2])
            else:
                bad = () if identify else self.conflict(cell)
            if bad:
                return Tree(tuple(w.name for w in rows), expected=None, worst=None, obstruction=bad)

        visited = 0

        def mass(group):
            return sum(w.weight for w in group)

        @lru_cache(maxsize=None)
        def visit(group):
            nonlocal visited
            visited += 1
            if visited > limit:
                raise Limit("adaptive state budget exhausted")
            keys = tuple(w.name for w in group)
            if identify:
                common = keys if len(group) == 1 else ()
            else:
                common = self.common(group)
            if common:
                return Tree(keys, common)
            splits = []
            for i, name in enumerate(self.names):
                cells = self.groups(group, (i,))
                if len(cells) > 1:
                    splits.append((i, name, cells))
            if policy == "entropy":
                def gain(split):
                    i, name, cells = split
                    return (-entropy(mass(c) for _, c in cells) / self.costs[i], name)
                splits = [min(splits, key=gain)]
            candidates = []
            for i, name, cells in splits:
                children = tuple((answer[0], visit(cell)) for answer, cell in cells)
                mean = self.costs[i] + sum(Fraction(mass(cell), mass(group)) * child.expected
                                           for (_, cell), (_, child) in zip(cells, children))
                worst = self.costs[i] + max(child.worst for _, child in children)
                candidates.append(Tree(keys, question=name, branches=children,
                                       expected=mean, worst=worst))
            if policy == "worst":
                return min(candidates, key=lambda t: (t.worst, t.expected, t.question))
            return min(candidates, key=lambda t: (t.expected, t.worst, t.question))

        try:
            return visit(rows)
        except RecursionError as exc:
            raise Limit("decision tree exceeds Python recursion budget") from exc
