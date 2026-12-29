# When is clarification worth the effort?

**A small disagreement test helped decide where to spend a limited number of rewrites.** In an analysis of [AmbiEnt](https://aclanthology.org/2023.emnlp-main.51/), we used three votes on a sentence pair to decide whether to show an explicit interpretation. We then measured how often two of the other six votes agreed on the inference label.

| Policy applied to recorded votes | Share rewritten | Pair agreement |
|---|---:|---:|
| Keep the original | 0% | 67.18% |
| Pick at random, expected value | 48.43% | 72.92% |
| Rewrite when the three votes disagree | 48.43% | 75.27% |
| Rewrite every item | 100% | 79.03% |

The difference at the same rewrite rate was **2.35 percentage points**. The simulation assumes the disambiguations already exist and averages over the available readings. It does not identify the author's preferred reading or charge for obtaining three opinions. An agreement score can reward a shared mistake. [See the calculation, controls and counterexample.](#2-language)

## Seven directions, seven tests

| Direction | What changed | Result |
|---|---|---|
| [1. Perspective](#1-perspective) | Remove the true possibility | Two views agreed on a false result in 1,496 of 14,400 cases. |
| [2. Language](#2-language) | Explain a reading explicitly | Agreement rose on 345 rows, fell on 129 and tied on 68. |
| [3. Clarification](#3-clarification) | Allow a tool agent to ask about missing information | One archived method rose from 13 to 25 tool successes in 50 tasks and used 55 more steps. |
| [4. Discovery](#4-discovery) | Introduce a frequency the instrument cannot distinguish | The previously trained rule was wrong on 97.29% of trials at that frequency. A new sample time resolved the noiseless ambiguity. |
| [5. Vocabulary](#5-vocabulary) | Allow two entries to change together after learning stalls | The number of starts reaching a lossless code rose from 7,296 to 16,412 of 19,683. |
| [6. Handover](#6-handover) | Change an exception in an unfamiliar way | Six probes found all eight development errors and only 3 of 12 held-back errors. |
| [7. Creativity](#7-creativity) | Change the criterion for the best story | In 36 of 96 prompts, no story was a joint leader for relevance and surprise. |

Sections 2, 3 and 7 include new analyses of existing public data. All seven include computations on stipulated examples. The two sources of evidence answer different questions. No new participants, live tool actions, paid APIs or fresh language model calls were involved.

## Reproduce

Run these commands in a source checkout with Python 3.9 or later. The experiments use the standard library. The original package and first study remain available.

```sh
python3 -m research.round2.run > /tmp/ambiguity-computed.json
diff -u research/round2/computed.json /tmp/ambiguity-computed.json
python3 -m research.round2.run discovery
python3 -m unittest discover -s tests -v
```

Use `perspective`, `language`, `clarification`, `discovery`, `vocabulary`, `handover` or `creativity` to select a study. The default runs all seven offline. The [computed results](computed.json) include small witnesses and counterexamples. Exact fractions are strings.

For the [public-data analyses](observed.json), the first command below fetches 19 pinned public files totalling about 21 MB from GitHub. It verifies each SHA-256 digest against [sources.json](sources.json). Existing files are checked and never silently replaced. The default cache is ignored by Git. A failed fetch can be resumed with the same command. Use a fresh directory with `--cache PATH` to investigate a mismatched file.

```sh
python3 -m research.round2.evidence --fetch > /tmp/ambiguity-observed.json
diff -u research/round2/observed.json /tmp/ambiguity-observed.json
AMBIGUITY_ARCHIVE=research/round2/cache python3 -m unittest discover -s tests -v
```

Omit `--fetch` to analyse the local files without network access. The archive check in the test suite uses the directory in `AMBIGUITY_ARCHIVE` when set. With a supplied archive, [three independent checks](../../tests/test_public_archive.py) count individual pairs of votes, compare stories directly and reconstruct tool scores from raw CSV columns. Without a cache path the suite validates the manifest, runs synthetic controls and skips those three checks. Node.js adds the original explorer check.

The [analysis code](evidence.py) reads inert data. The third-party material remains with its original publishers under their respective terms. This repository publishes its own code, fixed references, checksums and aggregates. The MIT licence does not relicense upstream data.

## 1. Perspective

**Can a second observer eliminate an error?** [Enumerate every partition](interpretation.py) of four objects into groups that look the same. Take every ordered pair of those 15 partitions and every binary decision on the four objects. This yields 3,600 models and 14,400 model–object trials, equally weighted. A decision is settled if all candidates in the observed group share a label.

One view settled 8,520 trials. Joining both settled 12,184. With exact alignment no settled answer was lost. In 540 models neither view alone sufficed everywhere, yet the pair did. In 240 models the views were identical. Withholding the second view restores the first count.

Two stress tests break the assumptions in different ways.

* **Bad alignment.** Swap the second observer's IDs for each of the six possible pairs, then query the corrupted table with true observations. Of 86,400 trials, 5,832 returned a definite false answer, 15,936 found no row and 11,712 remained undecided.
* **Missing possibility.** Remove the true object before looking it up. Of 14,400 trials, 10,304 had no joint match and 1,880 produced a wrong singleton label. In 1,496 trials even the two separate observers agreed on the wrong label.

For a concrete failure, take observations `x = 0011`, `y = 0001` and labels `1001`. Remove the first object. Each observer sees 0 and finds only label 0. Restoring the missing object reveals both labels. A system that records only settled answers would hide the cause.

## 2. Language

### Separating readings

[Seven finite constructions](interpretation.py) cover quantifier scope, negation, collective action, attachment, reference, time and units. Every entry includes a sentence, two predicates, a case where they agree and a case where they diverge. Boolean scenes are ordered by number of true atoms and then lexicographically. Numeric scenes test explicit boundary points.

For example, when exactly one of two reviewers signs, “neither signed” is false and “at least one did not sign” is true. A submission at noon distinguishes a strict cutoff from an inclusive one. A file of 1,000,000 bytes separates decimal and binary thresholds. The unit example illustrates competing conventions. The binary unit has its own name, mebibyte. The code supplies the interpretations. Whether a listener would naturally endorse each of them is a separate empirical question.

### Reader agreement and selective rewriting

We reanalysed the [AmbiEnt annotation files](https://github.com/alisawuffles/ambient/tree/1fcb43effda068f3047d46b6f9ff0e50e0ee1c1b/AmbiEnt) released by [Liu and colleagues](https://aclanthology.org/2023.emnlp-main.51/). Compare the original nine votes with the nine votes for each valid rewrite. Exclude distractors using the missing reference label. Pair agreement is the fraction of unordered pairs with equal labels. Average the two or three rewrites within a row before averaging rows.

* Across 542 rows, the mean increase was 11.84 percentage points. Two repeated sentence pairs have different votes. Equal weighting of the 540 distinct pairs gives 11.93 points with a descriptive standard error of 0.95 points across pairs. Shared readers or related texts may induce dependence.
* On 186 rows at least one rewrite reduced agreement. In 1,031 of 1,091 rewrites at least five readers selected the reference label. Three rewrites elicited a unanimous different label. Disagreement can involve the reference too.
* For the trigger at the top, enumerate all 84 three-position subsets per row. Use only their original votes to decide. Score the complementary six positions on the original and valid rewrites. This assumes consistent vote positions across each row, as in the [source aggregation](https://github.com/alisawuffles/ambient/blob/1fcb43effda068f3047d46b6f9ff0e50e0ee1c1b/mturk/crowdworker_utils.py). The 45,528 overlapping splits are repeated uses of 542 rows. They are not independent samples.
* The trigger selects 22,049 splits. Random selection at the same expected rate interpolates between original and rewritten agreement. A control in [the tests](../../tests/test_round2.py) gives one dissenting vote among nine. Every time the pilot sees that dissenter, the remaining votes already agree. Random selection then beats the trigger.

### Predicting a label, recovering alternatives and generating language

Using the official 100 development examples, retrieve neighbours by Jaccard overlap of case-folded words tagged by premise or hypothesis. Ties follow development order. The 1,545 test examples include 543 with several valid inference labels. No exact feature sets overlap with development. These are simple baselines on known public data.

| Prediction | Exact set, all 1,545 | All labels covered on 543 multi-label cases | No correct label, all 1,545 |
|---|---:|---:|---:|
| Most common development set | 642 | 0 | 423 |
| Nearest neighbour | 433 | 104 | 457 |
| Union of three neighbours | 210 | 380 | 112 |
| Return every label | 15 | 543 | 0 |

The three-neighbour union often preserves alternatives but frequently includes a spurious one. For the separate task of predicting a forced-choice majority, remove 32 rows overlapping development features and 13 without five matching votes. Among 497 remaining rows a three-neighbour vote matched 257 majorities. Always predicting neutral matched 354. Only 171 cases had both the voted majority and full coverage of the reference labels. Typicality, semantic validity and speaker intent can diverge.

The [archived GPT-4 generation file](https://github.com/alisawuffles/ambient/tree/1fcb43effda068f3047d46b6f9ff0e50e0ee1c1b/results/generative_evaluation) contains 506 of the 543 multi-label test IDs. The generated keys covered all reference labels on 409, matched exactly on 297 and missed every label on nine. A reference differs between files for one ID. Both references give the same aggregate exact and coverage counts. Only 25 of 1,015 reference texts matched verbatim after trimming. A different paraphrase may be perfectly valid. Key coverage cannot assess its meaning.

In the [archived true/false results](https://github.com/alisawuffles/ambient/tree/1fcb43effda068f3047d46b6f9ff0e50e0ee1c1b/results/TF_evaluation), we require all four probes per reading, including the distinction between possibility and necessity. GPT-4 passed all four for 29 of 1,173 readings, FLAN-T5-XXL for zero. We treat 113 missing GPT-4 predictions as unsuccessful. Four auxiliary rewrite keys differ but all prompt, template and answer multisets match by example. **A shortcut using only the template gives 4,692 of 4,692 correct** because each template has a fixed gold answer in these files. These probes expose inconsistency, but high scores here cannot establish comprehension. The archives describe historical systems.

## 3. Clarification

### Replaying the recorded tool judgements

We paired [Wang and colleagues’ released agent evaluations](https://github.com/Mysterchan/learning_to_ask/tree/2d192154762636ae6a44fc1b223518d7ba7b1053/data/result/claude_haiku) for the Haiku subset with and without their clarification method. [The evaluator](https://github.com/Mysterchan/learning_to_ask/blob/2d192154762636ae6a44fc1b223518d7ba7b1053/src/toolbench/tooleval/auto_evaluator.py) stores question success in **goal1** and the tool-call judgement in **goal2**. We used goal2. A high question score alone would reward asking. These are the study's automated judgements, not verified user outcomes.

| Method and instruction type | Matched tasks | Tool successes with / without | Wins / losses on changed tasks | Total steps with / without |
|---|---:|---:|---:|---:|
| CoT, missing information | 50 | 25 / 13 | 15 / 3 | 187 / 132 |
| CoT, incorrect | 49 | 17 / 12 | 8 / 3 | 184 / 148 |
| CoT, unclear | 50 | 15 / 14 | 8 / 7 | 201 / 170 |
| DFS, missing information | 50 | 22 / 9 | 14 / 1 | 337 / 167 |
| DFS, incorrect | 49 | 18 / 10 | 11 / 3 | 593 / 263 |
| DFS, unclear | 49 | 15 / 9 | 8 / 2 | 856 / 451 |

Each comparison starts with 50 numeric IDs per condition. Match the ID **and** exact query bytes within a method and task family. Exclude a text mismatch from each incorrect-instruction comparison and one unscored DFS unclear pair. Ignore non-task summary lines. Accept only Success or Failure after stripping spaces and Markdown stars. Limitation files lack comparable tool labels and were excluded before analysis. Repeated query text affects the two incorrect-instruction strata. Giving each unique query equal weight leaves respective success differences of +10.64 and +17.02 percentage points.

For the missing-information cases, the net 12 and 13 extra successes cost 55 and 170 extra steps respectively. The corresponding break-even values are 4.58 and 13.08 steps per extra success if every step costs the same and there are no other costs. One cannot infer time saved, user effort or the effect of a single question from this comparison. Methods reuse tasks. We report nominal two-sided binomial sign tests on discordant pairs and worst-case net-win bounds for exclusions in [observed.json](observed.json). The exploratory comparisons share tasks, may contain dependent observations and have no adjustment for multiple comparisons. See [the original study](https://aclanthology.org/2025.emnlp-main.1104/) for the experimental setup.

### Replaying a decision with and without evidence

[The sandbox](clarification.py) crosses all seven [protocol families](../PROTOCOL.md) with an inspectable fact, a private choice and an irrelevant bit. Each family has eight cases. Run all eleven policies on the same 56 cases, then hide the lookup and run them again. No method can execute a real action.

| Policy | Completions with lookup available | User questions with / without lookup |
|---|---:|---:|
| Ask every question | 56 | 168 / 168 |
| Look up the fact and ask only if necessary | 56 | 28 / 84 |
| Optimise the single-answer tree | 56 | 28 / 84 |
| Offer conditional answers where accepted, then ask if needed | 56 | 12 / 44 |
| Offer only conditional or already settled answers | 44 | 0 / 0 |
| Guess the default | 38 | 0 / 0 |
| Decline everything | 0 | 0 / 0 |

Conditional tables are acceptable only for reports, cost comparisons and theory selection. This expands the allowed outputs. The adaptive solver and simple lookup policy tie on their common contract. The conditional policy avoids 16 questions at the price of 16 tables with lookup. At four units per question, one per lookup, one per output and two extra per table, the total falls from 224 to 192. The advantage vanishes if a table costs four extra units. Reversible preparation overlaps one output unit with a wait in three families and reduces the adaptive total to 216. These prices and overlaps are assumptions.

A default-choice observer predicts every output of the policy that ignores the private choice correctly when lookup is possible. That policy still gets 14 decisions wrong. The fully informed policy violates 14 default forecasts but completes every case. Predictability and correctness can move in opposite directions. The eager baseline produces 18 prohibited labels in 56 cases. Refusing everything avoids them by abandoning every task.

### What breaks the original three-bit result?

[Recompute](ordering.py) all 256 functions for each of eight distributions and price schedules. A fixed policy takes the first still-relevant question in its order, with free skips and early stopping. Compare the best of six orders against every adaptive choice. All eight inputs have positive probability. Row weights are normalised within a model. The table counts strict adaptive wins.

| Weights on inputs (a,b,c) | Prices 1,1,1 | Prices 1,2,3 |
|---|---:|---:|
| All equal | 0 | 0 |
| Triple when a is 1 | 16 | 0 |
| Triple when a equals b | 16 | 8 |
| Triple on odd parity | 0 | 0 |

For the correlated second-to-last row, mask 30 saves 1/8 of a question at equal prices. The [original proof](../FINDINGS.md) relies on fair independent answers. Correlation can change the preferred next question. Parity weighting shows that dependence alone need not help.

## 4. Discovery

For a synthetic oscillator with displacement **A cos(πkt/2)**, take amplitude A in {1,2} and frequency index k in {1,2,3,4}. Call k ≤ 2 slow. Read amplitude for one cost unit. Read the sign at t = 0.5, 1 or 1.5 at respective costs 3, 1 and 1. The [planner](measurement.py) resolves slow versus fast at mean cost 3/2. It identifies the whole oscillator at 5/2. With k = 7 added, every original sign coincides with k = 1. A new sign at t = 0.25 costing two units restores noiseless classification at 11/5.

Now assume a sign is correct 90% of the time and each wrong sign occurs 5% of the time, independently. Use exact posterior probabilities. Minimise expected loss consisting of one unit for an error, 0.2 for abstention and 0.01 per measurement cost unit. The recursion compares both decisions, abstention and affordable future samples. An independent forward traversal checks the chosen policy. The budget limits the number of samples. The noisy comparison uses the three original sign sensors.

| Policy or evaluation condition | Mean samples | Wrong | Abstain | Mean loss |
|---|---:|---:|---:|---:|
| No measurement | 0 | 0% | 100% | 0.2000 |
| Best single measurement | 1 | 7.50% | 0% | 0.1050 |
| Up to five, only t = 0.5 | 2.26 | 0.73% | 0.15% | 0.0754 |
| Up to five, adaptive | 3.12 | 0.76% | 1.22% | 0.0429 |
| Same adaptive rule, error fixed per sensor | 2.74 | 9.63% | 0% | 0.1236 |
| Same rule, error rate raised to 25% | 3.60 | 5.79% | 7.22% | 0.1125 |
| Same rule, uniform over five frequencies including 7 | 3.34 | 20.06% | 1.34% | 0.2391 |

Error and abstention use all trials as denominator. The cheaper adaptive policy accepts slightly more errors than the repeated single sensor under the fitted model. With persistent errors its loss exceeds the single measurement's loss. At k = 7 alone it is wrong 97.29% of the time. No amount of repetition can separate identical observation laws. [Computed results](computed.json) also include squared probability error and a calibration gap, the mass-weighted absolute difference between each distinct posterior and its observed slow fraction. This is a model calculation. No instrument was tested.

## 5. Vocabulary

[Two agents](transfer.py) share a board of objects with two coordinates. The speaker knows the object. The listener knows one coordinate and which one. The speaker sends one symbol from an alphabet of size n. To work for either view, each symbol must occur exactly once per row and column. Exhaustive search finds 2 such codes among 16 for n = 2 and 12 among 19,683 for n = 3. These are Latin squares. The binary game permits the relational rule “same or different”.

The learner proposes a change to one object's symbol. The listener relearns the decoding table from all available target examples, choosing the lowest index on ties. A token costs one unit. A wrong guess costs one plus two for repair. Only a strict cost improvement is accepted. Equal-cost proposals break ties by the resulting code in lexical order. No frequency of use in human language is implied.

* With only the first coordinate visible in training, the three-coordinate-value game learns a perfect literal code. On switching sides, the old decoder cannot handle any of nine trials. Teaching the decoder again leaves six errors. Naming both coordinates costs two tokens and succeeds on all 18 ordered object–view trials.
* With both sides in training, the constant-zero start stalls with two errors in 18 trials. Across every initial table the learner ends at 528 distinct local optima. It reaches zero error from 7,296 starts. Allowing two simultaneous edits when stuck raises this to 16,412. The remaining 3,271 starts still end with two errors.
* A separately learned convention can invert a good code. In the binary mixed-view game, reversing the direction using the other learner's convention misses all eight trials. The raw results also score every independently selected lossless receiving convention.
* Hold back the final 1, 3, 4 or 6 objects in row-major order. Assume the true table is lossless and enumerate all compatible lossless completions. The first three suffixes are uniquely determined. With six objects withheld, none of 72 object predictions is forced and taking the first compatible table gets 36 right. This is inference under a known structural constraint, not evidence for transfer to arbitrary new concepts.

## 6. Handover

A draft qualifies when at least 30 days old, unpinned, unlinked and authorised. Quoted text cannot substitute for authorisation. [Two equivalent formulations](transfer.py) agree on all 96 records obtained by crossing ages 29, 30 and 31 with five binary features. Four records qualify. Hiding authorisation creates four unavoidable errors for any deterministic reader of the remaining fields. Hiding the quote flag costs zero.

Choose the smallest set of examples that distinguishes the reference from eight defective summaries. Five probes each isolate a necessary condition and a sixth catches always holding. The exact [six records](computed.json) include both sides of the age boundary. The selection algorithm sees no subsequent interaction mutations. Only **3 of 12** behaviour-changing mutations involving a specific day and quotation state are caught. For arbitrary single-record flips it catches exactly 6 of 96.

After inspecting those misses we expanded the six probes across all age and quote combinations, yielding 30 distinct records. These catch all 12 on replay. Fresh errors and independent human readers are needed to estimate transfer. The repair result is in-sample.

## 7. Creativity

In a [finite brief](transfer.py) two bits specify facts and another two describe style. Across 16 briefs a free generator admits 256 candidate drafts, 192 with a factual error. Constraining only the facts leaves 64 candidates, preserves every author's stipulated favourite and allows six unordered pairs of valid styles per brief. Fixing both style choices leaves one candidate per brief and the favourite survives in 4 of 16. It survives every time among authors who prefer that default. This counts availability, without assuming uniform human preferences or equating different codes with artistic quality.

In a separate [HANNA reanalysis](https://github.com/dig-team/hanna-benchmark-asg/tree/282f27536a5d05ad4ce14298abcd70c45668fed2), each of 96 prompts has 11 stories and three ratings per story. We retain every title tied on the sum of ratings for each criterion. The [original benchmark](https://aclanthology.org/2022.coling-1.509/) includes human and generated texts. The archive provides 3,168 rating rows. The highest relevance and surprise sets were disjoint for 36 prompts. Relevance and engagement leaders were disjoint for 29. No story led on all three criteria for 42.

| Minimum mean relevance out of five | Eligible stories of 1,056 | Prompts with no candidate | Prompts with multiple candidates | Prompts retaining a surprise leader |
|---|---:|---:|---:|---:|
| 2 | 837 | 0 | 96 | 92 |
| 3 | 421 | 0 | 91 | 78 |
| 4 | 126 | 15 | 30 | 59 |

For 759 stories at least two relevance scores differed by two points or more. The corresponding counts for surprise and engagement were 721 and 623. Averaging ordinal ratings is one convention. These data do not measure factual fidelity, author identity, preference or the causal effect of adding constraints to a creative brief.

## What still needs direct evidence?

**Follow-up.** [Third-series results](../round3/README.md) now include new inference, an offline trial rehearsal, the screening effect on separate annotations, live device polling and a replay of motion sensors. The original second-series conclusions below refer to that earlier snapshot.

The [prospective protocol](../PROTOCOL.md) separates fresh users, creators and agent runs from these replays. It calls for independent case authors, predictions made before outputs, actual correction times, blinded comparisons, genuine permission boundaries and held-out tasks. Simulated costs cannot settle those questions. The results here justify testing three selective strategies first.

1. Compare disagreement-triggered rewriting with random selection at the same total effort, charging for readers and checking whether the intended meaning survived.
2. Compare conditional answers with clarification where both are acceptable. Count wrong commitments, correction time and unfinished tasks separately.
3. When a new view increases confidence, check whether both views could share a missing case. Introduce a different observation when repeated measurements cannot distinguish the alternatives.
