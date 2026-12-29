# The cost of changing a decision

The cheapest observation can be worth buying on its own, useful only in combination, or a waste of money. We tested a planner that finds both the lowest price at which an answer could overturn a decision and the best way to spend a limited budget.

* **Some useful observations cannot change the decision alone.** In 136 of 256 equally priced three-bit problems, the selected optimal first test had no answer that could overturn the current choice on its own.
* **The cheapest reason to switch can still cost too much.** When the three prices were 1, 2 and 4, stopping was optimal in 200 of 254 problems with a possible switch.
* **A plan can win on its training distribution and lose on new cases.** On held-out phone measurements at a mistake cost of 20, looking ahead cost 12.34 per window. A one-step rule cost 11.87. At a mistake cost of 50, looking ahead narrowly won.

[Run the planner](../../docs/OBSERVE.md) · [Study plan](PLAN.md) · [Source](../../ambiguity_lab/observe.py) · [Tests](../../tests/test_observe.py)

## 1. What counts as a change

Let `b` be a probability distribution over the possible worlds. Each action has a loss in each world. For action `a`, write `L(b,a)` for its expected loss and `R(b)` for the smallest such loss. Given evidence `e` of positive probability, update the weights by Bayes' rule to obtain `b_e`. Evidence changes the decision if

```text
L(b_e, current) > R(b_e)
```

The strict inequality leaves ties alone. The diagnostic minimises the sum of observation prices over feasible answer combinations satisfying it. It reports one minimum with its probability and the size of the advantage. Nonnegative prices and fixed, one-use channels let the diagnostic search subsets in price order. Any useful path has a corresponding subset with the same likelihood and price. Conversely that subset can be queried in order on a path. An answer leaving the prior unchanged can be deleted from a minimum-length solution because its likelihood is constant on the remaining worlds.

For a purchasing decision, let `Q` contain the unused observations and `B` be the remaining budget. For each affordable question `q` with price `c(q)` compute

```text
buy(q) = c(q) + sum over answers y of P(y | b,q) V(b after y, Q without q, B - c(q))
V(b,Q,B) = min(R(b), minimum affordable buy(q))
```

The computation considers every possible first choice and then solves the smaller problem after each reply. With no affordable test, it stops. Equal expected totals favour lower expected spend, lower maximum spend, then the question name. The ceiling on any possible saving is the difference between current risk and the average loss with perfect information about the world.

Two additional searches minimise **expected spend** subject to a stopping condition. Certainty requires a shared optimum in every positive-weight world. Guaranteed change requires the incumbent to lose strictly at every leaf. A test is infeasible for either objective if any positive-probability branch cannot reach its condition. All objectives enforce a separate hard spending cap along every path.

