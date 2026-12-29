"""Deterministic enumerations. No participant data, network calls or trained models."""

from collections import Counter
from fractions import Fraction
from itertools import combinations, permutations, product
from math import log2

from .core import Problem, entropy
from .ordering import order_study
from .ranking import TABLES, compile_case, render
from .scope import contrast


def ranking():
    table = {}
    for dataset, display in product(TABLES, ("titles", "titles and scores")):
        spec = {"Use": dataset, "Consider": "unresolved", "Allow": "unresolved",
                "Rank by": "unresolved", "Return": "every leader", "Show": display}
        p = Problem(compile_case(render(spec)))
        tree = p.solve()
        table[dataset + " / " + display] = {
            "outputs": dict(Counter(next(iter(w.actions)) for w in p.worlds)),
            "mean_questions": str(tree.expected), "worst_questions": tree.worst,
            "first": tree.question, "fixed_questions": p.fixed()[0],
            "identify_reading": str(p.solve(goal="identity").expected),
        }
    return table


def bit_case(mask):
    """A truth table with three observable coordinates and two possible outputs."""
    rows = []
    for index in range(8):
        bits = format(index, "03b")
        rows.append({"id": bits, "actions": [str((mask >> index) & 1)],
                     "answers": dict(zip("abc", bits))})
    return Problem(dict(questions=dict(a=1, b=1, c=1), worlds=rows))


def ordered_cost(mask, order):
    """Try one order, stopping at the first constant subtable for each input."""
    total = 0
    for hidden in range(8):
        possible = list(range(8))
        for shift in order:
            if len({(mask >> i) & 1 for i in possible}) == 1:
                break
            total += 1
            possible = [i for i in possible if ((i ^ hidden) >> shift) & 1 == 0]
    return Fraction(total, 8)


def sweep():
    """Enumerate every binary decision on three fair, independent bits."""
    totals = Counter()
    counts = Counter()
    maxima = []
    largest = Fraction(-1)
    distribution = Counter()
    for mask in range(256):
        p = bit_case(mask)
        optimum = p.solve()
        baseline = p.solve(policy="entropy")
        fixed, _ = p.fixed()
        ordered = min(ordered_cost(mask, seq) for seq in permutations(range(3)))
        counts["below_best_order"] += optimum.expected < ordered
        costs = dict(best_order=ordered, optimal=optimum.expected, entropy=baseline.expected,
                     fixed=fixed, identity=3)
        totals.update(costs)
        distribution[str(optimum.expected)] += 1
        counts["below_fixed"] += optimum.expected < fixed
        counts["below_entropy"] += optimum.expected < baseline.expected
        gap = baseline.expected - optimum.expected
        if gap > largest:
            largest, maxima = gap, []
        if gap == largest:
            maxima.append(mask)
    return dict(functions=256, mean={k: str(Fraction(v, 256)) for k, v in totals.items()},
                strict_improvement=dict(counts), optimal_cost_histogram=dict(distribution),
                maximum_entropy_gap=str(largest), first_maximum_mask=maxima[0])


def parity():
    """When a guess is permitted, optimise expected reward minus question cost."""
    rows = [(x, y, x ^ y) for x, y in product(range(2), repeat=2)]
    results = {}
    for ix in [(), (0,), (1,), (0, 1)]:
        cells = {}
        for row in rows:
            key = tuple(row[i] for i in ix)
            cells.setdefault(key, Counter())[row[2]] += 1
        accuracy = Fraction(sum(max(c.values()) for c in cells.values()), len(rows))
        results["".join("xy"[i] for i in ix) or "none"] = {
            "accuracy": str(accuracy), "net": str(accuracy - Fraction(len(ix), 10))}
    return results


OBJECTS = tuple(product(range(2), repeat=2))


def vocabulary():
    """Two features, two bijections per feature. Tokens are local to a view."""
    dictionaries = list(OBJECTS)
    remaining = [len(dictionaries)]
    # (feature index, token, grounded object), 0 = red or square in the true code.
    for view, token, target in [(0, 0, (0, 0)), (1, 0, (1, 0))]:
        dictionaries = [d for d in dictionaries if d[view] ^ target[view] == token]
        remaining.append(len(dictionaries))
    # Without grounding, the observable distribution is identical for each dictionary.
    distributions = {tuple(sorted(Counter((x ^ a, y ^ b) for x, y in OBJECTS).items()))
                     for a, b in OBJECTS}
    channels = {}
    for name, fields in [("colour", (0,)), ("colour_twice", (0, 0)), ("both", (0, 1))]:
        cells = Counter(tuple(obj[i] for i in fields) for obj in OBJECTS)
        channels[name] = dict(referent_bits=round(2 - entropy(cells.values()), 6),
                              best_accuracy=str(Fraction(len(cells), len(OBJECTS))))
    return dict(grounded_dictionary_counts=remaining, dictionary_bits=[log2(x) for x in remaining],
                ungrounded_pair_distributions=len(distributions), channels=channels)


