import argparse
import json
import unittest
from contextlib import redirect_stderr, redirect_stdout
from io import StringIO
from pathlib import Path

from ambiguity_lab.__main__ import main
from ambiguity_lab.invent_cli import register, solve

EXAMPLE = Path(__file__).resolve().parents[1] / "examples" / "unknown-language.json"


class Interface(unittest.TestCase):
    def invoke(self, *args):
        with redirect_stdout(StringIO()) as buf:
            self.assertEqual(main(["invent", str(EXAMPLE), *args]), 0)
        return buf.getvalue()

    def test_controls_and_correction(self):
        parser = argparse.ArgumentParser()
        register(parser)
        self.assertEqual(
            {a.dest for a in parser._actions}, {"help", "file", "given", "predict", "depth", "json"}
        )
        predict = ["--predict", "[0,1,0,1,2,0,1,0,1]"]
        r = json.loads(self.invoke(*predict, "--json"))
        self.assertTrue(r["prediction"])
        trial = r["plan"]["root"]["word"]
        after = json.loads(self.invoke(*predict, "--given", json.dumps([[trial, False]]), "--json"))
        self.assertFalse(after["prediction"])
        self.assertIn("Next experiment", self.invoke())
        self.assertIn("No distinguishing", self.invoke("--depth", "3"))
        self.assertIn("prepend", self.invoke("--given", json.dumps([[trial, False]])))

    def test_separate_validation(self):
        data = json.loads(EXAMPLE.read_text())
        trial = solve(data, [], None, 10)["plan"]["root"]["word"]
        for w in (trial, [2]):
            with self.assertRaises(ValueError):
                solve({**data, "checks": [[w, True]]}, [], None, 10)
        r = solve(
            {**data, "checks": [[[0, 1, 1, 2, 1, 1, 0], True], [[0, 1, 1, 2, 0, 1, 1], False]]},
            [],
            None,
            10,
        )
        self.assertEqual(r["validation"]["misses"][r["selected"]], 0)
        self.assertNotEqual(r["selected"], r["before_checks"])
        self.assertEqual(r["plan"]["root"]["word"], trial)

    def test_bad_inputs(self):
        for args in (
            ["--predict", "null"],
            ["--depth", "-1"],
            ["--given", "[[1,2,3]]"],
            ["--given", "[[[2],false]]"],
            ["--predict", "[3]"],
        ):
            with self.assertRaises(SystemExit), redirect_stderr(StringIO()):
                self.invoke(*args)
