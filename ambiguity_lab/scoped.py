"""Use a learned state builder to control repetitions at different nesting depths."""

from .builders import Sample, build, complete
from .core import positive, require
from .languages import word


def measure_depths(known, read, *, depth=5, largest=4):
    """Infer an atom and wrapper from membership and probe increasing arities along one spine."""
    require(
        callable(read) and positive(depth) and depth <= 16 and positive(largest) and largest <= 8,
        "invalid scope experiment",
    )
    data = {}
    for raw, y in known:
        w = word(raw, 3)
        require(
            type(y) is bool and data.setdefault(w, y) == y, "need consistent Boolean observations"
        )
        require(len(data) <= 4096, "too many observations")
    atoms = [w for w, y in data.items() if len(w) == 1 and y]
    frames = [w for w, y in data.items() if len(w) == 2 and y]
    require(
        len(atoms) == len(frames) == 1 and len(set(atoms[0] + frames[0])) == 3,
        "expected a unique atom and wrapper",
    )
    atom = atoms[0]
    a, b = frames[0]
    trace = []
    samples = []
    for n in range(depth + 1):
        limit = largest + 1
        for size in range(largest + 2):
            w = (a,) * (n + 1) + atom * size + (b,) * (n + 1)
            if w not in data:
                y = read(w)
                require(type(y) is bool, "expected a membership reply")
                data[w] = y
                trace.append({"word": list(w), "answer": y})
            if not data[w]:
                require(size >= 2, "unsupported empty or unary frame")
                limit = size - 1
                break
        samples.append(((0,) * n, limit))
    return {
        "sample": Sample(1, samples),
        "trace": trace,
        "tokens": [a, b, atom[0]],
        "largest": largest,
    }


def scoped_program(builder, experiment):
    model = build(builder, experiment["sample"])
    if not complete(model):
        return None
    return {
        "kind": "scope",
        "width": 3,
        "machine": model,
        "tokens": experiment["tokens"],
        "largest": experiment["largest"],
    }


def compile_scope(program):
    """One atom or a single complete wrapped value. State transitions follow nesting."""
    left, right, atom = program["tokens"]
    states = program["machine"]["states"]
    unbounded = program["largest"] + 1

    def predict(seq):
        def parse(i, state):
            if i == len(w):
                return None
            if w[i] == atom:
                return i + 1
            if w[i] != left:
                return None
            row = states[state]
            cap = row["output"]
            count = 0
            i += 1
            while i < len(w) and w[i] != right:
                count += 1
                if cap != unbounded and count > cap:
                    return None
                i = parse(i, row["to"][0])
                if i is None:
                    return None
            return i + 1 if i < len(w) else None

        w = word(seq, 3)
        return parse(0, 0) == len(w)

    return predict
