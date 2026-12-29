"""Explicit observation models for sampling, calibration and model selection."""

from collections import Counter, defaultdict
from itertools import combinations, product
from math import cos, pi
from random import Random
from statistics import mean

from .instruments import detect
from .score import load


def sensing(add):
    # Integer frequencies alias on the original integer grid.
    freqs = range(1, 11)
    candidates = [k / 60 for k in range(1, 31)]

    def pairs(t, jitter, noise):
        bands = []
        for f in freqs:
            vals = [cos(2 * pi * f * (t + i * jitter / 20)) for i in range(-20, 21)]
            bands.append((min(vals) - noise, max(vals) + noise))
        return sum(max(a, c) <= min(b, d) + 1e-10 for (a, b), (c, d) in combinations(bands, 2))

    rows = {}
    for jitter, noise in product([0, 0.002, 0.01], [0, 0.05, 0.2]):
        best, t = min((pairs(t, jitter, noise), t) for t in candidates)
        rows[f"jitter{jitter}_noise{noise}"] = dict(
            half_step=pairs(0.5, jitter, noise), best=best, time=t
        )
    add(
        "H1",
        "Ten unit cosines with integer frequencies. Compare one half-step with the best of 30 offsets. Count overlapping amplitude intervals under 41 discrete timing perturbations and bounded noise. The interval hull is conservative.",
        rows,
    )
    c = {}
    for p in (0, 0.25, 0.5, 0.75, 1):
        # Signed clock offset introduces a common additive bias. Average both sensors.
        m = Counter()
        for same in (True, False):
            rng = Random(147)
            for _ in range(5000):
                y = rng.choice([-1, 1])
                a = rng.gauss(0, 1)
                b = rng.gauss(0, 1)
                z = rng.random()
                bias = a if same and z < p else b
                prediction = y + (a + (1 if same else 1.15) * bias) / 2
                m["common_errors" if same else "independent_errors"] += (prediction > 0) != (y > 0)
        c[p] = m
    add(
        "H2",
        "Classify the sign of a unit ramp. A fraction of second clock errors exactly repeat the first. Compare 5,000 paired trials with an independent second clock having 15% higher standard deviation.",
        c,
    )
    trace = load("../round3/sensor.json")["trace"]
    valid = [(a, b) for a, b in zip(trace, trace[1:]) if a and b]
    add(
        "H3",
        "Aggregate adjacent pairs in the published live battery trace. A repeated pair without a new timestamp cannot establish physical stability. No independent physical truth was measured.",
        dict(
            intervals=len(valid),
            unchanged=sum(a[2] == b[2] for a, b in valid),
            unchanged_without_update=sum(a[2] == b[2] and a[1] == b[1] for a, b in valid),
            unchanged_with_update=sum(a[2] == b[2] and a[1] != b[1] for a, b in valid),
        ),
        "Reanalysis",
    )
    shapes = list(product([0, 1], repeat=5))
    camera = {}

    def visible(g, s):
        return tuple(x if abs(i - 2 - s) > 1 else None for i, x in enumerate(g))

    for shift in range(5):
        observations = Counter((visible(g, 0), visible(g, shift)) for g in shapes)
        camera[shift] = dict(
            identified=sum(v == 1 for v in observations.values()),
            distinct=len(observations),
            cost=2 + shift,
        )
    add(
        "H4",
        "A five-pixel strip seen behind a three-pixel obstruction. Translate the occlusion mask by zero to four pixels. Cost is movement plus two captures. All 32 strips.",
        camera,
    )
    missing = {}
    for name, prob in [("random", (0.5, 0.5)), ("selective", (0.1, 0.9))]:
        truth = prob[1] / sum(prob)
        observed = (1 - prob[1]) / (2 - sum(prob))
        missing[name] = dict(
            missing_positive_rate=truth,
            observed_positive_rate=observed,
            absolute_error=abs(truth - observed),
        )
    add(
        "H5",
        "Equal prior on two states. Delete uniformly or with 10% versus 90% chance. Impute missing positives with the observed positive frequency. Exact conditional rates.",
        missing,
    )
    bitcost = {}
    for noise in (0, 1, 2, 3):
        grid = list(product(range(16), repeat=2))

        def safe(x, y, bits):
            return abs(x - y) > 2 * noise + 16 // (2**bits) - 1

        bitcost[noise] = dict(
            four_one_axis=sum(safe(x, u, 4) for (x, y), (u, v) in combinations(grid, 2)),
            two_each=sum(
                safe(x, u, 2) or safe(y, v, 2) for (x, y), (u, v) in combinations(grid, 2)
            ),
        )
    add(
        "H6",
        "Count guaranteed separated pairs on a 16 by 16 grid with four bits. Use worst-case unknown quantiser phase, integer positions, no saturation and bounded noise.",
        bitcost,
    )
    add(
        "H7",
        "Sixty new ten-bin trials. Each has idle endpoints and zero or two busy intervals. Measure process CPU divided by monotonic elapsed time. Compare checking bin six with stopping on the first bin above 50%. The trigger can read ten bins. This measures scheduling activity only.",
        detect(load("pulse.json")),
        "Live timing",
    )
    rotations = load("rotations.json")
    add(
        "H8",
        "Use archived phone accelerometer and gyroscope test windows. Inject known rotations into either, both or neither channel. Determine which changed by a fixed RMS threshold against aligned references. These are software rotations and an ideal reference. A physical blinded rotation remains open.",
        {
            k: dict(
                correct=sum(row[i] for i, row in enumerate(mat)),
                n=sum(map(sum, mat)),
                both_misidentified=sum(mat[3][:3]),
            )
            for k, mat in rotations.items()
        },
        "Sensor replay",
    )


