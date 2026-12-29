"""Exact panel sampling on published count vectors. Text and identities stay out of results."""

import argparse
import json
import math
from pathlib import Path
from fractions import Fraction as F
from statistics import stdev
from functools import lru_cache

from .sources import HERE, validate


def mismatch(counts):
    n = sum(counts)
    return F(math.comb(n, 2) - sum(math.comb(v, 2) for v in counts), math.comb(n, 2))


@lru_cache(None)
def panel(counts, size):
    """Return P(flag), P(disagreement), and P(flag and disagreement) for disjoint samples."""
    n = sum(counts)
    if (not counts or any(type(k) is not int or k < 0 for k in counts)
            or type(size) is not int or not 2 <= size <= n - 2):
        raise ValueError("need at least two pilot and two other responses")
    # Unconditional remaining pairs are uniform. Subtract all unanimous pilots.
    p = F(1)
    base = both = mismatch(counts)
    for j, v in enumerate(counts):
        if v < size:
            continue
        chance = F(math.comb(v, size), math.comb(n, size))
        left = list(counts)
        left[j] -= size
        p -= chance
        both -= chance * mismatch(left)
    return p, base, both


def stats(cases, size):
    obs = [panel(tuple(sorted(c)), size) for c in cases]
    n = len(obs)
    p, base, both = (sum(v) / n for v in zip(*obs))
    if not 0 < p < 1:
        raise ValueError("no policy contrast")
    # Leave one sentence pair out at a time. Repeated panels are integrated analytically.
    effects = [float((n*both-c)/(n*p-a) - (n*base-b)/(n-1)) for a, b, c in obs]
    out = dict(flag_rate=p, baseline=base, flagged_disagreement=both/p,
               unflagged_disagreement=(base-both)/(1-p), flagged_share_of_disagreements=both/base,
               random_captured=p*base, targeted_captured=both, lift_per_review=both/p-base)
    return dict({k: str(v) for k, v in out.items()}, jackknife_se=round(
        stdev(effects)*(n-1)/math.sqrt(n), 9))


def cohort(path):
    seen = set()
    counts = []
    with path.open(encoding="utf8") as stream:
        for line in stream:
            r = json.loads(line)
            row = r["label_count"]
            if (r["uid"] in seen or len(row) != 3 or sum(row) != 100 or
                    sorted(v for v in row if v) != sorted(r["label_counter"].values())):
                raise ValueError("unexpected label totals or duplicate item")
            seen.add(r["uid"])
            counts.append(row)
    return dict(items=len(counts), votes=sum(map(sum, counts)),
                panels={str(s): stats(counts, s) for s in (2, 3, 10)})


def run(folder):
    return {name: cohort(validate(folder, name+".jsonl")) for name in ("snli", "mnli_m")}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cache", type=Path, default=HERE/"cache")
    print(json.dumps(run(parser.parse_args().cache), sort_keys=True, indent=2))
