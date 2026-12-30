# Discovering which experiment to run

A list of questions can leave out the one observation that matters. We tested two ways to generate questions. The first searches for a setting at which competing programs make different predictions. The second learns tests from labelled numeric examples and charges for every distinct field it reads.

**The strongest result was an experiment the original model had no reason to run.** A predictor made 56 silent errors in 64 constructed cases. All 56 omitted rules could have been exposed before the target. An audit that expanded the set of explanations and gave equal prior weight to the two families caught all 56, with no false alarms. A rule that first differs at the target remained impossible to detect.

[Try the commands](../../docs/DISCOVERY.md) · [Study plan recorded before scoring](PLAN.md) · [Exact search](../../ambiguity_lab/discovery.py) · [Numeric learner](../../ambiguity_lab/induction.py) · [Reproduction](#reproduce)

## 4. Generating observations

### Designing inputs for an experiment

The investigator supplies controllable variables, their feasible ranges, prices and either competing response functions or a family of candidate formulas. The program generates the settings and works out which differences in their readings matter for the decision.

Consider the [forecast example](../../examples/forecast.json). The observations at 0 and 1 are 1 and 3. The target at 6 is off limits. Three of 27 possible quadratic formulas fit the measurements. Settings 2, 3, 4 and 5 all distinguish them, so the system chooses the cheapest, 2. Reading 5 at that setting predicts 13 at the target. Reading 7 predicts 43. Reading 9 predicts 73. This is a prediction conditional on the formula family.

1. Evaluate each reachable program at each eligible point. Remove the target, previous settings, constant responses and more expensive tests that induce exactly the same groups of hypotheses. The cheapest equivalent setting preserves all downstream decision options within the submitted model.
2. At each state consider stopping with each action and performing each affordable split. Trials are deterministic. Every previously measured setting is constant in a child, so the remaining hypotheses, budget and depth determine the subproblem. Search depth is at most one less than the number of surviving hypotheses.
3. Track a separate total cost for each prior. A parent pays the probe price times its probability mass and adds the children's costs. Discard a partial vector only when another is at least as good in every component. Adding the same future contributions preserves that order. The root therefore retains an optimum for each supplied prior and a minimum worst-regret **deterministic** tree. Randomised policies are outside this comparison.
4. Separately track the cheapest positive-probability path on which the nominal incumbent strictly loses. Break ties by fewer probes, higher event probability and stable path order. The outcome is hypothetical. The purchasing policy pays for all branches in expectation.

The [program-generation work of Rothe, Lake and Gureckis](https://papers.nips.cc/paper_files/paper/2017/hash/24681928425f5a9133504de568f5f6df-Abstract.html) motivates treating a question as an executable program. Here we optimise a decision loss over a bounded grammar. We have no evidence that these questions resemble what a person would naturally ask.

### A controlled test of the price of richer questions

[Calculation](bounds.py) · [Results](bounds.json)

For each of the 256 possible binary decisions on three hidden bits, a sensor returns the parity of the selected bits. A singleton reads one bit. The synthesiser can also request any pair or all three. We supplied the sensor operation and its price. We did not supply a proposed order of tests. All eight inputs are equally likely and a wrong choice costs 8.

| Sensor price | Strict gains from generated combinations | Mean total with individual bits | Mean total with all generated choices |
|---|---:|---:|---:|
| 1 per call | 136 / 256 | 1.969 | 1.648 |
| 1 per call plus 1 per included bit | 6 / 256 | 2.859 | 2.836 |

The difference is consequential. A sensor that supplies a combined reading cheaply can save work. Computing a combined reading by separately acquiring expensive inputs can erase that saving. The price in the first row assumes an actual joint sensor.

### Learning questions without a response program

[Training](field.py) · [Fitted trees and held-out scores](field.json) · [Unit control](units.py) · [Unit results](units.json)

We also tried constructing questions from training measurements alone. The restricted baseline tests one median per field. Single-field search uses up to seven training quantiles. The expanded search also tests sums, signed differences and absolute differences of two fields. The builder splits by the largest reduction in Gini impurity among affordable questions, with at least ten rows on each side and at most six levels. It prunes branches whose training mistakes and additional reads cost at least as much as stopping. A repeated read on a path is free. This is a greedy construction, and increasing the number of candidates can worsen the result.

The initial search considered 2,613 cuts for handwriting and 357 for motion, including different expressions with the same behaviour. Its most promising two-field sensor question subtracted unlike physical quantities. We therefore ran two further comparisons after seeing the first scores.

| Phone experiment with two reads | Errors out of 2,947 | Changes when angular velocity is rescaled by 1,000 |
|---|---:|---:|
| Raw pairs | 989 originally, 1,533 after rescaling | 1,583 predictions |
| Standardise each column from training statistics, then try pairs | 1,154 at both scales | 0 predictions |
| Single-field cuts at original scale | 1,256 | Untested |

The standardised search learned a comparison of normalised x acceleration and z gyroscope variation against 0.3652. It made 102 fewer mistakes than the single-field baseline at the same read count. This follow-up reused the test set. It needs fresh subject groups for confirmation. The default CLI only combines fields with a matching declared unit.

## 1. Uncertain priors

[Reference enumeration](robust.py) · [Results and a case with a changed probe](robust.json)

Regret for a prior is the expected total cost of the selected plan minus the lowest achievable expected cost if that prior were known. The robust plan minimises the maximum of those differences across supplied priors. This adapts the [minimax regret criterion used in preference elicitation](https://www.cs.toronto.edu/~cebly/Papers/BPPS-aij06.pdf) to uncertainty about world frequencies while keeping the loss table fixed.

We generated 180 four-world tasks, each with three possible controls, three actions, three positive priors and a budget of zero, one or two. A separate implementation enumerated unpruned outcome-cost vectors directly from the raw settings, including dominated choices. Both policies matched their independent optima in all 360 checks. Robust planning reduced mean worst regret from 0.619 to 0.281. It improved worst regret strictly in 44 cases. All 44 cost more under the nominal prior. The first observation or choice to stop changed in 27. Sixty zero-budget cases control for the effect of changing the terminal action alone.

In the [changed-batch example](../../examples/shift.json), the nominal policy accepts immediately and loses 0.1 on average. The robust policy spends 2 for a test. Under the changed batch, immediate acceptance loses 5. The choice of which priors to protect is external to the solver.

## 2. Missing explanations

[Held-out rule experiment](blind.py) · [Results](blind.json)

We created 64 sequences from six binary initial forward differences and observed days 0 and 1. The programme predicted day 7 from readings available through day 6. The simulator uses repeated addition while the learner evaluates binomial terms. The original family permits degrees up to two. Eight sequences belong to it. For the remaining 56 the original policy always predicted incorrectly and never encountered an impossible reading on its chosen path.

We changed the goal to detecting membership in the original family, and expanded the search space. Every extra order doubles the number of candidate vectors. The balanced variant gives half of the initial mass to each family.

| Audit expansion | Prior | Detected out of 56 | False alarms out of 8 | Mean probe price |
|---|---|---:|---:|---:|
| Through order 3 | Balanced | 32 | 0 | 4 |
| Through order 4 | Balanced | 48 | 0 | 5 |
| Through order 5 | Equal per formula | 56 | 8 | 0 |
| Through order 5 | Balanced | 56 | 0 | 6.375 |

At order five, equal mass per formula favours the expanded alternatives seven to one. The cheapest policy simply calls every sequence outside. The balanced comparison was added after seeing that failure. Its result depends on the chosen alternatives and on making errors expensive enough to justify checking.

**An impossibility control.** The zero sequence and a sequence with only its seventh difference equal to one agree at every available point. They disagree at day 7. No policy restricted to the available observations can tell them apart. An audit tests specified alternatives and cannot rule out every unknown explanation.

## 3. Deciding how long to search

[Bound computation](bounds.py) · [Search counts](bounds.json) · [First-measurement intervention](lookahead.py) · [Replay](lookahead.json)

At a search boundary, stopping supplies an upper bound. The cheaper of stopping or buying the cheapest further measurement and then receiving perfect information supplies an optimistic lower bound. Propagate both bounds back to the first decision. Once one upper bound is no larger than every competing lower bound, that first decision is optimal, possibly tied. Later steps can require more computation.

Across 512 parity tasks the certificate always agreed with full search. At unit price, 144 first decisions were certified at depth one and 112 at depth two. The procedure evaluated 7.56 cached states on average versus 42.67 for the three-level reference. A rule that simply stopped looking ahead at depth one picked a suboptimal first step in 112 cases. With per-bit surcharges every first decision was certified at depth one. These are state counts on this sensor family. The general-purpose command still uses full search up to its requested depth.

The previous phone study had a different result on unseen people. We forced each of six possible first measurements before allowing either strategy to choose later steps. The unmodified choices reproduced the prior costs. At a mistake penalty of 20, both continuations cost 12.344 per window after starting on acceleration y. Starting on acceleration x cost 11.865 with the one-step continuation and 12.495 with full planning. Changing only the first acquisition did not repair the full policy. These are the [earlier study's binary measurements and prices](../round5/README.md), separate from the numeric experiment below.

## 5. Real measurements and acquisition cost

[Archive readers and integrity checks](sources.py) · [Training and replay](field.py) · [Results](field.json) · [Training-only choice](selection.py) · [Selection results](selection.json)

We used 7,494 training and 3,498 test digits from the official [UCI Pen-Based Recognition of Handwritten Digits](https://doi.org/10.24432/C5MG6K) split. The writers in the test partition differ from the training writers. The sixteen inputs are the x and y coordinates of eight resampled points. For [UCI Human Activity Recognition Using Smartphones](https://doi.org/10.24432/C54S4K) we used 7,352 training windows from 21 people and 2,947 windows from nine different people. Each window gives three mean acceleration components and three angular-velocity standard deviations.

For each held-out row the predictor requests one named primitive value at a time. A counting callback rejects repeat purchases and spending beyond the cap. The price is one per distinct field and 20 per error. Total cost per row equals `(reads + 20 × errors) / rows`. All input values were already recorded. Reading a field is measurable here, while battery use, human effort and commercial savings remain unmeasured. Repeated windows or digits from one person are correlated.

| Test set | Maximum reads | Median cuts | Single-field cuts | Expanded search including raw pairs |
|---|---:|---:|---:|---:|
| Handwriting | 2 | 14.899 | 10.754 | 11.800 |
| Handwriting | 4 | 10.382 | 8.310 | 8.946 |
| Handwriting | 8 | 8.503 | 8.724 | 10.208 |
| Phone | 2 | 12.533 | 10.524 | 8.712 |
| Phone | 4 | 11.220 | 9.348 | 9.435 |
| Phone | 8 | 11.228 | 9.376 | 9.407 |

Stopping without any measurements cost 17.924 per digit and 16.356 per phone window. In handwriting, single-field questions with a four-read cap used 13,487 reads and made 779 mistakes. With an eight-read cap the expanded tree made just 567 errors but used 24,369 reads, so its overall cost was higher.

An exploratory three-fold selection procedure then tried smaller budgets and same-unit combinations. It selected single-field questions in all six settings. Phone folds grouped training subjects. The digit file lacks training writer IDs, so contiguous blocks of training rows were used for selection. On the digit test set at eight reads, the selected single-field tree lost to the median tree. Training-only selection does not guarantee a win. All choices within a comparison were fitted on training rows. We designed the additional comparisons after reading the initial scores.

## 6. Learning from outcomes

[Feedback policy](feedback.py) · [Simulated changes](learning.json) · [Archive replay](online.json)

We compared fixed estimates, cumulative updates and recent updates. The agent chooses a strategy, pays for its actual reads and receives its own error feedback afterwards. It learns only from the chosen strategy. Updated policies begin with eight observations' worth of prior weight and try a rotating alternative every sixteenth step. The recent policy retains at most 48 results per strategy. Our choice of that window is exploratory. [Online decision trees with active feature acquisition](https://ijcai.org/proceedings/2023/463) provide related work. Here the learner selects among already defined policies and leaves their internal splits fixed.

In 100 seeded runs of 1,200 decisions each, two one-unit sensors had error rates of 5% and 35%. In the changing condition the rates exchanged halfway through. In the control they stayed fixed. The same underlying draws were used for all three policies. Errors cost 20.

| Condition | Frozen total | Cumulative total | Recent total | Runs where recent beat frozen |
|---|---:|---:|---:|---:|
| Stationary | 240,220 | 261,900 | 261,900 | 0 / 100 |
| Changed halfway | 599,740 | 572,580 | 314,860 | 99 / 100 |

We repeated the comparison in archive file order using median and single-field trees capped at two or four reads. The frozen policy won on both archives. The digit totals were 29,067 frozen, 30,108 cumulative and 31,752 recent. The phone totals were 27,549, 28,017 and 28,905 respectively. The archive order is an offline sequence with immediate labels, without evidence of a real-time change in instrument quality. Exploration has a cost even when every individual update is correct. Nothing automatically retrains the CLI.

## 7. Transfer across different tasks

[Executable experiments](transfer.py) · [Settings, answers and costs](transfer.json)

**Software.** We gave the planner seven alternative integer models of rounding to whole numbers and the ability to probe tenths from −1.9 to 1.9. The resulting plan was executed against the corresponding modes of Python's `decimal` library. A separate check matched every model to the library over all 273 setting and mode pairs. It took 20 actual calls across seven modes to identify all seven correctly, or 2.857 per mode under equal weights. The best nonadaptive subset needed four calls per mode. Those verification and search costs are excluded from the 20 calls. Restricting the experiment to nonnegative numbers made floor indistinguishable from rounding toward zero and ceiling indistinguishable from rounding away.

**Language.** For “Every editor checked a file”, the planner generated an example in which one editor checked file B and the other checked file A. Each editor checked something, yet no file was checked by everyone. Two of 16 possible two-by-two assignment tables separated the readings. With three editors and three files, 174 of 512 did. Direct enumeration with ordinary existential and universal tests matched the expression evaluator. No new reader responses were collected.

**Forecasting.** Across all 27 trajectories of the toy quadratic family, the plan predicted every target exactly with one new measurement when starting without prior measurements. Coarsening the readings to multiples of three produced eight errors. Multiples of nine produced 18 errors. The simulator evaluated the polynomials in a different form from the generator. This establishes finite behaviour under limited resolution and says nothing about which law describes a physical system.

The exact planner reused its search across these domains. A person still specified the meanings, controls, measurement functions or grammar. The numeric learner is a second method and requires labelled rows. Neither learns arbitrary natural-language intent from a sentence alone.

## Reproduce

From a source checkout, the standard-library run regenerates the six files `robust`, `blind`, `bounds`, `transfer`, `learning` and `lookahead`. It checks the internal arithmetic of the four archive-dependent files. It does not refit them.

```sh
python3 -B -m research.round6.run
python3 -B -m unittest discover -s tests -v
```

To repeat all ten results from source, use Python 3.12 and the reference NumPy version. The download step obtains two public ZIPs. Choose an external cache so the sources are never added to Git.

```sh
python3.12 -m venv .venv
. .venv/bin/activate
python -m pip install numpy==2.3.5
cache="$(mktemp -d)"
python -B -m research.round6.sources "$cache"
python -B -m research.round6.run --raw "$cache"
python -B -m unittest discover -s tests -v
(cd research/round4/replay && python -B -m unittest -q)
```

The runner compares sorted JSON byte for byte. Floating thresholds can differ on other NumPy builds. Check decisions and costs as well as cut values before interpreting any difference. `--only NAME` isolates a result and `--write` deliberately replaces the selected results. Names for archive-dependent results are `field`, `selection`, `units` and `online`. See the [pinned phone manifest](../round3/sources.json) and [digit pin](sources.py). The code publishes fitted trees and aggregate results. Raw recordings and writer or subject identifiers stay outside the release.

**Attribution.** The digit dataset by E. Alpaydin and F. Alimoglu and the phone dataset by J. Reyes-Ortiz, D. Anguita, A. Ghio, L. Oneto and X. Parra are available under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). We derived measurement summaries, questions and error and read counts as described above. The software is under the repository's MIT licence.

## Verification and limits

[Tests](../../tests/test_discovery.py) enumerate the CLI options, compare generated questions with the earlier solver on 30 further cases and check malformed input, unknown readings, signed rounding, remaining budgets, free settings, withheld targets and export back into `observe`. The package was built and installed outside the checkout. All nine guide commands and the Python example ran against that installation. All four numeric records were also regenerated from pinned data. Earlier archive tests use their own optional caches.

One test incorrectly assumed a ban on mixed-unit expressions would prevent a tree from fitting a small sample. Several single-field questions still worked. The corrected test checks the permitted expression family and holds depth to one when measuring the benefit of combining fields. No customer deployment or field trial assessed these tools.

The next useful test is to freeze a measurement policy and its competing alternatives before seeing a new dataset, then measure their true acquisition costs. The results above already show that the preferred question can change with the units, cost model, available hypotheses and reliability of the measuring process.
