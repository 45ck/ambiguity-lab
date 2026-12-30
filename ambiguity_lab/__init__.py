"""Finite ambiguity experiments. All results are conditional on the supplied model."""

from .core import Limit, Problem, Tree
from .discovery import design, discover, run_design, synthesize
from .induction import fit, predict
from .observe import Decision, follow

__all__ = [
    "Decision",
    "Limit",
    "Problem",
    "Tree",
    "design",
    "discover",
    "fit",
    "follow",
    "predict",
    "run_design",
    "synthesize",
]
