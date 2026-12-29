"""Signalling games, transfer of policies and creative briefs."""

from collections import Counter, defaultdict
from itertools import product


def trials(n, sides):
    """Each object has two coordinates. Receiver knows one of them and which one."""
    objects = tuple(product(range(n), repeat=2))
    return [(i, (s, obj[s])) for i, obj in enumerate(objects) for s in sides]


def decoder(code, rows):
    # Uniform target. A listener requests repair on a collision after a wrong guess.
    candidates = defaultdict(set)
    for i, context in rows:
        candidates[code[i], context].add(i)
    return {key: min(ids) for key, ids in candidates.items()}


def play(code, rows, listen, repair=2):
    errors = sum(listen.get((code[i], context)) != i for i, context in rows)
    tokens = sum(len(code[i]) for i, _ in rows)
    return dict(rows=len(rows), errors=errors, tokens=tokens, repairs=errors,
                cost=tokens + errors * (1 + repair))


def bargain(n, alphabet, sides, initial):
    """Ground the table after each accepted single-object proposal."""
    rows = trials(n, sides)

    def objective(code):
        return play(code, rows, decoder(code, rows))["cost"]

    code = initial
    trace = [objective(code)]
    while True:
        proposals = (code[:i] + (s,) + code[i+1:] for i in range(n*n) for s in alphabet)
        cost, proposal = min((objective(c), c) for c in proposals)
        if cost >= trace[-1]:
            return code, trace
        code = proposal
        trace.append(cost)


