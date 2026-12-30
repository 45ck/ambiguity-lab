# Generate an observation

Use `discover` when you can describe how each explanation would respond to an experiment, or can bound a family of formulas. Use `induce` when you have measured examples and labels. Use [`observe`](OBSERVE.md) when the available questions are already known, including noisy readings.

Run from a checkout with Python 3.9 or newer. All examples are local. The CLI prints settings to try and reads observations you provide. It opens no devices or external services.

## Infer a rule and test it

```sh
python3 -m ambiguity_lab discover examples/forecast.json --given '[{"at":{"x":0},"reading":1},{"at":{"x":1},"reading":3}]'
```

The [input](../examples/forecast.json) specifies an integer range, a price and a formula family. Possible outputs are `a + b x + c x²` with each coefficient in 0, 1, 2. Of 27 programs, three explain the readings. The target setting 6 is excluded. The two earlier settings are excluded as well.

| Proposed measurement | If the instrument returns | Surviving rule | Prediction at 6 |
|---|---:|---|---:|
| x = 2 | 5 | 1 + 2x | 13 |
| x = 2 | 7 | 1 + x + x² | 43 |
| x = 2 | 9 | 1 + 2x² | 73 |

These three remaining rules predict different results at all four eligible settings. Setting 2 is cheapest. It costs 3 because the base cost is 1 and each unit of displacement from zero costs 1. The planner reports one cheapest way to overturn the current choice and also prices the **whole plan** over every possible reading. A different reading such as 8 contradicts this model.

Repeat the command with the new reading appended. A budget is the remaining amount available after past measurements.

```sh
python3 -m ambiguity_lab discover examples/forecast.json --given '[{"at":{"x":0},"reading":1},{"at":{"x":1},"reading":3},{"at":{"x":2},"reading":7}]' --budget 0
```

### Using Python

```python
import json
from pathlib import Path
from ambiguity_lab import discover, run_design

model = json.loads(Path("examples/forecast.json").read_text())
known = [{"at": {"x": 0}, "reading": 1}, {"at": {"x": 1}, "reading": 3}]
report = discover(model, known)
tree = report["nominal"]["tree"]
assert tree["at"] == {"x": 2}
result = run_design(tree, lambda at: 1 + at["x"] + at["x"] ** 2)
assert result["action"] == "43" and result["spent"] == 3
assert run_design(tree, lambda at: 8)["status"] == "unexplained"
```

`run_design` calls only the reader you supply. The example uses a simulated instrument. When a reading is absent from the selected branch it stops, records the reading and returns `unexplained`. A valid-looking reading can still come from an omitted explanation. The `certain` flag means every represented world remaining at this leaf agrees that the chosen action minimises loss.

## Look for a missing rule

The [day example](../examples/challenge.json) starts with a second-order finite-difference model. With one axis, order `d` generates the terms `choose(x, 0)` through `choose(x, d)`. Each coefficient is the corresponding initial forward difference. This defines integer-valued sequences on nonnegative integer inputs.

```sh
python3 -m ambiguity_lab discover examples/challenge.json --given '[{"at":{"day":0},"reading":0},{"at":{"day":1},"reading":1}]' --challenge 2
python3 -m ambiguity_lab discover examples/challenge.json --given '[{"at":{"day":0},"reading":0},{"at":{"day":1},"reading":1}]' --challenge 3 --audit --balance
```

* `--challenge 2` adds two orders and fits all permitted programs again. The first command recommends day 4 to predict day 7.
* `--audit` changes the decision. It asks whether the additional coefficients are all zero (`inside`) or any are nonzero (`outside`). The same mistake penalty applies. An audit can stop with an uncertain best guess.
* Ordinarily every coefficient vector has equal prior mass. Adding many alternatives can make `outside` overwhelmingly likely before measuring anything. `--balance` gives each family half the prior mass before conditioning on the observations. Choose that option only when equal prior odds make sense. Neither setting supplies evidence about rules beyond the expansion.

## Use explicit response programs

```sh
python3 -m ambiguity_lab discover examples/shift.json
python3 -m ambiguity_lab discover examples/rounding.json --json
python3 -m ambiguity_lab discover examples/scope-probe.json --compile | python3 -m ambiguity_lab observe - --compare
```

In [shift](../examples/shift.json), the nominal defective fraction is 1%. Accepting immediately costs 0.1 in expectation. A changed batch might instead have 50% defects. The robust plan tests at load 1, which costs 2 under either prior. It reduces the largest regret from 3 to 1.9. Regret is the excess expected cost over what you could achieve if you knew which prior was correct.

