"""Read three battery fields. Retain relative times and equality of measurements only."""

import argparse
import json
import re
import statistics
import subprocess
import time
from collections import Counter


def reading():
    text = subprocess.check_output(["/usr/sbin/ioreg", "-rc", "AppleSmartBattery"],
                                   timeout=4, text=True)
    def pick(key):
        hits = re.findall(r'^\s*"' + key + r'" = (-?\d+)\s*$', text, flags=re.M)
        if len(hits) != 1:
            raise ValueError("missing or ambiguous sensor field")
        return int(hits[0])
    current = pick("InstantAmperage")
    if current >= 2**63:
        current -= 2**64
    return pick("UpdateTime"), current, pick("Voltage")


def capture(count=121, period=5):
    origin = time.monotonic()
    first = None
    for j in range(count):
        time.sleep(max(0, origin + period*j - time.monotonic()))
        try:
            item = reading()
        except (ValueError, OSError, subprocess.SubprocessError):
            yield None
            continue
        first = first or item
        yield [round(time.monotonic() - origin, 2)] + [a-b for a, b in zip(item, first)]


def anonymise(trace):
    """Preserve equality of the two channels jointly, without saving electrical values."""
    ids = {}
    return [None if row is None else row[:2] + [ids.setdefault(tuple(row[2:]), len(ids))]
            for row in trace]


def analyse(trace):
    valid = [row for row in trace if row is not None]
    if len(valid) < 2:
        raise ValueError("need at least two valid polls")
    stamps = [r[1] for r in valid]
    if stamps != sorted(stamps):
        raise ValueError("clock moved backwards")
    unique = sorted(set(stamps))
    gaps = [b-a for a, b in zip(unique, unique[1:])]
    repeated = [(a, b) for a, b in zip(valid, valid[1:]) if a[1] == b[1]]
    out = dict(polls=len(trace), missing=len(trace)-len(valid), updates=len(unique),
               distinct_pairs=len({tuple(v[2:]) for v in valid}),
               same_stamp=len(repeated), changed_inside_stamp=sum(a[2:] != b[2:] for a, b in repeated),
               median_update_gap=statistics.median(gaps) if gaps else None,
               gap_counts={str(k): v for k, v in Counter(gaps).items()})
    policies = {}
    for step in (1, 3, 6, 12, 24):
        samples = [r for r in trace[::step] if r is not None]
        policies[str(step)] = dict(polls=len(samples), updates=len({v[1] for v in samples}),
                                   distinct_pairs=len({tuple(v[2:]) for v in samples}))
        policies[str(step)]["all_phase_counts"] = [
            len({v[1] for v in trace[offset::step] if v is not None}) for offset in range(step)]
    return dict(summary=out, stride=policies)


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--capture", action="store_true", required=True, help="sample every 5s for 10 minutes")
    cli.parse_args()
    trace = anonymise(list(capture()))
    print(json.dumps(dict(trace=trace, analysis=analyse(trace)), indent=1))
