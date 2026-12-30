"""Follow-up selection on untouched task signatures."""

from ambiguity_lab.recursive import trial
from ambiguity_lab.retention import choose, retain
from ambiguity_lab.streams import Meter

from .cases import KNOWN, LIMITS, PRICE, learn, pack
from .replication import cohorts
from .transfer import GROUPS, fresh, summary


def plans(replication):
    library, _ = learn(KNOWN)
    out = []
    for c, (_, gates, _) in zip(replication["cohorts"], cohorts()):
        events = c["history"]["recursive"]
        out.append(retain(events, gates, library, price=PRICE, **LIMITS))
    return out


def panels():
    _, seen = fresh()
    list(cohorts(seen))
    return [pack(90000 + i, 20, seen, GROUPS, 32) for i in range(8)]


def run(learning, replication, routers):
    library, cost = learn((*KNOWN, "extra"))
    out = []
    for tasks, c, r in zip(panels(), replication["cohorts"], routers):
        history = c["history"]["recursive"]
        alternatives = {
            "once": {"policy": history[0]["after"]},
            "last": {"policy": history[-1]["after"]},
            "pooled": r["single"],
            "routed": r["router"],
            "reuse": {"policy": learning["recursive"]["history"][0]["after"]},
        }
        scores = {}
        for name, router in alternatives.items():
            meter = Meter()
            rows = [trial(t, library, choose(router, t["train"], meter), **LIMITS) for t in tasks]
            stats = summary(rows)
            for key in ("work", "loss", "double_wrong"):
                stats[key] += meter.total
            setup = 0 if name == "reuse" else history[0 if name == "once" else -1]["total"]
            if name in ("pooled", "routed"):
                setup += r["work"]
            scores[name] = {**stats, "setup": setup + cost, "rows": rows}
        out.append(scores)
    return out
