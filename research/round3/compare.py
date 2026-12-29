"""Post-hoc model contrasts on fixed observations. No inference."""
import json
from collections import Counter, defaultdict
from .cases import INSTRUCTIONS, prompts
from fractions import Fraction
from .models import identity, HERE, score
from .generate import summarise, trials


def resample(values, denominator):
    """Exact percentile interval for resampling family blocks with replacement."""
    frequencies = Counter({0: 1})
    for _ in values:
        next_counts = Counter()
        for current, count in frequencies.items():
            for diff in values:
                next_counts[current + diff] += count
        frequencies = next_counts
    def quantile(p):
        total = sum(frequencies.values())
        cumulative = 0
        for diff in sorted(frequencies):
            cumulative += frequencies[diff]
            if cumulative * 1000 >= p * total:
                return str(Fraction(diff, denominator))
    return dict(delta=str(Fraction(sum(values), denominator)), low=quantile(25), high=quantile(975))


def compare(raw, decoded):
    responses = raw["responses"]
    summary = score(raw)
    if summary != raw["summary"] or summarise(decoded["outputs"], responses) != decoded["summary"]:
        raise ValueError("prediction summary differs")
    by_case = defaultdict(Counter)
    expected = {}
    tolerant = defaultdict(Counter)
    for i, c, o, _ in prompts():
        answer = o[responses[identity(i, c, o)]["index"]]
        by_case[i["key"], c][answer] += 1
        expected[i["key"]] = i["correct"]
    for item, mode, order, _ in trials():
        response = decoded["outputs"][identity(item, mode, order)]
        text = response["answer"].lower().strip().rstrip(".")
        if response["ended"] and text in ("a)", "b)", "c)"):
            pos = "abc".index(text[0])
            if pos < len(order):
                tolerant[mode].update(additional_valid=1, additional_correct=int(order[pos] == item["correct"]))
    results = {}
    for mode in INSTRUCTIONS:
        counts = Counter()
        for key, ref in expected.items():
            distribution = by_case[key, mode]
            votes = sum(distribution.values())
            top, count = distribution.most_common(1)[0]
            stable = count == votes
            majority = count*2 > votes
            counts.update(n=1, majority=majority, correct_majority=majority and top == ref,
                          stable=stable, stable_correct=stable and top == ref)
            if mode != "forced":
                diff = distribution[ref] - by_case[key, "ordinary"][ref]
                counts.update(order_adjusted_wins=diff > 0, ties=diff == 0, losses=diff < 0)
        results[mode] = dict(voting=counts, extra_closing_parenthesis=tolerant[mode])
        if mode not in ("forced", "ordinary"):
            groups = summary["by_family"]
            diff = [v["correct"] - groups["ordinary"][family]["correct"]
                    for family, v in groups[mode].items()]
            results[mode]["family_resampling"] = resample(diff, summary["totals"][mode]["n"])
    return results


def load(name):
    return json.loads((HERE/(name+".json")).read_text(encoding="utf8"))


if __name__ == "__main__":
    print(json.dumps({model: compare(load(model), load("greedy-"+model)) for model in ("small", "base")},
                     sort_keys=True, indent=2))