def codes():
    out = {}
    for n in (2, 3):
        alphabet = tuple(map(str, range(n)))
        mixed = trials(n, (0, 1))
        books = list(product(alphabet, repeat=n*n))
        counts = Counter()
        for book in books:
            hits = len(decoder(book, mixed))
            counts[str(len(mixed) - hits)] += 1
        summary = dict(books=len(books), error_histogram=counts,
                       zero_error=counts["0"])
        # Base cases with a common fixed dictionary. The receiver can invert y
        # only when it knows x. A complete two-symbol message names both.
        literals = tuple(str(i % n) for i in range(n*n))
        full = tuple(str(i // n) + str(i % n) for i in range(n*n))
        for key, code in (("literal", literals), ("full", full)):
            summary[key] = play(code, mixed, decoder(code, mixed))
        for name, sides in (("one_side", (0,)), ("either_side", (0, 1))):
            code, trace = bargain(n, alphabet, sides, books[0])
            trained = decoder(code, trials(n, sides))
            # Exchanging speaker/listener with no lessons can be evaluated
            # against every independently grounded lossless receiving convention.
            optimal = [b for b in books if len(decoder(b, mixed)) == len(mixed)]
            independent = Counter(str(play(code, mixed, decoder(b, mixed))["errors"])
                                  for b in optimal)
            changed = trials(n, (1,))
            reverse, _ = bargain(n, alphabet, sides, books[-1])
            summary[name] = dict(code=code, successive_costs=trace,
                                 training=play(code, trials(n, sides), trained),
                                 changed_view=play(code, changed, trained),
                                 after_grounding=play(code, changed, decoder(code, changed)),
                                 independent_receiver_errors=independent,
                                 swapped=play(reverse, mixed, trained))
        out[str(n)] = summary
    return out


FIELDS = ("age", "draft", "pinned", "linked", "authorised", "quoted")


def records():
    return tuple(dict(zip(FIELDS, row)) for row in product((29, 30, 31), *([(0, 1)] * 5)))


def clauses(r):
    return (r["age"] >= 30, r["draft"], not r["pinned"], not r["linked"], r["authorised"])


def reference(r):
    return all(clauses(r))


def minimum_suite(masks, count):
    """Dynamic programming on detected mutation subsets. Earliest shortest suite wins."""
    best = {0: ()}
    for i, mask in enumerate(masks):
        for covered, old in list(best.items()):
            new = old + (i,)
            prev = best.get(covered | mask)
            if prev is None or (len(new), new) < (len(prev), prev):
                best[covered | mask] = new
    return best[(1 << count) - 1]


def handover():
    rows = records()
    truth = tuple(map(reference, rows))
    development = {}
    for i, name in enumerate(FIELDS[:5]):
        development["ignore_" + name] = tuple(all(clauses(r)[:i] + clauses(r)[i+1:]) for r in rows)
    development["always_hold"] = (False,) * len(rows)
    development["strict_date"] = tuple(reference(r) and r["age"] > 30 for r in rows)
    development["trust_quote"] = tuple(reference(dict(r, authorised=r["authorised"] or r["quoted"]))
                                       for r in rows)
    masks = [sum((pred[i] != actual) << j for j, pred in enumerate(development.values()))
             for i, actual in enumerate(truth)]
    suite = minimum_suite(masks, len(development))
    held = {}
    # These mutations are withheld from suite selection. No fresh humans are involved.
    for j, field in enumerate(("pinned", "linked", "authorised")):
        for day in (29, 30, 31):
            for quoted in (0, 1):
                label = f"{field}_{day}_{quoted}"
                held[label] = tuple(reference(dict(r, **{field: int(j == 2)}))
                                    if (r["age"], r["quoted"]) == (day, quoted)
                                    else reference(r) for r in rows)
    held = {name: seq for name, seq in held.items() if seq != truth}

    def report(pred):
        return dict(false_include=sum(p and not y for p, y in zip(pred, truth)),
                    false_hold=sum(y and not p for p, y in zip(pred, truth)),
                    caught=any(pred[i] != truth[i] for i in suite))

    def hidden(fields):
        cells = defaultdict(Counter)
        for row, y in zip(rows, truth):
            cells[tuple(row[k] for k in FIELDS if k not in fields)][y] += 1
        return sum(min(c[True], c[False]) for c in cells.values())

    # Independent specification using a conjunction of field values.
    copy = tuple((r["age"] in (30, 31) and (r["draft"], r["pinned"], r["linked"],
                  r["authorised"]) == (1, 0, 0, 1)) for r in rows)
    # After examining the misses, expand each boundary case over date and quoted
    # text. Re-scoring the same mutations is a repair check, not a fresh holdout.
    variants = set()
    for i in suite:
        for age, quoted in product((29, 30, 31), (0, 1)):
            variants.add(rows.index(dict(rows[i], age=age, quoted=quoted)))
    repaired = sum(any(pred[i] != truth[i] for i in variants) for pred in held.values())
    return dict(records=len(rows), eligible=sum(truth), equivalent=report(copy),
                expanded_probes=len(variants), expanded_caught=repaired,
                selected=[dict(rows[i], expected=truth[i]) for i in suite],
                development={k: report(v) for k, v in development.items()},
                held_out={k: report(v) for k, v in held.items()},
                held_caught=sum(report(v)["caught"] for v in held.values()),
                single_record_flips_caught=len(suite), single_record_flips=len(rows),
                minimum_errors_if_hidden={k: hidden([k]) for k in FIELDS})


def briefs():
    # Two fact bits, two stylistic axes and an author's desired pair of styles.
    drafts = tuple(product((0, 1), repeat=4))
    out = {}
    for name, keep in (("free", 0), ("facts", 2), ("one_style", 3), ("prescribed", 4)):
        for author in ("uniform", "prefers_default", "avoids_default"):
            totals = Counter()
            for brief in drafts:
                if author == "prefers_default" and brief[2:] != (0, 0):
                    continue
                if author == "avoids_default" and brief[2:] == (0, 0):
                    continue
                required = brief[:2] + (0, 0)
                choices = [d for d in drafts if d[:keep] == required[:keep]]
                valid = [d for d in choices if d[:2] == brief[:2]]
                totals.update(briefs=1, drafts=len(choices), errors=len(choices) - len(valid),
                              ideal_available=brief in valid,
                              valid_style_pairs=len(valid) * (len(valid) - 1) // 2)
            out[name + "_" + author] = totals
    return out


def basins(n=3):
    """Check every initial codebook, then let two objects change symbols together."""
    rows = trials(n, (0, 1))
    alphabet = tuple(map(str, range(n)))
    books = {b: len(rows) - len(decoder(b, rows)) for b in product(alphabet, repeat=n*n)}
    # Equal message lengths and positive repair cost make error the only varying term.
    local = {}
    joint = {}
    for book in sorted(books, key=books.get):
        singles = [book[:i] + (s,) + book[i+1:] for i in range(n*n) for s in alphabet if s != book[i]]
        best = min(singles, key=lambda b: (books[b], b))
        if books[best] < books[book]:
            local[book], joint[book] = local[best], joint[best]
        else:
            local[book] = book
            if books[book]:
                pairs = (b[:j] + (s,) + b[j+1:] for b in singles
                         for j in range(n*n) for s in alphabet if s != b[j])
                best = min(pairs, key=lambda b: (books[b], b))
            joint[book] = joint[best] if books[best] < books[book] else book
    # Last object withheld. Infer a symbol only if all compatible lossless books agree.
    lossless = [b for b in books if not books[b]]
    transfers = {}
    for count in (1, n, n+1, 2*n):
        outcomes = Counter()
        for truth in lossless:
            compatible = [b for b in lossless if b[:-count] == truth[:-count]]
            for pos in range(-count, 0):
                forced = len({b[pos] for b in compatible}) == 1
                outcomes.update(cases=1, forced=forced,
                                first_correct=compatible[0][pos] == truth[pos])
        transfers[str(count)] = outcomes
    return dict(initial_books=len(books), local_minima=len(set(local.values())),
                single=Counter(str(books[b]) for b in local.values()),
                with_pair=Counter(str(books[b]) for b in joint.values()),
                withheld_suffix=transfers)
