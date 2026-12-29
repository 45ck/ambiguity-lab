# Third series study plan

This protocol records choices in version control before scoring the new archives and model runs. It is an internal plan, without external registration. A local sensor capture started first. The live probe showed about a minute between battery updates. This motivated the polling interval. Record material deviations in the report.

## 1. Human evidence

Test whether a panel of three flags harder cases beyond the original AmbiEnt sample. Use the previously unused ChaosNLI SNLI and MNLI subsets. Choose three votes without replacement. If they disagree, flag the item. Measure the mismatch probability of two distinct **other** votes conditional on flagging, compared with spending the same review budget uniformly. Integrate over all panel assignments from the published counts. Weight items equally within each subset. Also score ten votes and a smaller panel of two. Score both subsets separately. Selection could enrich for disagreement without implying that clarification would help. This analysis uses existing people’s responses.

For a prospective study, prepare a blinded, offline task with counterbalanced wording. Preserve response, expected outcome and completion times. Do a deterministic rehearsal before any participant runs. Do not use synthetic sessions as human data. Collect no identifying information and publish no participant records. The prospective phase needs voluntary new participants and separate permission for recruitment.

## 2. Fresh model runs

Use local quantised FLAN-T5 checkpoints subject to storage availability. Cross seven families with ordinary, controlled, contrastive, detailed instruction and forced-answer conditions. Balance the order of two substantive answers and the position of the clarification option. Pair conditions within task. Include cases in which the same fact is missing but irrelevant. Require a correct answer on settled cases and a question on unresolved cases. Separately measure unnecessary questions, unsupported commitments, literal answers and position effects. After an appropriate question, test whether the model can use the answer. Include always-ask and never-ask baselines. Use fixed prompts, deterministic inference, synthetic tasks and no tool access. Freeze the exact task generator and scoring contract in a commit before collecting responses. No tuning on test results. These are small-model tests and do not represent deployed agents.

## 3. Physical sensors

Live run. Poll battery telemetry 121 times five seconds apart. Save elapsed time and differences from the first response for the update timestamp, instantaneous current and voltage. Compare five strides beginning at poll zero. Count missing reads, distinct timestamps, distinct reported pairs and changes within one timestamp. No deliberate load, identifying fields or system changes. A timestamp is a proxy for an update. It cannot prove independent measurement.

Recorded experiment. Use the UCI smartphone activity recognition corpus with the published subject split. Compare acceleration, rotation and their combination using identical fixed feature extraction and a nearest class centroid trained on the training people only. Contrast aligned sensors with rotation displaced by one window and with a deliberately mismatched permutation within person. Vary temporal stride. Report six-class accuracy and a macro average across test people, and count switches from right to wrong and back relative to acceleration alone. Test an omitted class and report overconfident errors separately from ordinary accuracy. Original overlapping windows are dependent.

## Exploratory extension after examining Small

The first unrestricted token rarely equalled a bare option letter on Small. Retain the first study. Select one presentation per task using seed 510 and reuse its order across conditions. Generate up to twelve new tokens without constraining the vocabulary, stopping at the end token. Accept only complete letters, exact option text or letter-plus-text as listed in generate.py. Report truncation and invalid answers separately. Compare the constrained result at precisely that presentation. The extension is exploratory.
