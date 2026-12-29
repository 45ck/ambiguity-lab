"""Language games, software behaviour, transfer and observer selection."""

import csv
import io
import json
from collections import Counter, defaultdict
from itertools import combinations, permutations, product
from math import ceil
from random import Random
from statistics import mean


def language_games(add):
    add(
        "N1",
        "A new token costs 24 messages to teach, then saves two clarification messages on each encounter. Exact expected break-even in rounds as the distinction becomes more frequent.",
        {p: ceil(24 / (2 * p)) for p in (0.01, 0.05, 0.1, 0.25, 0.5)},
    )
    dialect = Counter()
    for code in permutations(range(4)):
        for taught in range(5):
            # Newcomers preserve mappings when possible and fill remaining gaps by order.
            guessed = code[:taught] + tuple(sorted(set(range(4)) - set(code[:taught])))
            dialect[f"examples_{taught}_errors"] += sum(a != b for a, b in zip(code, guessed))
            dialect[f"examples_{taught}_fluent"] += code == guessed
        dialect["glossary_entries"] += len(code)
        dialect["glossary_errors"] += sum(a != b for a, b in zip(code, code))
    add(
        "N2",
        "All 24 four-word dialects versus a default sorted code. A glossary transmits every entry. Reveal worked examples in canonical order, infer the remainder by sorted elimination.",
        dialect,
    )
    memory = {}
    for period in (0, 2, 5, 10, 20):
        # A two-entry LRU lexicon alternates two common tokens with rare tokens.
        cache = []
        m = Counter()

        def insert(x):
            if x in cache:
                cache.remove(x)
            cache.append(x)
            if len(cache) > 2:
                cache.pop(0)

        for i in range(1, 301):
            if period and i % period == 0:
                insert(2)
                m["rehearsals"] += 1
            word = 2 if i % 15 == 0 else i % 2
            m["rare_miss" if word == 2 else "common_miss"] += word not in cache
            insert(word)
        memory[period] = m
    add(
        "N3",
        "Two-entry least-recently-used memory for three meanings. Replay 300 events, 20 rare. Rehearse before every kth event or never at zero. Fixed schedules can align fortuitously.",
        memory,
    )
    replace = Counter()
    rng = Random(45)
    for _ in range(500):
        original = list(range(5))
        rng.shuffle(original)
        for k in (0, 2, 4):
            agents = [original[:]] * 6
            for j in range(24):
                source = agents[(j - 1) % 6]
                seen = rng.sample(range(5), k)
                unknown = sorted(set(range(5)) - {source[i] for i in seen})
                agents[j % 6] = [source[i] if i in seen else unknown.pop(0) for i in range(5)]
            replace[f"original_{k}"] += sum(agent == original for agent in agents)
            replace[f"peers_agree_{k}"] += len(set(map(tuple, agents))) == 1
    add(
        "N4",
        "Replace six members four times around a ring. Each receives zero, two or four examples from its predecessor then fills missing symbols in order. Count original mappings among 3,000 members and unanimity among 500 groups.",
        replace,
    )
    short = Counter()
    words = ["pine", "pint", "pink", "lime", "line", "link"]
    for k in (1, 2, 3, 4):
        for known in combinations(words, 2):
            for word in known:

                def matches(vocab):
                    return len([w for w in vocab if w[:k] == word[:k]])

                short[f"pair_unique_{k}"] += matches(known) == 1
                short[f"public_unique_{k}"] += matches(words) == 1
                short[f"characters_saved_{k}"] += len(word) - k
    add(
        "N5",
        "Both partners know a two-word subset. Strangers know the six-word lexicon. Test prefix lengths 1–4 on all 30 intended messages and count unique decodings.",
        short,
    )
    # Use the same small code for two coordinated edits. Count switching charges at each endpoint.
    change = {}
    for cost in (0, 0.5, 2, 10):
        group = Counter()
        for code in product(range(3), repeat=3):

            def loss(mapping):
                return 3 - len(set(mapping))

            for budget in (1, 2):
                best = max(
                    10 * (loss(code) - loss(new)) - (2 * cost + 1) * dist
                    for new in product(range(3), repeat=3)
                    for dist in [sum(a != b for a, b in zip(code, new))]
                    if dist <= budget
                )
                group[f"net_gain_{budget}"] += best
        change[cost] = group
    add(
        "N6",
        "For each of 27 three-symbol dictionaries allow one or two simultaneous entry edits. Loss is collisions over ten cycles. Charge each endpoint per edit plus one temporary error per edit.",
        change,
    )
    repair = Counter()
    for code in permutations(range(4)):
        for mode in ("failure", "guess", "example"):
            candidates = list(permutations(range(4)))
            sent = 0
            while len(candidates) > 1:
                hypothesis = candidates[0]
                i = next(j for j in range(4) if len({c[j] for c in candidates}) > 1)
                actual = code[i]
                if mode == "failure":
                    # A proposal of the full code receives yes or no.
                    sent += 1
                    candidates = [hypothesis] if hypothesis == code else candidates[1:]
                elif mode == "guess":
                    sent += 1
                    candidates = [
                        c
                        for c in candidates
                        if (c[i] == hypothesis[i]) == (actual == hypothesis[i])
                    ]
                else:
                    sent += 2
                    candidates = [c for c in candidates if c[i] == actual]
                repair[mode + "_rounds"] += 1
                if sent == 6:
                    repair[mode + "_solved_by_six_bits"] += len(candidates) == 1
                if sent < 6 and len(candidates) == 1:
                    repair[mode + "_solved_by_six_bits"] += 1
            repair[mode + "_bits"] += sent
    add(
        "N7",
        "Learn each of 24 permutations by whole-code confirmation, one guessed association or a revealed two-bit example. Count rounds and learner-bound feedback bits. Proposals and index choices are free.",
        repair,
    )
    add(
        "N8",
        "Two equiprobable meanings share a short word. Missing context forces a guess. A long unique word costs one extra bit. One error costs six bits. Compare expected excess cost.",
        {p: dict(short=3 * p, long=1) for p in (0, 0.1, 0.25, 0.333333, 0.5, 1)},
    )


