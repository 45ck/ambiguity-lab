"""Read local cases. Never perform the actions described by a case."""

import argparse
import json
import sys
from pathlib import Path

from .core import Problem, require
from .observe import Decision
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


def observation_cli(sub):
    sub.add_argument("file", help="Local UTF-8 decision case or - for stdin")
    sub.add_argument("--given", default="{}", help="JSON object of previous answers")
    sub.add_argument("--current", help="Incumbent label. Defaults to the first minimum-loss action")
    sub.add_argument("--mistake", help="Loss of a wrong choice in an existing actions case")
    sub.add_argument("--budget", help="Maximum additional observation spend per path")
    sub.add_argument("--limit", type=int, default=50000, help="Search work limit (default 50000)")
    group = sub.add_mutually_exclusive_group()
    group.add_argument(
        "--change-only", action="store_true", help="Search for cheapest evidence only"
    )
    group.add_argument("--compare", action="store_true", help="Add fixed and greedy comparisons")
    sub.add_argument("--json", action="store_true", help="Print the complete report")


def render_observation(report):
    print("Current action", report["current"])
    event = report["cheapest_change"]
    if event is None:
        print("No supported evidence strictly displaces this action within the remaining budget.")
    elif not event["evidence"]:
        print("Already suboptimal. No observation needed. Choose", " or ".join(event["best"]))
    else:
        print(
            f"Cheapest possible change costs {event['cost']} (event probability {event['probability']})"
        )
        for q, a in event["evidence"].items():
            print(f"  {q} = {a}")
        print(
            "  Then choose",
            " or ".join(event["best"]),
            "with expected loss lower by",
            event["advantage"],
        )
    if "plans" not in report:
        return
    plan = report["plans"]["optimal"]
    node = plan["nodes"][0]
    print("Best loss without new evidence", report["risk_now"])
    if "question" in node:
        print("Recommended next observation", node["question"])
        for a, edge in node["answers"].items():
            child = plan["nodes"][edge["node"]]
            next_step = child["action"] if "action" in child else "observe " + child["question"]
            print(f"  {a} ({edge['probability']}) -> {next_step}")
    else:
        print("Stop and choose", node["action"])
    print(
        f"Expected total {node['expected_total']} (spend {node['expected_spend']}, loss {node['expected_loss']})"
    )
    print("Expected saving", report["net_saving"])
    for key, title in [("certainty", "Certainty"), ("guaranteed_change", "Guaranteed change")]:
        policy = report["plans"][key]
        if policy is None:
            print(title, "unavailable within budget")
        else:
            root = policy["nodes"][0]
            first = (
                "start with " + root["question"]
                if "question" in root
                else "choose " + root["action"]
            )
            print(
                f"{title} costs {root['expected_spend']} on average, at most {root['max_spend']} ({first})"
            )
    if "fixed" in report:
        print("Cost of starting with each observation, including the best continuation")
        for row in report["observations"]:
            value = row["total_if_first"] or "over budget"
            print(f"  {row['question']} (price {row['cost']}) -> {value}")
        print("Best fixed total", report["fixed"]["expected_total"])
        for name in ("myopic", "cheapest", "entropy"):
            print(name, "total", report["plans"][name]["nodes"][0]["expected_total"])


def main(argv=None):
    parser = argparse.ArgumentParser(prog="ambiguity-lab", description=__doc__)
    modes = parser.add_subparsers(dest="mode", required=True)
    for name, summary in [
        ("solve", "Plan questions over a JSON case"),
        ("rank", "Compile a six-line ranking and plan questions"),
    ]:
        sub = modes.add_parser(name, help=summary)
        sub.add_argument("file", help="Local UTF-8 file or - for stdin")
        sub.add_argument("--given", default="{}", help="JSON object of observations")
        sub.add_argument("--goal", choices=["action", "identity"], default="action")
        sub.add_argument("--policy", choices=["expected", "worst", "entropy"], default="expected")
        sub.add_argument(
            "--fixed", action="store_true", help="Also find a minimum-cost fixed set of questions"
        )
        sub.add_argument("--limit", type=int, default=50000, help="State / subset search budget")
        sub.add_argument("--json", action="store_true", help="Include the entire tree as JSON")
        if name == "rank":
            sub.add_argument(
                "--compile", action="store_true", help="Print the case before planning"
            )
    observation_cli(
        modes.add_parser("observe", help="Price evidence and choose the next observation")
    )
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
        if args.mode == "observe":
            model = Decision(data, mistake=args.mistake)
            evidence = load(args.given)
            require(isinstance(evidence, dict), "--given requires an object")
            kwargs = {"current": args.current, "budget": args.budget, "limit": args.limit}
            if args.change_only:
                result = model.cheapest(evidence, **kwargs)
            else:
                result = model.analyze(evidence, compare=args.compare, **kwargs)
            if args.json:
                print(json.dumps(result, indent=2, ensure_ascii=False))
            else:
                render_observation(result)
            return 0
        problem = Problem(data)
        if getattr(args, "compile", False):
            print(json.dumps(data, indent=2))
            return 0
        evidence = load(args.given)
        require(isinstance(evidence, dict), "--given requires an object")
        plan = problem.solve(evidence, policy=args.policy, goal=args.goal, limit=args.limit)
        info = problem.diagnose(evidence)
        output = {
            "evidence": evidence,
            "diagnosis": info,
            "policy": args.policy,
            "goal": args.goal,
            "tree": plan.record(),
        }
        if args.fixed:
            if args.goal != "action":
                raise ValueError("--fixed compares action plans only")
            output["fixed"] = problem.fixed(evidence, limit=args.limit)
        if args.json:
            print(json.dumps(output, indent=2))
        else:
            print(
                f"{info['count']} compatible world(s), {info['world_entropy_bits']:g} bits of world uncertainty"
            )
            if plan.obstruction:
                print(
                    "Unresolved. Even all answers leave this conflict:",
                    *plan.obstruction,
                    sep="\n  ",
                )
            elif plan.question:
                print("Ask:", plan.question)
                for answer, child in plan.branches:
                    next_step = (
                        f"ask {child.question}" if child.question else " or ".join(child.actions)
                    )
                    print(f"  {answer} -> {next_step}")
                print(f"Mean cost {plan.expected}, worst cost {plan.worst}")
            else:
                print(
                    "Common outputs:" if args.goal == "action" else "Identified:",
                    *plan.actions,
                    sep="\n  ",
                )
            if args.fixed:
                print("Fixed plan (cost, questions):", output["fixed"])
        return 1 if plan.obstruction else 0
    except (ValueError, OSError, RecursionError, OverflowError) as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    raise SystemExit(main())
