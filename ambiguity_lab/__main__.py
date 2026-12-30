"""Read local cases. Never perform the actions described by a case."""

import argparse
import json
import sys
from pathlib import Path

from . import evolve_cli, invent_cli, laboratory, rebuild_cli
from .core import Problem, require
from .discovery import design, synthesize
from .induction import learn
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


def discovery_cli(sub):
    sub.add_argument("file", help="UTF-8 experiment specification or - for stdin")
    sub.add_argument("--given", default="[]", help="JSON array of observed settings and readings")
    sub.add_argument(
        "--balance",
        action="store_true",
        help="Prior odds one to one for inside versus outside before evidence",
    )
    sub.add_argument(
        "--audit",
        action="store_true",
        help="Test membership in the original family within an expanded forecast",
    )
    sub.add_argument(
        "--challenge",
        type=int,
        default=0,
        help="Expand a finite-difference forecast by this many orders",
    )
    sub.add_argument("--depth", type=int, help="Maximum number of future probes per path")
    sub.add_argument("--budget", type=int, help="Maximum additional spend per path")
    sub.add_argument("--limit", type=int, default=100000, help="Search work bound")
    out = sub.add_mutually_exclusive_group()
    out.add_argument("--compile", action="store_true", help="Export nominal case for observe")
    out.add_argument("--json", action="store_true", help="Show both complete plans")


def render_design(report):
    gen = report["generated"]
    print(
        f"Examined {gen['examined']} settings. Found {gen['partitions']} distinct ways to separate {len(report['survivors'])} hypotheses."
    )
    print("Current choice", report["current"], "with expected loss", report["risk_now"])
    event = report["cheapest_change"]
    if event:
        print(
            "Cheapest possible change costs",
            event["cost"],
            "with probability",
            event["probability"],
        )
        for step in event["evidence"]:
            print(" ", json.dumps(step["at"], ensure_ascii=False), "returns", step["reading"])
        print("Then choose", event["action"])
    else:
        print("No strict change within these limits.")
    for strategy in ("nominal", "robust"):
        policy = report[strategy]
        first = policy["tree"]
        if "at" in first:
            print(
                strategy,
                "first probe",
                json.dumps(first["at"], ensure_ascii=False),
                "costs",
                first["price"],
            )
            for reading, child in first["answers"].items():
                print(
                    " ",
                    reading,
                    "->",
                    child["action"] + (" (certain)" if child["certain"] else " (uncertain)")
                    if "action" in child
                    else "probe " + json.dumps(child["at"], ensure_ascii=False),
                )
        else:
            print(
                strategy,
                "stop and choose",
                first["action"],
                "(certain)" if first["certain"] else "(uncertain)",
            )
        print(
            "  Expected totals",
            json.dumps(policy["expected_total"], ensure_ascii=False),
            "worst regret",
            policy["worst_regret"],
        )
    if report["unresolvable"]:
        print(
            "Indistinguishable conflicts even with all readings", json.dumps(report["unresolvable"])
        )


