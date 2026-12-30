"""Learn predictive states from a resettable experiment. The teacher returns only the last reading."""

from collections import deque
from itertools import product

from .core import label, positive, require


def breadth(width, depth):
    """Enumerate each eligible word once. Single steps are acquired during initialisation."""
    for size in range(2, depth + 1):
        yield from product(range(width), repeat=size)


def predict_sequence(model, sequence):
    """Predict the last response without any access to the teacher."""
    require(isinstance(sequence, (tuple, list)) and sequence, "expected a nonempty sequence")
    state = 0
    states = model["states"]
    for token in sequence:
        require(type(token) is int and 0 <= token < model["width"], "invalid control")
        edge = states[state]["edges"][token]
        state = edge["to"]
    return edge["output"]


def separating_tests(model):
    """Shortest distinguishing continuation for each pair in a learned machine, if one exists."""
    states = model["states"]
    tests = []
    for i in range(len(states)):
        for j in range(i + 1, len(states)):
            queue = deque([(i, j, ())])
            seen = {(i, j)}
            answer = None
            while queue and answer is None:
                a, b, word = queue.popleft()
                for symbol, (left, right) in enumerate(zip(states[a]["edges"], states[b]["edges"])):
                    path = word + (symbol,)
                    if left["output"] != right["output"]:
                        answer = list(path)
                        break
                    pair = tuple(sorted((left["to"], right["to"])))
                    if pair[0] != pair[1] and pair not in seen:
                        queue.append((*pair, path))
                        seen.add(pair)
            tests.append({"states": [i, j], "test": answer})
    return tests


class _Stop(Exception):
    pass


class _Lab:
    def __init__(self, width, read, budget, depth):
        self.width = width
        self.read = read
        self.budget = budget
        self.depth = depth
        self.cache = {}
        self.log = []
        self.tests = []
        self.proposals = 0

    def measure(self, word, purpose):
        if word not in self.cache:
            if len(word) > self.depth:
                raise _Stop("sequence limit")
            if len(self.cache) >= self.budget:
                raise _Stop("query limit")
            # Log a committed query before observing its answer.
            q = {"sequence": list(word), "purpose": purpose}
            self.log.append(q)
            y = self.read(word)
            require(label(y), "the teacher must return a nonempty printable string")
            q["output"] = y
            self.cache[word] = y
        return self.cache[word]

    def fit(self):
        # Breadth-first access words are shortest paths in the candidate model.
        # Every row is a vector of *observed* replies to self-generated questions.
        rows = {}
        access = []
        states = []

        def intern(history):
            row = tuple(self.measure(history + t, "state test") for t in self.tests)
            if row not in rows:
                rows[row] = len(rows)
                access.append(history)
                states.append({"access": list(history), "signature": list(row), "edges": []})
            return rows[row]

        intern(())
        for i, h in enumerate(access):
            for a in range(self.width):
                word = h + (a,)
                y = self.measure(word, "transition")
                child = intern(word)
                states[i]["edges"].append({"output": y, "to": child})
        return {"width": self.width, "states": states, "tests": [list(t) for t in self.tests]}

    def split(self, model, word):
        """Localise a failed prediction by replacing prefixes with their predicted representatives."""
        states = model["states"]
        path = [0]
        for a in word:
            path.append(states[path[-1]]["edges"][a]["to"])
        # Compare adjacent replacements starting with the shortest continuation.
        # The unreplaced response differs from the final predicted output, so
        # some adjacent pair must disagree even if the replies fluctuate.
        for i in range(len(word) - 1, 0, -1):
            a = tuple(states[path[i - 1]]["access"]) + (word[i - 1],)
            b = tuple(states[path[i]]["access"])
            if a == b:
                continue
            t = word[i:]
            left = self.measure(a + t, "contrast")
            right = self.measure(b + t, "contrast")
            if left != right:
                if t in self.tests:
                    raise AssertionError("histories disagree on an existing test")
                return t, {
                    "histories": [list(a), list(b)],
                    "continuation": list(t),
                    "answers": [left, right],
                    "previous_state": path[i],
                }
        raise AssertionError("could not separate a contradicted transition")

    def run(self, proposals, proposal_limit):
        versions = []
        changes = []
        pending = None
        status = "candidate pool exhausted"

        def stream():
            # A generator can react to counterexamples, never to the teacher or scores.
            failures = tuple(tuple(c["sequence"]) for c in changes)
            return iter(proposals(failures))

        source = stream() if callable(proposals) else iter(proposals)
        model = self.fit()
        versions.append({"queries": len(self.log), "model": model})
        dirty = True
        try:
            while True:
                # Recheck every previous observation, including probes generated
                # during the last refit. A complete fit cannot ignore a conflict.
                witness = None
                if dirty:
                    witness = next(
                        (w for w, y in self.cache.items() if predict_sequence(model, w) != y), None
                    )
                    dirty = False
                if witness is None:
                    if len(self.cache) >= self.budget:
                        raise _Stop("query limit")
                    if self.proposals >= proposal_limit:
                        raise _Stop("proposal limit")
                    raw = next(source, None)
                    if raw is None:
                        break
                    self.proposals += 1
                    require(
                        isinstance(raw, (tuple, list))
                        and 1 <= len(raw) <= self.depth
                        and all(type(a) is int and 0 <= a < self.width for a in raw),
                        "invalid proposal",
                    )
                    witness = tuple(raw)
                    if witness in self.cache:
                        continue
                    predicted = predict_sequence(model, witness)
                    y = self.measure(witness, "experiment")
                    self.log[-1]["prediction"] = predicted
                    if y == predicted:
                        continue
                pending = {
                    "sequence": list(witness),
                    "predicted": predict_sequence(model, witness),
                    "actual": self.cache[witness],
                    "at_queries": len(self.cache),
                }
                t, contrast = self.split(model, witness)
                pending.update(contrast)
                self.tests.append(t)
                new = self.fit()
                if len(new["states"]) <= len(model["states"]):
                    raise AssertionError("refinement did not add a state")
                model = new
                dirty = True
                versions.append({"queries": len(self.log), "model": model})
                changes.append(pending)
                if callable(proposals):
                    source = stream()
                pending = None
        except _Stop as exc:
            status = str(exc)
        errors = sum(predict_sequence(model, w) != y for w, y in self.cache.items())
        return {
            "status": status,
            "queries": len(self.log),
            "actions": sum(map(len, self.cache)),
            "proposals": self.proposals,
            "trace": self.log,
            "versions": versions,
            "refinements": changes,
            "pending": pending,
            "observed_errors": errors,
        }


