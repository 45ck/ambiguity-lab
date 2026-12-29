"""Measurement checks. New timing trials are opt-in and local to this process."""

import argparse
import csv
import io
import json
import time
from collections import Counter, defaultdict
from itertools import combinations
from pathlib import Path
from zipfile import ZipFile

from research.round2.evidence import checked
from research.round3.sources import validate


def capture():
    # Calibrate ten relative intervals including idle start and end. Each
    # process has a two-bin pulse, early or late, or two separated pulses.
    data = []
    for rep in range(12):
        for shape, pulses in [
            ("idle", ()),
            ("early", (2, 3)),
            ("late", (6, 7)),
            ("split", (2, 7)),
            ("middle", (4, 5)),
        ]:
            bins = []
            for i in range(10):
                start = time.monotonic()
                cpu = time.process_time()
                if i in pulses:
                    while time.monotonic() - start < 0.012:
                        pass
                else:
                    time.sleep(0.012)
                bins.append(round((time.process_time() - cpu) / (time.monotonic() - start), 4))
            data.append(dict(shape=shape, cpu_fraction=bins))
    return data


def detect(data):
    counts = Counter()
    for row in data:
        ys = [x > 0.5 for x in row["cpu_fraction"]]
        if len(ys) != 10:
            raise ValueError("bad trace")
        active = row["shape"] != "idle"
        counts["trials"] += 1
        counts["active"] += active
        counts["endpoint_changes"] += ys[0] != ys[-1]
        for name, flag in [("middle", ys[5]), ("trigger", any(ys))]:
            counts[name + "_caught"] += flag and active
            counts[name + "_false"] += flag and not active
        counts["trigger_bins_read"] += ys.index(True) + 1 if any(ys) else len(ys)
    return counts


def rotations(folder):
    """Paired original windows and injected rotations, no raw signal export."""
    import numpy as np

    with ZipFile(validate(folder, "har.zip")) as wrapper:
        with ZipFile(io.BytesIO(wrapper.read("UCI HAR Dataset.zip"))) as z:

            def load(sensor):
                block = []
                for axis in "xyz":
                    path = (
                        "UCI HAR Dataset/test/Inertial Signals/" + sensor + "_" + axis + "_test.txt"
                    )
                    with z.open(path) as f:
                        block.append(np.loadtxt(f))
                return np.stack(block, axis=2)

            refs = [load(s) for s in ["total_acc", "body_gyro"]]
    # Faults rotate x and y about z. A rotation of the whole reference
    # rotates both channels. Calibrate from aligned pre-change windows.
    if any(x.shape != (2947, 128, 3) for x in refs):
        raise ValueError("unexpected source shape")
    result = {}
    for length in (1, 8, 128):
        for degrees in (5, 45, 90):
            a = np.deg2rad(degrees)
            matrix = np.array([[np.cos(a), -np.sin(a), 0], [np.sin(a), np.cos(a), 0], [0, 0, 1]])
            counts = np.zeros((4, 4), int)
            for label in range(4):
                # Same additive disturbance in the four matched scenarios.
                pred = np.zeros(len(refs[0]), int)
                for j, x in enumerate(refs):
                    ref = x[:, :length]
                    noise = np.random.default_rng(921 + j).normal(0, 0.02, ref.shape)
                    observed = (ref @ matrix if label & (1 << j) else ref) + noise
                    rms = np.sqrt(np.mean((observed - ref) ** 2, axis=(1, 2)))
                    pred += (1 << j) * (rms > 0.04)
                counts[label] = np.bincount(pred, minlength=4)
            result[f"{length}_samples_{degrees}_degrees"] = counts.tolist()
    return result


def compare_sets(ids, train, held, counts):
    def quality(pair):
        return sum(row[x] for x in pair for row in train)

    def coverage(pair):
        return sum(max(row[x] for x in pair) >= 4 for row in train)

    pairs = list(combinations(ids, 2))
    avg = max(pairs, key=quality)
    diverse = max(pairs, key=lambda p: (coverage(p), quality(p)))
    counts.update(
        held_out=1,
        different_pairs=diverse != avg,
        average_hits=max(held[x] for x in avg) >= 4,
        coverage_hits=max(held[x] for x in diverse) >= 4,
        training_gain=coverage(diverse) - coverage(avg),
    )


def curation(folder):
    """Check full menus and matched subsets without exporting individual ratings."""
    content = checked("hanna.csv", (folder / "hanna.csv").read_bytes())
    data = defaultdict(lambda: defaultdict(dict))
    for row in csv.DictReader(io.StringIO(content.decode())):
        scores = data[row["Prompt"]][row["Worker ID"]]
        if row["Story ID"] in scores:
            raise ValueError("duplicate")
        scores[row["Story ID"]] = int(row["Engagement"])
    result = Counter()
    for prompt in data.values():
        readers = [d for d in prompt.values() if len(d) == 11]
        if len(readers) < 2:
            continue
        result["eligible_prompts"] += 1
        ids = sorted(readers[0])
        if any(sorted(d) != ids for d in readers):
            raise ValueError("different menus")
        for i, d in enumerate(readers):
            compare_sets(ids, readers[:i] + readers[i + 1 :], d, result)
    # Leave one reader out on the intersection of three readers' rated
    # stories. Each test reader ranks the same menu as its two training peers.
    extra = Counter()
    for prompt in data.values():
        for trio in combinations(prompt.values(), 3):
            ids = sorted(set.intersection(*(set(d) for d in trio)))
            if len(ids) < 4:
                continue
            extra["matched_trios"] += 1
            for i, d in enumerate(trio):
                train = trio[:i] + trio[i + 1 :]
                compare_sets(ids, train, d, extra)
    return dict(full_menu=result, common_subset=extra)


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("job", choices=["capture", "rotations", "curation"])
    cli.add_argument("folder", type=Path, nargs="?")
    a = cli.parse_args()
    if a.job != "capture" and not a.folder:
        cli.error("provide the archive folder")
    print(
        json.dumps(
            capture()
            if a.job == "capture"
            else rotations(a.folder)
            if a.job == "rotations"
            else curation(a.folder),
            indent=2,
            sort_keys=True,
        )
    )
