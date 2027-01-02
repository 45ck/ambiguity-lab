# Ambiguity Lab

**Which question would change the answer?** An open research project about the difference between identifying what someone meant and knowing enough to respond well.

A long video earned 1,600 watch hours. A Short earned 90,000 views. Which did better? If watch time matters, one question may settle the ranking. If views matter, the release date and whether Shorts count can change the winner. A different month can make the same question unnecessary.

[Explore the examples](docs/explorer.html) by opening the downloaded HTML file in a browser. It runs locally. The first example changes the context of a single mark. The second lets you change the evidence, generate a controlled English instruction and see every remaining reading.

## What we learned

**Start with the choice that could change.** If every plausible reading permits the same action, you can choose it while the meaning is still uncertain. If one reading leaves no workable action, a perfect explanation of that reading still leaves you stuck. In between, it can be worth buying one observation. Its value depends on what you would do with each possible result and how much a mistake costs.

### What we observed in the world

| Question | Evidence | Practical consequence |
|---|---|---|
| How many fresh observations did we get? | A [ten-minute laptop battery trace](research/round3/sensor.json) contained 121 polls but only 12 distinct update timestamps. A 30-second schedule caught all 12 at one starting offset and only 10 at others. | Count updates at the source. Repeated reads can return the same report. This one trace tells us about the operating system's output, not the battery's internal sampling rate. |
| Can a few readers tell us where to look? | In [311,300 archived votes](research/round3/humans.json), when three readers disagreed, two further votes differed 41.27% of the time on SNLI, against 34.20% on randomly chosen items. On MNLI the figures were 48.78% and 46.03%. | Disagreement can help direct scarce review time. Its usefulness varied by collection. A split vote alone cannot tell us why readers differed or who was right. |
| Does rewriting help? | In a [replay of 542 AmbiEnt rows](research/round2/README.md#2-language), selecting rewrites after three votes split gave 75.27% agreement among the remaining votes. Random selection at the same rate gave 72.92% in expectation. On 186 rows at least one rewrite reduced agreement. | Review the specific rewrite. Readers can also agree on the wrong answer. The replay used existing rewrites and did not measure the time needed to produce them. |
| Does an extra sensor help? | On [2,947 phone activity windows from nine held-out people](research/round3/README.md#3-physical-measurements), adding rotation to acceleration fixed 85 errors and introduced 237. Keeping every sixteenth sample reversed the balance to 181 fixes and 127 new errors. | Count errors introduced alongside errors fixed. These overlapping windows test one classifier and two ways to read the same recordings. |
| Is a longer plan worth it? | On [the same phone data](research/round5/transfer.json), a one-step policy cost 11.865 units per window versus 12.344 for the full plan at 20 units per mistake. At 50 units the full plan won, 25.761 against 26.141. | State the cost of mistakes and test the plan on new people. Prices here were assigned for the experiment. The two phone results share data. |

These voting results come from replaying archived responses. No new participants took part. See the [vote calculation](research/round3/votes.py) and [measurement methods](research/round3/README.md) for sampling assumptions.

### What the controlled experiments establish

- **Agreement in pairs can hide a conflict.** In [three briefs](examples/overlap.json), each pair shares an acceptable draft. No draft satisfies all three. To decide whether you can stop asking, intersect the acceptable choices across **all** readings that still look alike.
- **The cheapest answer that could change your mind can be a poor buy.** In [the inspection example](examples/inspection.json), a one-unit screen changes the action on a result with 14% probability. A four-unit test has lower expected total cost when affordable. Across [all 256 binary decisions on three fair bits](research/round5/README.md#2-exhaustive-and-independent-checks), 254 allowed a change. With tests priced at 1, 2 and 4 and mistakes priced at 8, stopping immediately was optimal in **200 of those 254**.
- **An impressive score can come from the question format.** A [template-only control](research/round2/README.md#2-language) got all 4,692 archived true/false probes right without using the sentences. Each template had a fixed answer in those files. A useful new test should make the same wording require opposite answers.
- **A better way to search can be lost on the next round.** On [120 fresh synthetic tasks](research/round10/README.md), the original order solved 18, the first learned order solved 55 and the final recursive order solved 48. The first learned order also did less work than the final one. These tasks share generators. They give a reason to keep earlier versions for comparison.

## What to do next

**First, test whether asking one well-chosen question prevents more mistakes than it creates.** The archive shows where readers disagree. The open question is whether directing that effort to the right cases improves decisions enough to cover its cost.

1. Collect fresh cases with independently checkable outcomes. Before looking at results, record which actions count as correct, the time budget and the price of an error. Include cases where every reading permits the same action and cases where none of the available actions works.
2. Compare acting immediately, asking at random at the same rate, and selecting a question by its expected reduction in loss. Hold out whole authors or task families. Keep an untouched final set after choosing the policy.
3. Report errors fixed, new errors, unanswered cases and time spent per case. Keep the simpler approach if the benefit disappears after charging for questions or removing the largest family. Show where changing the cost of an error changes the winner.

For a computational starting point, [try one decision](docs/OBSERVE.md) and [compare the policies](research/round5/README.md). For a prospective study, adapt the [protocol](research/PROTOCOL.md) before collecting responses. For work on recursive search, compare each successor with the **best earlier version** on fresh workloads and include the cost of finding it in the [accounting](research/round10/accounting.json).

## Explore the ten research series

[1 · Decisions](research/FINDINGS.md) · [2 · Language](research/round2/README.md) · [3 · Measurements](research/round3/README.md) · [4 · 128 ideas](research/round4/README.md) · [5 · Costs](research/round5/README.md) · [6 · New questions](research/round6/README.md) · [7 · Hidden state](research/round7/README.md) · [8 · New languages](research/round8/README.md) · [9 · New builders](research/round9/README.md) · [10 · Recursive search](research/round10/README.md)

## Learn when to change the search

Two programs fit every example up to four bits. At five bits one remembers the whole sequence and the other starts over. The learner invents a growing memory, tests the difference and uses its new instruction in a larger program.

```sh
python3 -m ambiguity_lab evolve examples/loop.json --baseline --predict 10101
python3 -m ambiguity_lab evolve examples/loop.json --predict 10101
```

The learner can also change how it searches for the next search order. On 120 fresh tasks the original order solved 18, the first learned order solved 55 and the final recursive order solved 48. The [study](research/round10/README.md) shows when another round earned back its cost and why keeping the earlier order often won.

[Retrain from scratch](docs/EVOLVE.md#watch-a-search-retrain-and-solve-a-new-task) · [Run your own cases](docs/EVOLVE.md) · [Compare outcomes](research/round10/results.csv) · [Reproduce the experiments](research/round10/README.md#reproduce)

## Learn a better way to build a model

Two 14-state models give opposite answers on the same input. The new learner observes how a calendar changes, turns its transitions into an operation and combines that operation with another rule. It tests the resulting procedure on separate tasks before using it to build a model on a new alphabet.

```sh
python3 -m ambiguity_lab rebuild examples/builder.json --baseline --predict '[1,0,1,0,1,0,1,0,1,0,1,0,1]'
python3 -m ambiguity_lab rebuild examples/builder.json --predict '[1,0,1,0,1,0,1,0,1,0,1,0,1]'
```

The first answer is 0. The second is 1, the correct answer after seven advances. Across eight ordinary software tasks the learner kept the existing procedure every time. The [report](research/round9/README.md) shows where the extra search helps, how a skipped search affects later work, and why passing every check can still hide an error.

[Use your own observations](docs/REBUILD.md) · [Compare results](research/round9/results.csv) · [Study plan](research/round9/PLAN.md)

## Invent a language and an experiment

Two explanations accept exactly the same short examples. One copies a string. The other reverses it. The learner constructs both programs, then invents an experiment on which they disagree.

```sh
python3 -m ambiguity_lab invent examples/unknown-language.json --predict '[0,1,0,1,2,0,1,0,1]'
python3 -m research.round8.demo collapse_spaces
python3 -m research.round8.twins
```

In the second example the system tries its own rules against live software. An experiment with two spaces between letters exposes a missing rule. In another study, using learned edits to propose the next experiments took 1,616 additional queries across 28 runs. Trying the unchanged input first took 3,404 for the same final prediction score.

The third example starts with two parsers that agree on all 63 known inputs. A single four-token question leads the system to keep its original grammar for XML and split categories for JSON. An artificial limit of two children defeats that decision. The [follow-up](research/round8/README.md#how-a-third-representation-emerged) shows how the learner builds and tests intermediate grammars.

[Try a local evaluator](docs/INVENT.md) · [Read the full study](research/round8/README.md) · [Compare results by interface](research/round8/results.csv)

## Discover a missing variable

A fresh file returns the same byte four times. On the fifth read the prediction fails. Give the learner only control numbers and the last output from each experiment. It discovers five distinguishable histories and generates tests that separate them.

```sh
python3 -m ambiguity_lab explore reader --predict 00000 --check
python3 -m ambiguity_lab explore groups --policy revised --compare
```

The second command shows why more detail can hurt. A nine-state model missed 128 of 417 longer sequences. Checking earlier explanations recovered a simpler one that missed 19.

[Try 13 systems or connect a local evaluator](docs/EXPLORE.md) · [Read the discovery experiments](research/round7/README.md) · [See the two runtime behaviours](research/round7/profiles.py)

## Discover an experiment when no one supplied a list of questions

Suppose an instrument returned 1 at setting 0 and 3 at setting 1. You need its output at 6, but you cannot measure there. Which setting should you try?

```sh
python3 -m ambiguity_lab discover examples/forecast.json --given '[{"at":{"x":0},"reading":1},{"at":{"x":1},"reading":3}]'
```

Three formulas in the specified family still fit. The program generates an experiment at **2**. A reading of 5 predicts 13 at the target, 7 predicts 43, and 9 predicts 73. No one specified those questions or answers. The formula family and feasible range are explicit inputs.

* [Design a probe, challenge a model or learn numeric questions](docs/DISCOVERY.md)
* [Read the seven studies](research/round6/README.md) covering generated questions, uncertain priors, missing explanations, search cost, real measurements, feedback and transfer.
* [Try a sentence](examples/scope-probe.json) or [inspect the questions learned on handwriting and motion data](research/round6/field.json).

## Find the cheapest observation that could change a decision

```sh
python3 -m ambiguity_lab observe examples/inspection.json --compare
```

A one-unit screen can change the decision from dispatch to rework. The result that does it occurs 14% of the time in [this model](examples/inspection.json). A four-unit bench test has the lowest expected total cost. With just one unit to spend, the screen becomes the best choice.

The `observe` command prices individual answers and combinations, reports when a switch is guaranteed, and recommends a next observation or a stopping action. Supply possible situations, losses, prices and how reliable each observation is. The command runs locally with Python 3.9+.

[Use your own case](docs/OBSERVE.md) · [Check the experiments](research/round5/README.md) · [See a case that needs two answers](examples/paired.json)

## 128 studies of ambiguity

[Browse the fourth series](research/round4/README.md) or [jump to the results by idea](research/round4/INDEX.md). Every proposal has a computational check. Thirty-one are preliminary tests of materials for future reader studies. No new human participants were enrolled.

* **When does new evidence change a vote?** Across 84 matched comparisons per model, a ninth informed vote never made the panel correct under both opposing criteria. Even a perfect ninth vote could do so in only eight comparisons.
* **What can a local view hide?** Among 65,536 four-by-four grids, 670 groups shared the same local patches but disagreed about a crossing path. In 624 groups one carefully chosen cell settled the question.
* **Which readings get missed?** On 155 of 542 archived AmbiEnt rows, nine votes together missed at least one label in the reference interpretations.

Run `python3 -B -m research.round4.run` from a checkout to verify the scores offline. [Full reproduction instructions](research/round4/REPRODUCE.md) include the source data, model and timing procedures.

## Fresh model runs, human judgements and sensor measurements

[The third series](research/round3/README.md) tests what changes when we leave a perfect-answer simulator.

* Changing answer order changed the selected meaning on 55 of 56 ordinary FLAN-T5 Small cases and all 56 Base cases. The effect of longer instructions differed between models.
* In 311,300 archived human judgements, an initial disagreement helped identify items likely to divide two other readers. A [prospective pilot](research/round3/PILOT.md) is ready for evaluation with new participants. Only its scripted rehearsal has run.
* A live ten-minute battery trace contained 12 updates in 121 polls. Joining recorded phone sensors helped at one sampling rate and hurt at another.

[Reproduce the scores offline](research/round3/REPRODUCE.md) or run `python3 -m research.round3.compare` from the checkout. Downloading weights is optional.

## Results across seven research directions

[Read the second series](research/round2/README.md) for the experiments, counterexamples and remaining questions. The project now includes seven offline studies and reanalyses of AmbiEnt, Learning to Ask and HANNA.

* **Where to rewrite.** In a replay of 542 annotation rows, rewriting when three votes disagreed produced 75.27% agreement on the other votes. Random selection at the same rewrite rate gave 72.92% in expectation. This measures agreement and can reward a shared mistake.
* **When to ask.** On 50 archived requests with missing information, one tool agent succeeded on 25 with the clarification method and 13 without it. Recorded steps rose from 132 to 187.
* **When to change the observation.** Two frequencies gave the same signs at every original sample time. Measuring at a different time resolved the ambiguity in the noiseless model.

From a checkout, run `python3 -m research.round2.run` for all seven offline experiments. See [public input pins and reproduction instructions](research/round2/README.md#reproduce) to repeat the archival analysis.

## Try it in a minute

Python 3.9 or newer. The exact solvers run with the standard library. Learning numeric questions with `induce` uses optional NumPy. No keys, account, model or installation required.

```sh
git clone https://github.com/45ck/ambiguity-lab.git
cd ambiguity-lab
python3 -m ambiguity_lab rank examples/video.txt --fixed
python3 -m ambiguity_lab rank examples/video.txt --given '{"Rank by":"June watch hours"}'
python3 -m ambiguity_lab scope
```

The first command starts with eight interpretations. The second leaves four of them open and still resolves the requested title to **Night Train**. The last command finds a scene where every reviewer read some paper yet no single paper was read by everyone.

## First series

When should the next question depend on the previous answer? We computed minimum expected question counts for every binary decision on three and four independent fair bits. Each question reveals one bit at unit cost. Every policy must get every answer right.

| Task family | Functions | Adaptive order beats a fixed order with early stopping | Adaptive order still wins when the fixed order can skip irrelevant questions |
|---|---:|---:|---:|
| Three bits | 256 | 24 | 0 |
| Four bits | 65,536 | 35,416 | 13,792 |

In each of those 13,792 four-bit cases the gain over the stronger baseline was exactly **one quarter of a question on average**. The result is exhaustive for these finite models. [Unequal probabilities change the three-bit result](research/round2/README.md#3-clarification). It makes no prediction about the proportion of real conversations that would benefit.

[Read the calculation, independent check and limits](research/FINDINGS.md) or [inspect the machine-readable results](research/results.json).

## Use your own case

List plausible interpretations, the answers each would give to available questions and all outputs acceptable under each interpretation. An output can be a report, a classification or a permitted next step. Keep all relevant exceptions. The planner only returns labels.

```sh
python3 -m ambiguity_lab solve examples/fieldwork.json --json
python3 -m ambiguity_lab solve examples/fieldwork.json --policy worst
python3 -m ambiguity_lab solve examples/order-361.json --fixed
python3 -m ambiguity_lab solve examples/overlap.json
```

The final example intentionally exits with status 1. Every pair of briefs shares an acceptable draft, yet no draft works for all three. Even all available observations cannot separate them. The program shows the conflicting group instead of choosing a draft.

- [Case format, supported grammar and Python API](docs/USAGE.md)
- [What counts as ambiguity?](docs/MODEL.md)
- [Research programme and reading list](research/PROGRAMME.md)
- [Test a clarification strategy with people or agents](research/PROTOCOL.md)
- [Contribute a counterexample](CONTRIBUTING.md)

## Reproduce

```sh
python3 -m unittest discover -s tests -v
python3 -m ambiguity_lab studies > reproduced.json
diff -u research/results.json reproduced.json
```

An optional Node.js test checks the offline explorer against Python. All other tests run without Node. In a virtual environment, `python -m pip install .` adds the `ambiguity-lab` command using setuptools. A source checkout is sufficient for reproducing the studies.

## Scope

Ambiguity Lab is an exact reference tool for small, explicit cases. People supply the decision problem and either a model, a bounded space of programs or labelled training examples. An omitted reading, mistaken label or noisy answer can overturn the conclusion. The program cannot infer arbitrary intent from free text, confer authority or execute actions. The offline solver examples are synthetic. The second series separately analyses archived judgements. The research programme distinguishes computed results from hypotheses for future studies.

## Theories and assumptions

Full entries, with scope, evidence and what would refute each, are in [THEORIES.md](THEORIES.md).

- T-01: Shared-acceptable-action stop rule for error-free action by a decision maker whose observations leave several cases indistinguishable
- T-02: Expected-gain-over-price condition for buying one more observation before choosing an action, for an expected-cost decision maker
- T-03: Question-count advantage of answer-dependent ordering over the best fixed order that may skip irrelevant questions, for binary decisions on fair independent bits at equal price
- T-04: Failure of one-observation-at-a-time selection when observations are informative only in combination
- T-05: Loss of the advantage of exact multi-step observation planning when the fitted probabilities are applied to new people or collections
- T-06: Higher disagreement among further readers on language items where a small first panel of readers already disagreed
- T-07: Gain in later reader agreement from showing an explicit interpretation only on items where a three-reader pilot split, compared with random rewriting at the same rate
- T-08: Prevention of more consequential mistakes than are introduced by asking one question chosen by expected loss reduction, for people or agents at equal asking rate, on fresh tasks
- T-09: Reduction of consequential misunderstandings without extra delay or refusal from an agent instruction to state the wanted result, find the smallest distinguishing example, check evidence and only then ask
- T-10: Fewer user questions and lower total cost from conditional answers than from clarification, for requests where a table of answers is acceptable and cheap
- T-11: Higher tool-task success at the price of more steps for tool agents allowed to ask about missing, wrong or unclear instructions
- T-12: False settlement of a decision by agreeing observers when the true case is missing from the candidate list or the observers' records are wrongly joined
- T-13: Impossibility of detecting an unlisted explanation that agrees with a listed one at every observation the investigator is able to make, and detectability of specified alternatives by a deliberate audit
- T-14: Failure of passively observed correlations alone to determine which of two variables causes the other
- T-15: Underdetermination of a whole-grid path property by the counts of all its two-by-two patches once patch positions are discarded
- T-16: No added independent evidence from polling a sensor faster than its source updates or from repeating a reading whose error persists
- T-17: Possible loss of classification accuracy from adding a second physical sensor to a fitted classifier on held-out people
- T-18: Inability of majority pooling to let one better-informed late voter change a group answer when earlier votes are not tied
- T-19: Strong dependence of a small language model's chosen interpretation on the order in which answer options are listed
- T-20: Perfect scores on true or false ambiguity probes obtainable from the question template alone when each template has a fixed gold answer
- T-21: Dependence of the smallest error-free one-word vocabulary size on how much side information the listener already has, and loss of a learned code when listener views change
- T-22: Missed interaction errors by boundary examples chosen only to catch previously known defects in a handed-over rule
- T-23: Frequent disagreement between relevance, surprise and engagement leaders among candidate stories for the same prompt
- T-24: Lower worst-case regret across uncertain case frequencies from minimax-regret observation plans, paid for with higher cost under the nominal frequencies
- T-25: Saving from generated combined-reading questions only when a combined reading is priced below acquiring its parts
- T-26: Discovery of hidden history differences from counterexamples by a learner that can reset a deterministic system and try chosen action sequences
- T-27: Fewer queries to reach the same prediction accuracy from proposing trials with learned rules or a reused diagnostic experiment, excluding the cost of finding them
- T-28: Extension of the set of predictable functions by learned growing-memory or synchronised-field operations beyond every fixed finite composition of the starting operations
- T-29: Transfer of learned model-building procedures to longer inputs and wider alphabets where a greedy state-merging builder fails, within deliberately related task families
- T-30: Survival of errors past any finite set of checks when system behaviour changes under a condition that no check exercises
- T-31: Higher later search cost from skipping procedure search on already solved tasks when later related tasks need the skipped building blocks
- T-32: No reliable gain from further rounds of a learner improving its own search order beyond the first adopted improvement, on fresh composed tasks
- A-01: Closed candidate set assumption that the true case is among the listed interpretations or worlds
- A-02: Supplied acceptable-action sets and losses are correct and complete for each listed case
- A-03: Deterministic truthful stable answers assumption for the zero-error solver, with questions that do not change the thing being asked about
- A-04: Assigned prices, case weights and error costs stand in for the real costs and frequencies in every cost comparison
- A-05: Conditional independence of separate observation errors given the true case
- A-06: Archived crowd votes and archived records can stand in for new readers answering the same items
- A-07: Small authored and generated cases are informative enough to suggest which policies are worth testing on real tasks
- A-08: The system under study behaves as a deterministic resettable process representable by a bounded state machine or program within the supplied operations

Released under the [MIT License](LICENSE).
