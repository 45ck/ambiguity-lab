import json
import unittest
from itertools import product

from ambiguity_lab import adopt, compile_language, conditions, translate
from research.round8.software import software
from research.round8.tasks import starting


class ConditionedRules(unittest.TestCase):
    def setUp(self):
        self.tasks = software()

    def test_replay_and_alphabet(self):
        for name, n in (("capitalise", 2), ("group_runs", 4), ("xml_names", 1)):
            task = self.tasks[name]
            data = {w: task.read(w) for w in starting(task.width)}
            calls = []

            def read(w, data=data, task=task, calls=calls):
                self.assertNotIn(w, data)
                calls.append(w)
                return task.read(w)

            r = conditions(task.width, data.items(), read)
            self.assertEqual(r["queries"], len(set(calls)))
            self.assertEqual(r["actions"], sum(map(len, calls)))
            model = json.loads(json.dumps(r["program"]))
            self.assertEqual(len(model["states"]), n)
            predict = compile_language(model)
            for x in product((0, 1), repeat=5):
                w = x + (2,) + translate(model, x)
                self.assertTrue(predict(w))
                self.assertTrue(task.read(w))
                self.assertFalse(predict(w + (1,)))

    def test_incompatible_and_interrupted(self):
        for name, status in [
            ("relative_path", "multiple outputs"),
            ("deque", "no supported extension"),
        ]:
            task = self.tasks[name]
            r = conditions(task.width, [(w, task.read(w)) for w in starting(task.width)], task.read)
            self.assertEqual(r["status"], status)
            self.assertIsNone(r["program"])
        t = self.tasks["capitalise"]
        r = conditions(t.width, [(w, t.read(w)) for w in starting(t.width)], t.read, budget=1)
        self.assertEqual(r["status"], "query limit")
        self.assertEqual(r["queries"], 1)
        self.assertIsNone(r["program"])

    def test_retain_or_change(self):
        for name, expected in (("capitalise", "replaced"), ("xml_names", "no selection errors")):
            task = self.tasks[name]
            x = (0, 1, 1, 0, 1, 0)
            w = x + (2,) + ((3,) + x[1:] if name == "capitalise" else x)
            cases = [(w, True), (w + (0,), False)]
            samples = [(s, task.read(s)) for s in starting(task.width)]
            report = adopt(task.width, samples, cases, task.read)
            self.assertEqual(report["status"], expected)
            self.assertEqual(report["additional_queries"] == 0, name == "xml_names")
            for invalid in ([], [cases[0], cases[0]], [((1,), False)]):
                with self.assertRaises(ValueError):
                    adopt(task.width, samples, invalid, task.read)
