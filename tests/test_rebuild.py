import argparse
import json
import subprocess
import sys
import unittest
from itertools import permutations
from pathlib import Path

from ambiguity_lab import compile_language, distinguish, predict_graph
from ambiguity_lab.rebuild_cli import register
from ambiguity_lab.scoped import compile_scope, measure_depths, scoped_program
from research.round8.expansions import restricted
from research.round8.tasks import starting
from research.round9.example import example

ROOT = Path(__file__).resolve().parents[1]
EXAMPLE = ROOT / "examples" / "builder.json"
QUERY = [1, 0] * 6 + [1]


class RebuildCommand(unittest.TestCase):
    def invoke(self, *args, stdin=None, code=0):
        p = subprocess.run(
            [sys.executable, "-B", "-m", "ambiguity_lab", "rebuild", *args],
            input=stdin,
            check=False,
            cwd=ROOT,
            text=True,
            capture_output=True,
        )
        self.assertEqual(p.returncode, code, p.stderr)
        self.assertNotIn("Traceback", p.stderr)
        return p.stdout if not code else p.stderr

    def test_options_and_readback(self):
        p = argparse.ArgumentParser()
        register(p)
        self.assertEqual(
            {a.dest for a in p._actions}, {"file", "help", "json", "predict", "baseline"}
        )
        self.assertIn("--baseline", self.invoke("--help"))
        raw = EXAMPLE.read_text()
        self.assertEqual(json.loads(raw), json.loads(json.dumps(example())))
        args = ("--json", "--predict", json.dumps(QUERY))
        live = json.loads(self.invoke("-", *args, stdin=raw))
        old = json.loads(self.invoke(str(EXAMPLE), "--baseline", *args))
        self.assertTrue(live["event"]["changed"])
        self.assertEqual((old["prediction"], live["prediction"]), (0, 1))
        self.assertEqual(tuple(QUERY), distinguish(live["graph"], old["graph"]))
        self.assertEqual(predict_graph(live["graph"], QUERY), 1)
        self.assertIn("Prediction 0", self.invoke(str(EXAMPLE), "--predict", "[1]"))
        self.assertIn("Skipped discovery", self.invoke(str(EXAMPLE), "--baseline"))

    def test_bad_input(self):
        for raw in (
            "null",
            "{}",
            '{"target":null,"target":0}',
            '{"target":{"width":1,"examples":[[[],null]]}}',
        ):
            self.assertIn("error:", self.invoke("-", stdin=raw, code=2))
        for value in ("[-1]", "[true]", "null", "[3]"):
            self.invoke(str(EXAMPLE), "--baseline", "--predict", value, code=2)


class Scoped(unittest.TestCase):
    def test_all_relabellings(self):
        oracle = restricted(2, True)
        for alphabet in permutations(range(3)):

            def read(w, alphabet=alphabet):
                return oracle(tuple(alphabet.index(a) for a in w))

            known = [(w, read(w)) for w in starting(3)]
            data = measure_depths(known, read)
            program = scoped_program({"method": "partition", "paths": [["input", "last"]]}, data)
            for w in [(0, 2, 2, 2, 1), (0, 0, 2, 2, 2, 1, 1), (0, 1, 0, 1), (2,)]:
                v = tuple(alphabet[i] for i in w)
                self.assertEqual(compile_language(program)(v), read(v))
                self.assertEqual(compile_scope(program)(v), oracle(w))

    def test_inadequate_evidence(self):
        with self.assertRaises(ValueError):
            measure_depths([], self.fail)
        with self.assertRaises(ValueError):
            measure_depths([((0,), True), ((1, 2), True)], lambda w: None)
