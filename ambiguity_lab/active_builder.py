"""Use a synthesized merging procedure to request only representative transitions."""

from collections import deque
from itertools import product

from .builders import Sample, build, complete, output, predict_graph
from .core import positive, require
from .synthesis import _extend, columns


class _Stop(Exception):
    pass


def acquire(builder, width, read, *, budget=256, audit=0, horizon=32):
    """Grow a table by following one access history per key. An audit can falsify a merge."""
    require(positive(width) and width <= 12 and callable(read), "invalid reader or alphabet")
    require(
        positive(budget)
        and budget <= 8192
        and type(audit) is int
        and 0 <= audit <= 3
        and positive(horizon)
        and horizon <= 32,
        "invalid acquisition limits",
    )
    require(
        isinstance(builder, dict) and builder.get("method") == "partition" and "paths" in builder,
        "need a synthesized partition builder",
    )
    dummy = Sample(width, [((), 0)] + [((a,), 0) for a in range(width)])
    list(columns(builder, dummy))  # validate the entire program before calling the reader
    trace = []
    seen = {}
    count = 0
    conflict = None
    model = None

    def measure(w, purpose):
        if w not in seen:
            if len(w) > horizon:
                raise _Stop("horizon")
            if len(trace) >= budget:
                raise _Stop("budget")
            event = {"word": list(w), "purpose": purpose}
            trace.append(event)
            seen[w] = output(read(w))
            event["answer"] = seen[w]
        return seen[w]

    def key(w):
        sources = {
            "input": w,
            "roles": tuple(int(seen[(a,)] != seen[()]) for a in w),
            "outputs": tuple(seen[w[:i]] for i in range(len(w) + 1)),
        }
        return tuple(
            _extend((sources[p[0]],), p[1:], builder.get("folds"))[0] for p in builder["paths"]
        )

    try:
        measure((), "start")
        for a in range(width):
            measure((a,), "token")
        queue = deque([()])
        representatives = {key(()): ()}
        aliases = []
        while queue:
            w = queue.popleft()
            for a in range(width):
                v = w + (a,)
                y = measure(v, "transition")
                k = key(v)
                if k not in representatives:
                    representatives[k] = v
                    queue.append(v)
                else:
                    rep = representatives[k]
                    if seen[rep] != y:
                        conflict = {
                            "left": list(rep),
                            "right": list(v),
                            "expected": seen[rep],
                            "actual": y,
                        }
                        raise _Stop("conflict")
                    aliases.append((v, rep))
        count = len(seen)
        model = build(builder, Sample(width, seen.items()))
        require(complete(model), "acquisition produced an incomplete machine")
        for n in range(1, audit + 1):
            for v, rep in aliases:
                for tail in product(range(width), repeat=n):
                    w = v + tail
                    y = measure(w, "audit")
                    guess = predict_graph(model, w)
                    if guess != y:
                        conflict = {
                            "left": list(rep),
                            "right": list(v),
                            "tail": list(tail),
                            "expected": guess,
                            "actual": y,
                        }
                        raise _Stop("conflict")
        status = "complete"
    except _Stop as exc:
        status = str(exc)
        model = None
    return {
        "model": model,
        "status": status,
        "conflict": conflict,
        "queries": len(trace),
        "actions": sum(map(len, seen)),
        "construction": count,
        "trace": trace,
    }
