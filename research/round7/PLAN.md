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
