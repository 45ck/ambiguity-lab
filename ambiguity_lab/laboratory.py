"""Run a local discovery session and optionally compare how to spend extra trials."""

import json
from importlib.resources import files

from .components import COMPONENTS, PANEL
from .core import require
from .methods import adaptive
from .panel import DEPTH, WIDTH, checks, samples
from .progression import challenge, explore, predict_sequence
from .rewrites import compose, rewrite

SYSTEMS = {**COMPONENTS, **PANEL}
POLICIES = ("breadth", "local", "learned", "revised")


def policy(name):
    require(name in POLICIES, "unknown procedure")
    if name == "breadth":
        return None
    if name == "local":
        return adaptive([], WIDTH, DEPTH)
    data = json.loads(files("ambiguity_lab").joinpath("procedures.json").read_text(encoding="utf8"))
    rules = [tuple(tuple(part) for part in script) for script in data["loops"]]
    if name == "learned":
        return adaptive(rules, WIDTH, DEPTH)
    edits = [rewrite(a, b) for a, b in data["edits"]]
    return compose(edits, WIDTH, DEPTH, rules)


def register(parser):
    parser.add_argument("system", choices=sorted(SYSTEMS))
    parser.add_argument("--policy", choices=POLICIES, default="learned")
    parser.add_argument("--budget", type=int, default=96, help="Discovery queries, 3 to 512")
    parser.add_argument("--predict", metavar="WORD", help="Predict a sequence of digits 0, 1 and 2")
    parser.add_argument(
        "--check", action="store_true", help="Spend 24 more queries comparing versions"
    )
    parser.add_argument(
        "--compare",
        action="store_true",
        help="Run checks and continued discovery, then score on 417 further trials",
    )
    parser.add_argument(
        "--json", action="store_true", help="Show the experiment log and every version"
    )


def session(args):
    require(3 <= args.budget <= 512, "choose a discovery budget from 3 to 512")
    word = args.predict
    if word is not None:
        require(
            0 < len(word) <= 128 and set(word) <= set("012"),
            "expected 1 to 128 digits from 0, 1 and 2",
        )
    proposals = policy(args.policy)
    reader = SYSTEMS[args.system]
    cache = {}

    def read(seq):
        if seq not in cache:
            cache[seq] = reader(seq)
        return cache[seq]

    def train(budget):
        return explore(WIDTH, read, budget=budget, depth=DEPTH, proposals=proposals)

    study = train(args.budget)
    versions = study["versions"]
    selected = len(versions) - 1
    out = {"system": args.system, "policy": args.policy, "study": study}
    if args.check or args.compare:
        test = challenge(study, read, checks(study))
        selected = test["selected"]
        out["validation"] = test
    out["selected"] = selected
    model = versions[selected]["model"]
    if word is not None:
        out["prediction"] = {"word": word, "output": predict_sequence(model, tuple(map(int, word)))}
    if args.compare:
        more = train(args.budget + 24)
        randoms, patterns = samples(14, 628, 384)
        cases = randoms + patterns

        def score(candidate):
            return sum(predict_sequence(candidate, w) != read(w) for w in cases)

        out["comparison"] = {
            "cases": len(cases),
            "last": score(versions[-1]["model"]),
            "checked": score(model),
            "continued": score(more["versions"][-1]["model"]),
            "continued_queries": more["queries"],
            "continued_actions": more["actions"],
            "continued_status": more["status"],
        }
    out["distinct_queries"] = len(cache)
    out["total_actions"] = sum(map(len, cache))
    return out


def render(out):
    h = out["study"]
    print(out["system"], "using", out["policy"])
    print(f"Discovery used {h['queries']} queries and {h['actions']} actions ({h['status']}).")
    for i, c in enumerate(h["refinements"], 1):
        a, b = c["histories"]
        print(
            f"Version {i} separates {a} and {b} with {c['continuation']} yielding {c['answers']}."
        )
    if h["observed_errors"]:
        print(f"Warning, the latest model contradicts {h['observed_errors']} acquired readings.")
    if "validation" in out:
        v = out["validation"]
        print(f"Errors on {v['queries']} independent checks by version", v["errors"])
    index = out["selected"]
    n = len(h["versions"][index]["model"]["states"])
    print(f"Using version {index} with {n} predictive state(s). Unseen behaviour remains possible.")
    if "prediction" in out:
        p = out["prediction"]
        print(f"Predicted last output of {p['word']} is {p['output']}")
    if "comparison" in out:
        r = out["comparison"]
        print(
            f"Errors on {r['cases']} longer tests | latest {r['last']} | checked {r['checked']} | continued {r['continued']}"
        )
    print(
        f"All stages used {out['distinct_queries']} distinct queries and {out['total_actions']} actions."
    )