def explore(width, read, *, budget=96, depth=8, proposals=None, proposal_limit=100000):
    """Run bounded experiments. read receives a fresh tuple of control indices per query.

    A reader must start from the same condition on every call and return the
    final response only. Interrupted revisions retain the last complete model
    and an explicit pending contradiction. A callable proposals receives
    only the previous counterexample sequences at each revision. It returns
    an iterable of candidate experiments. No conformance guarantee is implied.
    """
    require(
        positive(width)
        and width <= 32
        and positive(budget)
        and width <= budget
        and positive(depth)
        and depth <= 128
        and positive(proposal_limit)
        and callable(read),
        "need 1..32 controls, enough initial queries and a depth of 1..128",
    )
    words = breadth(width, depth) if proposals is None else proposals
    return _Lab(width, read, budget, depth).run(words, proposal_limit)


def challenge(history, read, probes):
    """Select among completed explanations using new, independent queries.

    Choose the latest version on an exact tie. This is model selection.
    Its error count is not an estimate from a separate test population.
    """
    versions = history["versions"]
    seen = {tuple(r["sequence"]) for r in history["trace"]}
    words = [tuple(w) for w in probes]
    require(
        words and len(set(words)) == len(words) and not seen.intersection(words),
        "need distinct new validation probes",
    )
    predictions = [[predict_sequence(v["model"], w) for v in versions] for w in words]
    labels = []
    for word in words:
        y = read(word)
        require(label(y), "the teacher must return a nonempty printable string")
        labels.append(y)
    misses = [sum(row[i] != y for row, y in zip(predictions, labels)) for i in range(len(versions))]
    selected = min(range(len(misses)), key=lambda i: (misses[i], -i))
    return {
        "selected": selected,
        "errors": misses,
        "queries": len(words),
        "actions": sum(map(len, words)),
        "checks": [
            {"sequence": list(w), "predictions": p, "output": y}
            for w, p, y in zip(words, predictions, labels)
        ],
    }
