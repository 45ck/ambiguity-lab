"""Finite ambiguity experiments. All results are conditional on the supplied model."""

from .core import Limit, Problem, Tree
from .discovery import design, discover, run_design, synthesize
from .induction import fit, predict
from .observe import Decision, follow
from .progression import challenge, explore, predict_sequence, separating_tests

__all__ = [
    "Decision",
    "Limit",
    "Problem",
    "Tree",
    "challenge",
    "design",
    "discover",
    "explore",
    "fit",
    "follow",
    "predict",
    "predict_sequence",
    "run_design",
    "separating_tests",
    "synthesize",
]
