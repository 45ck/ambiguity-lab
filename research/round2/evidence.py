"""Analyse archived annotations. Downloads are opt-in, pinned and never executed."""

import argparse
import csv
import hashlib
import io
import json
import re
import sys
import urllib.request
from collections import Counter, defaultdict
from fractions import Fraction
from itertools import combinations
from statistics import mean, stdev
from math import comb
from pathlib import Path

HERE = Path(__file__).resolve().parent
MANIFEST = json.loads((HERE / "sources.json").read_text())
CACHE = HERE / "cache"


def check(condition, message):
    if not condition:
        raise ValueError(message)


def checked(name, data):
    check(hashlib.sha256(data).hexdigest() == MANIFEST[name]["sha256"],
          f"Unexpected bytes in {name}. Check the source pin before replacing any file.")
    return data


def inputs(folder, fetch=False):
    for name, source in MANIFEST.items():
        path = folder / name
        if not path.exists() and fetch:
            print("Downloading", name, file=sys.stderr)
            with urllib.request.urlopen(source["url"], timeout=60) as stream:
                data = checked(name, stream.read(20_000_000))
            folder.mkdir(exist_ok=True, parents=True)
            with path.open("xb") as h:
                h.write(data)
        if not path.is_file():
            raise ValueError(f"Missing {name}. Use --fetch for the pinned public data.")
        yield name, checked(name, path.read_bytes())


def lines(content):
    return [json.loads(line) for line in content.decode("utf8").splitlines()]


def paired(pairs):
    """Two-sided exact sign test on discordant pairs, descriptive here."""
    cells = Counter((bool(a), bool(b)) for a, b in pairs)
    x, y = cells[True, False], cells[False, True]
    n = x + y
    p = min(1, 2 * sum(comb(n, k) for k in range(min(x, y) + 1)) / 2**n)
    return dict(n=sum(cells.values()), both=cells[True, True], neither=cells[False, False],
                left_only=x, right_only=y, nominal_sign_p=round(p, 8))


def options(row):
    return frozenset(row["labels"].split(", "))


def features(row):
    # Keep roles distinct. Only the surface text is accessible to the retriever.
    return {(role, t) for role in ("premise", "hypothesis")
            for t in re.findall(r"\w+", row[role].casefold())}


def retrieve(train, test):
    """Predict candidate inference labels by Jaccard nearest neighbour."""
    lookup = [(features(x), options(x)) for x in train]
    check(all(k for k, _ in lookup), "empty training input")
    universe = frozenset.union(*(v for _, v in lookup))
    common = Counter(v for _, v in lookup).most_common(1)[0][0]
    counts = {k: Counter() for k in ("constant", "all", "nearest", "union_3")}
    overlaps = 0
    for row in test:
        key, actual = features(row), options(row)
        neighbours = sorted(lookup, key=lambda kv: -len(key & kv[0]) / len(key | kv[0]))
        overlaps += key == neighbours[0][0]
        predictions = dict(constant=common, all=universe, nearest=neighbours[0][1],
                           union_3=frozenset.union(*(v for _, v in neighbours[:3])))
        for name, guess in predictions.items():
            counts[name].update(rows=1, candidate_count=len(guess), exact=guess == actual,
                                covers_all=actual <= guess, misses_all=actual.isdisjoint(guess),
                                multi_label=len(actual) > 1,
                                covers_multi=len(actual) > 1 and actual <= guess,
                                false_singleton=len(guess) == 1 and guess != actual)
    return dict(train=len(train), test=len(test), exact_feature_overlap=overlaps, policies=counts)


