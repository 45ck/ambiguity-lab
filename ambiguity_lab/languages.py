"""Induce executable languages from membership observations over anonymous integer tokens.

Programs are data. There is no source-code generation or execution of input strings.
"""

from collections import defaultdict
from functools import lru_cache
from itertools import product

from .core import positive, require


def order(w):
    return len(w), w


def word(seq, width, limit=96):
    require(
        isinstance(seq, (list, tuple))
        and 1 <= len(seq) <= limit
        and all(type(k) is int and 0 <= k < width for k in seq),
        "expected a bounded nonempty word of control indices",
    )
    return tuple(seq)


def evidence(width, examples):
    require(positive(width) and width <= 12, "need 1 to 12 controls")
    seen = {}
    for raw, label in examples:
        w = word(raw, width, 16)
        require(type(label) is bool, "expected a boolean observation")
        require(w not in seen or seen[w] == label, "inconsistent replies after reset")
        seen[w] = label
    require(0 < len(seen) <= 4096, "need 1 to 4096 distinct observations")
    return seen


def partitions(accepted, observed):
    """Coalesce substrings sharing a context unless a measured substitution contradicts it."""
    contexts = defaultdict(set)
    supports = defaultdict(set)
    for w in accepted:
        for i in range(len(w)):
            for j in range(i + 1, len(w) + 1):
                x = w[i:j]
                frame = (w[:i], w[j:])
                contexts[frame].add(x)
                supports[x].add(frame)

    # Try shorter derivations first. Classes remember every member and known context.
    classes = {x: x for x in supports}
    members = {x: {x} for x in supports}
    for ctx in sorted(contexts, key=lambda c: (len(c[0]) + len(c[1]), c)):
        fragments = sorted(contexts[ctx], key=order)
        for i, x in enumerate(fragments):
            for y in fragments[i + 1 :]:
                a, b = sorted((classes[x], classes[y]), key=order)
                if a == b:
                    continue
                if any(
                    observed.get(l + v + r) is False
                    for left, right in ((a, b), (b, a))
                    for l, r in supports[left]
                    for v in members[right]
                ):
                    continue
                for v in members[b]:
                    classes[v] = a
                members[a].update(members.pop(b))
                supports[a].update(supports.pop(b))
    return classes, members


def grammar(accepted, observed):
    """Each constituent is assigned a learned sort. Shared sorts permit recursive calls."""
    classes, members = partitions(accepted, observed)
    return productions(classes, members, accepted)


def productions(classes, members, accepted):
    """Rebuild the productions implied by a chosen partition of observed fragments."""
    ids = {x: i for i, x in enumerate(sorted(members, key=order))}

    def sort(x):
        return ids[classes[x]]

    binary = set()
    literal = []
    for x in sorted(classes, key=order):
        if len(x) == 1:
            literal.append([sort(x), x[0]])
        else:
            for i in range(1, len(x)):
                binary.add((sort(x), sort(x[:i]), sort(x[i:])))
    return {
        "kind": "grammar",
        "roots": sorted({sort(x) for x in accepted}),
        "literal": literal,
        "join": [list(t) for t in sorted(binary)],
        "classes": [[list(w) for w in sorted(members[x], key=order)] for x in ids],
    }


def chart(program):
    leaves = defaultdict(set)
    for parent, token in program["literal"]:
        leaves[token].add(parent)
    joins = defaultdict(set)
    for parent, left, right in program["join"]:
        joins[left, right].add(parent)
    roots = set(program["roots"])

    @lru_cache(maxsize=16384)
    def derive(w):
        if len(w) == 1:
            return leaves.get(w[0], ())
        labels = set()
        for i in range(1, len(w)):
            for a in derive(w[:i]):
                for b in derive(w[i:]):
                    labels.update(joins.get((a, b), ()))
        return labels

    return lambda w: not roots.isdisjoint(derive(w))


def split(w, anchor):
    """Read the fields separated by the inferred invariant subsequence, including empty fields."""
    result = []
    start = 0
    for i, k in enumerate(w):
        if k in anchor:
            if len(result) >= len(anchor) or anchor[len(result)] != k:
                return None
            result.append(w[start:i])
            start = i + 1
    if len(result) != len(anchor):
        return None
    return tuple(result + [w[start:]])


def combine(slots, anchor):
    return slots[0] + sum(((a,) + v for a, v in zip(anchor, slots[1:])), ())


