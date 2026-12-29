"""Replay physical accelerometer and gyroscope measurements on a subject-disjoint split."""

import argparse
import io
import json
from pathlib import Path
from zipfile import ZipFile

import numpy as np

from .sources import HERE, validate


def extract(x, stride):
    sub = x[:, ::stride]
    return np.column_stack([sub.mean(axis=1), sub.std(axis=1), np.ptp(sub, axis=1),
                            np.sqrt((np.diff(sub, axis=1)**2).mean(axis=1))])


def read(z, part):
    prefix = f"UCI HAR Dataset/{part}/"

    def load(path, dtype):
        with z.open(prefix + path + "_" + part + ".txt") as handle:
            return np.loadtxt(handle, dtype=dtype)
    y, who = load("y", int), load("subject", int)
    if len(y) != len(who) or sorted(set(y)) != list(range(1, 7)):
        raise ValueError("invalid labels")
    features = {}
    for sensor in ("total_acc", "body_gyro"):
        blocks = {step: [] for step in (1, 4, 16)}
        for axis in "xyz":
            x = load("Inertial Signals/" + sensor + "_" + axis, float)
            if x.shape != (len(y), 128) or not np.isfinite(x).all():
                raise ValueError("invalid readings")
            for step in blocks:
                blocks[step].append(extract(x, step))
        features[sensor] = {k: np.column_stack(v) for k, v in blocks.items()}
    return y, who, features


def pairings(who):
    # No class labels used. Shuffle all windows separately within each test person.
    rng = np.random.default_rng(784)
    shift = np.arange(len(who))
    shuffle = shift.copy()
    for s in np.unique(who):
        ix = np.flatnonzero(who == s)
        shift[ix] = np.roll(ix, 1)
        shuffle[ix] = rng.permutation(ix)
    return shift, shuffle


def classifier(train, labels):
    classes = np.unique(labels)
    sd = train.std(axis=0)
    sd[sd == 0] = 1
    centers = np.stack([train[labels == c].mean(axis=0) for c in classes])

    def evaluate(test):
        d = (((test[:, None, :] - centers) / sd) ** 2).sum(axis=2)
        return classes[d.argmin(axis=1)], d.min(axis=1)
    return evaluate


def metrics(y, who, pred, base):
    right = pred == y
    by_person = [float(right[who == s].mean()) for s in np.unique(who)]
    table = np.zeros((6, 6), int)
    np.add.at(table, (y-1, pred-1), 1)
    return dict(correct=int(right.sum()), windows=len(y),
                mean_subject_accuracy=round(float(np.mean(by_person)), 8),
                gained=int((right & (base != y)).sum()), lost=int((~right & (base == y)).sum()),
                confusion=table.tolist())


def squared_dist(train, labels, test):
    sd = train.std(axis=0)
    sd[sd == 0] = 1
    centers = np.stack([train[labels == c].mean(axis=0) for c in range(1, 7)])
    return (((test[:, None, :] - centers) / sd) ** 2).sum(axis=2)


def exploratory(a, ids, ta, tg, b, people, va, vg):
    """Tune the relative distance weight on training volunteers. Reuse of test set is disclosed."""
    weights = [0, .0625, .125, .25, .5, 1, 2]
    cv = []
    for person in np.unique(ids):
        held = ids == person
        da, dg = [squared_dist(t[~held], a[~held], t[held]) for t in (ta, tg)]
        cv.append([float(((da+w*dg).argmin(axis=1)+1 == a[held]).mean()) for w in weights])
    means = np.mean(cv, axis=0)
    chosen = weights[int(np.argmax(means))]
    da = squared_dist(ta, a, va)
    dg = squared_dist(tg, a, vg)
    pred = (da + chosen*dg).argmin(axis=1)+1
    return dict(train_mean={str(w): round(float(y), 8) for w, y in zip(weights, means)},
                selected=chosen, evaluation=metrics(b, people, pred, da.argmin(axis=1)+1))


def run(folder):
    with ZipFile(validate(folder, "har.zip")) as wrapper:
        with ZipFile(io.BytesIO(wrapper.read("UCI HAR Dataset.zip"))) as z:
            a, train_ids, train = read(z, "train")
            b, test_ids, test = read(z, "test")
    if set(train_ids) & set(test_ids):
        raise ValueError("person overlaps between train and test")
    shift, shuffle = pairings(test_ids)
    scores = {}
    withheld = {}
    explorations = {}
    for step in (1, 4, 16):
        ta, tg = (s[step] for s in train.values())
        va, vg = (s[step] for s in test.values())
        explorations[str(step)] = exploratory(a, train_ids, ta, tg, b, test_ids, va, vg)
        accel = classifier(ta, a)(va)[0]
        gyro = classifier(tg, a)(vg)[0]
        tx = np.column_stack((ta, tg))
        vx = np.column_stack((va, vg))
        joined = classifier(tx, a)
        candidates = {"acceleration": accel, "rotation": gyro, "aligned": joined(vx)[0],
                      "previous": joined(np.column_stack((va, vg[shift])))[0],
                      "shuffled": joined(np.column_stack((va, vg[shuffle])))[0]}
        scores[str(step)] = {k: metrics(b, test_ids, p, accel) for k, p in candidates.items()}
        # Hold back each label in turn. Accept if within a training distance threshold.
        if step == 1:
            for label in np.unique(a):
                mask = a != label
                fit = classifier(tx[mask], a[mask])
                threshold = np.quantile(fit(tx[mask])[1], .95)
                guess, distance = fit(vx)
                accept = distance <= threshold
                novel = b == label
                withheld[str(label)] = dict(novel=int(novel.sum()),
                    novel_accepted=int((novel & accept).sum()), known=int((~novel).sum()),
                    known_rejected=int((~novel & ~accept).sum()),
                    known_correct_accepted=int(((b == guess) & accept).sum()))
    return dict(training=len(a), train_people=len(set(train_ids)), test_people=len(set(test_ids)),
                unchanged_after_shuffle=int((shuffle == np.arange(len(b))).sum()),
                stride=scores, omission=withheld, exploratory=explorations)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cache", type=Path, default=HERE/"cache")
    print(json.dumps(run(parser.parse_args().cache), sort_keys=True, indent=2))
