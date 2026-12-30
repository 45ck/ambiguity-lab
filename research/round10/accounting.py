"""Derive break-even workloads from measured work and hypothetical failure costs."""

from .example import read


def cost(row, price, wrong):
    return row["work"] + price * (row["missing"] + wrong * row["wrong"])


def compare(baseline, challenger, overhead, price, wrong):
    saving = cost(baseline, price, wrong) - cost(challenger, price, wrong)
    return {
        "incremental_setup": overhead,
        "saving_per_panel": saving,
        "first_persistent_win": max(1, overhead // saving + 1) if saving > 0 else None,
    }


def run():
    learned = read("learning")
    events = learned["recursive"]["history"]
    totals = read("transfer")["totals"]
    views = []
    for price in (10000, 300000, 3000000):
        for wrong in (1, 2):
            previous = "start"
            setup = 0
            comparisons = []
            for i, e in enumerate(events, 1):
                if e["before"] != e["after"]:
                    current = f"round{i}"
                    comparisons.append(
                        {
                            "from": previous,
                            "to": current,
                            **compare(
                                totals[previous], totals[current], e["total"] - setup, price, wrong
                            ),
                        }
                    )
                    if i > 1:
                        fork = next(
                            r["event"] for r in learned["recursive"]["forks"] if r["round"] == i
                        )
                        comparisons.append(
                            {
                                "from": f"fork{i}",
                                "to": current,
                                **compare(
                                    totals[f"fork{i}"],
                                    totals[current],
                                    e["increment"] - fork["increment"],
                                    price,
                                    wrong,
                                ),
                            }
                        )
                    previous = current
                    setup = e["total"]
            for name, setup in (
                ("start", 0),
                ("greedy", 0),
                ("round1", events[0]["total"]),
                ("frozen", sum(learned["frozen"]["work"].values())),
            ):
                comparisons.append(
                    {
                        "from": name,
                        "to": "recursive",
                        **compare(
                            totals[name],
                            totals["recursive"],
                            events[-1]["total"] - setup,
                            price,
                            wrong,
                        ),
                    }
                )
            views.append({"price": price, "wrong_multiplier": wrong, "comparisons": comparisons})
    rep = read("replication")
    wins = sum(v["regret"] == 0 for v in rep["survey"])
    reps = rep["cohorts"]
    full = sum(
        sum(
            row["scores"][k]["setup"] + row["scores"][k]["work"]
            for k in ("recursive", "frozen", "once", "greedy", "start")
        )
        - row["history"]["recursive"][0]["total"]
        - 4 * learned["invention"]
        for row in reps[:4]
    )
    return {
        "views": views,
        "forecast_wins": wins,
        "forecast_cases": len(rep["survey"]),
        "survey_calibration_work": full,
        "diagnostic_forks": sum(r["event"]["increment"] for r in learned["recursive"]["forks"]),
    }
