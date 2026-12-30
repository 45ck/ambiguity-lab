# Replace a representation builder

A builder is a short program that decides which input histories should share a state. It runs during learning. The graph it creates makes the subsequent predictions. The same builder can create different graphs for different alphabets, labels and roles.

## Run a complete comparison

Use Python 3.9 or later from the checkout. The package has no required third-party dependencies. The [portable example](../examples/builder.json) also works with the installed `ambiguity-lab` command.

```sh
python3 -m ambiguity_lab rebuild examples/builder.json --baseline --predict '[1,0,1,0,1,0,1,0,1,0,1,0,1]'
python3 -m ambiguity_lab rebuild examples/builder.json --predict '[1,0,1,0,1,0,1,0,1,0,1,0,1]'
```

Both build 14 states. The first predicts **0**, the second **1**. The question tests seven marked inputs separated by idle steps. Only alternating positions count. After the seventh mark the hidden process returns to its starting phase. The second answer is correct. The word is a shortest disagreement between these two fitted graphs.

The example supplies observations of a two-action donor, two discovery tables, two separate promotion tasks and one new target. The new method reduces errors on the two promotion tasks from 22 and 10 to zero. It then builds the target graph from scratch. Its two parts are visible in the output.

- `input → length → mod2` remembers which position comes next.
- `roles → even → fold0` identifies tokens whose single-step response differs from the empty input, keeps positions 0, 2, 4 and so on, and runs a learned transition table on those flags. The donor table came from advancing or holding a calendar date. Only the transitions remain in the builder.

Use `--json` to inspect the learned transitions, search costs, promotion record and target graph. Use `-` for stdin. `--baseline` needs only a target and bypasses all learning of new procedures. Without `--predict` the command still constructs the graph. An incomplete target graph raises an error. A valid response of zero is printed as zero. A prediction is a hypothesis for the supplied interface.

## Bring another case

A UTF-8 JSON object has the following fields. Recreate the bundled file with `python3 -m research.round9.example` from a checkout.

| Field | Contents |
|---|---|
| `training` | One to twelve objects with `width` and `examples` |
| `promotion` | One to twelve separate objects with `width`, `examples` and `checks` |
| `donors` | Optional list of up to eight two-action tables with enough observations to construct complete machines |
| `target` | Another table with `width` and `examples`. Keep the final test labels out of this object |

A row is `[history, output]`. History is a list of integers between zero and width minus one. Include the empty history and every prefix. Outputs are integers from zero to 65,535. Nulls, Booleans and contradictory observations are invalid. Sparse tables must include all one-step responses to use role projections. Checks must be distinct from the corresponding examples. Use independently generated cases, since checking for identical tables cannot detect every kind of overlap.

The command supports widths 1–12, histories through length 32, up to 8,192 unique rows per table and prediction or check lengths through 128. It searches up to 720 columns and four transformations across the two branches. The search limits total training rows to 4,096 and the product of column budget and training rows to 1,200,000. With 720 columns this permits 1,666 total training rows. These bounds keep the search small. A failed search leaves the incumbent in place.

## Run a continuing learner

This example loads the same data through the public API. Keep `state` to continue learning, or restore `previous` to undo the last change. Both are data suitable for JSON. The package never edits its own Python files.

```python
import json
from pathlib import Path
from ambiguity_lab import Sample, advance, build, harvest, predict_graph, start

data = json.loads(Path("examples/builder.json").read_text())
def sample(item):
    return Sample(item["width"], item["examples"])

training = [sample(t) for t in data["training"]]
promotion = [(sample(t), t["checks"]) for t in data["promotion"]]
folds = harvest([sample(t) for t in data["donors"]])
event = advance(start(), training, promotion, folds=folds,
                plans=[{"steps": 4, "limit": 720}])
state = json.loads(json.dumps(event["state"]))
model = build(state["active"], sample(data["target"]))
assert predict_graph(model, [1, 0] * 6 + [1]) == 1
assert event["previous"] == start()
```

In a later call, pass the returned state as the first argument. The default search tries three instructions and 500 columns, then expands to six and 1,800 only if there was no complete fit. `skip_if_exact=True` lets a successful existing procedure avoid a new search. This saves work on isolated tasks. It can also prevent the library from gaining an instruction useful later. The [comparison](../research/round9/README.md#when-skipping-work-cost-more) measures both directions.

## Let the builder ask for observations

Use a deterministic, resettable reader that accepts a tuple of token indices and returns an integer. Keep it local, authorized and free of side effects. The package limits calls, not the work a reader performs. Use the saved builder from the preceding example.

```python
from ambiguity_lab import audited

def observe(w):
    return int(w[::2].count(1) % 7 == 0)

result = audited(state["active"], 3, observe, [(1,) * 25, (0, 1) * 15],
                 horizon=20, budget=100)
assert result["status"] == "complete"
assert result["queries"] == 45
```

`acquire` follows one representative per state. A finished graph with `n` states on `k` symbols uses `1 + nk` construction calls. Set `audit` to one, two or three to check continuations after histories treated as equivalent. `audited` also reserves space for a separate panel beyond the construction horizon. A contradiction, exhausted budget or cutoff returns no graph. An accepted model can still fail outside the probe distribution.

| Operation | Purpose |
|---|---|
| `synthesize_builder` | Search for one merging procedure that builds total graphs on every supplied training table |
| `mine` and `harvest` | Extract common operation sequences and learn new transition-based operations |
| `compare` | Replace only for a strict gain without a worse promotion case or an inconsistent new fit |
| `cheaper` | Compare two exact partition builders on a separate cost criterion, requiring equivalent fitted graphs |
| `distinguish` | Search the reachable product of two complete graphs, up to 65,536 pairs. A returned tuple is a shortest disagreement. `None` means equivalence |
| `reconsider` | Rebuild two procedures and ask at most one distinguishing question. A reply contradicting both withholds the choice |

Reproduction and all known failures are in the [series-nine report](../research/round9/README.md).
