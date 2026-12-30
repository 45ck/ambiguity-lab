"""Finite ambiguity experiments. All results are conditional on the supplied model."""

from .active_builder import acquire
from .builders import Sample, build, distinguish, predict_graph
from .conditional import adopt, conditions, translate
from .core import Limit, Problem, Tree
from .discovery import design, discover, run_design, synthesize
from .expansions import count_expansions, test_expansions
from .induction import fit, predict
from .invention import apply_operator, design_language, experiment
from .languages import compile_language, induce
from .observe import Decision, follow
from .progression import challenge, explore, predict_sequence, separating_tests
from .refinement import refine_categories
from .replacement import compare, reconsider
from .revision import evolve
from .synthesis import harvest, mine
from .synthesis import synthesize as synthesize_builder
from .workshop import advance, audited, cheaper, start

__all__ = [
    "Decision",
    "Limit",
    "Problem",
    "Sample",
    "Tree",
    "acquire",
    "adopt",
    "advance",
    "apply_operator",
    "audited",
    "build",
    "challenge",
    "cheaper",
    "compare",
    "compile_language",
    "conditions",
    "count_expansions",
    "design",
    "design_language",
    "discover",
    "distinguish",
    "evolve",
    "experiment",
    "explore",
    "fit",
    "follow",
    "harvest",
    "induce",
    "mine",
    "predict",
    "predict_graph",
    "predict_sequence",
    "reconsider",
    "refine_categories",
    "run_design",
    "separating_tests",
    "start",
    "synthesize",
    "synthesize_builder",
    "test_expansions",
    "translate",
]
