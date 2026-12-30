"""Learn executable temporal measurements from physical accelerometer traces."""

import io
from zipfile import ZipFile

import numpy as np

from research.round3.sources import validate


def read(z, part):
    def load(name, dtype):
        with z.open(f"UCI HAR Dataset/{part}/{name}_{part}.txt") as stream:
            return np.loadtxt(stream, dtype=dtype)

    y = load("y", int)
    people = load("subject", int)
    data = np.stack([load("Inertial Signals/total_acc_" + ax, float) for ax in "xyz"])
    if (
        data.shape != (3, len(y), 128)
        or len(people) != len(y)
        or not np.isfinite(data).all()
        or set(y) != set(range(1, 7))
    ):
        raise ValueError("unexpected sensor panel")
    return data, y, people


def encode(data, cuts):
    return np.stack([np.searchsorted(q, x).astype(np.uint8) for x, q in zip(data, cuts)])


def count(stream, feature):
    axis, pattern = feature
    seq = stream[axis]
    size = seq.shape[1] - len(pattern) + 1
    if not pattern or size < 1:
        raise ValueError("invalid temporal measurement")
    matches = seq[:, :size] == pattern[0]
    for offset, value in enumerate(pattern[1:], 1):
        matches &= seq[:, offset : offset + size] == value
    return matches.sum(axis=1)


def measure(stream, features):
    return np.column_stack([count(stream, f) for f in features]).astype(float)


def estimator(x, y):
    classes = np.unique(y)
    labels = (y[:, None] == classes).astype(float)
    average = x.mean(axis=0)
    scale = x.std(axis=0)
    scale[scale == 0] = 1
    z = (x - average) / scale
    bias = labels.mean(axis=0)
    weights = np.linalg.solve(z.T @ z + 0.01 * len(y) * np.eye(z.shape[1]), z.T @ (labels - bias))

    def predict(other):
        return classes[(((other - average) / scale) @ weights + bias).argmax(axis=1)]

    return predict, labels - (z @ weights + bias)


def grow(stream, y, *, bins=4, width=8, rounds=5, rng=None):
    """Extend surviving words by one reading. Rank by correlation with current residuals."""
    active = [(a, (k,)) for a in range(len(stream)) for k in range(bins)]
    features = active.copy()
    table = measure(stream, features)
    versions = []
    for step in range(rounds + 1):
        predict, residual = estimator(table, y)
        versions.append((features.copy(), predict, int((predict(table) == y).sum())))
        if step == rounds or step + 2 > stream.shape[2]:
            break
        pool = [(a, p + (v,)) for a, p in active for v in range(bins)]
        extra = measure(stream, pool)
        centered = extra - extra.mean(axis=0)
        scores = ((centered.T @ residual) ** 2).sum(axis=1) / (1 + (centered**2).sum(axis=0))
        order = sorted(range(len(pool)), key=lambda j: (-round(float(scores[j]), 8), j))
        if rng is not None:
            order = list(range(len(pool)))
            rng.shuffle(order)
        keep = [
            j for j in order if (rng is not None or scores[j] > 0) and (extra[:, j] > 0).sum() >= 10
        ][:width]
        if not keep:
            break
        active = [pool[j] for j in keep]
        features.extend(active)
        table = np.column_stack([table, extra[:, keep]])
    return versions


def shuffle(stream, seed):
    perm = np.random.default_rng(seed).random(stream.shape[1:]).argsort(axis=1)
    return np.take_along_axis(stream, perm[None, :, :], axis=2)


def summaries(data):
    return np.column_stack([f(ax, axis=1) for ax in data for f in (np.mean, np.std, np.ptp)])


def scores(y, people, prediction, base):
    ok = prediction == y
    ref = base == y
    by_person = [int(ok[people == s].sum() - ref[people == s].sum()) for s in np.unique(people)]
    return {
        "correct": int(ok.sum()),
        "gained": int((ok & ~ref).sum()),
        "lost": int((ref & ~ok).sum()),
        "person_wins_ties_losses": [
            sum(i > 0 for i in by_person),
            by_person.count(0),
            sum(i < 0 for i in by_person),
        ],
        "mean_person_accuracy": round(
            float(np.mean([ok[people == s].mean() for s in np.unique(people)])), 7
        ),
    }


def run(folder):
    with ZipFile(validate(folder, "har.zip")) as wrapper:
        inner = io.BytesIO(wrapper.read("UCI HAR Dataset.zip"))
    with ZipFile(inner) as z:
        x, y, people = read(z, "train")
        cuts = np.quantile(x, [0.25, 0.5, 0.75], axis=(1, 2)).T
        symbols = encode(x, cuts)
        paths = grow(symbols, y)
        mixed = grow(shuffle(symbols, 77), y)[-1]
        noise = [grow(symbols, np.random.default_rng(i).permutation(y))[-1] for i in range(72, 78)]
        random_paths = [grow(symbols, y, rng=np.random.default_rng(i))[-1] for i in range(102, 114)]
        simple = estimator(x[:, :, -1].T, y)[0]
        ordinary = estimator(summaries(x), y)[0]
        # No evaluation file is opened until every model and measurement has been fitted.
        test, truth, subjects = read(z, "test")
    if set(people) & set(subjects):
        raise ValueError("subject leakage")
    values = encode(test, cuts)
    swapped = shuffle(values, 78)

    def forecast(version, data=values):
        features, predict, _ = version
        return predict(measure(data, features))

    baseline = forecast(paths[0])
    if not np.array_equal(measure(values, paths[0][0]), measure(swapped, paths[0][0])):
        raise AssertionError("time scrambling changed symbol counts")
    guesses = {
        "last": simple(test[:, :, -1].T),
        "continuous": ordinary(summaries(test)),
        "shuffled_time": forecast(mixed, swapped),
        "test_only_shuffle": forecast(paths[-1], swapped),
        "shuffled_labels": forecast(noise[0]),
    }
    guesses.update({f"length_{j}": forecast(p) for j, p in enumerate(paths, 1)})
    return {
        "train": len(y),
        "test": len(truth),
        "people": [len(set(people)), len(set(subjects))],
        "readings_per_window": int(np.prod(test.shape[::2])),
        "cutpoints": cuts.tolist(),
        "label_controls": [int((forecast(m) == truth).sum()) for m in noise],
        "random_measurements": [
            {"features": len(m[0]), "correct": int((forecast(m) == truth).sum())}
            for m in random_paths
        ],
        "train_correct": [p[-1] for p in paths],
        "features": [[axis, list(pattern)] for axis, pattern in paths[-1][0]],
        "scores": {k: scores(truth, subjects, g, baseline) for k, g in guesses.items()},
    }
