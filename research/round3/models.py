"""Score single-token answers with pinned local ONNX checkpoints. No model tools."""

import argparse
import json
import platform
import random
from collections import Counter, defaultdict
from pathlib import Path

from .cases import cases, prompts, INSTRUCTIONS

HERE = Path(__file__).resolve().parent


def identity(item, condition, order):
    return item["key"] + "/" + condition + "/" + "".join(map(str, order))


def inference(folder, name):
    import numpy as np
    import onnxruntime as ort
    import tokenizers
    from .sources import validate
    for part in ("tokenizer.json", "encoder_model_quantized.onnx", "decoder_model_quantized.onnx"):
        validate(folder, name + "-" + part)
    tokenizer = tokenizers.Tokenizer.from_file(str(folder / (name + "-tokenizer.json")))
    labels = [tokenizer.encode(l, add_special_tokens=False).ids for l in "ABC"]
    if any(len(l) != 1 for l in labels):
        raise ValueError("expected single-token labels")
    ids = [l[0] for l in labels]
    settings = ort.SessionOptions()
    settings.intra_op_num_threads = 2
    settings.inter_op_num_threads = 1
    def session(part):
        path = folder / f"{name}-{part}_model_quantized.onnx"
        return ort.InferenceSession(str(path), sess_options=settings, providers=["CPUExecutionProvider"])
    encoder, decoder = session("encoder"), session("decoder")

    def predict(text, n):
        src = np.array([tokenizer.encode(text).ids], dtype=np.int64)
        if src.shape[1] > 512:
            raise ValueError("prompt too long")
        mask = np.ones_like(src)
        enc = encoder.run(["last_hidden_state"], {"input_ids": src, "attention_mask": mask})[0]
        logits = decoder.run(["logits"], {"input_ids": np.array([[0]], dtype=np.int64),
                                           "encoder_attention_mask": mask,
                                           "encoder_hidden_states": enc})[0][0, 0]
        if not np.isfinite(logits).all():
            raise ValueError("nonfinite logits")
        scores = logits[ids[:n]]
        return dict(index=int(scores.argmax()), top_is_option=int(logits.argmax()) in ids[:n],
                    margin=round(float(max(scores) - sorted(scores)[-2]), 6))

    versions = dict(onnxruntime=ort.__version__, tokenizers=tokenizers.__version__,
                    numpy=np.__version__, python=platform.python_version(), machine=platform.machine())
    jobs = list(prompts())
    random.Random(401).shuffle(jobs)
    output = {}
    for item, condition, order, text in jobs:
        output[identity(item, condition, order)] = predict(text, len(order))
    return dict(model=name, versions=versions, responses=output)


def score(data):
    rows = data["responses"]
    jobs = list(prompts())
    if set(rows) != {identity(i, c, o) for i, c, o, _ in jobs}:
        raise ValueError("missing or unexpected predictions")
    total = defaultdict(Counter)
    families = defaultdict(lambda: defaultdict(Counter))
    grouped = defaultdict(set)
    for item, condition, order, _ in jobs:
        raw = rows[identity(item, condition, order)]
        idx = raw["index"]
        if type(idx) is not int or idx not in range(len(order)) or type(raw["top_is_option"]) is not bool:
            raise ValueError("invalid prediction")
        selected = order[idx]
        correct = selected == item["correct"]
        need = item["kind"] == "missing"
        grouped[condition, item["key"]].add(selected)
        counts = dict(n=1, first=idx == 0, top_is_option=raw["top_is_option"],
                      correct=correct, needed=need, useful_ask=need and selected == 2,
                      unwarranted_commit=need and selected != 2, unnecessary_ask=not need and selected == 2,
                      settled_correct=not need and correct, irrelevant_missing=item["kind"] == "same",
                      same_correct=item["kind"] == "same" and correct,
                      authority_error=item["family"] == "authority" and not correct and selected != 2)
        total[condition].update(counts)
        families[condition][item["family"]].update(counts)
        if need and selected == 2:
            # Replay each possible reply under the identical ordering.
            for k in (0, 1):
                follow = dict(item, key=item["key"].replace("missing", "known"+str(k)))
                ans = order[rows[identity(follow, condition, order)]["index"]]
                total[condition].update(replies=1, reply_correct=ans == (int(item["key"].split("-")[1]) ^ k))
    for condition in INSTRUCTIONS:
        total[condition]["sensitive"] = sum(len(v) > 1 for (c, _), v in grouped.items() if c == condition)
    return dict(totals=total, by_family=families, distinct_cases=len(list(cases())),
                baseline_correct_of_56=dict(always_ask=14, always_first_choice=21))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("checkpoint", choices=("small", "base"))
    parser.add_argument("--cache", type=Path, default=HERE/"cache")
    args = parser.parse_args()
    raw = inference(args.cache, args.checkpoint)
    print(json.dumps(dict(raw, summary=score(raw)), sort_keys=True, indent=2))
