# Find the cheapest observation that could change a decision

If you have a response model or labelled examples but no questions yet, [generate observations first](DISCOVERY.md).

Start with the action you would take now. List the other possible actions, what each would cost in each situation, and the observations you can buy. The planner can answer four different questions.

| What you need | Where to look |
|---|---|
| The cheapest possible evidence against the current choice | `cheapest_change` names the observations **and the answers** that would make another action strictly better. |
| The next observation worth buying | `plans.optimal` minimises expected observation spend plus the expected loss of the final decision. It may stop immediately. |
| An action that works in every remaining situation | `plans.certainty` minimises expected spend until some action minimises loss in every remaining world. The world itself can stay unknown. |
| A change whatever the answers turn out to be | `plans.guaranteed_change` minimises expected spend until the original choice is strictly worse on every possible terminal branch. Different answers can favour different replacements. |

Each guarantee applies to the supplied model and remaining budget. A missing plan or event appears as `null`. The tool only makes recommendations. It never buys observations or carries out the actions.

## Try an inspection

Run these commands from the [repository](../README.md) with Python 3.9 or later. A local installation with `python3 -m pip install .` also provides the `ambiguity-lab` command.

```sh
python3 -m ambiguity_lab observe examples/inspection.json --compare
python3 -m ambiguity_lab observe examples/inspection.json --budget 1
python3 -m ambiguity_lab observe examples/inspection.json --given '{"Quick screen":"flag"}' --budget 3
```

The [inspection case](../examples/inspection.json) assigns one chance in ten to a faulty part. Dispatching a faulty part costs 100. Rework costs 15 for any part. Dispatching without a test therefore has expected loss 10.

A quick screen costs 1. It flags half the faulty parts and one in ten sound parts. The chance of a flag is `0.1 × 0.5 + 0.9 × 0.1 = 0.14`. Given a flag, the chance of a fault rises to `5/14`. Dispatch would then cost about 35.71 in expectation, which makes rework preferable. The flag is the cheapest possible reason to switch.

| Remaining funds before testing | Recommended first step | Decision after the result | Expected total |
|---|---|---|---:|
| 0 | Stop | Dispatch | 10 |
| 1 to less than 4 | Quick screen | Rework on a flag, otherwise dispatch | 8.10 |
| At least 4 | Bench test | Rework on failure, otherwise dispatch | 5.50 |

With both tests affordable together, starting with the screen and then choosing the best continuation costs 6.50 in expectation. Going straight to the bench saves 1. After an actual flag with only 3 left to spend, the third command stops and chooses rework.

## Describe a case

```json
{
  "questions": {"Quick screen": 1, "Bench test": 4},
  "worlds": [
    {
      "id": "sound", "weight": 9,
      "losses": {"dispatch": 0, "rework": 15},
      "answers": {"Quick screen": {"flag": 1, "clear": 9}, "Bench test": "pass"}
    },
    {
      "id": "faulty", "weight": 1,
      "losses": {"dispatch": 100, "rework": 15},
      "answers": {"Quick screen": {"flag": 1, "clear": 1}, "Bench test": "fail"}
    }
  ]
}
```

* Save a UTF-8 JSON object with exactly `questions` and `worlds`. Use unique printable names, without leading or trailing spaces. Duplicate keys fail. Supply at least one world, each with a unique `id`. The positive relative `weight` defaults to 1.
* Express question prices and action losses in the **same units**. Use nonnegative integers or exact strings such as `"1/3"` and `"0.25"`. Quote decimals. Each world needs the same nonempty set of loss columns and one answer for every question.
* A string is a certain answer. A map of possible answers contains relative weights, normalised separately in each world. At least one weight must be positive. Zero weights exclude an outcome. Model a failed reading with an explicit answer such as `"unavailable"`. An empty question map is valid.
* Each observation has a fixed price and can be used once. Noisy answers are independent **given the world**. If two reports copy a common source, include the source's possible outputs in separate worlds and make both answers agree there. Giving each copy its own independent noise can make repeated information look valuable.
* To reuse an [action-list case](USAGE.md) use `--mistake 10`. This assigns loss zero to each acceptable action and 10 to the others. Every world needs a nonempty list. A finite loss can be traded against price. Use `solve` for a required common acceptable action under deterministic answers.

