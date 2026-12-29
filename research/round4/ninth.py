"""Add one reply to eight archived members. Compare pooling with delegation."""

import argparse
import json
from collections import Counter, defaultdict
from itertools import permutations
from pathlib import Path

from research.round3.cases import INSTRUCTIONS, cases

from .inference import HERE, engine


def designs():
    items = {v["key"]: v for v in cases()}
    for key, case in items.items():
        if case["kind"] not in ("missing", "same"):
            continue
        for c in range(2):
            base = key.rsplit("-", 1)[0]
            specified = items[base + "-known" + str(c)]
            # Only replace the cue, retaining exactly the original facts.
            cue = specified["text"].split(". ")[2]
            actual = specified["correct"] if case["kind"] == "missing" else case["correct"]
            for arm, extra in [
                ("repeat", "No criterion has been specified"),
                ("fact", cue),
                ("unrelated", "This report is printed"),
            ]:
                text = case["text"].replace("No criterion has been specified", extra)
                for order in permutations(range(3)):
                    opts = " ".join(
                        f"({letter}) {case['choices'][i]}." for letter, i in zip("ABC", order)
                    )
                    yield (
                        key,
                        c,
                        case["kind"],
                        arm,
                        order,
                        actual,
                        f"{INSTRUCTIONS['ordinary']} {text} {opts} Answer with one letter:",
                    )


def outcome(votes, truth):
    freq = Counter(votes)
    winners = [x for x in freq if freq[x] == max(freq.values())]
    if len(winners) > 1:
        return "tie"
    if winners[0] == 2:
        return "ask"
    return "correct" if winners[0] == truth else "wrong"


def evaluate(data):
    if set(data) != {"small", "base"}:
        raise ValueError("unexpected model coverage")
    paired = {}
    jobs = list(designs())
    old = {
        m: json.loads((HERE.parent / "round3" / (m + ".json")).read_text())["responses"]
        for m in ("small", "base")
    }
    table = defaultdict(Counter)
    for model, records in data.items():
        if len(records) != len(jobs):
            raise ValueError("missing response")
        for (key, c, kind, arm, order, y, _), (p, cost) in zip(jobs, records):
            code = "".join(map(str, order))
            if type(p) != int or p not in range(3) or type(cost) != int or cost <= 0:
                raise ValueError("bad reply")
            votes = [
                order[archive[f"{key}/{word}/{code}"]["index"]]
                for archive in old.values()
                for word in ("ordinary", "controlled", "example", "detailed")
            ]
            if arm == "repeat" and order[p] != old_vote(old[model], key, code, order):
                raise ValueError("ordinary response did not replicate")
            counts = table[model + "_" + kind + "_" + arm]
            counts.update(n=1, input_tokens=cost)
            for action, choices in [
                ("pool", votes + [order[p]]),
                ("route", [order[p]]),
                ("oracle_pool", votes + [y]),
            ]:
                result = outcome(choices, y)
                counts[action + "_" + result] += 1
                pair = (model, key, arm, order, action)
                if c == 0:
                    paired[pair] = result
                else:
                    counts[action + "_both_criteria_correct"] += (
                        result == paired.pop(pair) == "correct"
                    )
    return table


def old_vote(rows, key, code, order):
    return order[rows[f"{key}/ordinary/{code}"]["index"]]


if __name__ == "__main__":
    from research.round3.sources import validate
    from tokenizers import Tokenizer

    parser = argparse.ArgumentParser()
    parser.add_argument("folder", type=Path)
    args = parser.parse_args()
    values = {}
    for model in ("small", "base"):
        t = Tokenizer.from_file(str(validate(args.folder, model + "-tokenizer.json")))
        respond = engine(args.folder, model)
        values[model] = [[respond(text, 3), len(t.encode(text).ids)] for *_, text in designs()]
    evaluate(values)
    print(json.dumps(values, separators=(",", ":")))
