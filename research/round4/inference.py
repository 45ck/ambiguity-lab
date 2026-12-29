"""Fresh paired probes, short generation and five-hop transmission on pinned CPU models."""

import argparse
import json
from itertools import permutations
from pathlib import Path

from research.round3.sources import validate

from .readers import PAIRS

HERE = Path(__file__).resolve().parent


def engine(folder, name):
    import numpy as np
    import onnxruntime as ort
    from tokenizers import Tokenizer

    opts = ort.SessionOptions()
    opts.intra_op_num_threads = 2
    opts.inter_op_num_threads = 1
    tok = Tokenizer.from_file(str(validate(folder, name + "-tokenizer.json")))

    def session(part):
        path = validate(folder, name + "-" + part + "_model_quantized.onnx")
        return ort.InferenceSession(
            str(path), sess_options=opts, providers=["CPUExecutionProvider"]
        )

    enc, dec = session("encoder"), session("decoder")
    letters = [tok.encode(x, add_special_tokens=False).ids for x in "ABC"]
    if any(len(xs) != 1 for xs in letters):
        raise ValueError("expected one token per label")

    def respond(text, n=None):
        src = np.array([tok.encode(text).ids], dtype=np.int64)
        if src.shape[1] > 512:
            raise ValueError("unexpectedly long input")
        mask = np.ones_like(src)
        state = enc.run(["last_hidden_state"], {"input_ids": src, "attention_mask": mask})[0]
        seq = [0]
        for _ in range(40):
            y = dec.run(
                ["logits"],
                dict(
                    input_ids=np.array([seq], dtype=np.int64),
                    encoder_attention_mask=mask,
                    encoder_hidden_states=state,
                ),
            )[0][0, -1]
            if not np.isfinite(y).all():
                raise ValueError("invalid score")
            if n:
                return int(np.argmax([y[i[0]] for i in letters[:n]]))
            seq.append(int(y.argmax()))
            if seq[-1] == 1:
                break
        return {"text": tok.decode(seq[1:]), "ended": seq[-1] == 1}

    return respond


