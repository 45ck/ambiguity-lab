"""Exhaustive small worlds for group communication, text and clarification."""

import itertools as it
import random
from collections import Counter, defaultdict
from functools import lru_cache

bits = (0, 1)
prod = it.product


def subsets(xs):
    xs = tuple(xs)
    for n in range(len(xs) + 1):
        yield from it.combinations(xs, n)


def path(grid):
    n = int(len(grid) ** 0.5)
    if n * n != len(grid) or not grid:
        raise ValueError("expected a square")
    queue = [i for i in range(0, len(grid), n) if grid[i]]
    seen = set(queue)
    for i in queue:
        if i % n == n - 1:
            return True
        for j in (i - 1, i + 1, i - n, i + n):
            if (
                0 <= j < len(grid)
                and j not in seen
                and grid[j]
                and abs(i % n - j % n) + abs(i // n - j // n) == 1
            ):
                seen.add(j)
                queue.append(j)
    return False


def patches(g):
    n = int(len(g) ** 0.5)
    return tuple(
        sorted(
            (g[i], g[i + 1], g[i + n], g[i + n + 1]) for i in range(n * (n - 1)) if i % n != n - 1
        )
    )


@lru_cache(None)
def depth(group):
    if len(set(map(path, group))) == 1:
        return 0
    return 1 + min(
        max(depth(tuple(g for g in group if g[i] == b)) for b in bits)
        for i in range(len(group[0]))
        if len({g[i] for g in group}) > 1
    )


def communications(add):
    rows = {}
    for copies in (1, 3, 9):
        c = Counter()
        for votes in prod(bits, repeat=5):
            # A copied source is repeated exactly, others independent fair bits.
            for hide in (False, True):
                pool = list(votes[:1]) * copies + list(votes[1:])
                # Treat two distinct equal sources as one when metadata is lost.
                unique = list(votes)
                if hide and votes[1] == votes[2]:
                    del unique[2]
                suffix = "bad_ids" if hide else "true_ids"
                c["cases_" + suffix] += 1
                c["raw_errors_" + suffix] += sum(pool) * 2 <= len(pool)
                c["dedup_errors_" + suffix] += sum(unique) * 2 <= len(unique)
                c["decision_changes_" + suffix] += (sum(pool) * 2 > len(pool)) != (
                    sum(unique) * 2 > len(unique)
                )
                if votes[0] == 0:
                    c["wrong_origin_raw_errors_" + suffix] += sum(pool) * 2 <= len(pool)
                    c["wrong_origin_dedup_errors_" + suffix] += sum(unique) * 2 <= len(unique)
        rows[copies] = c
    add(
        "B3",
        "Five binary reports, truth 1. Vary copies of report one. Merge two matching independent reports on the bad-ID arm. Ties choose 0. Each wrong-origin stratum has 16 cases.",
        rows,
    )
    rng = random.Random(65)
    networks = {}
    for name in ("ring", "hub", "all"):
        c = Counter()
        for seed in range(9):
            for _ in range(100):
                # One mistaken initial report. The truth can overwrite hearsay,
                # but nodes do not know which is true. Record first extinction.
                v = [1] * 9
                v[seed] = 0
                repaired = None
                for t in range(72):
                    i = rng.randrange(9)
                    choices = {
                        "ring": [(i + 1) % 9],
                        "hub": [0] if i else list(range(1, 9)),
                        "all": [j for j in range(9) if j != i],
                    }[name]
                    v[rng.choice(choices)] = v[i]
                    if all(v) and repaired is None:
                        repaired = t + 1
                c.update(
                    trials=1,
                    repaired=repaired is not None,
                    wrong_nodes=v.count(0),
                    all_wrong=not any(v),
                    capped_messages=repaired or 72,
                )
        networks[name] = c
    add(
        "B6",
        "Nine nodes copy a random neighbour message for 72 transmissions. Vary the initial mistaken node. Time to extinction is capped at 72. No fact checking.",
        networks,
    )
    stop = {}
    for gap in (1, 2, 4):
        m = Counter()
        for votes in prod(bits, repeat=4):
            stream = [0, 1] + [1] * gap + [2, 3]
            # Count unique sources only. Stop when a consecutive repeat appears.
            for label, prefix in [("stop", stream[:3]), ("fixed", stream)]:
                v = [votes[j] for j in sorted(set(prefix))]
                m[label + "_calls"] += len(prefix)
                m[label + "_correct"] += sum(v) * 2 > len(v)
            early = sum(votes[:2]) > 1
            late = sum(votes) > 2
            m["missed_reversals"] += late and not early
            m["avoided_errors"] += early and not late
        stop[gap] = m
    add(
        "B7",
        "Sixteen binary source profiles per delay. A repeated source precedes two new sources. Each call costs one, so saved calls also bound affordable tracing overhead. Ties choose 0.",
        stop,
    )

    groups = defaultdict(list)
    for g in prod(bits, repeat=16):
        groups[patches(g)].append(g)
    splits = [tuple(g) for g in groups.values() if len(set(map(path, g))) > 1]
    add(
        "C3",
        "After finding no conflicts on 512 three by three images, group 65,536 binary four by four images by unordered 2 by 2 patch multiset. Recover four-neighbour left-to-right connectivity with adaptive queries for one cell at a time.",
        dict(
            groups=len(groups),
            conflicting=len(splits),
            worst_depth_counts=Counter(map(depth, splits)),
            example=next(([list(g) for g in group] for group in splits), []),
        ),
    )
    worlds = list(prod(bits, repeat=2))
    mixed = [(u, v, (u[0], v[1])) for u, v in prod(worlds, repeat=2)]
    add(
        "C4",
        "One witness reports the earlier first bit and another the later second bit. Timestamp preservation keeps two partial states. Count impossible merged histories and incomplete timestamped histories.",
        dict(
            histories=len(mixed),
            fabricated=sum(w not in (u, v) for u, v, w in mixed),
            timed_partial=sum(u != v for u, v, w in mixed),
            timed_complete=0,
        ),
    )
    # speaker sees a target and some distractors. Two binary attributes.
    views = list(subsets(worlds[1:]))
    rc = Counter()
    for speaker, listener in prod(views, repeat=2):
        for label, belief in [("stale", speaker), ("informed", listener)]:
            attrs = next(
                s for s in subsets(range(2)) if all(any(obj[i] for i in s) for obj in belief)
            )
            rc[label + "_ambiguous"] += any(not any(obj[i] for i in attrs) for obj in listener)
            rc[label + "_attributes"] += len(attrs)
    add(
        "C5",
        "A speaker names the minimum attributes distinguishing 00 from believed distractors. Check uniqueness against the actual listener in all 64 view pairs. Empty descriptions work when alone.",
        rc,
    )
    ps = list(it.permutations(range(4)))
    add(
        "C6",
        "Match four incidents one-to-one to four causes. Ask which cause produced incident zero. Every assignment has identical entity lists.",
        dict(
            assignments=len(ps),
            lost_without_edges=len(ps) - max(Counter(p[0] for p in ps).values()),
            lost_with_target_edge=0,
            lost_with_other_edge=sum(
                len(g) - max(Counter(x[0] for x in g).values())
                for g in [[p for p in ps if p[1] == j] for j in range(4)]
            ),
        ),
    )
    scores = Counter()
    for a, b in prod(prod(range(1, 5), repeat=3), repeat=2):
        for key, ix in [("upstream", 0), ("downstream", 2)]:
            before = a[1] - b[1]
            after = before + a[ix] - b[ix]
            scores[key + "_reversed"] += before * after < 0
            scores[key + "_new_tie"] += bool(before) and not after
    add(
        "C7",
        "Compare two synthetic three-step processes with durations 1–4. Extend the middle-step measure by one adjacent step over 4,096 pairs. Ignore existing ties for reversals.",
        scores,
    )


def logic(add):
    # Controlled vocabulary, exact word edit distance for one substitution.
    edits = Counter()
    for values in prod(bits, repeat=2):
        for i in bits:
            edits["cases"] += 1
            edits["criterion_swap_changes"] += values[i] != values[1 - i]
            # Compare changing the chosen fact with rewriting both facts.
            edited = list(values)
            edited[i] ^= 1
            edits["one_word_flip"] += edited[i] != values[i]
            edits["two_word_flip"] += (1 - values[i]) != values[i]
    add(
        "D1",
        "Eight controlled two-clause briefs each name one of two winners per criterion. Swap criterion, replace the selected name, or replace both names. An unchanged brief cannot flip.",
        edits,
    )
    count = Counter()
    for f in prod(bits, repeat=4):
        for q in range(2):
            pairs = [
                (i, j)
                for i, j in it.combinations(range(4), 2)
                if f[i] != f[j] and i ^ (1 << q) == j
            ]
            for omitted in range(4):
                count["proposals"] += 1
                count["unnecessary"] += not pairs
                count["useful_lost"] += bool(pairs) and all(omitted in p for p in pairs)
                count["verified_after_omission"] += any(omitted not in p for p in pairs)
    add(
        "D2",
        "Test whether toggling one bit ever changes an action over all 16 two-bit tasks. Remove one world and demand a surviving witness pair differing only on that bit.",
        count,
    )
    menus = [set(x) for x in subsets(range(4)) if x]
    bad = Counter()
    for n in (3, 4, 5):
        for group in it.combinations(menus, n):
            if all(a & b for a, b in it.combinations(group, 2)) and not set.intersection(*group):
                k = next(
                    k
                    for k in range(3, n + 1)
                    if any(not set.intersection(*g) for g in it.combinations(group, k))
                )
                bad[f"{n}_menus_min_{k}"] += 1
    add(
        "D3",
        "Enumerate distinct subsets of 15 nonempty four-output menus. Count false pairwise consensus by group size and size of the smallest conflicting subgroup.",
        bad,
    )
    size = Counter()
    xs = list(prod(bits, repeat=3))
    for f in prod(bits, repeat=8):
        for x, y in zip(xs, f):

            def works(s):
                return all(
                    label == y for row, label in zip(xs, f) if all(row[i] == x[i] for i in s)
                )

            s = next(s for s in subsets(range(3)) if works(s))
            if any(works(set(s) - {i}) for i in s):
                raise ArithmeticError("redundant fact")
            size[len(s)] += 1
    add(
        "D4",
        "For every three-bit task and world retain the fewest observed bits that fix the output. Delete each retained bit to verify necessity. Counts by facts retained.",
        size,
    )

    # Count quantifier trees by their finite truth tables.
    def signatures(n):
        sig = defaultdict(list)
        for a, b in prod((any, all), repeat=2):
            for rev in bits:
                sig[
                    tuple(
                        a(b(r[n * j + i if rev else n * i + j] for j in range(n)) for i in range(n))
                        for r in prod(bits, repeat=n * n)
                    )
                ].append([a.__name__, b.__name__, rev])
        return list(sig.values())

    add(
        "D6",
        "Execute eight nested existential or universal readings with both argument orders on every binary relation for domains of one, two and three objects. Count distinct truth tables.",
        {n: len(signatures(n)) for n in (1, 2, 3)},
    )
    verdict = Counter()
    for f in prod(bits, repeat=4):
        for channels in subsets(range(3)):
            tests = [(0, 0, 1, 1), (0, 1, 0, 1), (0, 1, 1, 0)]

            def possible(indexes):
                if len({f[i] for i in indexes}) <= 1:
                    return True
                return any(
                    all(possible([i for i in indexes if tests[q][i] == b]) for b in bits)
                    for q in channels
                    if len({tests[q][i] for i in indexes}) == 2
                )

            collision = any(
                f[i] != f[j] and all(tests[q][i] == tests[q][j] for q in channels)
                for i, j in it.combinations(range(4), 2)
            )
            if possible(range(4)) == collision:
                raise ArithmeticError("invalid certificate")
            verdict["impossible" if collision else "solvable"] += 1
    add(
        "D7",
        "All 16 tasks on four worlds and all subsets of three binary tests. Compare recursive tree feasibility against a conflicting indistinguishable pair.",
        verdict,
    )
    repairs = Counter()
    for world, redundant in prod(range(4), bits):
        true = [{world} if redundant else set(range(4)), {world, world ^ 1}, {world, world ^ 2}]
        for false in [set(s) for s in subsets(set(range(4)) - {world}) if s]:
            evidence = true + [false]
            feasible = [
                set.intersection(*(evidence[i] for i in range(4) if i != j)) for j in range(4)
            ]
            repairs[f"cases_redundancy_{redundant}"] += 1
            repairs[f"possible_true_deletion_{redundant}"] += any(feasible[:3])
            repairs[f"action_conflict_{redundant}"] += (
                len({v % 2 for v in set.union(*feasible)}) > 1
            )
    add(
        "D8",
        "A precise (1) or uninformative (0) claim, two partial truths and one false claim about four worlds. Enumerate every one-statement repair. Action is parity. Count cases with a possible mistaken deletion.",
        repairs,
    )
