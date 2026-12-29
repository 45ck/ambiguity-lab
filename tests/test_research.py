import json
import subprocess
import sys
import unittest
from fractions import Fraction
from itertools import product
from pathlib import Path

from ambiguity_lab import Problem, studies
from ambiguity_lab.ranking import GRAMMAR, ORIGINAL, compile_case, parse, rank, render
from ambiguity_lab.scope import contrast

ROOT = Path(__file__).resolve().parents[1]
TEXT = (ROOT / "examples/video.txt").read_text(encoding="utf8")


class Ranking(unittest.TestCase):
    def test_every_sentence_combination(self):
        cases = 0
        for values in product(*GRAMMAR.values()):
            spec = dict(zip(GRAMMAR, values))
            text = render(spec)
            self.assertEqual(parse(text), spec)
            p = Problem(compile_case(text))
            self.assertEqual(len(p.worlds), 2 ** values.count("unresolved"))
            self.assertIsNotNone(p.solve().expected)
            cases += 1
        self.assertEqual(cases, 162)

    def test_concrete_readings_against_hand_grid(self):
        # Metrics first, then format and release. Hours then views, both then long.
        for dataset, grid in zip(GRAMMAR["Use"], ["NNNNPPTL", "TNTNPPTL", "NNNNNNNN"]):
            spec = parse(TEXT)
            spec["Use"] = dataset
            p = Problem(compile_case(render(spec)))
            for idx, title in enumerate(grid):
                bits = format(idx, "03b")
                obs = dict(zip(["Rank by", "Consider", "Allow"], [
                    ["June watch hours", "June views"][int(bits[0])],
                    ["both formats", "long videos"][int(bits[1])],
                    ["any release date", "June releases only"][int(bits[2])]]))
                self.assertEqual(p.solve(obs).actions[0][0], title)

    def test_reject_partial_or_unsupported(self):
        for text in [TEXT.lower(), TEXT + TEXT, TEXT.replace("unresolved", "best"),
                     TEXT.replace("Use", "Send"), TEXT.replace("Allow", "Consider")]:
            with self.assertRaises(ValueError):
                compile_case(text)

    def test_ties_missing_and_empty(self):
        rows = [("A", False, True, 200, 0), ("B", False, True, 200, 100)]
        self.assertEqual(rank(rows, "both formats", "any release date", "June views", False), "A + B")
        self.assertEqual(rank(rows, "long videos", "any release date", "June views", False), "No eligible videos")
        broken = [("C", False, True, None, 10), *ORIGINAL]
        with self.assertRaises(ValueError):
            rank(broken, "both formats", "any release date", "June views", False)
        self.assertEqual(rank(broken, "long videos", "any release date", "June views", False), "Tide Pool")

    def test_output_boundary(self):
        p = Problem(compile_case(TEXT))
        self.assertEqual(p.solve().expected, Fraction(7, 4))
        self.assertEqual(p.solve(goal="identity").expected, 3)
        self.assertEqual(p.solve({"Rank by": "June watch hours"}).actions, ("Night Train",))
        moved = TEXT.replace("June original", "June with Night Train leading")
        self.assertEqual(Problem(compile_case(moved)).solve().expected, 0)
        self.assertEqual(Problem(compile_case(moved.replace("titles", "titles and scores"))).solve().expected, 1)


class Results(unittest.TestCase):
    def test_scope_algebra(self):
        for m, n in product([1, 2, 3], repeat=2):
            d = contrast(n, m)
            counts = d["counts"]
            self.assertEqual(sum(counts.values()), 2 ** (n*m))
            self.assertEqual(counts["shared_only"], 0)
            self.assertEqual(counts["neither"], 2 ** (n*m) - (2**m - 1)**n)
            self.assertEqual(counts["both"], 2 ** (n*m) - (2**n - 1)**m)
            self.assertEqual(d["smallest_difference"] is None, min(n, m) == 1)
        with self.assertRaises(ValueError):
            contrast(5, 4)

    def test_dictionary_vs_reference(self):
        d = studies.vocabulary()
        self.assertEqual(d["dictionary_bits"], [2, 1, 0])
        self.assertEqual(d["ungrounded_pair_distributions"], 1)
        self.assertEqual(d["channels"]["colour"], d["channels"]["colour_twice"])
        self.assertEqual(d["channels"]["both"]["best_accuracy"], "1")
        self.assertEqual([v["minimum_symbols"] for v in studies.compression().values()], [4, 2, 2, 1])

    def test_no_causal_oracle(self):
        d = studies.causality()
        self.assertEqual(*d["observed_pairs"].values())
        self.assertNotEqual(*d["probability_y1_if_set_x1"].values())

    def test_omission_and_discretion(self):
        self.assertEqual(studies.stress()["after_adding_amber"]["status"], "unresolved")
        self.assertEqual(studies.creativity()["distinct_pairs"], 6)
        d = studies.handover()
        self.assertEqual(len(d["distinguishing_suite"]), 2)
        self.assertEqual(d["errors"]["omit_links"]["wrong_inclusions"], 1)
        self.assertEqual(studies.parity()["xy"]["net"], "4/5")

    def test_frozen_results(self):
        self.assertEqual(json.loads((ROOT / "research/results.json").read_text()), studies.results())


class Command(unittest.TestCase):
    def cli(self, *args, text=""):
        return subprocess.run([sys.executable, "-m", "ambiguity_lab", *args], cwd=ROOT,
                              input=text, capture_output=True, text=True, timeout=15)

    def test_pipe_and_evidence(self):
        a = self.cli("rank", "-", "--compile", text=TEXT)
        self.assertEqual(a.returncode, 0, a.stderr)
        b = self.cli("solve", "-", "--given", '{"Rank by": "June watch hours"}', "--json", text=a.stdout)
        self.assertEqual(b.returncode, 0, b.stderr)
        self.assertEqual(json.loads(b.stdout)["tree"]["actions"], ["Night Train"])

    def test_null_evidence_and_budget(self):
        for options in [("--given", "null"), ("--limit", "0"), ("--limit", "1")]:
            result = self.cli("rank", "-", *options, text=TEXT)
            self.assertEqual(result.returncode, 2)
            self.assertEqual(result.stdout, "")
            self.assertNotIn("Traceback", result.stderr)

    def test_unresolved_and_failure(self):
        a = self.cli("solve", "examples/overlap.json", "--json")
        self.assertEqual(a.returncode, 1)
        self.assertEqual(len(json.loads(a.stdout)["tree"]["indistinguishable_conflict"]), 3)
        for bad in ['{"a": 1,"a": 2}', '[]', 'not JSON']:
            result = self.cli("solve", "-", text=bad)
            self.assertEqual(result.returncode, 2)
            self.assertNotIn("Traceback", result.stderr)
