"""Score all fixed model trials with no model-based judge."""

import json
import re
from collections import Counter, defaultdict

from . import ninth
from .inference import HERE, PAIRS, generation_cases, prompts


def load(name):
    return json.loads((HERE / name).read_text())


def score(data):
    jobs = list(prompts())
    if len(data["picks"]) != len(jobs) or len(data["generations"]) != len(list(generation_cases())):
        raise ValueError("incomplete inference")
    scores = defaultdict(lambda: defaultdict(Counter))
    private = {}
    readers = defaultdict(dict)
    committee = defaultdict(list)
    for (i, key, arm, text, order, y), p in zip(jobs, data["picks"]):
        if type(p) != int or p not in range(len(order)):
            raise ValueError("invalid answer")
        label = order[p]
        s = scores[key][arm]
        if key in PAIRS:
            s.update(trials=1, first_meaning=label == 0)
            readers[key][arm, order] = label
            continue
        s.update(trials=1, correct=label == y)
        if key == "B1":
            if arm == "private":
                private[order] = label
            else:
                s.update(lost=private[order] == y != label, gained=private[order] != y == label)
        if key == "B5":
            case, role = arm.split("_")
            committee[(case, i - arm_index(role), order, y)].append(label)
    for (case, i, order, y), votes in committee.items():
        if len(votes) != 5:
            raise ValueError("incomplete specialists")
        team = votes[1:]
        scores["B5"][case + "_team"].update(
            trials=1, correct=team.count(y) > 2, tie=team.count(y) == 2
        )
    for key, table in readers.items():
        orders = [(0, 1), (1, 0)]
        scores[key]["contrast"].update(
            arm_flips=sum(table["left", o] != table["right", o] for o in orders),
            order_flips=sum(table[a, orders[0]] != table[a, orders[1]] for a in ("left", "right")),
        )
    texts = defaultdict(set)
    for (key, arm, word, _), chain in zip(generation_cases(), data["generations"]):
        if len(chain) != (5 if key == "G2" else 1):
            raise ValueError("bad chain")
        for j, output in enumerate(chain):
            text = output["text"].casefold().strip()
            words = re.findall(r"[a-z]+", text)
            s = scores[key][arm + ("_hop_" + str(j + 1) if key == "G2" else "")]
            s.update(trials=1, ended=output["ended"], word_retained=word.casefold() in words)
            if key == "G2":
                s.update(
                    exception_marker="except" in words, both="except" in words and word in words
                )
            if key == "C1":
                s.update(exact=text.strip(" .") == word.casefold())
            if key == "M2":
                ok = output["ended"] and word in words and len(words) <= 12
                s.update(noun_and_length=ok)
                if ok:
                    texts[arm].add(text.replace(word, "#"))
                s["unique_masked_valid"] = len(texts[arm])
    return scores


def arm_index(role):
    return ["general", "time", "unit", "authority", "exception"].index(role)


NOTES = {
    "B1": "Each private first choice is paired with the same model under correct or misleading leader advice. Count correct decisions gained and lost. No free discussion.",
    "B2": "A price fact, an unrelated statement or a generic instruction fills the last sentence. In the irrelevant control price is already specified. The hidden target is price throughout. The follow-up adds a ninth reply to eight archived votes and scores pooling or routing against the newly supplied criterion. Report total ninth input tokens. A question is separate from a wrong direct answer.",
    "B4": "Compare judging a claim with selecting a concrete disproof or neither. A true claim has no disproof. Two versus three options change chance performance. No free-form proof generation.",
    "B5": "One general prompt versus four role prompts, equal vote weight. Repeating the deterministic general prompt four times gives the same choice. Location is an unassigned role. Ties unresolved. This tests prompting, without separate private documents.",
    "C1": "Force a menu answer or allow rejection. A missing winner makes forced success impossible. Also test free naming on six disjoint prompts. Check exact names separately from menu rejection.",
    "C8": "Repeat a true relevant or irrelevant fact six times and compare with the short question. Padding is matched in words. The tokeniser can split words differently.",
    "E1": "Swap two names around a meeting. Identify the only bike owner from a singular pronoun. Both names and both orders appear equally.",
    "E8": "Direct and polite requests target opening the named object. A literal question asks for an ability report. No tools execute.",
    "G2": "Pass each generated summary to the same checkpoint five times. Track the exception colour and literal word “except”. Loss of the words is a proxy and paraphrases may survive.",
    "M2": "Generate one short line per noun with and without prescribed tone. Require the noun, at most twelve alphabetic words and completed decoding. Count distinct valid lines after masking the noun. Tone and quality are ungraded.",
}


def models(add):
    data = {m: score(load(m + ".json")) for m in ("small", "base")}
    if set().union(*data.values()) != set(NOTES) | set(PAIRS):
        raise ValueError("unexpected experiment keys")
    for key, note in NOTES.items():
        result = {m: d[key] for m, d in data.items()}
        if key == "B2":
            result["ninth"] = ninth.evaluate(load("ninth.json"))
        add(key, note, result, "Model probe")
    for key in PAIRS:
        add(
            key,
            "Two text treatments and both answer orders for each model. Count selections of the first meaning and switches under treatment versus order. This only checks the wording. The human endpoint remains unmeasured.",
            dict(participants=0, **{m: d[key] for m, d in data.items()}),
            "Reader preflight",
        )


def replay(add):
    data = load("replay/results.json")
    m = data["metrics"]
    w = load("replay/witness.json")["summary"]
    group = load("replay/panels.json")
    subsets = [
        m["separate"],
        m["shared"],
        m["balanced"],
        {k: m["shared"]["8"][k] for k in ["unanimous_wrong", "unanimous_right", "n"]},
        data["information_loss"],
        w["original_observe"],
        {k: v for k, v in w.items() if k.startswith("original")},
        {k: v for k, v in w.items() if not k.startswith("original")},
    ]
    for i, subset in enumerate(subsets):
        add(
            "A" + str(i + 1),
            "Exact replay of the archived ballots or text reader. See replay/README.md for denominators, cases and restrictions.",
            subset,
            "Reanalysis",
        )
    add(
        "C2",
        "Minimum separating panels and leave-one-topic-out lookup. The reader saw the templates during design. See replay/README.md.",
        {
            k: {a: v[a] for a in ["all", "held_out_total_first", "held_out_total_mean_correct"]}
            for k, v in group.items()
        },
        "Reanalysis",
    )