def software(add):
    xs = range(-8, 9)
    candidate = [
        (a, b, c)
        for a, b, c in product(range(-3, 4), repeat=3)
        if all(a * x * x + b * x + c == x for x in [0, 1])
    ]

    def val(p, x):
        a, b, c = p
        return a * x * x + b * x + c

    different = [
        x for x in sorted(xs, key=lambda x: (abs(x), x)) if len({val(p, x) for p in candidate}) > 1
    ]
    add(
        "O1",
        "Find quadratic integer implementations agreeing on 0 and 1 with identity. Enumerate inputs by absolute size. Test the added identity example and count survivors. Intended rule is stipulated.",
        dict(
            programs=candidate,
            first_input=different[0],
            outputs=[val(p, different[0]) for p in candidate],
            survivors=sum(val(p, different[0]) == different[0] for p in candidate),
        ),
    )
    sorts = Counter()
    for rows in product(product(range(3), repeat=3), repeat=2):

        def winner(j):
            return (rows[0][j] > rows[1][j]) - (rows[0][j] < rows[1][j])

        sorts.update(
            pairs=1,
            switches=winner(0) * winner(1) < 0,
            approval_ties=winner(1) == 0,
            publication_disagrees=winner(1) != winner(2),
            all_unique_same=len(set(map(winner, range(3)))) == 1 and winner(0) != 0,
        )
    add(
        "O2",
        "Two generated documents. Vary edit, approval and publication ranks independently from 0 to 2. Compare latest edit with latest approval. Ties have no implicit winner.",
        sorts,
    )
    states = [{}, dict(v=None), dict(v="withheld"), dict(v=0), dict(v="")]
    words = ["missing", "unknown", "withheld", "zero", "empty"]

    def roundtrip(x):
        buf = io.StringIO()
        csv.DictWriter(buf, fieldnames=["v"]).writerow(x)
        return next(csv.reader(io.StringIO(buf.getvalue())))[0]

    table = [roundtrip(x) for x in states]
    add(
        "O3",
        "Serialize five distinct states through an explicit single CSV column or JSON and read back. Actions are unique per state. Measure collisions even if a downstream decoder is optimal.",
        dict(
            states=words,
            csv_values=table,
            csv_min_errors=len(states) - len(set(table)),
            json_changes=sum(json.loads(json.dumps(x)) != x for x in states),
        ),
    )
    logs = Counter()
    for stream in product(
        [(site, user, session) for site in range(2) for user in range(2) for session in range(2)],
        repeat=5,
    ):

        def delta(length):
            a, b = [
                len(
                    {
                        (j,) if length == 3 else row[1 : 1 + length]
                        for j, row in enumerate(stream)
                        if row[0] == site
                    }
                )
                for site in range(2)
            ]
            return (a > b) - (a < b)

        leaders = list(map(delta, (1, 2, 3)))
        logs.update(
            logs=1,
            any_difference=len(set(leaders)) > 1,
            reversals=min(leaders) < 0 < max(leaders),
            named_user_key_mismatch=leaders[0] != delta(1),
        )
    add(
        "O4",
        "Exhaust all five-event streams across two sites with two users and two sessions each. Compare distinct user, user-session and event counts in one fixed window. Query definitions are explicit.",
        logs,
    )
    mutants = [(l, h) for l, h in product(range(1, 5), range(6, 10)) if (l, h) != (2, 8)]

    def survivors(tests):
        return sum(all((l <= x <= h) == (2 <= x <= 8) for x in tests) for l, h in mutants)

    add(
        "O5",
        "Range predicate accepts 2 through 8 inclusive. Fifteen threshold mutations. Four ordinary inputs cover both outcomes. Compare four boundary probes. Test count stands in for runtime.",
        dict(
            mutants=len(mutants),
            ordinary_survive=survivors([0, 5, 6, 10]),
            boundary_survive=survivors([1, 2, 8, 9]),
        ),
    )
    changes = Counter()
    for row, flag in product([{}, dict(allow=True), dict(allow=False)], (True, False)):
        old = row.get("allow", False) and flag
        new = row.get("allow", True) and flag
        migrated = dict(allow=row.get("allow", False))
        changes["explicit_changes" if row else "omitted_changes"] += old != new
        changes["after_migration"] += old != (migrated["allow"] and flag)
    add(
        "O6",
        "Six generated rows with a second required flag. Compare false and true schema defaults, then materialise the old default during migration. No real permissions.",
        changes,
    )
    counts = Counter()
    for a, b in product(range(1, 8), repeat=2):
        valid = [j for j in range(3) if a & (1 << j) and b & (1 << j)]
        for i in range(3):
            reference = i in valid[:1]
            permitted = i in valid
            independent = all(
                i in {j for j, v in enumerate(reversed(format(mask, "03b"))) if v == "1"}
                for mask in (a, b)
            )
            counts.update(
                actions=1,
                extra_valid=permitted and not reference and independent,
                admitted_invalid=permitted and not independent,
                impossible=not valid,
            )
    add(
        "O7",
        "Exhaust two-world action menus. One reference is the first feasible action. Compare with intersection checked by a second bit-string decoder. Both use generated labels. No independent annotator.",
        counts,
    )
    failures = list(product(range(3), repeat=3))
    diagnosis = {}
    for key, cols in [
        ("environment", [0]),
        ("input", [1]),
        ("trace", [1, 2]),
        ("combined", [0, 1, 2]),
    ]:
        match = lambda a, b: all(a[j] == b[j] for j in cols)
        sets = [[other for other in failures if match(row, other)] for row in failures]
        diagnosis[key] = dict(
            remaining=mean(map(len, sets)),
            first_guess_reproduced=sum(row == s[0] for row, s in zip(failures, sets)),
        )
    add(
        "O8",
        "Each of 27 toy failures requires a matching runtime, input and state transition. Simulate reproduction by the first matching configuration. Trace includes input. Message sizes differ.",
        diagnosis,
    )