def judge(rows):
    """Require all four logical probes for each proposed reading, including nulls."""
    groups = defaultdict(dict)
    for r in rows:
        key = (r["example_id"], r["ambiguous_sentence_key"], r["disambiguation"])
        i = r["template_id"]
        check(i in range(4) and i not in groups[key] and r["answer"] == (i < 2),
              "unexpected template, duplicate or changed gold")
        check(r["prediction"] in (None, 0, 1), "unrecognised prediction")
        groups[key][i] = r["prediction"]
    check(all(len(g) == 4 for g in groups.values()), "missing probe")
    complete = defaultdict(list)
    scores = Counter()
    for key, g in groups.items():
        values = [g[i] for i in range(4)]
        scores.update(probes=4, missing=values.count(None),
                      correct=sum(v == (i < 2) for i, v in enumerate(values)),
                      readings=1, may_true=g[0] == 1,
                      may_and_only=g[0] == g[3] == 1,
                      contradictory=sum(g[i] is not None and g[i] == g[i + 2] for i in (0, 1)))
        complete[key[0]].append(values == [1, 1, 0, 0])
    scores.update(full_readings=sum(map(sum, complete.values())),
                  whole_examples=sum(map(all, complete.values())), examples=len(complete))
    return dict(scores), groups, {k: all(v) for k, v in complete.items()}


def agreement(votes):
    """Probability of matching labels when sampling two distinct votes."""
    return Fraction(sum(comb(n, 2) for n in Counter(votes).values()), comb(len(votes), 2))


def human(rows):
    clusters = defaultdict(list)
    totals = Counter()
    for row in rows:
        original = row["q0_gold"]
        check(len(original) == 9, "expected nine original votes")
        after = []
        for j, label in enumerate(row["labels"]):
            if label is None:
                check(j == row["distractor_idx"], "unidentified distractor")
                continue
            votes = row[f"q{j+1}_gold"]
            check(len(votes) == 9, "expected nine disambiguated votes")
            after.append(agreement(votes))
            totals.update(rewrites=1, majority_matches=votes.count(label) >= 5,
                          unanimous_wrong=len(set(votes)) == 1 and votes[0] != label)
        check(len(after) in (2, 3), "unexpected number of readings")
        before = agreement(original)
        avg = sum(after) / len(after)
        clusters[row["premise"], row["hypothesis"]].append(avg - before)
        totals.update(rows=1, increase=avg > before, tie=avg == before, decrease=avg < before,
                      lower_on_some=min(after) < before,
                      unanimous_before=before == 1, unanimous_then_lower=before == 1 and avg < before,
                      before=before, after=avg)
    for key in ("before", "after"):
        totals[key] = str(totals[key] / len(rows))
    changes = [mean(d) for d in clusters.values()]
    totals["unique_pairs"] = len(changes)
    totals["equal_pair_change"] = str(mean(changes))
    totals["pair_standard_error"] = round(stdev(changes) / len(changes)**0.5, 8)
    totals["mean_change"] = round(float(Fraction(totals["after"]) - Fraction(totals["before"])), 8)
    return totals


def preference(train, rows):
    """The most frequent forced answer is a proxy for typicality, not intent."""
    candidates = [(features(r), options(r)) for r in train]
    seen = {frozenset(k) for k, _ in candidates}
    out = Counter()
    for row in rows:
        x = features(row)
        if frozenset(x) in seen:
            out["excluded_training_overlap"] += 1
            continue
        votes = Counter(row["q0_gold"])
        label, count = votes.most_common(1)[0]
        if count < 5:
            out["no_majority"] += 1
            continue
        neighbors = sorted(candidates, key=lambda kv: -len(x & kv[0]) / len(x | kv[0]))
        pool = frozenset.union(*(v for _, v in neighbors[:3]))
        # Give each neighbour one total vote, split equally across its labels.
        prediction = min(pool, key=lambda t: (-sum(Fraction(t in v, len(v))
                                                   for _, v in neighbors[:3]), t))
        allowed = set(row["labels"]) - {None}
        out.update(rows=1, neutral_correct=label == "neutral", voted_correct=prediction == label,
                   pooled_coverage=allowed <= pool, both=prediction == label and allowed <= pool,
                   majority_outside=label not in allowed)
    return out


