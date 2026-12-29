"""A six-sentence controlled language with deliberately unresolved choices."""

from itertools import product

from .core import require


# Each entry is (title, long format, released in June, June views, June watch hours).
ORIGINAL = (
    ("Lighthouse", True, True, 28000, 980),
    ("Night Train", True, True, 16000, 1600),
    ("Tide Pool", True, False, 46000, 1150),
    ("Paper Plane", False, True, 90000, 300),
)
TABLES = {
    "June original": ORIGINAL,
    "June with Tide Pool rising": tuple(
        row[:-1] + (2100,) if row[0] == "Tide Pool" else row for row in ORIGINAL),
    "June with Night Train leading": tuple(
        row[:3] + (104000, row[4]) if row[0] == "Night Train" else row for row in ORIGINAL),
}
GRAMMAR = {
    "Use": tuple(TABLES),
    "Consider": ("long videos", "both formats", "unresolved"),
    "Allow": ("any release date", "June releases only", "unresolved"),
    "Rank by": ("June views", "June watch hours", "unresolved"),
    "Return": ("every leader",),
    "Show": ("titles", "titles and scores"),
}


def parse(text):
    lines = text.splitlines()
    require(len(lines) == len(GRAMMAR), "expected six lines")
    result = {}
    for num, ((verb, choices), line) in enumerate(zip(GRAMMAR.items(), lines), 1):
        options = {f"{verb} {value}.": value for value in choices}
        require(line in options, f"line {num} must be one of {list(options)}")
        result[verb] = options[line]
    return result


def render(spec):
    require(set(spec) == set(GRAMMAR), "missing or unknown clause")
    result = "".join(f"{verb} {spec[verb]}.\n" for verb in GRAMMAR)
    require(parse(result) == spec, "invalid clause value")
    return result


def rank(rows, fmt, release, metric, scored):
    eligible = [row for row in rows if (fmt == "both formats" or row[1])
                and (release == "any release date" or row[2])]
    if not eligible:
        return "No eligible videos"
    index = {"June views": 3, "June watch hours": 4}[metric]
    require(all(type(row[index]) is int and row[index] >= 0 for row in eligible),
            "missing or invalid score in eligible rows")
    maximum = max(row[index] for row in eligible)
    titles = sorted(row[0] for row in eligible if row[index] == maximum)
    return " + ".join(titles) + (f" | {maximum} {metric}" if scored else "")


def compile_case(text):
    spec = parse(text)
    fields = ("Consider", "Allow", "Rank by")
    questions = {k: 1 for k in fields if spec[k] == "unresolved"}
    choices = [GRAMMAR[k][:-1] if k in questions else (spec[k],) for k in fields]
    worlds = []
    for args in product(*choices):
        output = rank(TABLES[spec["Use"]], *args, spec["Show"] == "titles and scores")
        obs = {k: a for k, a in zip(fields, args) if k in questions}
        worlds.append(dict(id=" / ".join(args), answers=obs, actions=[output]))
    return {"questions": questions, "worlds": worlds}