def discovery(add):
    xs = [i / 10 for i in range(1, 10)]

    def prediction(k, x):
        return 2 * x + k * x * (1 - x)

    table = {}
    for noise in (0.02, 0.1, 0.3):
        rng = Random(155)
        m = Counter()
        for _ in range(2400):
            y = rng.choice([-1, 0, 1])
            err = rng.uniform(-noise, noise)
            for policy, x in [
                ("random", rng.choice(xs)),
                ("spread", max(xs, key=lambda x: prediction(1, x) - prediction(-1, x))),
            ]:
                obs = prediction(y, x) + err
                m[policy + "_rivals"] += sum(
                    abs(prediction(k, x) - obs) <= noise for k in [-1, 0, 1] if k != y
                )
        table[noise] = m
    add(
        "I1",
        "Three curves agree at both observed endpoints. Minimise remaining false curves after one new measurement. Matched additive errors over 2,400 trials per noise bound.",
        table,
    )
    novel = {}
    rng = Random(184)
    events = [(k, rng.gauss(0, 0.2)) for k in (-1, 0, 1, 1.35) for _ in range(500)]
    for cut in (0.1, 0.25, 0.5):
        m = Counter()
        for k, e in events:
            reject = min(abs(k + e - x) for x in (-1, 0, 1)) > cut
            m.update(missed_novel=k == 1.35 and not reject, false_alarms=k != 1.35 and reject)
        novel[cut] = m
    add(
        "I2",
        "Three known scalar means and a fourth outside the list. Threshold nearest residual. Vary cutoff on the same 1,500 known and 500 novel noisy samples.",
        novel,
    )
    # Large x increases slope precision. Interior x distinguishes curvature.
    worlds = list(product((1, 2, 3), (-1, 1)))
    results = {}
    for x in (0.5, 1, 2):
        buckets = defaultdict(list)
        for slope, kind in worlds:
            buckets[slope * x + kind * x * (2 - x)].append((slope, kind))
        results[x] = dict(
            mechanism_ambiguous=sum(len(v) for v in buckets.values() if len({k for s, k in v}) > 1),
            slope_squared_loss=sum(
                sum((s - mean(a for a, b in v)) ** 2 for s, k in v) for v in buckets.values()
            ),
        )
    add(
        "I3",
        "One noiseless intervention x in y = slope × x + sign × x × (2 − x). Six equally likely mechanisms. Estimate slope by conditional mean. Count sign ambiguity and total squared loss.",
        results,
    )
    paradox = Counter()
    witness = None
    for n, m in product(range(1, 10), repeat=2):
        for a, b, c, d in product((0.1, 0.3, 0.5, 0.7, 0.9), repeat=4):
            if a <= c or b <= d:
                continue
            paradox["tables"] += 1
            if a * n + b * (10 - n) < c * m + d * (10 - m) - 1e-8:
                paradox["reversals"] += 1
                if witness is None:
                    witness = [n, m, a, b, c, d]
    add(
        "I4",
        "Generate expected rates with ten mass units per arm. First stratum masses n,m and rates a,b versus c,d. Both strata favour the first arm. With masses known, revealing one rate per arm determines both omitted rates by subtraction. No reader trial.",
        dict(counts=paradox, witness=witness),
    )
    swaps = Counter()
    for a, b, offset in product(range(5), range(5), range(4)):
        before = a + offset - b
        after = a - b - offset
        swaps.update(
            cases=1,
            reverses=before * after < 0,
            vanishes=before != 0 and after == 0,
            identical_process=a == b,
            identical_reverses=a == b and before * after < 0,
        )
    add(
        "I5",
        "Swap a biased instrument between two simulated labs. Include equal processes and controls with genuine differences. Count order reversals across offsets zero to three.",
        swaps,
    )
    m = Counter()
    for n in (2, 8, 32):
        rng = Random(18)
        for j in range(2000):
            wide = j % 2
            draws = [rng.gauss(0, 3 if wide else 1) for _ in range(n)]
            m[f"correct_mean_{n}"] += (abs(mean(draws)) > 1.5 / n**0.5) == wide
            m[f"correct_spread_{n}"] += (mean(x * x for x in draws) > 3) == wide
            m[f"correct_pairs_{n}"] += (
                mean((a - b) ** 2 for a, b in zip(draws[::2], draws[1::2])) > 6
            ) == wide
    add(
        "I6",
        "Equal zero means and standard deviations one or three. Compare fixed absolute-mean, second-moment and paired-difference rules on 2,000 balanced trials per sample count.",
        m,
    )
    models = list(product(range(3), repeat=3))

    def predict(m, x):
        return sum(a * x**k for k, a in enumerate(m))

    pairs = list(combinations(models, 2))
    add(
        "I7",
        "Group 27 integer quadratic models by shared predictions at zero and one. Test the merged pairs at two, chosen in advance. Synthetic catalogue.",
        dict(
            pairs=len(pairs),
            merged=sum(
                predict(a, 0) == predict(b, 0) and predict(a, 1) == predict(b, 1) for a, b in pairs
            ),
            still_merged=sum(
                all(predict(a, x) == predict(b, x) for x in (0, 1, 2)) for a, b in pairs
            ),
        ),
    )