def attach(slots, unit, directions):
    return tuple(b + a if flip else a + b for a, b, flip in zip(slots, unit, directions))


def recognizer(units, directions):
    """Strip a complete update from every field at once. At least one field must shrink."""

    @lru_cache(maxsize=8192)
    def parse(slots, remaining=None):
        if not any(slots):
            return True
        if remaining == 0:
            return False
        for unit in units:
            rest = []
            for field, part, flip in zip(slots, unit, directions):
                n = len(part)
                if not n:
                    rest.append(field)
                elif flip and field[:n] == part:
                    rest.append(field[n:])
                elif not flip and field[-n:] == part:
                    rest.append(field[:-n])
                else:
                    break
            else:
                if parse(tuple(rest), None if remaining is None else remaining - 1):
                    return True
        return False

    return parse


def bindings(accepted, observed):
    """Infer a shared anchor, the arity of a relation, joint updates and field directions."""
    if len(accepted) < 2:
        return []
    anchor = accepted[0]
    if len(anchor) > 4:
        return []
    samples = [split(w, anchor) for w in accepted]
    if any(s is None for s in samples):
        return []
    candidates = []
    # Simultaneously reversing directions preserves the language (reverse the derivation).
    for tail in product((0, 1), repeat=len(anchor)):
        directions = (0,) + tail
        units = []
        parse = recognizer([], directions)
        for parts in samples:
            if not parse(parts):
                units.append(parts)
                parse = recognizer(tuple(units), directions)
        misses = sum(
            1
            for w, y in observed.items()
            if not y and (s := split(w, anchor)) is not None and parse(s)
        )
        candidates.append(
            {
                "kind": "binding",
                "anchor": list(anchor),
                "directions": list(directions),
                "units": [[list(u) for u in parts] for parts in units],
                "conflicts": misses,
            }
        )
    return sorted(candidates, key=lambda m: (m["conflicts"], len(m["units"]), m["directions"]))


def induce(width, examples):
    """Fit inspectable alternatives. No reader or validation labels are accepted here."""
    data = evidence(width, examples)
    accepted = sorted((w for w, y in data.items() if y), key=order)
    require(len(accepted) <= 256, "at most 256 positive examples")
    programs = {
        "literal": {"kind": "literal", "words": [list(w) for w in accepted]},
        "adjacent": {
            "kind": "adjacent",
            "first": sorted({w[0] for w in accepted}),
            "last": sorted({w[-1] for w in accepted}),
            "pairs": [list(p) for p in sorted({pair for w in accepted for pair in zip(w, w[1:])})],
        },
        "grammar": grammar(accepted, data),
    }
    for j, m in enumerate(bindings(accepted, data)):
        programs[f"binding_{j}"] = m
    for m in programs.values():
        m["width"] = width
    return programs


def compile_language(program):
    """Return a bounded membership predicate for a learner-produced program."""
    width = program["width"]
    kind = program["kind"]
    if kind == "scope":
        from .scoped import compile_scope

        return compile_scope(program)
    if kind == "layered":
        from .lexical import compile_layer

        return compile_layer(program)
    if kind == "edits":
        from .revision import compile_edits

        return compile_edits(program)
    if kind == "conditional":
        from .conditional import accepts

        return lambda seq: accepts(program, seq)
    if kind == "literal":
        corpus = {tuple(w) for w in program["words"]}
        predicate = corpus.__contains__
    elif kind == "adjacent":
        pairs = {tuple(p) for p in program["pairs"]}

        def predicate(w):
            return (
                w[0] in program["first"]
                and w[-1] in program["last"]
                and all(pair in pairs for pair in zip(w, w[1:]))
            )
    elif kind == "grammar":
        predicate = chart(program)
    elif kind == "binding":
        anchor = tuple(program["anchor"])
        directions = tuple(program["directions"])
        units = tuple(tuple(tuple(u) for u in parts) for parts in program["units"])
        require(
            len(directions) == len(anchor) + 1
            and all(len(u) == len(directions) and any(u) for u in units),
            "invalid synchronous production",
        )
        parse = recognizer(units, directions)

        def predicate(w):
            slots = split(w, anchor)
            return slots is not None and parse(slots)
    else:
        raise ValueError("unknown language")
    return lambda seq: predicate(word(seq, width))
