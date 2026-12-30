"""Inspect an induced grammar, contrast two explanations and optionally supply a new reading."""

from .core import require
from .invention import design_language
from .languages import compile_language, evidence, word


def register(parser):
    parser.add_argument("file", help="Local membership examples as JSON or - for stdin")
    parser.add_argument(
        "--given", default="[]", help="Additional [word, boolean] pairs, encoded as a JSON list"
    )
    parser.add_argument("--predict", help="One JSON array of control indices")
    parser.add_argument(
        "--depth", type=int, default=10, help="Maximum proposed word length, 1 through 16"
    )
    parser.add_argument(
        "--json", action="store_true", help="Export all productions, errors and decision branches"
    )


def solve(case, given, query, depth):
    require(
        isinstance(case, dict)
        and {"width", "examples"} <= case.keys()
        and set(case) <= {"width", "examples", "checks"},
        "expected width, examples and optional checks",
    )
    width = case["width"]
    for group in (case["examples"], given, case.get("checks", [])):
        require(
            isinstance(group, list) and all(isinstance(p, list) and len(p) == 2 for p in group),
            "observations must be a list of [word, boolean] pairs",
        )
    data = evidence(width, case["examples"] + given)
    require(
        sum(len(w) for w, y in data.items() if y) <= 1500,
        "this command supports up to 1500 tokens across accepted examples",
    )
    if query is not None:
        word(query, width)
    result = design_language(width, data.items(), depth=depth)
    result["observations"] = len(data)
    models = {k: compile_language(p) for k, p in result["programs"].items()}
    checks = case.get("checks", [])
    if checks:
        validation = evidence(width, checks)
        require(
            not data.keys() & validation.keys() and len(validation) == len(checks),
            "selection requires distinct checks outside training",
        )

        # Keep selection separate from experiment synthesis, including all possible follow-ups.
        def pending(node):
            if "word" not in node:
                return set()
            return {tuple(node["word"])} | pending(node["yes"]) | pending(node["no"])

        if result["plan"]:
            require(
                not pending(result["plan"]["root"]) & validation.keys(),
                "do not use a proposed experiment as a selection check",
            )
        errors = {k: sum(f(w) != y for w, y in validation.items()) for k, f in models.items()}
        result["before_checks"] = result["selected"]
        result["selected"] = min(errors, key=lambda k: (errors[k], result["errors"][k]))
        result["validation"] = {"count": len(validation), "misses": errors}
    if query is not None:
        result["predictions"] = {k: f(query) for k, f in models.items()}
        result["prediction"] = result["predictions"][result["selected"]]
    return result


def describe(program):
    kind = program["kind"]
    if kind == "binding":
        print("Start with empty fields separated by", program["anchor"])
        for unit in program["units"]:
            edits = [
                ("prepend" if flip else "append") + f" {part} to field {i}"
                for i, (flip, part) in enumerate(zip(program["directions"], unit))
                if part
            ]
            print("  In one step", ", ".join(edits))
    elif kind == "grammar":
        print("Accept a complete parse rooted in", program["roots"])
        for n, t in program["literal"]:
            print(f"  N{n} -> {t}")
        for n, a, b in program["join"]:
            print(f"  N{n} -> N{a} N{b}")
    elif kind == "adjacent":
        print(
            "Allowed starts", program["first"], "ends", program["last"], "pairs", program["pairs"]
        )
    else:
        print("Accept only these words", program["words"])


def render(result):
    print("Observed words", result["observations"], "| training misses", result["errors"])
    if "validation" in result:
        print("Selection misses", result["validation"]["misses"])
    selected = result["selected"]
    print("Current hypothesis", selected)
    describe(result["programs"][selected])
    if "prediction" in result:
        print("Prediction", result["prediction"], "| alternatives", result["predictions"])
    if result["plan"]:
        root = result["plan"]["root"]
        print("Next experiment", root["word"], "derived from", root["source"])
        print("Expect acceptance", root["expects_yes"], "| rejection", root["expects_no"])
    else:
        print("No distinguishing query in this search. Other explanations may still fit.")
