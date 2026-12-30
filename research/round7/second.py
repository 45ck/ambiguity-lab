"""Second transfer panel, kept separate from the components that taught the edits."""

from ambiguity_lab.components import PANEL
from ambiguity_lab.rewrites import compose, rewrite

from .methods import CAP, DEPTH, WIDTH
from .transfer import plans
from .transfer import run as evaluate


def run(record, edits):
    policies = {k: v for k, v in plans(record).items() if not k.startswith("shuffle_")}
    prior = policies["transfer"]
    rules = [rewrite(r["lhs"], r["rhs"]) for r in edits["rules"]]
    policies["edits"] = compose(rules, WIDTH, DEPTH)
    policies["revised"] = compose(rules, WIDTH, DEPTH, prior)
    for i, group in enumerate(edits["controls"]):
        shuffled = [rewrite(a, b) for a, b in group]
        policies[f"sham_{i}"] = compose(shuffled, WIDTH, DEPTH, prior)
    extra = sum(CAP + n for n in edits["additional_queries"].values())
    return evaluate(record, components=PANEL, policies=policies, seed=9777, additional=extra)
