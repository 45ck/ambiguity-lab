# Teach the search from examples

From the repository root, run these commands with Python 3.9 or newer. The command uses the standard library and reads only the supplied case.

```sh
python3 -m ambiguity_lab evolve examples/loop.json --baseline --predict 10101
python3 -m ambiguity_lab evolve examples/loop.json --predict 10101
python3 -m ambiguity_lab evolve examples/loop.json --json --predict 10101
```

The baseline finds no program. The second command learns a loop that saves each new prefix and appends it to the answer. For `10101` the pieces are `1`, `10`, `101`, `1010` and `10101`. The answer is `110101101010101`.

The [example](../examples/loop.json) contains 31 training pairs and two extra checks. It carries the first learned search order and two frozen decisions about paying for more search. The [example generator](../research/round10/example.py) retrieves them from the recorded experiments. Those decisions use a hypothetical failed-task price of 50,000 and one use. They were trained in separate experiments with smaller base searches. The combined example demonstrates interoperability. Choose costs for your own task before relying on them.

## Supply observations

Use a JSON file or pass `-` for standard input. Keep strings in quotes to preserve leading zeroes. The only required field is `examples`.

```json
{
  "examples": [["", ""], ["0", "00"], ["1", "1"], ["01", "001"]],
  "stream": {"buy": true},
  "audit": [["10", "100"]]
}
```

| Field | Meaning |
|---|---|
| `examples` | Unique inputs paired with outputs. Each side is a string of zeroes and ones. Include the empty string and every prefix for induction. |
| `audit` | Optional separate pairs. A single failed check withholds prediction. Rejected programs remain visible for diagnosis. |
| `policy` | Optional signed terms added to score each pending program. Lower scores go first. Empty uses insertion order. |
| `library` | Optional map of up to seven identifier names to previously learned machines. Reserve `p` for a new operation. |
| `stream` and `register` | Whether to pay for the respective fallback. Both default to `{"buy": false}`. An unconditional true buys an attempt when earlier search fails. |
| `train` | Optional policy training instead of `policy`. Supply `tasks`, a list of separate `gates` and a positive integer `price`. |

A learned decision tree uses `feature`, integer `max`, `left` and `right`. A value at most the threshold takes the left branch. Two tests are allowed on any path. Features count rows, expanded outputs, missing immediate prefixes, nonempty or absent empty-input response, or failures of output prefix or suffix consistency. Their exact names are `rows`, `expanded`, `missing`, `offset`, `prefix` and `suffix`. The [implementation](../ambiguity_lab/investment.py) trains these trees from paired attempts.

The CLI fits no more than 1,024 pairs and 65,536 total input and output symbols per table. Individual strings and intermediate registers stop at 4,096 bits. A stream has at most 32 states and emits at most 16 bits per transition. A register uses a two-atom update and a three-atom emission at most. Search tries up to ten expansions of depth at most five. An expanding observation rules out every stock composition. Adding any library disables this shortcut. `--baseline` also disables it and uses only the initial ordering and stock instructions.

`training only` means there was no separate audit. `passed supplied checks` covers just those examples. `no fit`, `rejected` and `prediction limit` leave a requested prediction as JSON `null`. The empty string is a valid answer. Malformed cases exit with a diagnostic. Inspect `status` before reusing a machine. Costs separate new training, search, and audit plus prediction. A precomputed policy's original training cost is in the research record.

## Reuse an invented instruction

The program is data. This example puts it in a new search with a different goal. It also checks that a contrary observation can stop a prediction.

```python
import json
from pathlib import Path
from ambiguity_lab.evolve_cli import run

data = json.loads(Path("examples/loop.json").read_text())
first = run(data, "10101")
assert first["status"] == "passed supplied checks"
assert first["prediction"] == "110101101010101"

reverse = lambda rows: [[x, y[::-1]] for x, y in rows]
new = {"library": {"prefixes": first["machine"]},
       "examples": reverse(data["examples"]), "audit": reverse(data["audit"]),
       "policy": first["policy"]}
second = run(new, "10101")
assert second["prediction"] == first["prediction"][::-1]
assert "prefixes" in second["program"]
new["audit"][0][1] = ""
assert run(new, "10101")["prediction"] is None
```

## Retrain the search itself

Each task has `train` and `check` tables. Keep the checks out of training, use different tasks for each gate and keep the final evaluation outside all of them. The CLI rejects duplicates with identical training tables. It cannot detect two different encodings of the same underlying problem. It accepts 1 to 8 gates and 1 to 32 tasks per panel, with up to 64 examples and 64 checks per task. Training inputs and outputs and check inputs can contain at most 128 bits.

The small example below exercises the full nested search. Here the starting order already works. No adoption is necessary.

```python
from ambiguity_lab.evolve_cli import run

def task(x, y, test, answer):
    return {"train": [[x, y]], "check": [[test, answer]]}

training = {"price": 1000, "tasks": [task("10", "01", "110", "011")],
            "gates": [[task("1", "0", "00", "11")],
                      [task("11", "00", "01", "10")]]}
report = run({"train": training, "examples": [["00", "00"]]}, "101")
assert report["history"][1]["controller"] == report["history"][0]["after"]
assert report["prediction"] == "101"
```

For a larger example with three actual promotions run `python3 -m research.round10.run --emit learning` from a source checkout. To learn another cost rule, run `outcomes` on local practice tasks and pass the returned records to `learn_rule(records, price, uses)` in [investment.py](../ambiguity_lab/investment.py). Keep test cases separate. See [the comparisons](../research/round10/README.md) before commissioning a long search.

## Watch a search retrain and solve a new task

```sh
python3 -m research.round10.demo | python3 -m ambiguity_lab evolve - --predict 10101 --json
```

The [generator](../research/round10/demo.py) first infers three instructions from short examples. It supplies them with practice tasks, six gates and a separate target. The command learns the order from scratch. In the JSON, follow `history` from `before` through `expanded` to `after`. The next `controller` uses that winner. This reproduces the three adoptions, finds `tabs → flip → tail`, passes all 32 checks and returns `110110`. We selected this example after seeing the results to illustrate a case where the final policy helped. Use the entire panel for performance comparisons.