def transfer(add):
    # Format-independent cut: {1} if selector 0, {2} if selector 1.
    states = list(product((0, 1), repeat=3))

    def target(x):
        return x[1 + x[0]]

    def render(x):
        a, b, c = x
        return (
            " ".join("high" if i else "low" for i in x),
            "\n".join(("".join("X" if i == row else "." for i in x)) for row in (1, 0)),
            tuple(2 * i - 1 for i in x),
        )

    def read(j, view):
        if j == 0:
            return tuple(int(word == "high") for word in view.split())
        if j == 1:
            return tuple(int(ch == "X") for ch in view.splitlines()[0])
        return tuple(int(val > 0) for val in view)

    m = Counter()
    for test in range(3):
        training = {
            (read(j, render(s)[j])): target(s) for j in range(3) if j != test for s in states
        }
        raw = {render(s)[j]: target(s) for j in range(3) if j != test for s in states}
        for x in states:
            v = render(x)[test]
            m[f"raw_unseen_{test}"] += v not in raw
            m[f"recovered_{test}"] += training[read(test, v)] == target(x)
            m[f"reversed_channel_errors_{test}"] += training[read(test, v)[::-1]] != target(x)
    add(
        "P1",
        "Encode an eight-state selector as words, a two-row ASCII diagram and a signed trace. Leave one representation out of lookup training. Supply hand-coded decoders and then reverse the test channel order. This tests encoding, without learned vision.",
        m,
    )

    rng = Random(488)
    results = {}
    for error in (0, 0.05, 0.2):
        out = Counter()
        for _ in range(2000):
            true = rng.choice(states)
            live = states[:]
            # Every surviving hypothesis nominates its most discriminating bit.
            # For a fixed noisy answer, the rejected hypotheses drop out.
            for t in range(3):
                proposals = []
                for h in live:
                    proposals.append(
                        max(range(3), key=lambda i: sum(other[i] != h[i] for other in live))
                    )
                question = max(range(3), key=proposals.count)
                observed = true[question] ^ int(rng.random() < error)
                live = [h for h in live if h[question] == observed]
                out["measurements"] += 1
                if len(live) == 1:
                    break
            # Consensus with no new observation, then three nonadaptive measurements.
            out.update(
                trials=1,
                lost=true not in live,
                unresolved=len(live) > 1,
                initial_vote_wrong=states[0] != true,
                fixed_lost=any(v < error for v in [rng.random() for _ in range(3)]),
            )
        results[error] = out
    add(
        "P2",
        "Eight competing bit vectors vote on diagnostic probes. Eliminate inconsistent hypotheses after noisy readings. Compare a blind tie-break and querying all three bits. The fixed comparison gets the same observation budget.",
        results,
    )

    commissioning = {}
    # Exact expected loss over a uniform finite domain. Fixed strategies
    # commit to a subset and order but can stop when further probes cost too much.
    for costs in [(1, 1, 1), (1, 2, 4), (4, 1, 1), (9, 4, 2), (2, 8, 8)]:
        pairs = []
        for task, fn in [
            ("branch", target),
            ("threshold", lambda x: sum(x) >= 2),
            ("parity", lambda x: sum(x) % 2),
        ]:

            def plan(live, available, mode):
                ones = sum(map(fn, live))
                stop = 10 * min(ones, len(live) - ones) / len(live)
                best = stop
                for col in available[:1] if mode == "fixed" else available:
                    future = (
                        tuple(i for i in available if i != col)
                        if mode == "adaptive"
                        else available[available.index(col) + 1 :]
                    )
                    expected = costs[col]
                    for v in (0, 1):
                        group = [x for x in live if x[col] == v]
                        expected += len(group) / len(live) * plan(group, future, mode)
                    best = min(best, expected)
                return best

            flex = plan(states, (0, 1, 2), "adaptive")
            skip = min(plan(states, perm, "skip") for perm in permutations(range(3)))
            fixed = min(plan(states, perm, "fixed") for perm in permutations(range(3)))
            pairs.append(dict(task=task, adaptive=flex, fixed_skip=skip, fixed=fixed))
        commissioning[str(costs)] = pairs
    add(
        "P3",
        "Price three perfect observations as asking, retrieval and moving. Recompute exact policies for five cost schedules and three tasks, with cost ten per error. Both fixed orders can stop early. The stronger fixed_skip comparator may also skip any remaining observation irreversibly. No training or unseen physical domain.",
        commissioning,
    )
    # Atlas indexed only by a cheap ambiguity signal. Train on six tasks,
    # add two shifted tasks where that signal reverses.
    atlas = Counter()
    for task in range(8):
        fn = lambda s: s[2] if (s[0] ^ (task >= 6)) else s[1]
        lookup = defaultdict(set)
        for s in states:
            lookup[s[:2]].add(fn(s))
        for view, answers in lookup.items():
            # The historical witness is any two training states with the same
            # visible pair and different outcomes.
            known = {
                a[:2]
                for a, b in combinations(states, 2)
                if a[:2] == b[:2] and target(a) != target(b)
            }
            warn = view in known
            arm = "shifted" if task >= 6 else "same_rule"
            atlas[arm + "_flagged_true"] += warn and len(answers) > 1
            atlas[arm + "_false_alarm"] += warn and len(answers) == 1
            atlas[arm + "_missed"] += not warn and len(answers) > 1
    # Broader stress test. Switch exactly k output cells in the training rule.
    shifted = {}
    for k in range(9):
        summary = Counter()
        for flips in combinations(states, k):
            labels = defaultdict(set)
            for x in states:
                labels[x[:2]].add(target(x) ^ (x in flips))
            for view, ys in labels.items():
                summary.update(
                    views=1,
                    false_alarm=view in known and len(ys) == 1,
                    missed=view not in known and len(ys) > 1,
                    intercepted=view in known and len(ys) > 1,
                )
        shifted[k] = summary
    add(
        "P4",
        "Build a failure index from conflicting hidden completions of the selector task. Retrieve exact matching visible keys. Six repeats of the same rule and two inverted tasks test transfer under a semantic shift. Also invert k entries exhaustively over 256 truth tables. Repeated views share the same index.",
        dict(repeats=atlas, flips=shifted),
    )
    scale = Counter()
    for desired in product((0, 1), repeat=6):
        for size in (1, 3, 6):
            choices = []
            for i in range(0, 6, size):
                team = desired[i : i + size]
                choices.extend([int(sum(team) > size / 2)] * size)
            scale[f"personal_mismatches_{size}"] += sum(x != y for x, y in zip(choices, desired))
            scale[f"interface_breaks_{size}"] += sum(x != y for x, y in zip(choices, choices[1:]))
    add(
        "P5",
        "Each of six adjacent units needs one of two conventions. Enforce a majority convention within blocks of one, three or six. Ties choose zero. Count unmet needs and adjacent handover mismatches across 64 preferences.",
        scale,
    )
    # Discover a missing bit from labelled failures using one-step feature search.
    train = list(product((0, 1), repeat=4))
    out = Counter()
    for hidden in range(1, 4):
        for parity in (False, True):
            y = lambda x: x[hidden] ^ (x[0] if parity else 0)

            def fit(ix):
                table = defaultdict(list)
                for x in train:
                    if sum(x) % 2 == 0:
                        table[tuple(x[i] for i in ix)].append(y(x))
                return {a: int(sum(v) > len(v) / 2) for a, v in table.items()}

            def errors(ix, odd):
                d = fit(ix)
                return sum(
                    d.get(tuple(x[i] for i in ix)) != y(x) for x in train if sum(x) % 2 == odd
                )

            best = min(range(1, 4), key=lambda j: errors((0, j), 0))
            out.update(
                learned_bit=best == hidden,
                held_out=8,
                old_errors=errors((0,), 1),
                new_errors=errors((0, best), 1),
            )
    add(
        "P6",
        "Vocabulary initially exposes only the first bit. Learn which one of three candidate distinctions reduces errors on even-parity examples. Evaluate six target rules on unseen odd-parity states. Candidate concepts are supplied.",
        out,
    )
    frontier = {}
    for cost in (0, 0.25, 0.75, 1.5, 3):
        # Four possible drafts. In each world two adjacent drafts are permitted.
        sets = [{i, (i + 1) % 4} for i in range(4)]
        actions = [set(s) for k in range(1, 5) for s in combinations(range(4), k)]
        totals = Counter()
        for a, b in combinations(sets, 2):

            def metrics(s):
                return (sum(len(s - v) for v in (a, b)), sum(len(v - s) for v in (a, b)))

            best = min(
                actions, key=lambda s: (metrics(s)[0] + cost * metrics(s)[1], len(s), sorted(s))
            )
            bad, removed = metrics(best)
            totals.update(invalid=bad, valid_removed=removed, options=len(best))
        frontier[cost] = totals
    add(
        "P7",
        "Select a nonempty draft menu before the world is known. Charge one per forbidden draft and vary the cost per permitted draft excluded. Sum across six world pairs. Ties favour smaller menus.",
        frontier,
    )
    depth = {}
    for shared, delay in product((0, 0.4, 0.8), (0, 0.02, 0.1)):
        # Reviewers are all wrong together with probability shared times p.
        from math import comb

        p = 0.2
        risks = {
            n: shared * p
            + (1 - shared)
            * sum(comb(n, j) * p**j * (1 - p) ** (n - j) for j in range(n // 2 + 1, n + 1))
            + delay * (n - 1)
            for n in (1, 3, 5, 7, 9, 11)
        }
        depth[f"{shared}_{delay}"] = dict(risks=risks, best_depth=min(risks, key=risks.get))
    add(
        "P8",
        "Choose review depth before voting. With probability shared all reviewers copy one 20% error signal, otherwise they are independent. Unit loss for majority error plus delay for each extra reviewer.",
        depth,
    )