def induction_cli(sub):
    sub.add_argument("file", help="UTF-8 numeric training table or - for stdin")
    sub.add_argument("--given", default="{}", help="JSON object of observed numeric inputs")
    sub.add_argument("--family", choices=["median", "single", "pair"], default="single")
    sub.add_argument(
        "--budget", type=int, required=True, help="Maximum distinct fields used per prediction"
    )
    sub.add_argument(
        "--penalty", type=int, required=True, help="Cost of one wrong prediction in reads"
    )
    sub.add_argument("--depth", type=int, default=6)
    sub.add_argument("--minimum", type=int, default=10, help="Minimum training samples per child")
    sub.add_argument("--json", action="store_true", help="Include complete reusable tree")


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
    discovery_cli(modes.add_parser("discover", help="Generate experiments from response models"))
    induction_cli(modes.add_parser("induce", help="Learn numeric questions with NumPy"))
    evolve_cli.register(
        modes.add_parser("evolve", help="Learn search order and missing bit-string operations")
    )
    rebuild_cli.register(
        modes.add_parser("rebuild", help="Discover and test a state construction procedure")
    )
    invent_cli.register(
        modes.add_parser("invent", help="Infer a language and a separating experiment")
    )
    laboratory.register(
        modes.add_parser("explore", help="Discover predictive states through local experiments")
    )
    scope = modes.add_parser("scope", help="Find a quantifier-scope counterexample")
    scope.add_argument("--reviewers", type=int, default=2)
    scope.add_argument("--papers", type=int, default=2)
    modes.add_parser("studies", help="Recompute the research tables as JSON")
    args = parser.parse_args(argv)
    try:
        if args.mode == "explore":
            session = laboratory.session(args)
            if args.json:
                print(json.dumps(session, indent=2))
            else:
                laboratory.render(session)
            return 0
        if args.mode == "studies":
            from .studies import results

            print(json.dumps(results(), sort_keys=True, indent=2))
            return 0
        if args.mode == "scope":
            print(json.dumps(contrast(args.reviewers, args.papers), indent=2))
            return 0
        text = sys.stdin.read() if args.file == "-" else Path(args.file).read_text(encoding="utf8")
        data = compile_case(text) if args.mode == "rank" else load(text)
        if args.mode == "evolve":
            report = evolve_cli.run(data, args.predict, args.baseline)
            if args.json:
                print(json.dumps(report, indent=2))
            else:
                evolve_cli.render(report)
            return 0
        if args.mode == "rebuild":
            query = load(args.predict) if args.predict is not None else None
            require(args.predict is None or isinstance(query, list), "--predict expects an array")
            report = rebuild_cli.solve(data, query, args.baseline)
            if args.json:
                print(json.dumps(report, indent=2))
            else:
                rebuild_cli.render(report)
            return 0
        if args.mode == "invent":
            query = load(args.predict) if args.predict is not None else None
            require(args.predict is None or isinstance(query, list), "--predict expects an array")
            result = invent_cli.solve(data, load(args.given), query, args.depth)
            if args.json:
                print(json.dumps(result, indent=2))
            else:
                invent_cli.render(result)
            return 0
        if args.mode == "induce":
            given = load(args.given)
            require(isinstance(given, dict), "--given needs an object")
            result = learn(
                data,
                given=given,
                family=args.family,
                budget=args.budget,
                penalty=args.penalty,
                depth=args.depth,
                minimum=args.minimum,
            )
            if args.json:
                print(json.dumps(result, indent=2, ensure_ascii=False))
            else:
                print("Candidate questions", result["candidates"])
                step = result["next"]
                if "prediction" in step:
                    print("Prediction", step["prediction"])
                else:
                    print("Read", ", ".join(step["missing"]))
                    q = step["question"]
                    print("Test", q["op"], q["fields"], "<=", q["cut"])
            return 0
        if args.mode == "discover":
            evidence = load(args.given)
            require(isinstance(evidence, list), "--given requires a list")
            compiled = synthesize(
                data, evidence, challenge=args.challenge, audit=args.audit, balance=args.balance
            )
            if args.compile:
                require(
                    args.depth is None and args.budget is None and args.limit == 100000,
                    "--compile only generates settings, omit planning limits",
                )
                # Preserve physical settings as labels in the exported nominal problem.
                case = compiled["case"]
                names = {
                    q: json.dumps(probe["at"], sort_keys=True)
                    for q, probe in compiled["probes"].items()
                }
                case["questions"] = {names[k]: v for k, v in case["questions"].items()}
                for row in case["worlds"]:
                    row["answers"] = {names[k]: v for k, v in row["answers"].items()}
                print(json.dumps(case, indent=2, ensure_ascii=False))
                return 0
            report = design(compiled, budget=args.budget, depth=args.depth, limit=args.limit)
            if args.json:
                print(json.dumps(report, indent=2, ensure_ascii=False))
            else:
                if args.audit:
                    print("Testing membership within the specified expansion only.")
                render_design(report)
            return 0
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
