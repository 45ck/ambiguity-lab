import json
import unittest
from pathlib import Path

from ambiguity_lab.components import COMPONENTS
from ambiguity_lab.progression import predict_sequence
from research.round7.methods import CAP, DEPTH
from research.round7.methods import test_words as panels
from research.round7.transfer import audit, fit_one, plans, snapshot


class Replay(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        folder = Path(__file__).resolve().parents[1] / "research" / "round7"
        cls.record = json.loads((folder / "methods.json").read_text())
        cls.study = json.loads((folder / "transfer.json").read_text())

    def test_costs_and_separation(self):
        lengths = {len(w) for group in panels(7777).values() for w in group}
        self.assertGreater(min(lengths), DEPTH)
        self.assertEqual(self.study["cases_per_task"], {"random": 243, "structured": 105})
        self.assertEqual(len(self.study["studies"]), len(COMPONENTS))
        for runs in self.study["studies"].values():
            self.assertEqual(len({tuple(x["order"]) for x in runs}), 6)
            for run in runs:
                for key, row in run["methods"].items():
                    if key != "breadth_plus_training":
                        self.assertEqual(row["queries"], CAP)
                        self.assertGreaterEqual(row["actions"], run["cutoff"])
                    self.assertLessEqual(row["confirmed"], row["pairs"])

    def test_live_and_heldout(self):
        rules = plans(self.record)["transfer"]
        for name, read in COMPONENTS.items():
            with self.subTest(component=name):
                calls = []

                def teach(w, read=read, calls=calls):
                    calls.append(w)
                    return read(w)

                observed = fit_one(teach, rules, CAP)
                row = self.study["studies"][name][0]
                self.assertEqual(observed, row["trace"])
                self.assertEqual(len(calls), len(set(calls)))
                self.assertLessEqual(max(map(len, calls)), DEPTH)
                model = snapshot(observed, observed["actions"])
                self.assertEqual(model, observed["versions"][-1]["model"])
                self.assertEqual(len(snapshot(observed, 3)["states"]), 1)
                for key, value in audit(model, read).items():
                    self.assertEqual(value, row["methods"]["transfer"][key])
                errors = [
                    sum(predict_sequence(model, w) != read(w) for w in panel)
                    for panel in panels(7777).values()
                ]
                self.assertEqual(errors, row["progress"][-1])

    def test_apparent_fit_can_fail(self):
        r = self.study["studies"]["signature"][0]
        self.assertEqual(r["trace"]["observed_errors"], 0)
        self.assertGreater(sum(r["progress"][-1]), 0)
        self.assertEqual(len(self.study["studies"]["stateless"][0]["trace"]["refinements"]), 0)
