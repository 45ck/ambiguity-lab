"""Read local cases. Never perform the actions described by a case."""

import argparse
import json
import sys
from pathlib import Path

from .core import Problem
from .ranking import compile_case
from .scope import contrast


def unique(pairs):
    result = {}
    for k, v in pairs:
        if k in result:
            raise ValueError(f"duplicate field {k!r}")
        result[k] = v
    return result


def load(text):
    return json.loads(text, object_pairs_hook=unique)


def main(argv=None):
    parser = argparse.ArgumentParser(prog="ambiguity-lab", description=__doc__)
    modes = parser.add_subparsers(dest="mode", required=True)
    for name, summary in [("solve", "Plan questions over a JSON case"),
                          ("rank", "Compile a six-line ranking and plan questions")]:
        sub = modes.add_parser(name, help=summary)
        sub.add_argument("file", help="Local UTF-8 file or - for stdin")
        sub.add_argument("--given", default="{}", help="JSON object of observations")
        sub.add_argument("--goal", choices=["action", "identity"], default="action")
        sub.add_argument("--policy", choices=["expected", "worst", "entropy"], default="expected")
        sub.add_argument("--fixed", action="store_true", help="Also find a minimum-cost fixed set of questions")
        sub.add_argument("--limit", type=int, default=50000, help="State / subset search budget")
        sub.add_argument("--json", action="store_true", help="Include the entire tree as JSON")
        if name == "rank":
            sub.add_argument("--compile", action="store_true", help="Print the case before planning")
    scope = modes.add_parser("scope", help="Find a quantifier-scope counterexample")
    scope.add_argument("--reviewers", type=int, default=2)
    scope.add_argument("--papers", type=int, default=2)
    modes.add_parser("studies", help="Recompute the research tables as JSON")
    args = parser.parse_args(argv)
    try:
        if args.mode == "studies":
            from .studies import results
            print(json.dumps(results(), sort_keys=True, indent=2))
            return 0
        if args.mode == "scope":
            print(json.dumps(contrast(args.reviewers, args.papers), indent=2))
            return 0
        text = sys.stdin.read() if args.file == "-" else Path(args.file).read_text(encoding="utf8")
        data = compile_case(text) if args.mode == "rank" else load(text)
        problem = Problem(data)
        if getattr(args, "compile", False):
            print(json.dumps(data, indent=2))
            return 0
        evidence = load(args.given)
        if not isinstance(evidence, dict):
            raise ValueError("--given requires an object")
        plan = problem.solve(evidence, policy=args.policy, goal=args.goal, limit=args.limit)
        info = problem.diagnose(evidence)
        output = dict(evidence=evidence, diagnosis=info, policy=args.policy,
                      goal=args.goal, tree=plan.record())
        if args.fixed:
            if args.goal != "action":
                raise ValueError("--fixed compares action plans only")
            output["fixed"] = problem.fixed(evidence, limit=args.limit)
        if args.json:
            print(json.dumps(output, indent=2))
        else:
            print(f"{info['count']} compatible world(s), {info['world_entropy_bits']:g} bits of world uncertainty")
            if plan.obstruction:
                print("Unresolved. Even all answers leave this conflict:", *plan.obstruction, sep="\n  ")
            elif plan.question:
                print("Ask:", plan.question)
                for answer, child in plan.branches:
                    next_step = f"ask {child.question}" if child.question else " or ".join(child.actions)
                    print(f"  {answer} -> {next_step}")
                print(f"Mean cost {plan.expected}, worst cost {plan.worst}")
            else:
                print("Common outputs:" if args.goal == "action" else "Identified:", *plan.actions, sep="\n  ")
            if args.fixed:
                print("Fixed plan (cost, questions):", output["fixed"])
        return 1 if plan.obstruction else 0
    except (ValueError, OSError, RecursionError, OverflowError) as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    raise SystemExit(main())
