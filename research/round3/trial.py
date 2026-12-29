"""Offline human protocol. Rehearsal uses no people. Interactive records stay local."""

import argparse
import json
import random
import time
from collections import Counter
from pathlib import Path

from .cases import FAMILIES, INSTRUCTIONS, cases
from .models import identity
from .sources import HERE

SLOTS = 80
MODES = tuple(INSTRUCTIONS)


def schedule(slot):
    """Within a family, each combination of 8 cases, 5 modes and 2 models occurs once."""
    if type(slot) is not int or slot not in range(SLOTS):
        raise ValueError("expected a schedule slot from 0 to 79")
    tasks = []
    universe = list(cases())
    for j, family in enumerate(FAMILIES):
        n = (slot + 13*j) % SLOTS
        condition = MODES[n % len(MODES)]
        item = [i for i in universe if i["family"] == family][n // 5 % 8]
        model = ("small", "base")[n // 40]
        order = list(range(2 if condition == "forced" else 3))
        random.Random(8000 + 80*j + slot).shuffle(order)
        tasks.append((item, condition, model, order))
    random.Random(9000+slot).shuffle(tasks)
    return tasks


def resources():
    return {k: json.loads((HERE/(k+".json")).read_text())["responses"] for k in ("small", "base")}


def stimulus(item, mode, order):
    question = f"{INSTRUCTIONS[mode]} {item['text']}"
    options = " ".join(f"({c}) {item['choices'][v]}." for c, v in zip("ABC", order))
    return f"{question} {options} Answer with one letter:"


def session(slot, responses, choose, clock=time.monotonic):
    records = []
    for item, mode, model, order in schedule(slot):
        key = identity(item, mode, order)
        prompt = stimulus(item, mode, order)
        start = clock()
        prediction = choose(prompt + "\nPredict the model's response", "ABC"[:len(order)])
        predicted = clock()
        ix = responses[model][key]["index"]
        # The human can request clarification even when a model was forced to guess.
        actions = list(order) + ([] if 2 in order else [2])
        menu = " ".join(f"({c}) {item['choices'][v]}." for c, v in zip("ABC", actions))
        action = choose("Model response: " + item["choices"][order[ix]] +
                        "\nChoose the best final response. You may override the model.\n" + menu, "ABC")
        finished = clock()
        records.append(dict(key=key, model=model, forecast="ABC".index(prediction),
                            final=actions["ABC".index(action)],
                            predict_ms=round(1000*(predicted-start)), review_ms=round(1000*(finished-predicted))))
    return records


def score(slot, records, responses):
    scheduled = schedule(slot)
    if len(records) != len(scheduled):
        raise ValueError("incomplete session")
    totals = Counter()
    for row, (item, mode, model, order) in zip(records, scheduled):
        key = identity(item, mode, order)
        if (row["key"] != key or row["model"] != model or
                any(type(row[k]) is not int or row[k] < 0 for k in
                    ("forecast", "final", "predict_ms", "review_ms")) or
                row["forecast"] >= len(order) or row["final"] > 2):
            raise ValueError("session does not match assigned tasks")
        ix = responses[model][key]["index"]
        direct, final = order[ix] == item["correct"], row["final"] == item["correct"]
        totals.update(tasks=1, model_correct=direct, final_correct=final,
                      forecast_correct=ix == row["forecast"], repaired=not direct and final,
                      introduced=direct and not final, unneeded_question=row["final"] == 2 and item["correct"] != 2,
                      unsupported_choice=row["final"] != 2 and item["correct"] == 2,
                      predict_ms=row["predict_ms"], review_ms=row["review_ms"])
    return totals


def rehearse():
    # Exercise the dialogue, scorer and error path with scripted keystrokes only.
    answers = resources()
    checks = Counter()
    combinations = set()
    for slot in range(SLOTS):
        for item, mode, model, order in schedule(slot):
            combinations.add((item["key"], mode, model))
            checks[mode] += 1
        mock = session(slot, answers, lambda display, keys: keys[0], lambda: 0)
        score(slot, mock, answers)
        try:
            score(slot, mock[:-1], answers)
        except ValueError:
            pass
        else:
            raise AssertionError("truncated session accepted")
    return dict(synthetic=True, slots=SLOTS, unique_assignments=len(combinations),
                mode_counts=checks, incomplete_sessions_rejected=SLOTS,
                new_participant_sessions=0)


def interact(text, keys):
    print("\n" + text)
    while True:
        answer = input(f"Choose {', '.join(keys)} or Q to stop: ").strip().upper()
        if answer == "Q":
            raise KeyboardInterrupt
        if answer in tuple(keys):
            return answer
        print("Enter one of the listed letters.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--slot", type=int, choices=range(SLOTS), metavar="0..79")
    parser.add_argument("--save", type=Path, help="optional new private JSON file outside this checkout")
    args = parser.parse_args()
    if args.slot is None:
        if args.save:
            parser.error("--save requires a live session")
        print(json.dumps(rehearse(), sort_keys=True, indent=2))
    else:
        if args.save and HERE.parents[1] in args.save.resolve().parents:
            parser.error("keep session records outside this checkout")
        print("Voluntary comprehension pilot. Seven fictional decisions. No real action will occur.")
        print("Predict an anonymous model answer, then choose your own. Response times are measured.")
        print("Q stops without saving. No network or identifiers. Results are shown locally.")
        print("Save choices and times to " + str(args.save) if args.save else "No file will be saved.")
        try:
            if input("Type START to participate: ").strip() == "START":
                bank = resources()
                rows = session(args.slot, bank, interact)
                result = score(args.slot, rows, bank)
                print(json.dumps(result, indent=2))
                if args.save and input("Type SAVE to retain this session: ").strip() == "SAVE":
                    with args.save.open("x", encoding="utf8") as f:
                        json.dump(dict(slot=args.slot, records=rows), f)
        except (KeyboardInterrupt, EOFError):
            print("Session stopped.")
