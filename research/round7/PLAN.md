# Progressive discovery with an independent evaluator

## Question

Can a system progressively discover variables, concepts, explanations, experiments and methods of discovery using reality as its evaluator?

The previous [bounded search](../round6/README.md) assumes that a setting has a fixed response in a world. A fan with memory was an initial synthetic proof of concept. This series moves to stateful, resettable systems. Use the same public learner across simulated controls and real, local, independently implemented software. No user files, communications, external services or machine identifiers enter the observations.

## What would count

* A **variable** is a history distinction learned from future outputs. Produce two histories, a separating continuation, the observed outputs and the point at which the previous explanation failed.
* A **concept** is an executable test or reusable group of tests. Check whether earlier tests can be dropped and which new ones carry predictive information.
* An **explanation** predicts the output of an action sequence. Save explicit state transitions, competing versions, training contradictions and error on separate sequences. Distinguish a predictive account from a unique internal mechanism.
* An **experiment** is an input sequence proposed without access to the evaluator's answer. Record failed proposals, cost and the result before revision.
* A **discovery method** generates many experiments. Construct and revise executable generators from experience. Keep their lineage and costs. Withhold interface families and action names. Compare transferred methods to ordinary breadth-first search, a predefined repertoire, construction without prior experience and a shuffled credit control.

## Evaluation

The teacher resets before each sequence and returns only the final output. Control the number of distinct requests and count the issued actions separately. The learner receives opaque action tokens, with deterministic permutations for checking order dependence. Train generator construction on finite controls and bounded buffers. Reserve independent file, streaming text and database behaviour for transfer. Use actual library calls in the evaluation. Keep at least one memoryless control and a delayed response that short probes can miss. A held-out score must never train the method or the model being scored. Check for overlap, label access, repetition, partial searches and failed transfers.

Evaluate mean error on frozen longer sequences, counts of verified improvements and regressions, discovery queries and training overhead. Report any case in which a simple strategy ties or wins. State growth and an internally consistent trace alone do not demonstrate discovery. Include an explicit negative control for behaviour outside the observations. Check whether the same approach can learn from physical measurements and report its limits separately.

This is an internal design record. The earlier fan example and existing archives informed the choices. Keep subsequent changes in the commit history and distinguish exploratory tests from fresh evaluations. No claim of open-ended intelligence follows from finite tests.

## Method selection before software transfer

The initial fit selected a simple repeat generator from both lists. Its random and periodic validation set gave little weight to rare triggering events. Preserve this run in `initial.json`. For a second fit add 48 validation sequences per synthetic task deliberately ending in a known trigger, including the task with no memory. This uses designer knowledge during calibration. Freeze this second library in `methods.json` before observing the target results. The fixed repertoire gets exactly the same selection procedure and challenge examples.

The transfer panel uses fresh temporary files with read, rewind and skip operations, a separate cursor with inspection after advance, incremental newline and UTF-8 signature decoders, a SQLite transaction and a SQLite cursor. Include a memoryless control. Use 96 distinct requests, depth 10, all six permutations, 243 seeded random and 105 structured sequences of length 13 per case. The seed is 7777. Measure both equal query caps and a retrospective common action cutoff. Score both broad and structured traffic even when the aggregate hides a regression. Repeat the same transfer against 12 shuffled choices. Report pooled counts as descriptive paired comparisons. The six orderings of an interface share their physical sequences.

## Learning again from the component experiments

After examining the first transfer scores, use the original training logs in identity order and challenge those models on all length-four sequences. Reuse cached training answers. Turn unequal-length state contrasts and one-step deletions that repair a failed prediction into symbolic suffix rewrites. Recursively apply the learned edits to new experiments, alone and alternating with the frozen loop strategy. This new representation was introduced by the investigators. Each specific rewrite and its order come from observed performance. Preserve 12 shuffled right-hand sides as a control.

Before scoring, reserve fresh StringIO line reading, BytesIO truncation, Python token grouping, a UTF-16 little-endian incremental decoder, HTML text callbacks and a memoryless control. Use the same caps and all orders, with a fresh length-13 random sample (seed 9777) and the structured panel. Keep the previous method even if the revision regresses. These are new interfaces with some related families. They cannot establish generalisation to arbitrary mechanisms.

## Physical measurements

Use the same pinned UCI HAR archive used in earlier series, with its official partition by volunteer. Quantise raw total acceleration on the three axes using training data. Grow executable temporal measurements by recursively combining observed symbols, with classification residuals determining which combinations survive. Compare with readings at one instant, unordered symbol counts, shorter explanations, a shuffled temporal order, label permutation and standard continuous summary features. Check on held-out people and report paired reversals and the cost in sensor samples. No access to new measurements or physical interventions is implied by replay.

## Rejecting a revision

The grouping example got worse even though all pairwise state contrasts replayed. Compare the latest explanation with selecting an earlier one by a separate 24-query panel of length 10. No evaluation answer can enter this choice. Use randomly drawn and periodic probes, exclude training queries, and charge their full cost. Compare spending all 120 queries on continued exploration, selection after 96, and the original 96. Repeat with fresh length-14 trials and all input permutations. This follow-up is exploratory because we have seen these interfaces before.

## An unplanned natural experiment

Reproducing the study with another interpreter exposed different markup callback behaviour. Capture both local components on every input of length one through seven. Compute a shortest distinguishing sequence, verify whether the 96-query identity-order revised sessions had identical learning transcripts, then supply the new sequence after the original training transcript. Compare continuing with ordinary breadth search at matched query caps of 96, 120, 160, 240 and 384. Score on 2,048 fresh random sequences of length 15 with seed 29691. Exclude these labels from training. This comparison is exploratory and includes the cost of discovering the diagnostic separately.

The ten-step search halted during a contradiction after 204 queries in one runtime. Retain that failure. Repeat at depth 24 with caps 96, 240, 384, 768 and 1,536 and a fresh 2,048 length-26 sequence panel (seed 19671). A failure that survives the new limit stays unresolved.

The extended diagnostic still missed 56 of 2,048 fresh predictions on one installation. For the final follow-up, use the same 96 prior readings and let a failed refit trigger a longer horizon automatically, up to 24. Compare ordinary breadth, the diagnostic, random trials and the diagnostic followed by random trials, all at 768 and 1,536 queries. Use six fixed seeds 461 through 466. Keep the known readings cached when a trial has to be replayed. Score only after fitting on 2,048 new length-27 sequences with seed 40977. Report the first completed versions and their action costs. A method that needs a comparison installation has to account for obtaining its reference panel.