def generation(rows, test):
    """Count generated label sets and surface edits. Neither measures semantic validity."""
    index = {r["id"]: r for r in test}
    out = Counter()
    found = set()
    for r in rows:
        key = r["id"]
        check(key in index and key not in found, "invalid generation ID")
        found.add(key)
        target, predicted = r["gold_rewrites"], r["predicted_rewrites"]
        check(all(r[f] == index[key][f] for f in ("premise", "hypothesis")), "text mismatch")
        official = options(index[key])
        valid = {k: v.strip() for k, v in predicted.items() if v.strip()}
        gold = set(target)
        out.update(rows=1, disagreement=gold != official, exact_test=official == valid.keys(),
                   covers_test=official <= valid.keys(),
                   covers_all=gold <= valid.keys(), exact=gold == valid.keys(),
                   extraneous=bool(valid.keys() - gold), missing=bool(gold - valid.keys()),
                   omitted_all=not (gold & valid.keys()), gold_labels=len(gold),
                   exact_text_hits=sum(valid.get(k) == v.strip() for k, v in target.items()),
                   distinct_strings=len(set(valid.values())) >= 2)
    out["multi_label_test_omitted"] = sum(len(options(r)) > 1 for r in test) - len(found)
    return out


def triage(rows):
    """Use three original votes to decide, then measure agreement on six other positions."""
    bins = defaultdict(Counter)
    splits = [(p, sorted(set(range(9)) - set(p))) for p in combinations(range(9), 3)]
    for row in rows:
        before = row["q0_gold"]
        rewrites = [row[f"q{j+1}_gold"] for j, label in enumerate(row["labels"]) if label is not None]
        for pilot, assess in splits:
            name = {1: "unanimous", 2: "split", 3: "three_way"}[len({before[j] for j in pilot})]
            def score(col):
                return agreement([col[j] for j in assess])
            base = score(before)
            revised = sum(map(score, rewrites)) / len(rewrites)
            bins[name].update(n=1, before=base, after=revised, worse=revised < base)
    n = sum(b["n"] for b in bins.values())
    base = sum(b["before"] for b in bins.values()) / n
    full = sum(b["after"] for b in bins.values()) / n
    share = 1 - Fraction(bins["unanimous"]["n"], n)
    targeted = base + sum(b["after"] - b["before"] for k, b in bins.items() if k != "unanimous") / n
    matched = base + share * (full - base)
    return dict(splits=n, selected=str(share), base=str(base), full=str(full),
                if_disagree=str(targeted), random_same_rate=str(matched),
                groups={k: dict(splits=b["n"], worse=b["worse"],
                                before=str(b["before"]/b["n"]), after=str(b["after"]/b["n"]))
                        for k, b in bins.items()})


def language(data):
    train, test = (lines(data[p + ".jsonl"]) for p in ("dev", "test"))
    g, f = (lines(data[x + ".jsonl"]) for x in ("gpt-4", "flan-t5-xxl"))
    gpt, a, c = judge(g)
    flan, b, d = judge(f)

    def signatures(rows):
        table = defaultdict(Counter)
        for r in rows:
            table[r["example_id"]][r["template_id"], r["prompt"], r["answer"]] += 1
        return table

    left, right = signatures(g), signatures(f)
    ids = c.keys() | d.keys()
    common = [i for i in ids if left.get(i) == right.get(i)]
    votes = lines(data["crowdworker_annotations.jsonl"])
    return dict(human_votes=human(votes), triage=triage(votes), majority_proxy=preference(train, votes),
                label_retrieval=retrieve(train, test),
                gpt4_generation=generation(lines(data["gen.jsonl"]), test), gpt4_archive=gpt, flan_archive=flan,
                whole_examples_gpt4_vs_flan=paired((c[k], d[k]) for k in common),
                excluded_examples=len(ids) - len(common), differing_reading_keys=len(a.keys() - b.keys()),
                template_only_control_correct=4 * len(a))


def agent_rows(content):
    # A reversible one-byte mapping preserves exact query bytes across mixed encodings.
    rows = csv.DictReader(io.StringIO(content.decode("latin1"), newline=""))
    kept = {}
    other = 0
    for row in rows:
        if not row["query_id"].isdigit():
            other += 1
            continue
        key = int(row["query_id"])
        check(key not in kept and row["query"], "duplicate or empty query")
        label = row["goal2"].strip(" *")
        check(label in ("Success", "Failure", ""), "unrecognised tool judgement")
        kept[key] = (row["query"], None if not label else label == "Success", int(row["steps"]))
    return kept, other


