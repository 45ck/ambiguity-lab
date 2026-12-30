"""Paired check of the deployment shortcut, including controls where it costs extra."""

from ambiguity_lab.investment import escalate

from .economics import testing
from .example import example


def run():
    parts = example()
    results = []
    for t in testing() + [{"family": "loop", "train": parts["examples"]}]:

        def evaluate(flag, t=t):
            r = escalate(
                t["train"], parts["stream"], parts["register"], parts["policy"], certify=flag
            )
            assert sum(r["counts"].values()) == r["work"]
            return r

        a, b = evaluate(False), evaluate(True)
        assert all(a[k] == b[k] for k in ("action", "program", "machine"))
        results.append(
            {
                "family": t["family"],
                "action": a["action"],
                "skipped": bool(b["counts"].get("length_test") and not b["counts"].get("compare")),
                "original": a["work"],
                "certified": b["work"],
            }
        )
    return results
