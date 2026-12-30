"""Finite ambiguity experiments. All results are conditional on the supplied model."""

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
from .revision import evolve

__all__ = [
    "Decision",
    "Limit",
    "Problem",
    "Tree",
    "adopt",
    "apply_operator",
    "challenge",
    "compile_language",
    "conditions",
    "count_expansions",
    "design",
    "design_language",
    "discover",
    "evolve",
    "experiment",
    "explore",
    "fit",
    "follow",
    "induce",
    "predict",
    "predict_sequence",
    "refine_categories",
    "run_design",
    "separating_tests",
    "synthesize",
    "test_expansions",
    "translate",
]
