"""Compute a deterministic experiment or the full synthetic series, without network access."""

import argparse
import json

from .clarification import clarification
from .interpretation import contrasts, perspectives
from .measurement import measurements
from .ordering import sensitivity
from .transfer import basins, briefs, codes, handover


def questions():
    return dict(sandbox=clarification(), weighted_orders=sensitivity())


def vocabulary():
    return dict(games=codes(), starts=basins())


STUDIES = dict(perspective=perspectives, language=contrasts, clarification=questions,
               discovery=measurements, vocabulary=vocabulary, handover=handover, creativity=briefs)


def results():
    return {k: run() for k, run in STUDIES.items()}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("study", nargs="?", choices=list(STUDIES) + ["all"], default="all")
    arg = parser.parse_args().study
    print(json.dumps(results() if arg == "all" else STUDIES[arg](), indent=2, sort_keys=True))