def agents(data):
    results = {}
    for method in ("CoT", "DFS"):
        for task in ("incorrect", "missing", "unclear"):
            stem = f"haiku_{method}_inference_{task}_evaluation"
            (a, na), (b, nb) = (agent_rows(data[stem + s + "_gpt4o.csv"])
                                for s in ("", "_withoutask"))
            keys = sorted(a.keys() | b.keys())
            same = [k for k in keys if k in a and k in b and a[k][0] == b[k][0]]
            valid = [k for k in same if a[k][1] is not None and b[k][1] is not None]
            score = paired((a[k][1], b[k][1]) for k in valid)
            score.update(union_ids=len(keys), unmatched=len(keys) - len(same),
                         missing_scores=len(same) - len(valid), non_task_rows=na + nb,
                         steps=[sum(t[k][2] for k in valid) for t in (a, b)],
                         repeated_queries=len(valid) - len({a[k][0] for k in valid}))
            delta = score["left_only"] - score["right_only"]
            lost = len(keys) - len(valid)
            score["net_wins_including_exclusions_bounds"] = [delta - lost, delta + lost]
            # Count each byte-identical task once. Average within repeats first.
            by_query = defaultdict(list)
            for k in valid:
                by_query[a[k][0]].append(a[k][1] - b[k][1])
            score["mean_effect_per_unique_query"] = round(
                mean(mean(v) for v in by_query.values()), 8)
            results[method + "_" + task] = score
    return results


def stories(content):
    """Which titles survive a change in the objective? Include all tied leaders."""
    rows = csv.DictReader(io.StringIO(content.decode("utf8"), newline=""))
    ratings = defaultdict(list)
    prompts = defaultdict(set)
    owners = {}
    for r in rows:
        k = r["Story ID"]
        vals = tuple(int(r[t]) for t in ("Relevance", "Surprise", "Engagement"))
        check(all(1 <= v <= 5 for v in vals), "rating out of range")
        check(owners.setdefault(k, r["Prompt"]) == r["Prompt"], "inconsistent prompt")
        ratings[k].append(vals)
        prompts[r["Prompt"]].add(k)
    check(all(len(x) == 3 for x in ratings.values()), "expected three ratings")
    spread = [0, 0, 0]
    for values in ratings.values():
        for i, col in enumerate(zip(*values)):
            spread[i] += max(col) - min(col) >= 2
    sums = {k: tuple(map(sum, zip(*rr))) for k, rr in ratings.items()}
    out = Counter()
    for ids in prompts.values():
        check(len(ids) == 11, "incomplete choice set")
        def best(candidates, i):
            top = max(sums[k][i] for k in candidates)
            return {k for k in candidates if sums[k][i] == top}
        relevance, surprise, engagement = (best(ids, i) for i in range(3))
        out.update(no_shared_relevance_surprise=not relevance & surprise,
                   no_shared_all=not relevance & surprise & engagement,
                   no_shared_relevance_engagement=not relevance & engagement,
                   tied_relevance=len(relevance) > 1)
        for threshold in (2, 3, 4):
            eligible = {k for k in ids if sums[k][0] >= 3 * threshold}
            key = str(threshold)
            out["eligible_titles_" + key] += len(eligible)
            out["empty_" + key] += not eligible
            out["surprise_leader_retained_" + key] += bool(eligible & surprise)
            out["multiple_choices_" + key] += len(eligible) > 1
    return dict(prompts=len(prompts), stories=len(ratings), rating_rows=sum(map(len, ratings.values())),
                range_at_least_two=dict(zip(("relevance", "surprise", "engagement"), spread)),
                decisions=out)


def analyse(data):
    return dict(ambient=language(data), learning_to_ask=agents(data), hanna=stories(data["hanna.csv"]))


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--cache", type=Path, default=CACHE, help="directory of pinned data")
    cli.add_argument("--fetch", action="store_true", help="download missing files from GitHub")
    flags = cli.parse_args()
    try:
        print(json.dumps(analyse(dict(inputs(flags.cache, flags.fetch))), indent=2, sort_keys=True))
    except (ValueError, OSError, csv.Error) as exc:
        cli.error(str(exc))