These are finite decision problems related to [Javdani et al. on overlapping decision regions](https://proceedings.mlr.press/v33/javdani14.html) and [Golovin, Krause and Ray on noisy, cost-sensitive tests](https://papers.nips.cc/paper_files/paper/2010/hash/1e6e0a04d20f50967c64dac2d639a577-Abstract.html). This implementation compares possible, guaranteed and cost-effective changes within one explicit model. Its exact search is intended for small cases.

## 2. Exhaustive and independent checks

[Code](exact.py) · [Results](exact.json) · [Independent enumeration](reference.py)

We enumerated all 256 binary decisions on the eight three-bit inputs under each of three conditions. The wrong action cost 8. The skewed condition used weights `10,1,2,1,1,1,1,4` in binary input order. In each condition 254 decisions admitted a strict switch. Two constant functions never needed one.

| Input weights and test prices | No single test sufficed for a possible switch | Bought a test | Stopped despite a possible switch | Selected first test could not switch alone | Beat a fixed subset | Beat one-step selection |
|---|---:|---:|---:|---:|---:|---:|
| Equal, 1 / 1 / 1 | 144 | 206 | 48 | 136 | 192 | 200 |
| Equal, 1 / 2 / 4 | 144 | 54 | 200 | 2 | 0 | 2 |
| Skewed, 1 / 2 / 4 | 126 | 116 | 138 | 0 | 8 | 0 |

Counts in the two rightmost columns are strict improvements in expected total cost. A fixed subset buys every member before inspecting answers, including the possibility of buying nothing. One-step selection repeatedly buys the observation with highest positive immediate net value. On equally priced, uniformly weighted inputs, mean total cost fell from 2.90625 for stopping to 1.96875 for the adaptive plan. The one-step rule cost 2.4296875. These counts describe the enumerated truth tables only.

All 768 certainty costs matched the original deterministic solver. Separately, we generated 200 cases with two to five worlds, three actions, three observations, mixed deterministic and noisy replies, variable budgets and prices including zero. The independent check expands every complete string of answers, groups rows by observed replies and enumerates choices recursively. All **1,000** comparisons agreed on minimum switch price, best fixed total, optimal adaptive total, certainty spend and guaranteed-change spend, including infeasibility. In 35 of 37 cases admitting guaranteed change the supplied choice was already inferior. Tests also check 40 additional cases with three possible answers and fractional prices.

## 3. Where to look on an ambiguous grid

[Code](grids.py) · [Results and example grids](grids.json) · [Original definitions](../round4/finite.py)

We grouped every 4 by 4 binary grid by its unordered collection of 2 by 2 patches. Of 65,536 grids, 1,932 belonged to 670 groups in which the grids disagreed on a left-to-right crossing. Starting with the group known, the planner could inspect named cells and then predict the crossing. Each grid within a group had equal weight, an error cost 12, and constant or more expensive equivalent cell partitions were removed.

| Price and budget | Groups with possible change | Groups with certainty | Beat stopping | Beat fixed | Beat one-step | Beat cheapest informative first |
|---|---:|---:|---:|---:|---:|---:|
| Each cell 1, budget 3 | 670 | 670 | 668 | 40 | 26 | 163 |
| Row number 1 to 4, budget 5 | 670 | 668 | 662 | 72 | 62 | 132 |

Under unit prices, 624 groups could be settled with one cell, 44 needed two in the worst case and two needed three. The weighted mean total per grid was 1.115 with adaptive selection versus 4.820 for stopping. Under row prices it was 1.490 versus 4.820. The two minimum-evidence algorithms agreed for every group in both settings.

## 4. When the model is wrong or the search gets too large

[Stress tests](stress.py) · [Results](stress.json) · [Dependence and prior shifts](exact.json)

* **Shared sources.** Two 80% reliable reports were treated as independent given the true state. With 6 to 1 prior odds and both reports actually copies, this policy cost 44/7. Accounting for the common source cost 25/7. The extra 19/7 came from treating agreement as fresh information.
* **Calibration.** A plan trained with 5% meter error cost 1.5 at that rate. It cost 5.5 at 45% error. Stopping immediately cost 2.5.
* **Missing worlds.** Removing the faulty part from the [inspection case](../../examples/inspection.json) reduced the apparent loss of dispatch to zero. The same choice costs 10 under the full model. An unexpected failed bench test triggered an error. An incomplete model can also remain undetected when its predictions overlap real observations.
* **Changing prevalence.** A plan trained at 1% prevalence lost 4 extra units per decision at 50%. This example used a perfect check priced at 2 and a mistake cost of 12.

For the scaling check we gave the planner independent readings of an 80% reliable binary sensor, 3 to 1 prior odds and a mistake cost of 20. Each reading costs one. Tests with equal prices and identical answer distributions in **every** world can be consumed in name order. We keep each independent measurement available once. With this symmetry, counts of positive and negative results determine the posterior.

| Available readings | Diagnostic states, grouped | Diagnostic states, ungrouped | Full search states, grouped | Full search without grouping, cap 1,024 |
|---:|---:|---:|---:|---:|
| 4 | 3 | 9 | 15 | 48 |
| 12 | 3 | 25 | 91 | Limit reached |
| 64 | 3 | 129 | 2,145 | Limit reached |
| 256 | 3 | 513 | 33,153 | Limit reached |

The grouped full search used the default 50,000-state cap. The diagnostic found a one-unit switch in each case. The table counts visited states. Runtime depends on the cost of processing each state. Different response distributions can destroy the symmetry and make a much smaller instance intractable.

## 5. Replay on unfamiliar data

[Training and evaluation](transfer.py) · [Full scores](transfer.json) · [Aggregate inputs](counts.json) · [Source transforms](archives.py)

The planner learned a discrete distribution on one set, then followed its frozen decisions on another. Every reported total includes the observations actually requested plus the cost of mistakes. Prices are assigned units. These archives were used in earlier research, so these are exploratory replays. The comparison that buys only the tests in the cheapest example, and the breakdown by individual test, were added after the first transfer run.

### Phone measurements

The [UCI Human Activity Recognition Using Smartphones dataset](https://doi.org/10.24432/C54S4K) provided 7,352 training windows from 21 people and 2,947 test windows from nine other people. The task predicts one of six activities. Each 128-sample window was reduced to six bits indicating whether a value exceeded its training median. The three mean total acceleration components cost 1 each. The three standard deviations of angular velocity cost 2 each. These prices describe a feature acquisition experiment. They do not measure battery use or hardware sampling cost.

We added 1/32 of a training window to each of 384 feature and label combinations, 12 windows of prior mass in total. Eight test windows had a bit pattern absent from training. Windows from the same person can overlap, so window counts overstate how many independent observations we have.

| Mistake cost | Stop | Buy only the cheapest example's test | Best fixed set from training | One-step rule | Adaptive plan from training | Buy all |
|---:|---:|---:|---:|---:|---:|---:|
| 2 | 1.636 | 2.330 | 1.636 | 1.636 | 1.636 | 9.869 |
| 5 | 4.089 | 4.325 | 4.089 | 4.089 | 4.089 | 11.172 |
| 10 | 8.178 | 7.651 | 7.579 | 7.327 | 7.327 | 13.343 |
| 20 | 16.356 | 14.302 | 13.196 | 11.865 | 12.344 | 17.687 |
| 50 | 40.889 | 34.254 | 26.989 | 26.141 | 25.761 | 30.717 |
| 100 | 81.778 | 67.508 | 49.979 | 48.095 | 47.945 | 52.434 |

The lowest-priced example was `ax = 1`, with probability 1/2 under the fitted model and an observed frequency of 1,613/2,947. Three equally priced acceleration readings each had a fitted switch probability of 1/2. The tie broke alphabetically. Acting on the result of each single test produced different outcomes on the test set.

| Single observation | Price | Decisions changed | Errors corrected | Correct decisions spoiled | Total per window at mistake cost 20 |
|---|---:|---:|---:|---:|---:|
| Acceleration x | 1 | 1,613 | 450 | 0 | 14.302 |
| Acceleration y | 1 | 1,469 | 411 | 53 | 14.926 |
| Acceleration z | 1 | 1,265 | 334 | 49 | 15.421 |
| Gyroscope x | 2 | 1,552 | 496 | 29 | 15.186 |
| Gyroscope y | 2 | 1,536 | 496 | 46 | 15.302 |
| Gyroscope z | 2 | 2,947 | 968 | 537 | 15.431 |

A change can replace one wrong label with another. A diagnostic that rewards only the frequency of a switch would favour gyroscope z here. Its 537 spoiled decisions offset much of the benefit.

At mistake cost 20 the adaptive plan began with acceleration y. Relative to stopping it corrected 1,140 errors and spoiled 53 correct predictions. This left 1,323 errors versus 2,410 initially. The mean total was `(9,917 + 20 × 1,323) / 2,947`. The one-step rule spent 9,547 and made 1,271 errors. An exact optimum for the fitted model can lose on a different group of people.

### Predicting a fourth vote

[ChaosNLI](https://github.com/easonnie/ChaosNLI) supplies 100 archived labels per item, with 1,514 SNLI items and 1,599 matched MNLI items. Each question reveals one ballot for one unit. The target is another person's vote. Agreement on that vote provides no guarantee of semantic correctness.

We counted ordered draws of four distinct ballots without replacement within each item, pooling items with equal weight. The first three positions can be observed. The fourth is the target. The counts encode all possible draw orders from each panel, with 0, 1 and 2 standing for entailment, neutral and contradiction. The large masses in the JSON are combinatorial weights over 3,113 items. No new judgements were collected.

| Training → evaluation | Mistake cost | Stop | Buy one | Best fixed from training | One-step | Adaptive |
|---|---:|---:|---:|---:|---:|---:|
| SNLI → MNLI | 20 | 12.145 | 10.205 | 10.205 | 10.205 | 10.202 |
| MNLI → SNLI | 20 | 14.039 | 7.840 | 7.840 | 7.852 | 7.852 |
| SNLI → MNLI | 100 | 60.724 | 47.027 | 44.993 | 45.860 | 44.453 |
| MNLI → SNLI | 100 | 70.193 | 35.202 | 32.736 | 33.427 | 33.427 |

At cost 100 the adaptive plan beat the fitted fixed subset in one transfer direction and lost in the other. The full results include both directions for all six mistake prices, together with observation counts, mistakes and total spend.

## Reproduce

From the repository root with Python 3.9 or later, the default run compares all four result files byte for byte. The published aggregate counts suffice. The 256-reading stress test can take longer than the other cases.

```sh
python3 -B -m research.round5.run
python3 -B -m unittest discover -s tests -v
```

Use `--only exact`, `--only grids`, `--only stress` or `--only transfer` for one study. Use `--write` to deliberately replace the corresponding derived results. The package itself has no third-party runtime dependencies. The research modules run from a source checkout.

For an optional check against the original archives, use Python 3.12 and the [third series source pins](../round3/sources.json). This path requires NumPy and access to the two archive hosts. [Source notes](../round3/REPRODUCE.md) cover the mirror and checksum verification.

```sh
python3.12 -m venv .venv
. .venv/bin/activate
python -m pip install numpy==2.3.5
python -m research.round3.sources votes
python -m research.round3.sources motion
python -m research.round5.archives research/round3/cache > /tmp/observation-counts.json
diff -u research/round5/counts.json /tmp/observation-counts.json
AMBIGUITY_ROUND3=research/round3/cache python -B -m unittest discover -s tests -v
```

The UCI archive by Reyes-Ortiz, Anguita, Ghio, Oneto and Parra is distributed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). We transformed its sensor windows into thresholded feature and label counts. For ChaosNLI by Nie, Zhou and Bansal, we transformed vote histograms into joint draw counts. The repository includes aggregate counts, excluding source text, individual identifiers and sensor traces.

## Verification and remaining questions

The installed console command was exercised outside the checkout on all seven [usage examples](../../docs/OBSERVE.md). The tests inventory command options and exercise stdin, files, JSON, previous answers, prices, tied decisions, rejection of duplicate keys, limits, unreachable replies and recovery on a subsequent valid call. During development the command accepted explicit null evidence as an empty object and an early action-list conversion excluded noisy replies. Both cases were corrected. The repeated-sensor search also reached its work cap before symmetry reduction. Default outputs reproduced on Python 3.9 and 3.12. We have no deployment, prospective intervention, customer outcome or independent user review to report.

Three questions remain open. How well do these prices match the true cost of acquiring evidence in practice? How much should the planner discount unreliable estimates from small training sets? Can a cheaper bound identify when deeper search might change the first choice on large, asymmetric problems? Each can change a purchasing decision even if the finite calculation is correct.
