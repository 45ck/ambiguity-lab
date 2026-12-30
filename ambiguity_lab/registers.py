"""Synthesize a bounded description of a growing string register and its emission."""

from itertools import product

from .core import require
from .streams import MAX_WORD, Meter, examples

ATOMS = ("state", "bit", "flip", "mirror", "0", "1")


def validate_loop(loop):
    require(isinstance(loop, dict) and set(loop) == {"update", "emit"}, "invalid register program")
    for key, limit in (("update", 2), ("emit", 3)):
        code = loop[key]
        require(
            isinstance(code, list) and 1 <= len(code) <= limit and all(x in ATOMS for x in code),
            "invalid register expression",
        )
    return loop


def _expression(code, state, bit):
    parts = {"bit": bit, "flip": "01"[bit == "0"], "0": "0", "1": "1", "state": state}
    if "mirror" in code:
        parts["mirror"] = state[::-1]
    return "".join(parts[x] for x in code)


def loop_value(loop, x, meter):
    state = ""
    length = 0
    out = []
    for symbol in x:
        value = _expression(loop["emit"], state, symbol)
        state = _expression(loop["update"], state, symbol)
        length += len(value)
        meter.add("memory", 1 + len(state))
        if length > MAX_WORD or len(state) > MAX_WORD:
            return None
        out.append(value)
    return "".join(out)


def _instructions(n):
    for i in range(1, n + 1):
        yield from product(ATOMS, repeat=i)


def infer_loop(rows, meter=None):
    """Factor output differences into expressions of prior register and current bit."""
    xs, ys = examples(rows)
    meter = Meter() if meter is None else meter
    table = dict(zip(xs, ys))
    if table.get("") != "" or "0" not in table or "1" not in table:
        return None
    words = sorted((x for x in xs if x), key=lambda x: (len(x), x))
    increments = {}
    for x in words:
        prev = table.get(x[:-1])
        meter.add("prefix", 1 + len(x) + len(table[x]))
        if prev is None or not table[x].startswith(prev):
            return None
        increments[x] = table[x][len(prev) :]
    # Reject infeasible emissions once at the empty register.
    emissions = []
    for code in _instructions(3):
        meter.add("form", 1 + len(code))
        if all(_expression(code, "", a) == increments[a] for a in "01"):
            emissions.append(code)
    if not emissions:
        return None
    for update in _instructions(2):
        meter.add("update")
        states = {"": ""}
        for x in words:
            value = _expression(update, states[x[:-1]], x[-1])
            meter.add("write_state", 1 + len(value))
            if len(value) > MAX_WORD:
                break
            states[x] = value
        else:
            for emit in emissions:
                meter.add("pair")
                for x in words:
                    y = _expression(emit, states[x[:-1]], x[-1])
                    meter.add("compare_register", 1 + len(y))
                    if y != increments[x]:
                        break
                else:
                    return {"update": list(update), "emit": list(emit)}
    return None
