"""Independent arithmetic checks for the published archive aggregates.

These checks enumerate individual vote pairs, compare every pair of stories,
and match tool outcomes without using the analysis functions.
"""

import csv
import json
import os
import unittest
from collections import defaultdict
from fractions import Fraction
from itertools import combinations, permutations
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1] / "research" / "round2"


@unittest.skipUnless(os.environ.get("AMBIGUITY_ARCHIVE"), "optional pinned data not supplied")
class IndependentArchiveChecks(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = Path(os.environ["AMBIGUITY_ARCHIVE"])
        cls.report = json.loads((ROOT / "observed.json").read_text())

    def test_disagreement_trigger(self):
        original = rewritten = targeted = selected = n = 0
        votes = (self.data / "crowdworker_annotations.jsonl").read_text(encoding="utf8")
        for line in votes.splitlines():
            row = json.loads(line)
            # Use the distractor index instead of the missing-label indicator.
            columns = [row[f"q{i}_gold"] for i in range(4)
                       if i == 0 or i-1 != row["distractor_idx"]]
            for holdout in combinations(range(9), 6):
                change = len({columns[0][j] for j in range(9) if j not in holdout}) > 1
                selected += change
                before, *alternatives = [
                    sum(v[i] == v[j] for i, j in permutations(holdout, 2)) for v in columns
                ]
                after = Fraction(sum(alternatives), len(alternatives))
                original += before
                rewritten += after
                targeted += after if change else before
                n += 1
        expected = self.report["ambient"]["triage"]
        self.assertEqual(n, expected["splits"])
        self.assertEqual(Fraction(selected, n), Fraction(expected["selected"]))
        for k, matches in (("base", original), ("full", rewritten), ("if_disagree", targeted)):
            self.assertEqual(Fraction(matches, 30*n), Fraction(expected[k]))

    def test_story_pairs_including_ties(self):
        scores = defaultdict(lambda: defaultdict(lambda: [0, 0, 0]))
        with (self.data / "hanna.csv").open(encoding="utf8", newline="") as f:
            for row in csv.DictReader(f):
                for i, k in enumerate(["Relevance", "Surprise", "Engagement"]):
                    scores[row["Prompt"]][row["Story ID"]][i] += int(row[k])
        self.assertEqual(len(scores), 96)
        for label, axes in (("no_shared_relevance_surprise", (0, 1)),
                            ("no_shared_all", (0, 1, 2)),
                            ("no_shared_relevance_engagement", (0, 2))):
            lost = 0
            for options in scores.values():
                joint = [x for x in options.values() if all(
                    x[j] >= y[j] for y in options.values() for j in axes)]
                lost += not joint
            self.assertEqual(lost, self.report["hanna"]["decisions"][label])

    def test_agent_scores(self):
        for family, reported in self.report["learning_to_ask"].items():
            method, task = family.split("_")
            prefix = f"haiku_{method}_inference_{task}_evaluation"
            arms = []
            for suffix in ("", "_withoutask"):
                path = self.data / (prefix + suffix + "_gpt4o.csv")
                arm = {}
                with path.open(encoding="latin1", newline="") as f:
                    rows = csv.reader(f)
                    header = next(rows)
                    # The interactive files insert a redundant_asking column.
                    qid, text, steps, goal = map(header.index, ["query_id", "query", "steps", "goal2"])
                    for row in rows:
                        if row and row[qid].isdigit():
                            answer = "".join(c for c in row[goal] if c.isalpha())
                            if answer:
                                self.assertIn(answer, ("Success", "Failure"))
                                arm[row[qid], row[text]] = (answer == "Success", int(row[steps]))
                arms.append(arm)
            shared = set.intersection(*(set(a) for a in arms))
            self.assertEqual(len(shared), reported["n"])
            for side, arm in enumerate(arms):
                wins = reported[("left_only", "right_only")[side]]
                self.assertEqual(sum(arm[k][0] for k in shared), reported["both"] + wins)
                self.assertEqual(sum(arm[k][1] for k in shared), reported["steps"][side])