## Run other cases

```sh
python3 -m ambiguity_lab observe examples/paired.json --mistake 10 --current match --change-only
python3 -m ambiguity_lab observe examples/paired.json --mistake 10 --compare --json
python3 -m ambiguity_lab observe examples/backup.json
python3 -m ambiguity_lab observe - --budget 4 --json < examples/inspection.json
```

In [paired](../examples/paired.json), a single bit leaves both actions tied. Two bits together settle whether they match. The plan pays 2 to avoid expected loss 5. A rule that only buys immediately profitable observations stops too early. In [backup](../examples/backup.json), every result changes a central allocation to an eastern or western one. Learning the destination costs 3 and the central choice loses only 2. The planner recommends stopping.

### Options and interpretation

* `--current` selects the action to challenge. By default the planner chooses the first minimum-loss label alphabetically after applying `--given`. Ties keep the incumbent when possible. If it already loses strictly, empty evidence suffices at cost zero. The savings baseline is always the best action available now.
* `--given` supplies a JSON object of actual answers. `--budget` is a cap on **additional** observation prices along each possible path. Leave it out to allow every remaining test. Reduce it yourself after paying for a test. Reuse `--current` to keep challenging the original choice.
* `--change-only` searches in increasing price order without building a policy. Equally cheap examples favour fewer observations, then higher probability, then lexical order. The event probability is for the one answer combination shown. Other combinations can also change the decision. A tied alternative does not count.
* `--compare` adds a best fixed subset paid for in full, a rule that buys only positive immediate net value (`myopic`), the cheapest informative test first (`cheapest`) and world entropy reduction per price (`entropy`). The last two keep buying informative tests until certainty or exhaustion. Entropy ranking uses floating point. `--compare` and `--change-only` are mutually exclusive.
* `--json` includes posterior world probabilities, expected losses by action, and a row for each remaining observation. `gross_value` measures the drop in risk if you stop after one answer. `net_value` deducts its price. `total_if_first` includes the best follow-up, and `regret_if_first` is the extra expected cost compared with the optimum. Both are null if over budget. `advantage` is conditional on the specified answers and excludes observation prices.
* `--limit` defaults to 50,000. It bounds generated evidence search states, distinct adaptive states or fixed subset and branch work separately. Larger asymmetric cases can grow exponentially. The software reports an error when the search exceeds a limit. Reduce the question set, try `--change-only` or deliberately raise the limit. Invalid, duplicate or impossible inputs and search failures exit with code 2. A completed search with no switch exits successfully.

## Use in Python

```python
import json
from pathlib import Path
from ambiguity_lab import Decision, follow

case = json.loads(Path("examples/inspection.json").read_text())
model = Decision(case)
print(model.cheapest()["cheapest_change"])
report = model.analyze(budget=4, compare=True)
plan = report["plans"]["optimal"]
assert follow(plan, {})["question"] == "Bench test"
assert follow(plan, {"Bench test": "fail"})["action"] == "rework"
updated = model.analyze({"Quick screen": "flag"}, budget=3)
assert updated["best_now"] == ["rework"]
```

`follow` returns the next question or terminal action and the list of observations used. It reads only answers requested by the plan, rejecting unexpected replies on that path. Call `analyze` again to incorporate other observations. Plan records have a `root` index and a `nodes` array. Each answer edge has a probability and destination index. Costs and probabilities are exact rational strings readable by `fractions.Fraction`. Python raises `ValueError` on invalid cases and `ambiguity_lab.Limit` on a search bound.

[Read the recurrence, experimental checks and failure cases](../research/round5/README.md).