The [scope case](../examples/scope-probe.json) asks what “Every editor checked a file” could mean. Each axis marks whether editor `e` checked file `f`. A generated scene with each editor checking a different file separates two readings. The calculated scene establishes a logical distinction. A person's intended meaning would still require their answer.

### Input reference

The two forms share the same controls. Use JSON objects, unique keys, printable nonblank names and exact integers. A leading `-` in place of a file reads standard input.

| Key | Meaning |
|---|---|
| `axes` | Each setting name maps to `[minimum, maximum, price_per_absolute_tick]`. The Cartesian product of these inclusive integer ranges is feasible. |
| `base` | Optional nonnegative fixed cost per probe, default 1. Total price adds each axis's rate times the absolute setting. |
| `quantum` | Optional positive resolution, default 1. Each observed integer rounds down to a multiple of this value. Supply the rounded reading in `--given`. The prediction target retains its exact value. |
| `worlds` | Explicit alternatives with unique `id`, a `response` expression, optional positive relative `weight` and nonnegative `losses` using the same actions in each row. |
| `priors` | Optional named alternatives to the nominal weights for explicit worlds. Each gives every world a positive integer weight. Up to seven alternatives. |
| `forecast` | Alternative to `worlds`. Use `terms` or `order`, an inclusive integer `coefficients` range, an axis assignment `target` and a positive `mistake` cost. Unknown coefficients are enumerated from the same range for each term. |

Expressions are integer constants, axis names or JSON arrays beginning with an operator. Allowed binary operators are `+`, `-`, `*`, `//` (floor division), `%`, `<`, `==`, `min` and `max`. Comparisons return 0 or 1. Use `["abs", term]` and `["if", condition, then, else]` for absolute values and conditional evaluation. Arbitrary Python is unsupported. Use `["*", "x", "x"]` for the square of x. The entire series of settings assumes repeatable deterministic responses.

`--depth` limits the number of additional probes per path. `--budget` limits their total price. `--limit` bounds search work, with a default of 100,000 operations including candidate comparisons. A completed search with no affordable change is successful. Invalid input or an exceeded bound exits with code 2. The generator allows up to eight axes, 4,096 settings, 64 explicit or surviving hypotheses, ten terms and 10,000 initial coefficient vectors. These limits do not guarantee that every search fits. With many priors the search can become expensive.

`--json` includes complete nominal and robust trees, prior-specific optimal costs, surviving identifiers, possible change, search counts and indistinguishable conflicts. `--compile` exports the reduced nominal problem, with settings as question names, for the earlier solver. Planning flags belong on the second command. Equivalent settings are merged only when they distinguish the same groups of surviving hypotheses. A discarded setting might have exposed a model omission.

## Learn a question from measured examples

With NumPy installed, the same package can learn a decision tree. Install the optional dependency with `python3 -m pip install '.[induction]'` in a virtual environment.

```sh
python3 -m ambiguity_lab induce examples/measurements.json --family pair --minimum 1 --budget 2 --penalty 10
python3 -m ambiguity_lab induce examples/measurements.json --family pair --minimum 1 --budget 2 --penalty 10 --given '{"left":4,"right":2}'
```

The [training file](../examples/measurements.json) has named input columns, a rectangular numeric sample matrix, integer class labels and unit names. The first command learns to ask whether the absolute distance between left and right is at most zero. The second predicts class 1. The tiny example illustrates the interface. Its training fit gives no independent accuracy estimate.

* Keep the target and all information unavailable at decision time out of `fields`. Split by person or other relevant group **before** fitting. The program cannot detect label leakage by inspecting names.
* `median` tries a median cut per field. `single` tries up to seven training quantiles per field. `pair` adds sums, differences and absolute differences of same-unit fields. The CLI requires `units` for pairs. The research API permits deliberately unrestricted pairs when units are omitted.
* A field costs one read the first time a path needs it. `--budget` caps distinct fields across that entire prediction, including supplied values used by the tree. `--penalty` prices one error in reads. `--depth` defaults to six tests. `--minimum` defaults to ten training rows in each child. The method grows greedily and prunes with training costs. It has no global optimality guarantee.
* `--given` takes a JSON object of observed values. `--json` returns the fitted tree, training cost and next question or prediction. Save the tree to avoid refitting. In Python, call `predict(tree, read)` with a function that returns the named field. It returns the label and fields used. Running an already fitted tree needs no NumPy.

[Results, negative controls and reproduction commands](../research/round6/README.md)
