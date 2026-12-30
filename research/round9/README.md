# Learning and replacing the procedure that constructs a model

**The system learned new ways to decide which observations belong in the same state.** It tested each proposed procedure on other tasks, used the winner to build a fresh graph and restored an earlier method when the task changed. It could also turn a graph learned on one task into a new instruction for constructing models on another.

The strongest test used observations of a calendar and a file cursor. A search given both learned operations selected the relevant one in each of two deliberately related task families. The resulting graphs agreed with independent finite-state specifications for all input lengths on eight five-symbol interfaces. A separate panel of eight ordinary Python behaviours kept the simpler incumbent every time.

[Run the example](../../docs/REBUILD.md) · [Study plan and changes](PLAN.md) · [595 comparison rows](results.csv) · [Reproduce](#reproduce)

## What actually changed

Suppose two histories have the same last response. Should they be remembered as one state? If tomorrow's response depends on how many advances have occurred, merging them can erase the very difference needed for prediction.

The system searches for a program that assigns a key to every history in a table of observations. Histories with identical keys can share a state only if their labels and known successor keys agree. Every retained state must have a transition for every symbol. The program that makes the keys is the **builder**. The resulting table of states, transitions and labels is the **model**. Prediction uses that table alone.

One learned builder produced these two keys.

| Program found by the search | Information retained |
|---|---|
| `input → length → mod2` | Whether the next position is active or idle |
| `roles → even → fold0` | Which symbols change the starting reply, followed by the state reached in a learned operation after processing alternating flags |

The second operation came from a different task. Its seven transition rows were learned from advancing or holding a date and observing the weekday. We removed the weekday labels and allowed the search to run the transitions on an intermediate sequence of zero and nonzero values. A different donor used an in-memory file with two actions, rewind and read one byte. It produced a six-state operation that stops advancing at the end and resets on rewind. No operation named after either target was supplied to the search.

The [portable example](../../examples/builder.json) lets the old and new procedures build models from identical target evidence. Both have 14 states. The shortest disagreement is `1010101010101`. The old model predicts 0. The new one predicts 1. The latter correctly recognises the seventh advance.

### What humans supplied

We supplied prefix tables, reset semantics, the use of deterministic state graphs, a finite vocabulary of operations, the ability to compose and pair pipelines and the ability to execute learned transitions. We chose the experiments, budgets, objectives and promotion criteria. The learner discovered programs within those bounds, including reusable subsequences and stateful instructions whose transition tables came from observations. It did not change its interpreter, reward function or Python source.

Related work includes [DreamCoder](https://arxiv.org/abs/2006.08381) on learning reusable programming abstractions and [AutoML-Zero](https://proceedings.mlr.press/v119/real20a.html) on searching over learning algorithms. Here the unit under test is a procedure for constructing a finite predictive graph. Neither paper supplies results for this implementation.

## How replacement works

1. Generate columns from raw histories, histories of output values, or token roles inferred from singleton responses. Compose transformations and try single columns and joined pairs. Counterexamples prune proposals that still conflate histories with different labels. A constant state number has no semantic significance.
2. Reject contradictory or incomplete quotients. Rank the remaining proposals by total states on discovery tables and then by description size and deterministic tie rules. Only a finished proposal reaches the separate gate.
3. On each promotion task, build fresh graphs using the incumbent and challenger with the same evidence. Require complete, consistent challenger graphs and fewer errors on at least one task without losing on any. Keep the incumbent on ties. Only exact gate successes enter the reusable library.
4. Store both the new state and the previous state as data. On a new interface the system can restore earlier procedures, or compare two complete graphs and ask for their shortest distinguishing continuation. A reply contradicting both withholds the choice.

The search is bounded. Failure to find a builder says nothing about larger programs. Promotion checks influence adoption and supply no independent estimate of subsequent performance. The [recorded pipeline](chain.json) contains both snapshots at each step. A fresh process can restore them from JSON.

[Graph construction](../../ambiguity_lab/builders.py) · [Search](../../ambiguity_lab/synthesis.py) · [Replacement](../../ambiguity_lab/replacement.py) · [Continuing learner](../../ambiguity_lab/workshop.py)

## The experiments

### 1. Constructing new procedures

[Discovery and gate results](discovery.json) · [Implementation](discovery.py)

Three development families expose whether a count is divisible by three. The events are marked tokens, marked tokens at alternating positions and starts of marked runs. These families were explored before the freeze. The initial search sees binary examples. Promotion uses a different alphabet, new labels and two panels of 128 checks each.

| Family | Greedy errors | Proposed errors | Decision |
|---|---:|---:|---|
| Count | 0 | 0 | Keep greedy |
| Alternating positions | 68 | 0 | Replace |
| Runs | 16 | 0 | Replace |

The first two successful procedures shared the sequence `nonzero → length → mod3`. The learner made this and two shorter fragments available as single search instructions. On runs, the restricted search without reuse found no total program. The same search with learned instructions found one in 3,101 attempted partitions. Reversing the instructions, allowing just one branch or applying either parent directly failed. A larger ordinary search also succeeded, examining 106,182 partitions and producing a smaller graph. The learned instruction reduced the search needed to reach a solution under these budgets. It did not guarantee the cheapest deployed model.

The discovery and promotion panels used 4,366 supplied observations across these three families. Training labels are shared across competing searches. Attempt counts include candidates pruned before graph construction. The JSON distinguishes those from evaluated graphs and rows transformed.

### 2. Frozen builders on wider alphabets

[Transfer results](transfer.json) · [Independent implementation](transfer.py)

We committed the selected procedures in [a6b556a](https://github.com/45ck/ambiguity-lab/commit/a6b556a) before scoring four new four-symbol role assignments per family. Each task used 512 longer words. The same examples went to the fixed builders and synthesized procedures.

| Misses out of 2,048 per family | Greedy | Series seven active learner | Selected procedure |
|---|---:|---:|---:|
| Count | 0 | 0 | 0 |
| Alternating positions | 797 | 635 | 0 |
| Runs | 473 | 643 | 0 |

Removing the count family leaves 1,270 greedy errors and zero selected errors on 4,096 predictions. Removing alternating positions, the largest contributor, leaves 473 greedy errors and zero selected errors. There are only three underlying tasks. The four encodings share structure. These figures measure longer-sequence transfer, not population accuracy.

The earlier active learner could read only the nonempty support and often used fewer observations. The [CSV](results.csv) reports its actual calls. Deleting a component of the selected procedure or reversing operations often prevented any prediction. In the alternating and runs cases each ablation withheld all 2,048 answers per family. These are missing predictions, not confidently wrong answers.

For a reversal test we constructed an alternative continuation using the greedy graph. It matched every starting response. A shortest extra word of length six or seven separated the graphs in the eight nontrivial cases. The answer retained the learned method on ordinary continuations and restored the incumbent on all eight adversarial continuations. This control deliberately makes the incumbent correct.

### 3. Letting the new builder choose what to observe

[Representative experiments](active.json) · [Acquisition code](../../ambiguity_lab/active_builder.py)

The first transfer used every prefix through a fixed depth. A follow-up visits each predicted state once and asks about each possible next symbol. The empty history costs one reading. A completed graph with `n` states and `k` symbols costs `1 + nk` construction calls. This bound assumes the proposed equivalences are right.

| Four-input replay, calls per case | Whole table | Representative queries | Plus a one-step audit |
|---|---:|---:|---:|
| Count | 341 | 13 | 53 |
| Alternating positions | 1,365 | 25 | 101 |
| Runs | 5,461 | 53 | 213 |

The count row uses the validated alternative even though it tied. All three proposals preserved the correct ordinary predictions in this replay. The one-step audit detected the misleading equivalences on the eight adversarial cases and withheld the graphs. It did not repair them.

On nine fresh five-input cases, 384 representative measurements were sufficient for zero errors on 4,608 longer predictions. When the true response was changed at length thirteen, **every one of those predictions was wrong**, even after two-step audits. No audit reached the change. Acquisition savings exclude discovery, promotion and independent checks.

### 4. Continuing, restoring and paying for verification

[Continuing learner](chain.json) · [Experiment](chain.py)

The learner moved through count, alternating positions, runs and count. It kept greedy, adopted the first synthesized partition, replaced it with a new one, and restored greedy. Each transition round-tripped through JSON.

For a second kind of replacement, require identical output behaviour on each pair of promotion graphs and a strict reduction in construction queries. The smaller runs graph passed. On three new six-input tasks this reduced representative calls from 115 to 37 per case. Four independent checks raised that to 41. All three methods made zero errors on the 1,536 stable predictions.

The first independent long check caught the imposed change at length thirteen and withheld all three affected graphs. A change at twenty-three still escaped, producing 1,536 wrong answers. A change conditional on a specific two-token prefix escaped too, producing 43 errors. Checks must cover conditions relevant to use. Merely adding four checks is no guarantee.

### 5–6. Extending the search with learned state machines

[Learned operators and removals](folds.json) · [Frozen deployment](proof.json) · [Reference machines](proof.py)

The two donor tables used 150 observations together. Each subsequent construction used 150 discovery labels and 696 supplied promotion labels. The targets hide the current state and use only alternate positions. We deliberately constructed them to share an underlying operation with a donor. This is a transfer test with an available mechanism, not evidence that the learner discovered a natural relation between calendars and files.

| Available operations | Periodic target | Reset and stop target |
|---|---|---|
| Both learned tables | Found a builder | Found a builder |
| Calendar alone | Found a builder | No complete fit |
| File alone | No complete fit | Found a builder |
| No learned tables, damaged tables or one branch | No complete fit | No complete fit |
| Larger search without tables | No complete fit in 108,419 attempts | No complete fit in 107,101 attempts |

After the [operator freeze](https://github.com/45ck/ambiguity-lab/commit/f9a015f), each target received four new five-input encodings. The incumbent missed 244 periodic and 523 reset predictions out of 2,048 per family. The new procedure made zero errors. Removing either family still leaves an improvement. Changing one transition in each selected donor prevented a complete fit. Renumbering internal states left predictions intact.

**Exact result within the specified model.** Start the fitted graph and reference at their initial states. Visit each reachable state pair, compare the outputs, and enqueue successor pairs for every possible input. Every input word ends in one such pair by induction on length. Equal outputs at every reachable pair therefore imply agreement for every finite word. This held on all eight interfaces for both table-based and representative acquisition. The proof concerns those graphs and reference functions. The public prediction API separately limits individual query lengths to 128.

Representative acquisition used 71 or 61 observations per target instead of 1,056 for the supplied sparse table. Across eight deployments this is 528 versus 8,448. Adding the entire 1,842-label donor, discovery and promotion cost to representative acquisition gives 2,370 calls. This accounting compares labelled readings only. It omits software design, search time, maintenance, evaluator construction and final verification. No human-time or financial saving was measured.

### 7. What solved the earlier XML failure

[Scope census](scope.json) · [Earlier experiment](../round8/README.md#how-a-third-representation-emerged)

The previous uniform grammar made 98 false rejections when a two-child limit applied only to the outermost element. We supplied an adapter that probes how many children are accepted at different depths. It infers the atom and wrapper from the existing examples. A learned graph can now control a nested grammar. A plain greedy graph can also use that information.

After excluding the union of new observations, the uniform grammar missed 93 of 88,514 words. Both depth methods missed zero. The revised procedure needed 31 distinct additional measurements beyond the 63 starting examples, including the two original queries. The simple controller won the tie. **Measuring depth explained the improvement here.** Synthesis added no demonstrated benefit on this case. A sibling-dependent limit still caused 71 errors, and a hidden late change caused 35 errors on deeper chains.

### 8–9. An ordinary software control

[Uniform inputs](software.json) · [Matched inputs](matched.json)

We tested identifier, title, uppercase and numeric checks, integer conversion, CSV parsing, shell-style word splitting and JSON parsing. No generated procedure displaced the greedy learner. Three tied, three were incomplete or inconsistent, and two searches returned no proposal. Skipping synthesis would have produced the same selected graphs.

The greedy learner passed 4,096 random inputs. Four tasks had no accepted examples and another had one. We kept those results and challenged the frozen choices with 128 accepted inputs and 128 single-token rejections per task. The retained learner missed **102 of the 128 valid JSON words**. It made zero errors on the other seven panels. A gate can preserve a deficient model when all available challengers fail.

### 10. When skipping work cost more

[Search economy](bypass.json) · [Bypass experiment](bypass.py)

Run the same four stages with or without skipping search when the best existing procedure is already exact on the promotion tasks.

| Policy | Partitions attempted | Rows transformed | Graph builds attempted | Later misses |
|---|---:|---:|---:|---:|
| Full search available, retain tied discoveries | 83,067 | 2,265,968 | 11,092 | 0 |
| Full search available, skip exact cases | 183,577 | 3,847,334 | 15,178 | 0 |
| Restricted search only, retain ties | 8,013 | 804,030 | 3,353 | 363 |
| Restricted search only, skip exact cases | 4,053 | 577,606 | 1,763 | 363 |

Skipping the first search saved 1,980 attempts. It also removed a building block from the third search, which then needed 108,291 attempts instead of 3,101. Under the small budget the second builder never appeared, so the earlier investment could not combine with it. Both policies had the same errors there. The last stage repeats count, so the four stages are not independent samples.

Use `skip_if_exact=True` for isolated work where the incumbent already passes meaningful checks. Keep searching when related tasks are expected and the next search can actually use the accumulated instructions. The table counts synthesis operations, excluding comparison overhead. It provides no elapsed-time guarantee.

## Reproduce

Run in the project root on Python 3.9 or newer. No network, third-party solver, private records or human pilot is needed for these ten studies.

```sh
python3 -m research.round9.run
python3 -m research.round9.run --study proof
python3 -m research.round9.run --emit chain
python3 -m research.round9.table
python3 -m research.round9.example
python3 -m unittest discover -s tests
```

The [runner](run.py) recomputes each result and compares the decoded data with its committed JSON. Dependent studies use the frozen upstream records, so rerun the whole sequence after changing any earlier stage. The CSV reports arm-level performance. Its numeric fixed method IDs follow the list in [transfer.json](transfer.json). `loss` counts wrong and unavailable predictions. A blank observation count means that the export omits the cost. Scope prices on the uniform rows refer to the original learner before collecting depth measurements. The scope selector has to buy those measurements even when it retains the original learner. The report keeps generated controls, ordinary interfaces and post hoc repairs separate.

### Command checks

The offline [command tests](../../tests/test_rebuild.py) enumerate the argument parser, replay the documented donor example from a file and stdin, compare the greedy and learned predictions, inspect the shortest disagreement, and test invalid inputs. The other builder tests cover unavailable predictions, real zero values, labelled conflicts, restarts, audit exhaustion and the decision to bypass search. The scope adapter initially rejected long evidence and the ordinary random panel hid invalid generalisation. Both have regression coverage or a retained follow-up. There is no remote service, persistent account or automatic installation step. The caller keeps the previous JSON state for recovery. No user trial, staff time, service reliability or customer outcome was measured.
