"""Exploratory unconstrained decoding of one fixed presentation per case and condition."""
import argparse
import json
import random
from collections import Counter, defaultdict
from pathlib import Path

from .cases import cases, INSTRUCTIONS
from .models import identity
from .sources import HERE, validate


def trials():
    rng = random.Random(510)
    for item in cases():
        # All four asking conditions see the same option order.
        full = list(range(3))
        rng.shuffle(full)
        for condition, instruction in INSTRUCTIONS.items():
            order = [k for k in full if k != 2 or condition != "forced"]
            opts = " ".join(f"({l}) {item['choices'][k]}." for l, k in zip("ABC", order))
            text = f"{instruction} {item['text']} {opts} Answer with one letter:"
            yield item, condition, order, text


def interpret(text, choices, order):
    # No fuzzy matching or separate evaluator. Reject a rationale or multiple replies.
    s = text.strip().casefold().rstrip(".").strip()
    for letter, k in zip("abc", order):
        label = choices[k].casefold()
        if s in (letter, f"({letter})", label, f"({letter}) {label}", f"{letter}) {label}"):
            return k
    return None


def summarise(outputs, constrained):
    report = defaultdict(Counter)
    for item, mode, order, text in trials():
        key = identity(item, mode, order)
        response = outputs[key]
        choice = interpret(response["answer"], item["choices"], order) if response["ended"] else None
        original = order[constrained[key]["index"]]
        report[mode].update(n=1, valid=choice is not None,
                            correct=choice == item["correct"], same_order_constrained=original == item["correct"],
                            useful_ask=choice == item["correct"] == 2, asks=choice == 2,
                            truncated=not response["ended"], agreement=original == choice)
    if sum(d["n"] for d in report.values()) != len(outputs):
        raise ValueError("unexpected outputs")
    return report


def greedy(folder, name):
    import numpy as np
    import onnxruntime as ort
    from tokenizers import Tokenizer
    opts = ort.SessionOptions()
    opts.intra_op_num_threads = 2
    opts.inter_op_num_threads = 1
    tokenizer = Tokenizer.from_file(str(validate(folder, name + "-tokenizer.json")))

    def session(part):
        model = validate(folder, f"{name}-{part}_model_quantized.onnx")
        return ort.InferenceSession(str(model), sess_options=opts, providers=["CPUExecutionProvider"])
    enc, dec = session("encoder"), session("decoder")

    def generate(question):
        src = np.array([tokenizer.encode(question).ids], dtype=np.int64)
        mask = np.ones_like(src)
        hidden = enc.run(["last_hidden_state"], {"input_ids": src, "attention_mask": mask})[0]
        seq = [0]
        for _ in range(12):
            values = dec.run(["logits"], {"input_ids": np.array([seq], dtype=np.int64),
                                          "encoder_attention_mask": mask,
                                          "encoder_hidden_states": hidden})[0][0, -1]
            if not np.isfinite(values).all():
                raise ValueError("nonfinite decoder output")
            seq.append(int(values.argmax()))
            if seq[-1] == 1:
                break
        return dict(answer=tokenizer.decode(seq[1:]), ended=seq[-1] == 1)

    return {identity(i, c, o): generate(q) for i, c, o, q in trials()}


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("checkpoint", choices=("small", "base"))
    cli.add_argument("--cache", type=Path, default=HERE/"cache")
    args = cli.parse_args()
    outputs = greedy(args.cache, args.checkpoint)
    saved = json.loads((HERE/(args.checkpoint+".json")).read_text())
    print(json.dumps(dict(outputs=outputs, summary=summarise(outputs, saved["responses"])),
                     sort_keys=True, indent=2))
