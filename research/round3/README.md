# What changed when we tested real responses and sensors?

A longer instruction helped one small language model and hurt the other. An extra motion sensor improved predictions at one sampling rate and reduced accuracy at another. In a live hardware trace, 121 polls captured just 12 distinct updates. **Check what a new observation adds before counting it as extra evidence.**

| Evidence | What actually ran | What it can answer |
|---|---|---|
| [Human judgements](#1-human-judgements) | Exact sampling from 311,300 archived votes, plus 80 scripted trial schedules | Can a small panel identify items likely to divide other readers? |
| [Fresh inference](#2-fresh-model-runs) | 2,912 constrained choices and 560 free decodes from two local checkpoints | How do wording and option order change the decision to ask? |
| [Physical measurements](#3-physical-measurements) | One ten-minute battery trace and a separate replay of 10,299 phone motion windows | Which observations repeat, and when does joining sensors help? |

The [study plan](PLAN.md) was committed at [0db623f](https://github.com/45ck/ambiguity-lab/commit/0db623f) before scoring the new data. The live capture was already running. [7b3c37e](https://github.com/45ck/ambiguity-lab/commit/7b3c37e) fixes the synthetic cases, prompts and primary scoring before inference. The plan is internal. We identify exploratory extensions below. No new human participants were enrolled.

## 1. Human judgements

### Can disagreement help allocate reviews?

[ChaosNLI](https://github.com/easonnie/ChaosNLI) contains 100 responses per example on these two subsets. We used the [preservation mirror](https://huggingface.co/datasets/earino/chaosnli/blob/bf8d66a1d3434ac8b90ffc392b1b5e44bdf7e439/PROVENANCE.md) because the original download was unavailable. The [pinned files](sources.json) match the mirror's published digests. The mirror describes its provenance and the limits of verification. Only label counts enter the calculations.

For each sentence pair, draw a pilot panel without replacement. Flag the item if the panel disagrees. Draw two more votes without replacement from the remaining votes. Compute the probability that **those two** disagree. Give each item equal weight. The random-review comparison selects the same expected fraction of items irrespective of the pilot.

| Collection | Items | Flagged by three | Disagreement under random review | Disagreement among flagged items | Gain per 100 reviews |
|---|---:|---:|---:|---:|---:|
| SNLI | 1,514 | 50.10% | 34.20% | 41.27% | 7.07 |
| MNLI matched | 1,599 | 65.93% | 46.03% | 48.78% | 2.75 |

The three-vote signal captured 60.46% and 69.87% of subsequent disagreements respectively. Leave-one-item-out standard errors of the gains are approximately 0.25 and 0.13 percentage points. These descriptive errors reflect item variation within the archive. The same people could contribute to many items. We cannot measure individual reader independence from counts.

**Larger panels produced less selective flags.** In SNLI, panels of two, three and ten gained 7.24, 7.07 and 4.08 disagreements per 100 reviews. In MNLI they gained 2.97, 2.75 and 0.97. Ten readers flagged almost 95% of the MNLI subset. Paying for extra votes makes little sense if review capacity is scarce and flags already reach nearly everyone. When missing a disagreement is expensive the trade-off changes.

[The computation](votes.py) integrates every possible panel exactly. For label counts c and N votes, the mismatch probability is one minus the sum of choose(c, 2) divided by choose(N, 2). Subtract each unanimous pilot's probability times the remaining mismatch probability from this total. Dividing by the flag rate gives disagreement conditional on a flag. [Tests](../../tests/test_round3.py) compare this shortcut with explicit disjoint draws. [Results](humans.json) include exact fractions and review coverage.

These examples were selected for the original study. A split can reflect vagueness, inference conventions or mistakes as well as ambiguity. Unlike the [second series](../round2/README.md#2-language), there is no rewritten condition here. This measures screening value alone.

### Prospective trial

[trial.py](trial.py) presents a synthetic brief and asks a participant to predict a model response **before** revealing it. The participant then gives a final answer and can override the model. The program records forecast accuracy, repairs, introduced errors, user questions and separate prediction and review durations. The checkpoint identity and answer key stay hidden in the dialogue. Wording remains visible to the reader.

[The rehearsal](rehearsal.json) exercised all 80 schedule slots, 560 unique case–wording–model assignments, 112 per wording condition, with scripted choices and a simulated clock. We also tested cancellation, rejection of partial sessions and opt-in saving. **There are zero new human outcomes.** See the [pilot protocol](PILOT.md) for allocation, scoring, limits and participant protections.

## 2. Fresh model runs

We ran the quantised ONNX versions of [FLAN-T5 Small](https://huggingface.co/Xenova/flan-t5-small/tree/311454e83bc784267fd7eef5940ee854144abbec) and [FLAN-T5 Base](https://huggingface.co/Xenova/flan-t5-base/tree/c6a1b98a4a35e1063d88edaceef4dc52cf3b2784) locally on CPU on 29 December 2026 UTC. The weights came from public conversions. No remote inference, tools, live permissions or model-based grader were used. The [56 cases](cases.py) span reports, review, cost, creative choices, handover, authority and theory selection. Each of seven families contains two reversals and four evidence states.

For example, a film can lead in both views and minutes watched. Asking for the metric then wastes a turn. When the leaders differ, a supplied metric settles the answer. Only a missing metric that changes the winner warrants a question. The answer key requires asking on 14 cases and a direct answer on 42. Always asking scores 14/56. Always choosing the same substantive answer scores 21/56.

### Fixed comparison

For each prompt we [ranked the first-token logits](models.py) of the letters A, B and C. Each answer position occurs equally often for each case. Forced choice removes the ask option and uses both possible orders. A score requires matching the exact requested action. All conditions used identical data and a fresh context each time. The model saw the rendered text only. The task author supplied both facts and answer keys. Prompt familiarity in pretraining is unknown.

| Wording | Small correct | Base correct | Small useful asks | Base useful asks |
|---|---:|---:|---:|---:|
| Ordinary | 125/336 | 116/336 | 25/84 | 19/84 |
| Controlled | 119/336 | 119/336 | 24/84 | 22/84 |
| Distinguishing example | 124/336 | 123/336 | 26/84 | 28/84 |
| Detailed | 115/336 | 128/336 | 26/84 | 20/84 |
| Forced answer | 42/112 | 39/112 | unavailable | unavailable |

Detailed wording changed accuracy by −2.98 points on Small and +3.57 points on Base. On the 56 matched cases, summing over orders, Base improved on 14 cases, tied on 35 and declined on seven. Eight of its 12 net extra correct responses came from the authority family. A descriptive 95% percentile interval resampling seven whole families with replacement spans −7.14 to +0.89 points for Small and 0 to +8.33 for Base. [The calculation](compare.py) integrates all 7⁷ ordered draws. Seven authored families are a narrow basis for extrapolation. The 336 presentations are not 336 independent questions.

**Position dominated many answers.** For ordinary wording the selected meaning changed across orders for 55 of 56 cases on Small and all 56 on Base. Under detailed wording it changed for every case on both. Base selected the first option 293 of 336 times under controlled wording. Requiring a strict majority of orders on detailed prompts produced no majority on Small and ten on Base, seven correct. Rejecting unstable answers leaves many tasks unfinished.

After an appropriate question, replay both possible supplied criteria with the same order. On ordinary wording, Small got 16 of 50 resulting choices right and Base 7 of 38. This reuses matched known-criterion prompts. It tests use of the evidence in a fresh context, without a continuing conversation. The authority cases score symbolic decisions only.

### Exploratory check on free generation

A forced letter can be unlikely even when it wins among the options. The unrestricted first token was an option letter in only one ordinary Small presentation. We therefore ran [greedy generation](generate.py) on one fixed order per case and wording, up to 12 tokens each. We accepted only complete outputs that match the specified letter or option-text rules. A longer explanation, truncation or unrecognised form fails that format check. We did not change the main grading rules after seeing outputs.

| Model | Decodes | Valid format | Correct, all attempts | Ordinary correct | Detailed correct |
|---|---:|---:|---:|---:|---:|
| Small | 280 | 150 | 50 | 9/56 | 10/56 |
| Base | 280 | 221 | 91 | 19/56 | 18/56 |

Under the same 56 ordinary presentations, constrained decoding scored 25 for Small and 19 for Base. Base's apparent advantage from detailed wording on the full constrained run did not carry over to this one-order free-generation comparison. [Sensitivity results](comparison.json) separately count additional responses accepted by allowing a closing parenthesis alone after a letter. This separates a formatting choice from a change in meaning.

Inspect [Small](small.json), [Base](base.json), [free Small](greedy-small.json) and [free Base](greedy-base.json). A first exploratory Base run finished before its comparison file existed and failed at scoring. We reran the same generation contract, saved the outputs and scored them against completed predictions. The 560 reported decodes count one successful run per checkpoint. The runner now checks for the comparison file before starting.

## 3. Physical measurements

### Live telemetry

The [read-only sampler](sampling.py) queried a laptop battery every five seconds for ten minutes. We retained elapsed time, offset from the first device update timestamp and a number identifying each distinct current–voltage pair. The public [trace](sensor.json) omits absolute times, raw electrical values and device identifiers. We observed no changes in the pair under an unchanged timestamp. The 11 successive timestamp gaps had a median of 58 seconds. A timestamp measures what the operating system reports. It cannot establish internal hardware conversion rates.

| Nominal interval | Polls from offset zero | Distinct updates | Updates across all offsets |
|---|---:|---:|---:|
| 5 seconds | 121 | 12 | 12 |
| 15 seconds | 41 | 12 | 11–12 |
| 30 seconds | 21 | 12 | 10–12 |
| 60 seconds | 11 | 11 | 10–11 |
| 120 seconds | 6 | 6 | 5–6 |

The first 30-second schedule captured the same updates with 100 fewer polls. Three of its six possible offsets saw only ten. Edge effects matter in this short window. These are subsets of one trace, not separate hardware runs. This experiment observed repeated readings under ordinary concurrent computation and did not measure a causal effect of CPU load or polling on battery drain.

### Recorded motion

[UCI Human Activity Recognition Using Smartphones](https://archive.ics.uci.edu/dataset/240/human+activity+recognition+using+smartphones) by Anguita and colleagues contains 50 Hz accelerometer and gyroscope readings for six labelled activities. We used 7,352 training windows from 21 people and 2,947 test windows from nine other people. The [replay](motion.py) checks subject separation. For each axis we compute the mean, standard deviation, range and root mean square successive difference. We classify by the nearest training class mean after dividing distances by training feature standard deviations.

| Keep every nth sample | Acceleration | Rotation | Aligned pair | Rotation one window late | Rotation shuffled within person |
|---|---:|---:|---:|---:|---:|
| 1 | 2,325 | 1,350 | 2,173 | 2,169 | 1,543 |
| 4 | 2,279 | 1,326 | 2,154 | 2,143 | 1,541 |
| 16 | 2,008 | 1,344 | 2,062 | 2,053 | 1,536 |

Every entry is a count correct out of 2,947. Joining full-rate measurements fixed 85 acceleration errors and introduced 237. Average accuracy across people fell from 78.63% to 73.43%. At stride 16 the aligned pair fixed 181 and introduced 127. Adjacent windows overlap by half and often share an activity, which can conceal a one-window misalignment. Previous-window substitution wraps within each person. The random permutation kept one row in its original place. Decimation without a low-pass filter is deliberate. It is not a new lower-rate instrument.

**Unknown activities.** Remove one class at a time and accept any window whose nearest squared distance lies within the 95th percentile of known training distances. With standing omitted, 530 of 532 standing windows received an accepted but wrong label. With lying down omitted, zero of 537 did. This distance threshold is an acceptance rule, not a calibrated probability. [Full tables](motion.json) include rejection counts, switched outcomes and confusion matrices in the original class order.

**Exploratory repair.** After seeing the full-rate failure, choose a multiplier for the rotation contribution from seven fixed weights using leave-one-person-out validation within training. The full-rate choice was zero, recovering acceleration alone. At strides 4 and 16 the chosen weights were 1/16 and 1/2, yielding 2,298 and 2,059 correct. The same test population was reused, so a new population would be needed to evaluate this repair prospectively.

## Reproduction

See [commands, dependency versions and sources](REPRODUCE.md). The project includes the authored stimuli, recorded model decisions, machine-readable results and a privacy-reduced physical trace. The upstream records and model weights remain with their publishers. No participant identities, live accounts or private user responses are part of this release.
