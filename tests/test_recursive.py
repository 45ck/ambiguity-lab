import unittest
from copy import deepcopy

from ambiguity_lab.recursive import Apprentice, search
from research.round10.cases import KNOWN, LIMITS, PRICE, development, learn


class RecursiveTests(unittest.TestCase):
    def test_feedback_reorders_an_identical_frontier(self):
        tasks, gates, _ = development()
        library, _ = learn(KNOWN)
        learner = Apprentice(tasks, library, price=PRICE, **LIMITS)
        first = learner.advance(gates[0])
        self.assertNotEqual(first["before"], first["after"])
        control = deepcopy(learner)
        frozen = control.advance(gates[1], controller=())
        adaptive = learner.advance(gates[1])
        self.assertEqual(first["after"], adaptive["controller"])
        self.assertNotEqual(frozen["expanded"], adaptive["expanded"])
        self.assertNotEqual(frozen["proposals"], adaptive["proposals"])
        self.assertEqual(first["total"] + adaptive["increment"], sum(learner.meter.counts.values()))

    def test_easy_task_does_not_require_adoption(self):
        task = {"train": [("01", "01")], "check": [("1", "1")]}
        learner = Apprentice([task], {}, price=1000)
        result = learner.advance([task])
        self.assertEqual(result["after"], [])
        self.assertEqual(result["incumbent_gate"], result["challenger_gate"])

    def test_outer_search_cannot_change_a_completed_inner_search(self):
        tasks, gates, seen = development()
        library, _ = learn(KNOWN)
        before = search(tasks[0]["train"], library)
        self.assertEqual(before, search(tasks[0]["train"], library))
        sigs = {tuple(y for _, y in t["train"]) for pack in [tasks, *gates] for t in pack}
        self.assertEqual(len(sigs), len(tasks) + sum(map(len, gates)))
        self.assertLessEqual(sigs, seen)
