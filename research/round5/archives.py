"""Optional source replay. Export aggregate counts only. No identifiers or raw sensor traces."""

import io
import json
import sys
from collections import Counter
from itertools import product
from pathlib import Path
from zipfile import ZipFile

from research.round3.sources import validate


def joint_draws(counts):
    """Ordered samples of four distinct ballots, including the prediction target."""
    d = Counter()
    for seq in product(range(3), repeat=4):
        left = list(counts)
        ways = 1
        for x in seq:
            ways *= left[x]
            left[x] -= 1
        if ways:
            d["".join(map(str, seq))] += ways
    return d


def readers(path):
    pooled = Counter()
    seen = set()
    with path.open() as f:
        for line in f:
            row = json.loads(line)
            counts = row["label_count"]
            expected = [row["label_counter"].get(name, 0) for name in ("e", "n", "c")]
            if row["uid"] in seen or sum(counts) != 100 or counts != expected or min(counts) < 0:
                raise ValueError("bad panel")
            seen.add(row["uid"])
            pooled.update(joint_draws(counts))
    if sum(pooled.values()) != len(seen) * 100 * 99 * 98 * 97:
        raise ValueError("incomplete draws")
    return {"items": len(seen), "counts": pooled}


def movement(folder):
    import numpy as np

    from research.round3.motion import read

    with ZipFile(validate(folder, "har.zip")) as wrapper:
        nested = io.BytesIO(wrapper.read("UCI HAR Dataset.zip"))
    with ZipFile(nested) as archive:
        data = [read(archive, subset) for subset in ("train", "test")]
    if set(data[0][1]) & set(data[1][1]):
        raise ValueError("shared subjects")
    result = {}
    for subset, (labels, people, features) in zip(("train", "test"), data):
        # Means of acceleration, standard deviations of angular velocity on x,y,z.
        values = np.column_stack(
            [features["total_acc"][1][:, [0, 4, 8]], features["body_gyro"][1][:, [1, 5, 9]]]
        )
        if subset == "train":
            cut = np.median(values, axis=0)
        keys = [
            "".join(str(int(b)) for b in row) + str(int(y)) for row, y in zip(values > cut, labels)
        ]
        result[subset] = {"people": len(set(people)), "items": len(keys), "counts": Counter(keys)}
    return result


def compile_counts(folder):
    return {
        "motion": movement(folder),
        "votes": {n: readers(validate(folder, n + ".jsonl")) for n in ("snli", "mnli_m")},
    }


if __name__ == "__main__":
    print(json.dumps(compile_counts(Path(sys.argv[1])), sort_keys=True, indent=2))