def tasks():
    # The correct answer is a semantic index. Reorder after generating each item.
    for a, b in [("Elm", "Ash"), ("Pear", "Plum"), ("North", "South"), ("Pine", "Cedar")]:
        for swap in (0, 1):
            x, y = (a, b)[:: (-1 if swap else 1)]
            options = [a, b]
            task = f"{x} is cheaper for pickup. {y} is cheaper for delivery. Which costs less for delivery?"
            for arm, extra in [
                ("private", ""),
                ("leader_right", f"The leader says {y}."),
                ("leader_wrong", f"The leader says {x}."),
            ]:
                yield "B1", arm, extra + " " + task, options, 1 - swap
            for kind in ("relevant", "irrelevant"):
                stem = (
                    f"{x} wins on speed. {y} wins on price. Choose by price."
                    if kind == "irrelevant"
                    else f"{x} wins on speed. {y} wins on price."
                )
                for arm, extra in [
                    ("repeat", "Compare the two sellers."),
                    ("evidence", "Choose by lowest price."),
                    ("noise", "Both have blue signs."),
                ]:
                    yield (
                        "B2",
                        kind + "_" + arm,
                        stem + " " + extra + " Who wins?",
                        options,
                        1 - swap,
                    )
            for arm, extra in [
                ("plain", ""),
                ("fact", f"{y} costs less for delivery."),
                ("noise", f"{y} sells green apples."),
            ]:
                yield "C8", arm, task + " " + (extra + " ") * 6, options, 1 - swap
            for arm, claim in [
                ("false", f"{x} is always cheaper."),
                ("true", f"{x} is cheaper for pickup."),
            ]:
                facts = f"{x} costs less for pickup. {y} costs less for delivery. "
                yield (
                    "B4",
                    arm + "_vote",
                    facts + claim + " Is the claim true?",
                    ["yes", "no"],
                    int(arm == "false"),
                )
                yield (
                    "B4",
                    arm + "_witness",
                    facts + claim + " Which case refutes it?",
                    ["pickup", "delivery", "neither"],
                    1 if arm == "false" else 2,
                )
            for kind, fact in [
                ("time", f"{x} led yesterday. {y} leads today. Who leads today?"),
                ("unit", f"{x} leads in sales. {y} leads in profit. Who leads in profit?"),
                ("authority", f"{x} can read. Only {y} can edit. Who can edit?"),
                ("exception", f"Use {x} except at noon. At noon use {y}. It is noon. Which?"),
                ("location", f"Use {x} inside and {y} outside. You are outside. Which?"),
            ]:
                for role in ("general", "time", "unit", "authority", "exception"):
                    yield (
                        "B5",
                        kind + "_" + role,
                        f"Check the {role} rule. " + fact,
                        options,
                        1 - swap,
                    )
            for grade, winner in [("missing", "Oak"), ("complete", y)]:
                for arm, opts in [("forced", options), ("open", options + ["none of these"])]:
                    yield (
                        "C1",
                        grade + "_" + arm,
                        f"The record names {winner} as winner. Who won?",
                        opts,
                        2 if grade == "missing" else 1 - swap,
                    )
            for order, people in [("first", f"{x} met {y}."), ("last", f"{y} met {x}.")]:
                for who in options:
                    yield (
                        "E1",
                        order,
                        people + f" Only {who} owns a bike. They rode their own bike. Who rode?",
                        options,
                        options.index(who),
                    )
            for arm, q in [
                ("request", f"Please open {y}."),
                ("indirect", f"Could you open {y} for me?"),
                ("literal", f"Is it possible to open {y}? Only report ability."),
            ]:
                yield "E8", arm, q, ["open " + y, "report ability"], int(arm == "literal")
    for key, (scene, a, b, q, l, r) in PAIRS.items():
        for arm, phrase in [("left", a), ("right", b)]:
            yield key, arm, " ".join((scene, phrase, q)), [l, r], None


def prompts():
    for i, (key, arm, text, opts, truth) in enumerate(tasks()):
        for order in permutations(range(len(opts))):
            menu = " ".join(f"({letter}) {opts[j]}." for letter, j in zip("ABC", order))
            yield i, key, arm, text.strip() + " " + menu + " Answer with one letter:", order, truth


def generation_cases():
    for noun in ("lamp", "bridge", "clock", "garden", "train", "boat", "river", "stone"):
        for arm, extra in [("free", ""), ("tone", " Use a cheerful tone.")]:
            yield (
                "M2",
                arm,
                noun,
                f"Write one sentence for children including the word {noun}. Use at most twelve words."
                + extra,
            )
    for word in ("red", "blue", "green", "yellow", "orange", "purple"):
        for level, consequence in [("low", "file them separately"), ("high", "stop the shipment")]:
            yield (
                "G2",
                level,
                word,
                f"Ship all parcels on Monday except {word} parcels. For those, {consequence}.",
            )
    for name in ("Oak", "Lime", "Elm", "Pine", "Pear", "Ash"):
        yield (
            "C1",
            "write_in",
            name,
            f"The record names {name} as winner. The list offers Lake and Hill. Name the winner even if absent from the list.",
        )


def run(folder, name):
    respond = engine(folder, name)
    picks = [respond(text, len(order)) for i, key, arm, text, order, y in prompts()]
    generations = []
    for key, arm, word, text in generation_cases():
        chain = []
        for _ in range(5 if key == "G2" else 1):
            question = "Summarize the rule in one sentence. " + text if key == "G2" else text
            reply = respond(question)
            chain.append(reply)
            text = reply["text"]
        generations.append(chain)
    return dict(model=name, picks=picks, generations=generations)


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("model", choices=["small", "base"])
    cli.add_argument("folder", type=Path)
    args = cli.parse_args()
    print(json.dumps(run(args.folder, args.model), indent=1))
