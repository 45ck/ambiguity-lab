"""Additional checks of label coverage on archived AmbiEnt votes, with no text export."""

import json
import sys
from collections import Counter, defaultdict
from pathlib import Path

from research.round2.evidence import checked, lines


def analyse(folder):
    name = "crowdworker_annotations.jsonl"
    rows = lines(checked(name, (folder / name).read_bytes()))
    votes = Counter()
    majority = Counter()
    by_pair = defaultdict(list)
    labels = {"entailment", "neutral", "contradiction"}
    for r in rows:
        valid = set(r["labels"]) - {None}
        original = Counter(r["q0_gold"])
        if sum(original.values()) != 9 or not valid <= labels or not set(original) <= labels:
            raise ValueError("invalid original panel")
        by_pair[r["premise"], r["hypothesis"]].append(original)
        # The strongest single original answer need not be the only permitted one.
        ref, n = original.most_common(1)[0]
        votes.update(
            rows=1,
            omitted_supported_labels=len(valid - set(original)),
            possible_labels=len(valid),
            observed_outside=sum(original[x] for x in labels - valid),
            absent_from_panel=bool(valid - set(original)),
            unanimous=n == 9,
            unanimous_multiple=n == 9 and len(valid) > 1,
        )
        if n < 5:
            continue
        majority["strict_majority_rows"] += 1
        for i, answer in enumerate(r["labels"]):
            if answer is None:
                continue
            new = r[f"q{i + 1}_gold"]
            if len(new) != 9:
                raise ValueError("invalid rewrite panel")
            majority.update(
                readings=1,
                single_matches=ref == answer,
                additional_readings=ref != answer,
                additional_with_vote_majority=ref != answer and new.count(answer) >= 5,
                additional_without_vote_majority=ref != answer and new.count(answer) < 5,
            )
    repeated = Counter()
    for groups in by_pair.values():
        if len(groups) < 2:
            continue
        repeated["pairs"] += 1
        tops = [next((x for x, n in g.items() if n >= 5), None) for g in groups]
        repeated["all_decisive"] += None not in tops
        repeated["different_majorities"] += None not in tops and len(set(tops)) > 1
        repeated["different_counts"] += any(g != groups[0] for g in groups)
    return dict(coverage=votes, scoring=majority, repeat_groups=repeated)


if __name__ == "__main__":
    print(json.dumps(analyse(Path(sys.argv[1])), sort_keys=True, indent=2))
