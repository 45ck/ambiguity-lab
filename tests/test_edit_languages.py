import json
import unittest
from itertools import product
from pathlib import Path

from ambiguity_lab import compile_language, evolve
from ambiguity_lab.contexts import audit_edits
from ambiguity_lab.revision import reduce_word
from research.round8.audit import task
from research.round8.demo import run
from research.round8.revision import new
from research.round8.tasks import panel, starting


class EditLanguages(unittest.TestCase):
    def test_interior_context(self):
        x = run(new()["collapse_spaces"], 512)
        self.assertEqual(x["selected"], "context")
        self.assertEqual(x["balanced_misses"], 0)
        self.assertEqual(len(x["context"]["trials"]), 1)
        before = compile_language(x["before_context"])
        after = compile_language(json.loads(json.dumps(x["program"])))
        self.assertEqual(x["observed_errors"], 0)
        self.assertEqual(x["queries"], len({tuple(r["word"]) for r in x["trace"]}))
        self.assertEqual(x["actions"], sum(len(r["word"]) for r in x["trace"]))
        self.assertTrue(all(len(r["word"]) <= 10 for r in x["trace"]))
        for word in product((0, 1, 3), repeat=3):
            for total in range(4):
                out = (0,) * total
                w = word + (2,) + out
                self.assertEqual(before(w), after(w))
        contrast = x["context"]["trials"][0]["word"]
        self.assertFalse(before(contrast))
        self.assertTrue(after(contrast))

    def test_reopening(self):
        t = task(2)
        data = {w: t.read(w) for w in starting(t.width)}
        checks, _, _ = panel(t, 4057, 11, 14, 12)
        report = evolve(t.width, data.items(), checks, t.read)
        self.assertEqual(report["selection_errors"], 0)
        self.assertEqual(report["observed_errors"], 0)
        data.update(checks)
        data.update((tuple(r["word"]), r["output"]) for r in report["trace"])
        program = report["program"]
        seen = []

        def read(w):
            self.assertNotIn(w, data)
            self.assertNotIn(w, seen)
            seen.append(w)
            return t.read(w)

        revised = audit_edits(program, data.items(), read)
        self.assertEqual(revised["status"], "revised")
        self.assertEqual(revised["queries"], len(seen))
        self.assertGreater(max(map(len, seen)), 0)
        trace = audit_edits(program, data.items(), t.read, budget=1)
        if trace["status"] == "query limit":
            self.assertEqual(trace["program"], program)
        with self.assertRaises(ValueError):
            audit_edits(program, [((2,), False)], read)
        f = compile_language(revised["program"])
        for n in range(3, 10):
            seq = (1,) + (0,) * n + (1, 2, 1, 0, 0, 1)
            self.assertTrue(f(seq))
            self.assertFalse(compile_language(program)(seq))

    def test_stops_and_guards(self):
        cycle = [((0,), (1,), False, False), ((1,), (0,), False, False)]
        self.assertIsNone(reduce_word(cycle, (0,)))
        t = new()["reverse"]
        r = run(t, 4)
        self.assertEqual(r["queries"], 0)
        self.assertEqual(r["selected"], "initial")
        self.assertLessEqual(run(new()["trailing_trim"], 3)["queries"], 3)
        with self.assertRaises(ValueError):
            evolve(3, [((1,), False)], [((1,), True)], t.read)
        with self.assertRaises(ValueError):
            evolve(3, [((1,), False)], [], t.read)

    def test_holdout_miss_is_retained(self):
        file = Path(__file__).resolve().parents[1] / "research" / "round8" / "audit.json"
        records = json.loads(file.read_text())
        harmful = records["conditional"]["runs"]
        self.assertTrue(any(sum(r["errors"]["old"]) < sum(r["errors"]["4"]) for r in harmful))