def compression():
    """Search all codes of a given alphabet size, including codes with unused symbols."""
    results = {}
    for name, context in [
        ("none", lambda x: 0),
        ("colour", lambda x: x[0]),
        ("shape", lambda x: x[1]),
        ("both", lambda x: x),
    ]:
        for size in range(1, 5):
            # Distinct objects must have distinct (side information, token) pairs.
            codes = [code for code in product(range(size), repeat=4)
                     if len({(context(obj), code[i]) for i, obj in enumerate(OBJECTS)}) == 4]
            if codes:
                results[name] = dict(minimum_symbols=size, solutions=len(codes),
                                     first_code=list(codes[0]))
                break
    return results


def handover():
    """Check policy summaries against the entire synthetic input space."""
    cases = tuple(product((False, True), repeat=4))

    def truth(row):
        old, draft, linked, pinned = row
        return old and draft and not (linked or pinned)

    errors = {}
    candidates = [
        ("exact", truth),
        ("omit_protections", lambda r: r[0] and r[1]),
        ("omit_links", lambda r: r[0] and r[1] and not r[3]),
        ("all_held", lambda r: False),
    ]
    for name, candidate in candidates:
        differences = [r for r in cases if candidate(r) != truth(r)]
        errors[name] = dict(wrong_inclusions=sum(not truth(r) for r in differences),
                            wrong_exclusions=sum(truth(r) for r in differences),
                            first_difference=list(differences[0]) if differences else None)
    # Minimum set of cases that distinguish the intended rule from every tested mutant.
    mutants = [fn for _, fn in candidates[1:]]
    probes = next(group for size in range(1, len(cases)+1) for group in combinations(cases, size)
                  if all(any(fn(r) != truth(r) for r in group) for fn in mutants))
    return dict(fields=["old", "draft", "linked", "pinned"], cases=len(cases),
                errors=errors, distinguishing_suite=[list(x) for x in probes])


def causality():
    """A deterministic intervention on X under two synthetic causal models."""
    observational, interventional = {}, {}
    for model in ("X causes Y", "Y causes X"):
        # The root is a fair bit. The child copies the root.
        pairs = []
        after = []
        for root in (0, 1):
            if model == "X causes Y":
                x = root
                y = x
                changed_y = 1
            else:
                y = root
                x = y
                changed_y = y
            pairs.append([x, y])
            after.append(changed_y)
        observational[model] = sorted(pairs)
        interventional[model] = str(Fraction(sum(after), len(after)))
    return dict(observed_pairs=observational, probability_y1_if_set_x1=interventional)


def creativity():
    """Preserve all permissible choices. Count variety without grading artistic merit."""
    drafts = list(product(("first", "third"), ("forward", "reverse"), ("keep", "change")))
    eligible = [d for d in drafts if d[2] == "keep"]
    pairs = [(a, b) for a, b in combinations(eligible, 2) if a[:2] != b[:2]]
    frozen = [d for d in eligible if d[0] == "first" and d[1] == "forward"]
    return dict(drafts=len(drafts), eligible=len(eligible), distinct_pairs=len(pairs),
                pairs_after_two_extra_defaults=len(list(combinations(frozen, 2))))


def stress():
    """One unmodelled reading can invalidate a confident one-step answer."""
    base = {"questions": {"measurement": 1}, "worlds": [
        {"id": "red", "actions": ["red"], "answers": {"measurement": "warm"}},
        {"id": "blue", "actions": ["blue"], "answers": {"measurement": "cool"}}]}
    cases = [{"id": "amber", "actions": ["amber"], "answers": {"measurement": "warm"}}]
    expanded = {**base, "worlds": base["worlds"] + cases}
    evidence = {"measurement": "warm"}
    return dict(original=Problem(base).solve(evidence).record(),
                after_adding_amber=Problem(expanded).solve(evidence).record())


def results():
    return dict(ordering=[order_study(n) for n in (3, 4)],
                ranking=ranking(), boolean_sweep=sweep(), parity=parity(), scope=contrast(),
                vocabulary=vocabulary(), compression=compression(), handover=handover(),
                causality=causality(), creativity=creativity(), omitted_world=stress())
