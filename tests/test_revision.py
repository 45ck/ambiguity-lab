import json
import unittest
from pathlib import Path

from research.round7.revise import revise
from research.round7.second import PANEL
from research.round7.transfer import audit


class Revision(unittest.TestCase):
    def test_no_scores_required(self):
        root = Path(__file__).resolve().parents[1] / "research" / "round7"
        r = json.loads((root / "transfer.json").read_text())
        clean = {"studies": {k: [{"trace": runs[0]["trace"]}] for k, runs in r["studies"].items()}}
        self.assertEqual(revise(clean), json.loads((root / "edits.json").read_text()))

    def test_distinct_states_insufficient(self):
        root = Path(__file__).resolve().parents[1] / "research" / "round7"
        data = json.loads((root / "second.json").read_text())
        row = data["studies"]["groups"][0]
        final = row["trace"]["versions"][-1]["model"]
        fresh = audit(final, PANEL["groups"])
        self.assertGreater(fresh["pairs"], 0)
        self.assertEqual(fresh["confirmed"], fresh["pairs"])
        self.assertGreater(sum(row["progress"][-1]), sum(row["initial"]))
