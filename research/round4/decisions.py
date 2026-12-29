"""Clarification under cost, stale records, incentives, and loss of optionality."""

from collections import Counter
from datetime import datetime, timedelta, timezone
from itertools import product
from math import log2
from random import Random
from zoneinfo import ZoneInfo


def language(add):
    def only(facts):
        # Positions are Ada reads, Ada writes, Ben reads, Ben writes.
        r, w, s, t = facts
        return r and not s, r and not w

    cases = list(product([0, 1], repeat=4))
    witnesses = [x for x in cases if len(set(only(x))) > 1]
    add(
        "E4",
        "Only Ada reads versus Ada only reads. Both require Ada reads. Enumerate two agents and two acts. Negate Ben reads for the former and Ada writes for the latter. Also check the logically equivalent reversed conjunction.",
        dict(
            scenes=len(cases),
            separators=len(witnesses),
            minimum_facts=min(map(sum, witnesses)),
            witness=min(witnesses, key=sum),
            control_mismatches=sum(only(x)[0] != (not x[2] and x[0]) for x in cases),
        ),
    )
    rates = Counter()
    for a, b in product(product(range(1, 6), (1, 60), (1, 3), (1, 7)), repeat=2):

        def totals(r):
            count, scale, people, days = r
            return (count, count * scale, count * scale / (people * days))

        goals = [(u > v) - (u < v) for u, v in zip(totals(a), totals(b))]
        rates.update(
            pairs=1,
            bare_reversed=goals[0] * goals[2] < 0,
            unit_reversed=goals[1] * goals[2] < 0,
            bare_false_ties=goals[0] == 0 != goals[2],
            unit_false_ties=goals[1] == 0 != goals[2],
        )
    add(
        "E6",
        "Reconstruct totals from seconds or minutes for one or three people over one or seven days. Compare rankings with seconds per person-day. Arithmetic only.",
        rates,
    )
    rows = {}
    for p in (0.01, 0.1, 0.2, 0.4):
        entropy = -p * log2(p) - (1 - p) * log2(1 - p)
        rows[p] = dict(
            irrelevant_bits=1,
            diagnostic_bits=entropy,
            entropy_policy_error=p if 1 > entropy else 0,
            decision_policy_error=0,
        )
    add(
        "F1",
        "One question. A fair independent bit or a rare bit that determines the action. Unit error cost and optimal guessing on missing bits. Exact expected loss.",
        rows,
    )
    add(
        "F2",
        "Assume 40% risk of drafting the wrong version and repair costs 1, 3 or 6. Abandonment loses 5. Asking costs 0.2 and always resolves if answered. Break-even by equating expected losses.",
        {
            r: dict(
                draft_loss=0.4 * r,
                abandonment_threshold=(0.4 * r - 0.2) / 5,
                ask_loss_at_20_percent=0.2 + 0.2 * 5,
            )
            for r in [1, 3, 6]
        },
    )
    routes = Counter()
    for truth, permission, belief, consent in product((0, 1), repeat=4):
        # Expert knows truth but guesses permission. Owner knows permission but guesses truth.
        for name, value, allowed in [
            ("expert", truth, consent),
            ("owner", belief, permission),
            ("split", truth, permission),
        ]:
            routes[name + "_false_authorisations"] += allowed and not permission
            routes[name + "_wrong_facts"] += value != truth
            routes[name + "_missed_permissions"] += permission and not allowed
    add(
        "F3",
        "Sixteen combinations of evidence, permission and each role’s guess outside its remit. Compare one source with two specialised queries. Simulated only.",
        routes,
    )
    result = {}
    for shared in (0, 0.25, 0.5, 0.75, 1):
        # First report held fixed. Two more votes either repeat a source
        # with a shared shock or are from two independent noisier sources.
        p = 0.2
        q = 0.27
        result[shared] = dict(
            repeat=shared * p + (1 - shared) * (3 * p * p - 2 * p**3),
            switch=q * q + 2 * q * (1 - q) * p,
        )
    add(
        "F4",
        "Three votes. A source with 20% error repeats twice. With varying probability all three errors coincide, otherwise errors are independent. Alternatively obtain two independent 27% error reports. Exact majority error.",
        result,
    )
    add(
        "F6",
        "One selector and two branch-specific facts. Batch asks all three at once. Branching asks two in series. Each round has the stated delay and processing one answer takes a minute.",
        {
            d: dict(batch_time=d + 3, branch_time=2 * d + 2, batch_wasted=1, branch_wasted=0)
            for d in (0, 1, 3, 10)
        },
    )
    # A test can prevent one of two disjoint harms. Unobserved hazards incur full cost.
    table = {}
    ps = [0.01, 0.05, 0.1, 0.2, 0.4]
    for p in ps:
        a = p * 12
        b = 1 - p
        table[p] = dict(
            cover_common=a, cover_rare=b, regret_common=a - min(a, b), regret_rare=b - min(a, b)
        )
    worst = {k: max(v[k] for v in table.values()) for k in ("regret_common", "regret_rare")}
    add(
        "F7",
        "One inspection can prevent either common unit losses or rare losses of 12. Compare the action optimal at 1% with minimax regret over the grid. Perfect detection in scope.",
        dict(grid=table, worst=worst),
    )
    batches = {}
    for num in (0, 1, 5, 10, 25):
        metrics = Counter()
        for shift in range(100):
            exceptions = {(shift + 100 * j // num) % 100 for j in range(num)}
            for block in (1, 10, 100):
                metrics[f"errors_block_{block}"] += sum(
                    (i in exceptions) != ((i // block * block) in exceptions) for i in range(100)
                )
        batches[num] = metrics
    add(
        "F8",
        "One convention with evenly spaced exceptions. Rotate the pattern through 100 offsets of a 100-item batch. Query the first member of each block of size 1, 10 or 100. Total errors per 10,000 item decisions.",
        batches,
    )


def transfer(add):
    expiry = {}
    for ttl in (1, 3, 6, 12):
        m = Counter()
        for flip in range(1, 12):
            for j in range(12):
                last = j - j % ttl
                m.update(
                    decisions=1, rechecks=last == j and j != 0, wrong=(j >= flip) != (last >= flip)
                )
        expiry[ttl] = m
    add(
        "G1",
        "One rule changes at one of eleven times during a twelve-step relay. Refresh on expiry in steps. A twelve-step lifetime never refreshes.",
        expiry,
    )
    # The rule and table fit in sixteen bits. Each example uses two bits of
    # offset within a known block, one label bit and one padding bit.
    groups = Counter()
    for cut in range(1, 15):
        for exc in range(cut + 1, 16):
            for x in range(16):
                truth = x < cut or x == exc
                if x in (1, 5, 9, 13):
                    continue
                ex = [1, 5, 9, 13]
                y = min(ex, key=lambda v: (abs(v - x), v))
                mask = sum(1 << k for k in range(16) if k < cut or k == exc)
                groups.update(
                    unseen=1,
                    nearest_error=(y < cut or y == exc) != truth,
                    mask_error=bool(mask & 1 << x) != truth,
                    threshold_error=(x < cut) != truth,
                    complete_rule_error=(x < cut or x == exc) != truth,
                )
    add(
        "G3",
        "Threshold plus one exception on 16 integers. Compare a rule, a truth table, a rule losing its exception, and nearest labelled example. Locations 1, 5, 9 and 13 follow a fixed convention. Hold them out of testing. This is a coding comparison with a 16-bit ceiling, without prose readers.",
        groups,
    )
    tz = ZoneInfo("America/New_York")
    dates = Counter()
    for month, day in ((3, 7), (10, 31), (5, 2)):
        for hour, lag in product(range(24), [1, 6, 12, 24, 36]):
            created = datetime(2026, month, day, hour, tzinfo=tz)
            utc = created.astimezone(timezone.utc)
            opened = (utc + timedelta(hours=lag)).astimezone(tz)
            intended = created.date() + timedelta(days=1)
            dates.update(
                cases=1,
                read_date_errors=opened.date() + timedelta(days=1) != intended,
                utc_date_errors=utc.date() + timedelta(days=1) != intended,
                day_not_24_hours=(created + timedelta(days=1)).astimezone(timezone.utc) - utc
                != timedelta(days=1),
            )
    add(
        "G4",
        "Read “tomorrow” after different delays around two US clock changes and an ordinary date. Compare reader-local and creation-UTC anchors to the creation-local date. Requires installed time-zone data.",
        dates,
    )
    graph = {}
    for n in (4, 8, 16):
        copied = {0}
        edges = {j: ((j - 1) // 2) for j in range(1, n)}
        while True:
            new = copied | {j for j, p in edges.items() if p in copied}
            if new == copied:
                break
            copied = new
        graph[n] = dict(
            root_edit_stale=len(copied) - 1,
            direct_edit_stale=len(copied - {0, 1, 2}),
            full_trace_stale=len(set(range(n)) - copied),
        )
    add(
        "G5",
        "Retract the root of a binary quotation tree. Count surviving dependants after local, direct-child and recursive invalidation. All recorded edges are correct.",
        graph,
    )
    cache = {}
    for age in (1, 2, 4, 8):
        old = [(t // age * age) % 3 for t in range(24)]
        current = [t % 3 for t in range(24)]
        latest = [max((t - t % age, old[t]), (t, current[t]))[1] for t in range(24)]
        cache[age] = dict(
            five_cached_errors=sum(v != w for v, w in zip(old, current)),
            four_cached_one_live_errors=sum(
                sorted([v] * 4 + [w])[2] != w for v, w in zip(old, current)
            ),
            latest_errors=sum(v != w for v, w in zip(latest, current)),
        )
    add(
        "G6",
        "A three-state value cycles every step. Refresh the common cache every k steps. At five reads compare majority with preferring a timestamped current read. Live source assumed correct.",
        cache,
    )
    rng = Random(108)
    drift = Counter()
    for _ in range(4096):
        x = 0
        for t in range(1, 21):
            delta = rng.choice((-1, 0, 1))
            x += delta
            if t in (2, 5, 10, 20):
                drift[t] += abs(x) > 1
    add(
        "G8",
        "Every change is within one unit of its parent. Count relays more than one unit from the origin among 4,096 random walks at four lengths.",
        drift,
    )


def cooperation(add):
    # Agents know or can verify an independent signal. A public answer fails with probability .3.
    rewards = {}
    for price in (0, 0.1, 0.25, 0.5):
        for mode in ("match", "truth"):
            reveal = 1 - price > 0.7 if mode == "truth" else 0.7 - price > 1
            rewards[mode + str(price)] = dict(verify=reveal, wrong_unanimity=0 if reveal else 0.3)
    add(
        "J1",
        "Identical agents compare expected reward for copying a 70% reliable public signal with buying perfect private evidence. Matching pays for copying the public vote. Ties copy. This is a one-step incentive model.",
        rewards,
    )
    delays = {}
    for target in (1, 2, 3):
        for flex in (0, 1):
            pairs = []
            for need in (1, 2, 3, 4):
                date = min(target + flex, need)
                pairs.append((max(0, need - date) * 3, max(0, date - target) * 2))
            delays[f"day{target}_window{flex}"] = dict(
                work_cost=sum(a for a, b in pairs),
                recipient_cost=sum(b for a, b in pairs),
                missed_original=sum(b > 0 for a, b in pairs),
            )
    add(
        "J2",
        "Four work durations. Compare a fixed date and a one-day window. Early completion costs three per compressed day and delay costs the recipient two per day.",
        delays,
    )
    bids = Counter()
    for prefs in product((1, 2, 5, -1, -2, -5), repeat=4):
        funding = (1, 1, 3, 5)
        for name, leader in [
            ("votes", sum(1 if p > 0 else -1 for p in prefs)),
            (
                "bids",
                sum((1 if p > 0 else -1) * min(abs(p), cap) for p, cap in zip(prefs, funding)),
            ),
        ]:
            wins = [(p > 0) == (leader >= 0) for p in prefs]
            bids[name + "_benefit"] += sum(abs(p) for p, w in zip(prefs, wins) if w) - 1
            bids[name + "_low_budget_misses"] += wins[:2].count(False)
    add(
        "J3",
        "All 1,296 four-person utility profiles over two questions. Caps 1, 1, 3, 5. Either tally first preferences or capped bids. Ties favour the positive question. Shared cost one.",
        bids,
    )
    unseen = Counter()
    for votes in product((0, 1), repeat=5):
        majority = sum(votes[:3]) >= 2
        # A documented constraint is a proxy. The unseen requirement may differ.
        unseen.update(
            groups=1,
            majority_reopen=majority != votes[4],
            protected_reopen=votes[3] != votes[4],
            matching_proxy=votes[3] == votes[4],
            protected_disagrees_with_majority=votes[3] != majority,
        )
    add(
        "J4",
        "Three voters, one recorded proxy constraint and one hidden stakeholder. Independently vary all five bits. Reopening occurs if the later requirement conflicts.",
        unseen,
    )
    obj = {}
    for reward, cost in product(("final", "objection", "verified"), (0.1, 0.6)):
        # An objection is profitable if expected credit exceeds its cost.
        cases = [i % 5 == 0 for i in range(100)]
        c = Counter()
        for wrong in cases:
            value = {"final": 0, "objection": 1, "verified": 0.85 if wrong else 0.1}[reward]
            challenge = value > cost
            c.update(
                challenges=challenge, prevented=challenge and wrong, empty=challenge and not wrong
            )
        obj[reward + str(cost)] = c
    add(
        "J7",
        "One hundred rounds with twenty errors. Compare no challenger credit, credit for every objection, and verification with 85% sensitivity and 10% false positives. Assume the challenger knows the error and correction is perfect.",
        obj,
    )
    systems = Counter()
    for desired in product(range(3), repeat=4):
        for slack in (0, 1, 2):
            chosen = [min(x, slack) for x in desired]
            systems[f"loss_{slack}"] += sum(abs(x - y) for x, y in zip(chosen, desired))
            systems[f"conflicts_{slack}"] += len(set(chosen)) > 1
    add(
        "J8",
        "Each of four teams wants one of three formats. Allow progressively more formats. Count local distance and nonuniform deliverables across 81 profiles.",
        systems,
    )
    add(
        "K3",
        "Choice of immediate commitment, reversible draft or clarification. Wrong commitments cost ten, draft costs 0.5 plus two per repair. Asking costs delay d. Pick minimum expected cost.",
        {
            f"risk{p}_delay{d}": dict(
                commit=10 * p, draft=0.5 + 2 * p, ask=d, best=min(10 * p, 0.5 + 2 * p, d)
            )
            for p, d in product((0.05, 0.25, 0.5), (0.25, 1, 3))
        },
    )
    add(
        "K4",
        "The evidence arrives after one draft. Duplicating a draft costs one. A wrong single draft requires the stated rework cost. Positive values favour duplication.",
        {f"risk{p}": {cost: p * cost - 1 for cost in (1, 2, 4, 8, 16)} for p in (0.05, 0.2, 0.5)},
    )
