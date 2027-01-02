## Theories and assumptions

`T-` is a theory, hypothesis or theorem. `A-` is an assumption taken as given. Evidence states are never raised above what the cited file supports.

### T-01: Shared-acceptable-action stop rule for error-free action by a decision maker whose observations leave several cases indistinguishable
- **Claim:** One can act now without error if and only if the cases still indistinguishable share an acceptable action.
- **Scope:** Finite listed cases with deterministic answers and supplied acceptable actions. It says nothing about cases missing from the list. Agreement between each pair of cases is not enough.
- **Evidence:** proved-under-premises Written argument in docs/MODEL.md; the test suite passed here (211 tests, 3 skipped).
- **Refuted by:** A finite model where every remaining case accepts one action yet that action is wrong, or where no action is shared yet one is right in every case.
- **Depends on:** 45ck/interventional-epistemology-and-observational-completeness-in-open-software-systems#T-01
- **Source:** docs/MODEL.md; examples/overlap.json; Golovin, Krause and Ray (2010), arXiv:1010.3091; Javdani and others (2014), AISTATS
- **Origin:** established science

### T-02: Expected-gain-over-price condition for buying one more observation before choosing an action, for an expected-cost decision maker
- **Claim:** An observation is worth buying only if the expected gain from changing the action, including what later observations then become useful, exceeds its cost.
- **Scope:** Finite models with supplied probabilities, losses and prices. An observation with no gain on its own can still be worth buying as part of a plan (see T-04).
- **Evidence:** proved-under-premises The recursion and its optimality argument are written in docs/MODEL.md and research/round5/README.md; the test suite passed here.
- **Refuted by:** A finite model where a policy that buys an observation with expected gain below its price has lower expected total cost than every policy that does not.
- **Depends on:** T-01, A-01, A-02, A-04
- **Source:** docs/MODEL.md; research/round5/README.md; Raiffa and Schlaifer (1961), Applied Statistical Decision Theory; Howard (1966), Information value theory
- **Origin:** established science

### T-03: Question-count advantage of answer-dependent ordering over the best fixed order that may skip irrelevant questions, for binary decisions on fair independent bits at equal price
- **Claim:** Choosing the next question from earlier answers saves nothing on any three-bit decision and saves exactly one quarter question on average for 13,792 of the 65,536 four-bit decisions.
- **Scope:** Fair independent bits, unit prices, error-free answers. Correlated inputs or unequal prices change the three-bit result. It does not estimate how often real conversations benefit.
- **Evidence:** proved-under-premises Exhaustive enumeration with a second in-project calculation; `ambiguity_lab studies` matched research/results.json here.
- **Refuted by:** A three-bit function where the best adaptive tree beats the best skipping order, or a different four-bit count from an independent enumeration.
- **Depends on:** none
- **Source:** research/FINDINGS.md; research/results.json; ambiguity_lab/ordering.py; tests/test_ordering.py
- **Origin:** agent-written

### T-04: Failure of one-observation-at-a-time selection when observations are informative only in combination
- **Claim:** A planner that buys only observations with immediate positive value can miss a set of observations that is jointly worth buying.
- **Scope:** Shown on parity of two fair bits and on enumerated three-bit decisions. It does not say how often this happens in real tasks.
- **Evidence:** proved-under-premises Exact calculation in research/FINDINGS.md and enumeration in research/round5/README.md.
- **Refuted by:** A proof that one-step selection is optimal for every finite cost model.
- **Depends on:** T-02
- **Source:** research/FINDINGS.md; research/round5/README.md; Golovin, Krause and Ray (2010), arXiv:1010.3091
- **Origin:** established science

### T-05: Loss of the advantage of exact multi-step observation planning when the fitted probabilities are applied to new people or collections
- **Claim:** A plan that is exactly optimal on training data can cost more than a one-step rule or a fixed set of observations on new data.
- **Scope:** Exploratory replays of phone activity and crowd vote archives at assigned prices. At other prices on the same data the full plan won.
- **Evidence:** tested Archive replay: 12.344 against 11.865 units per window at mistake cost 20; the study runner for it was not re-run here.
- **Refuted by:** Frozen plans never costing more than the one-step rule across prospectively chosen new datasets.
- **Depends on:** T-02
- **Source:** research/round5/README.md; research/round5/transfer.json
- **Origin:** agent-written

### T-06: Higher disagreement among further readers on language items where a small first panel of readers already disagreed
- **Claim:** When three readers disagree on an inference item, two further readers disagree more often than on a randomly chosen item.
- **Scope:** Archived ChaosNLI votes on SNLI and MNLI. The gain differs by collection and larger panels flag less selectively. A split does not show why readers differed or who was right.
- **Evidence:** published-data Reanalysis of 311,300 archived votes: 41.27% against 34.20% on SNLI and 48.78% against 46.03% on MNLI.
- **Refuted by:** No gain over random selection on a new collection with fresh readers.
- **Depends on:** A-06
- **Source:** research/round3/README.md; research/round3/votes.py; research/round3/humans.json; Nie, Zhou and Bansal, ChaosNLI
- **Origin:** agent-written

### T-07: Gain in later reader agreement from showing an explicit interpretation only on items where a three-reader pilot split, compared with random rewriting at the same rate
- **Claim:** Rewriting the items that split a pilot raises agreement among other readers more than rewriting the same share at random.
- **Scope:** Replay of 542 AmbiEnt rows with existing rewrites and no cost for writing them. Agreement can be agreement on a wrong answer, and on 186 rows some rewrite lowered it.
- **Evidence:** published-data Replay gives 75.27% pair agreement against 72.92% expected for random choice.
- **Refuted by:** A fresh study where split-triggered rewriting does no better than random rewriting at equal total effort.
- **Depends on:** A-06
- **Source:** research/round2/README.md; research/round2/observed.json; Liu and others (2023), AmbiEnt
- **Origin:** agent-written

### T-08: Prevention of more consequential mistakes than are introduced by asking one question chosen by expected loss reduction, for people or agents at equal asking rate, on fresh tasks
- **Claim:** Asking a well-chosen question prevents more mistakes than it creates, enough to cover its cost.
- **Scope:** Proposed test on new cases with checkable outcomes and prices set in advance.
- **Evidence:** untested The README names it as the next test and no new participants have been enrolled.
- **Refuted by:** No reduction in loss against acting immediately or asking at random at the same rate.
- **Depends on:** T-02
- **Source:** README.md; research/PROTOCOL.md
- **Origin:** agent-written

### T-09: Reduction of consequential misunderstandings without extra delay or refusal from an agent instruction to state the wanted result, find the smallest distinguishing example, check evidence and only then ask
- **Claim:** The candidate instruction in the protocol helps an agent misunderstand less without asking or refusing needlessly.
- **Scope:** Proposed for human and agent trials in sandboxed cases. The protocol says the simulation cannot evaluate the wording.
- **Evidence:** untested research/PROTOCOL.md calls it a hypothesis that is deliberately not installed.
- **Refuted by:** A simple preview doing as well for less effort, or the instruction raising failed or forbidden actions.
- **Depends on:** T-08
- **Source:** research/PROTOCOL.md
- **Origin:** agent-written

### T-10: Fewer user questions and lower total cost from conditional answers than from clarification, for requests where a table of answers is acceptable and cheap
- **Claim:** Offering one answer per reading avoids questions and lowers cost when the user accepts that form.
- **Scope:** A 56-case sandbox with assumed prices. The saving vanishes if a table costs four units more.
- **Evidence:** tested Simulation only: 12 questions against 28 with lookup, total 192 against 224 units; the study runner for it was not re-run here.
- **Refuted by:** Users in a live study rejecting conditional answers or spending more time with them.
- **Depends on:** A-04
- **Source:** research/round2/README.md; research/round2/clarification.py
- **Origin:** agent-written

### T-11: Higher tool-task success at the price of more steps for tool agents allowed to ask about missing, wrong or unclear instructions
- **Claim:** A clarification method raised automated tool success in all six archived comparisons and always used more steps.
- **Scope:** One published study's Claude Haiku records, scored by its automated judge. Not verified user outcomes.
- **Evidence:** published-data Reanalysis of released records, for example 25 against 13 successes in 50 missing-information tasks.
- **Refuted by:** Independent runs where asking does not raise verified success.
- **Depends on:** none
- **Source:** research/round2/README.md; research/round2/observed.json; Wang and others (2025), EMNLP
- **Origin:** established science

### T-12: False settlement of a decision by agreeing observers when the true case is missing from the candidate list or the observers' records are wrongly joined
- **Claim:** Two views that agree can both be wrong, so agreement does not certify an answer beyond the listed cases and correct alignment.
- **Scope:** Enumerated partitions of four objects. The rates belong to that construction.
- **Evidence:** proved-under-premises Enumeration: 1,496 of 14,400 trials gave the same wrong answer from both views after removing the true object.
- **Refuted by:** An argument that agreement inside the list implies correctness when the truth is outside it.
- **Depends on:** A-01
- **Source:** research/round2/README.md; research/round2/interpretation.py
- **Origin:** agent-written

### T-13: Impossibility of detecting an unlisted explanation that agrees with a listed one at every observation the investigator is able to make, and detectability of specified alternatives by a deliberate audit
- **Claim:** An audit that widens the set of explanations can expose silent errors, but it cannot separate explanations that differ only where no observation is allowed.
- **Scope:** 64 constructed number sequences and specified wider families. Detection depends on the chosen alternatives and prior.
- **Evidence:** tested Constructed cases only: a balanced order-five audit caught 56 of 56 with no false alarm; the study runner for it was not re-run here.
- **Refuted by:** A policy restricted to the available observations that separates two explanations identical on all of them.
- **Depends on:** A-01, 45ck/interventional-epistemology-and-observational-completeness-in-open-software-systems#T-01
- **Source:** research/round6/README.md; research/round6/blind.py
- **Origin:** agent-written

### T-14: Failure of passively observed correlations alone to determine which of two variables causes the other
- **Claim:** Two toy causal models give identical observed pairs and different results when one variable is set.
- **Scope:** Two stipulated models. The intervention is simulated inside them.
- **Evidence:** proved-under-premises Direct calculation on the two models in research/FINDINGS.md.
- **Refuted by:** A function of the observed pairs alone that returns the right intervention result in both models.
- **Depends on:** 45ck/interventional-epistemology-and-observational-completeness-in-open-software-systems#T-01
- **Source:** research/FINDINGS.md; Pearl, Causality
- **Origin:** established science

### T-15: Underdetermination of a whole-grid path property by the counts of all its two-by-two patches once patch positions are discarded
- **Claim:** Two grids can have identical local patch counts while only one has a left-to-right path.
- **Scope:** Four-by-four binary grids. Keeping patch positions removes the effect.
- **Evidence:** proved-under-premises Exhaustive check of 65,536 grids found 670 unresolved groups.
- **Refuted by:** An enumeration finding no such pair.
- **Depends on:** 45ck/interventional-epistemology-and-observational-completeness-in-open-software-systems#T-01
- **Source:** research/round4/README.md; research/round5/grids.py; Minsky and Papert (1969), Perceptrons
- **Origin:** established science

### T-16: No added independent evidence from polling a sensor faster than its source updates or from repeating a reading whose error persists
- **Claim:** Repeated reads that return the same report or the same fixed error do not narrow the answer the way independent readings would.
- **Scope:** One ten-minute laptop battery trace and a noisy oscillator model. It does not give the sensor's internal sampling rate.
- **Evidence:** tested 121 polls captured 12 updates, and a fixed-error model was wrong 9.63% of the time against 0.76% with independent errors.
- **Refuted by:** Faster polling under an unchanged timestamp yielding new and independently correct information.
- **Depends on:** A-05
- **Source:** research/round3/README.md; research/round3/sensor.json; research/round2/README.md
- **Origin:** agent-written

### T-17: Possible loss of classification accuracy from adding a second physical sensor to a fitted classifier on held-out people
- **Claim:** Adding rotation readings to acceleration readings can introduce more errors than it fixes.
- **Scope:** Nearest-class-mean classifier on nine held-out people. At one sampling rate the extra sensor helped.
- **Evidence:** tested Archive replay fixed 85 errors and introduced 237 at full rate; the study runner for it was not re-run here.
- **Refuted by:** Joint readings never doing worse than one sensor across new classifiers and people.
- **Depends on:** none
- **Source:** research/round3/README.md; research/round3/motion.py; research/round3/motion.json
- **Origin:** agent-written

### T-18: Inability of majority pooling to let one better-informed late voter change a group answer when earlier votes are not tied
- **Claim:** Adding one correct ninth vote to eight earlier votes made the group right under both criteria in only 8 of 84 matched comparisons.
- **Scope:** Eight model responses pooled with a ninth. The ceiling comes from those recorded ballots. Two small FLAN-T5 checkpoints reached 0 of 84 when pooled.
- **Evidence:** proved-under-premises Counting argument plus a ballot-table check recorded in research/round4/README.md.
- **Refuted by:** A plurality rule as stated where one added vote wins under both criteria without an earlier tie.
- **Depends on:** none
- **Source:** research/round4/README.md; research/round4/results.json
- **Origin:** agent-written

### T-19: Strong dependence of a small language model's chosen interpretation on the order in which answer options are listed
- **Claim:** For two FLAN-T5 checkpoints, changing option order changed the selected meaning on nearly every case.
- **Scope:** Two quantised small checkpoints on 56 authored cases with forced letter scoring. No claim about larger models or people.
- **Evidence:** tested Local model runs: 55 of 56 cases changed on Small and 56 of 56 on Base.
- **Refuted by:** Stable selections across orders on a rerun of the same checkpoints and prompts.
- **Depends on:** none
- **Source:** research/round3/README.md; research/round3/small.json; research/round3/base.json
- **Origin:** agent-written

### T-20: Perfect scores on true or false ambiguity probes obtainable from the question template alone when each template has a fixed gold answer
- **Claim:** A high score on such probes does not show that a system understood the sentences.
- **Scope:** The archived AmbiEnt true or false files.
- **Evidence:** published-data A template-only shortcut got 4,692 of 4,692 probes right.
- **Refuted by:** The same shortcut failing on the pinned files.
- **Depends on:** none
- **Source:** research/round2/README.md; research/round2/evidence.py; Liu and others (2023), AmbiEnt
- **Origin:** agent-written

### T-21: Dependence of the smallest error-free one-word vocabulary size on how much side information the listener already has, and loss of a learned code when listener views change
- **Claim:** The more the listener already sees, the fewer words are needed, and a code learned under one view can fail under another.
- **Scope:** Small boards of objects with simulated speaker and listener. No claim about human languages.
- **Evidence:** proved-under-premises Exhaustive code search: minimum alphabet 4, 2 and 1 as side information grows.
- **Refuted by:** A smaller error-free one-token code for one of the enumerated settings.
- **Depends on:** none
- **Source:** research/FINDINGS.md; research/round2/README.md; Piantadosi, Tily and Gibson (2012), Cognition
- **Origin:** established science

### T-22: Missed interaction errors by boundary examples chosen only to catch previously known defects in a handed-over rule
- **Claim:** A test set that catches every known faulty summary of a rule can miss most new combinations of errors.
- **Scope:** One stipulated draft-qualification rule with rule-based readers. No human readers.
- **Evidence:** tested Constructed case: six probes caught 3 of 12 held-back mutations; the study runner for it was not re-run here.
- **Refuted by:** Probe sets built from known defects reliably catching held-back interaction errors.
- **Depends on:** none
- **Source:** research/round2/README.md; research/round2/transfer.py
- **Origin:** agent-written

### T-23: Frequent disagreement between relevance, surprise and engagement leaders among candidate stories for the same prompt
- **Claim:** Optimising one rating criterion often selects a different story from optimising another.
- **Scope:** Archived HANNA ratings with three raters per story, summed ordinal scores. No causal claim about creative briefs.
- **Evidence:** published-data No story led on all three criteria for 42 of 96 prompts.
- **Refuted by:** The same archive showing a common leader on nearly every prompt.
- **Depends on:** none
- **Source:** research/round2/README.md; research/round2/observed.json; Chhun and others (2022), HANNA
- **Origin:** agent-written

### T-24: Lower worst-case regret across uncertain case frequencies from minimax-regret observation plans, paid for with higher cost under the nominal frequencies
- **Claim:** A plan chosen to protect several priors reduces worst regret and costs more when the nominal prior is right.
- **Scope:** 180 generated four-world tasks, deterministic policies, priors chosen from outside the solver.
- **Evidence:** tested Generated tasks only: mean worst regret fell from 0.619 to 0.281; the study runner for it was not re-run here.
- **Refuted by:** Robust plans failing to lower worst regret against the supplied priors on an independent implementation.
- **Depends on:** T-02
- **Source:** research/round6/README.md; research/round6/robust.py; Boutilier and others (2006), Artificial Intelligence
- **Origin:** established science

### T-25: Saving from generated combined-reading questions only when a combined reading is priced below acquiring its parts
- **Claim:** Letting the system ask for parities of several bits helps often when a joint reading is cheap and rarely when each included bit is charged.
- **Scope:** All 256 three-bit decisions with a parity sensor and wrong choice cost 8.
- **Evidence:** proved-under-premises Enumeration: strict gains in 136 of 256 at a flat price and 6 of 256 with a per-bit charge.
- **Refuted by:** An enumeration of the same settings giving gains that do not depend on the price of joint readings.
- **Depends on:** A-04
- **Source:** research/round6/README.md; research/round6/bounds.py
- **Origin:** agent-written

### T-26: Discovery of hidden history differences from counterexamples by a learner that can reset a deterministic system and try chosen action sequences
- **Claim:** A learner can split histories it had merged, using only responses to action sequences within supplied controls and limits.
- **Scope:** Bounded experiments on software components and toy machines. A distinction beyond the tried horizon stays invisible.
- **Evidence:** tested On software and synthetic controls only; the study runner for it was not re-run here.
- **Refuted by:** Fitted states that contradict replayed observations after refinement completes on a deterministic component.
- **Depends on:** A-08
- **Source:** research/round7/README.md; ambiguity_lab/progression.py; Angluin (1987), Information and Computation
- **Origin:** established science

### T-27: Fewer queries to reach the same prediction accuracy from proposing trials with learned rules or a reused diagnostic experiment, excluding the cost of finding them
- **Claim:** A learned experiment or rule can shorten later learning on a related system, but finding it may cost more than one reuse saves.
- **Scope:** Selected software tasks. On the whitespace task alone reuse cost more, and adding shared examples and checks shrinks the saving.
- **Evidence:** tested Software replays: 1,616 against 3,404 queries over seven tasks, and 317 against 673 with a diagnostic that cost 6,558 to find; the study runner for it was not re-run here.
- **Refuted by:** No saving on independently selected components.
- **Depends on:** A-08
- **Source:** research/round7/README.md; research/round8/README.md
- **Origin:** agent-written

### T-28: Extension of the set of predictable functions by learned growing-memory or synchronised-field operations beyond every fixed finite composition of the starting operations
- **Claim:** Some learned programs express functions that the starting languages cannot express at any length.
- **Scope:** The mathematical languages without length limits. The shipped interpreters cap lengths, and the interpreter and primitives are supplied by people.
- **Evidence:** proved-under-premises Growth-rate and pumping-lemma arguments written in the round 8 and round 10 reports.
- **Refuted by:** A fixed finite composition of the starting operations computing the same function at all lengths.
- **Depends on:** none
- **Source:** research/round10/README.md; research/round8/README.md
- **Origin:** agent-written

### T-29: Transfer of learned model-building procedures to longer inputs and wider alphabets where a greedy state-merging builder fails, within deliberately related task families
- **Claim:** A procedure found on small tasks and adopted only on strict gains can predict new tasks in the same family with no errors where the greedy builder errs.
- **Scope:** Constructed families that share structure by design. No ordinary Python behaviour adopted a new procedure.
- **Evidence:** tested Constructed tasks only: 0 against 797 and 473 misses of 2,048; the study runner for it was not re-run here.
- **Refuted by:** Errors by the adopted procedures on new encodings of the same families.
- **Depends on:** A-08
- **Source:** research/round9/README.md; research/round9/transfer.py
- **Origin:** agent-written

### T-30: Survival of errors past any finite set of checks when system behaviour changes under a condition that no check exercises
- **Claim:** Passing a bounded audit does not show that a learned model is right on longer or differently conditioned inputs.
- **Scope:** Black-box learning without a bound on the system's size. With known finite machines, checking all reachable state pairs does prove agreement.
- **Evidence:** tested Imposed changes at length 13 and 23 and after a given prefix escaped audits.
- **Refuted by:** A bounded black-box audit guaranteeing correctness without assuming anything about the system.
- **Depends on:** none
- **Source:** research/round9/README.md; Moore (1956), Gedanken-experiments on sequential machines
- **Origin:** established science

### T-31: Higher later search cost from skipping procedure search on already solved tasks when later related tasks need the skipped building blocks
- **Claim:** Skipping work that looks unnecessary can make a later search far more expensive.
- **Scope:** One four-stage sequence whose last stage repeats the first task.
- **Evidence:** tested One constructed run: 183,577 partitions with skipping against 83,067 without; the study runner for it was not re-run here.
- **Refuted by:** Skipping never raising total search work across independent task sequences.
- **Depends on:** T-29
- **Source:** research/round9/README.md; research/round9/bypass.py
- **Origin:** agent-written

### T-32: No reliable gain from further rounds of a learner improving its own search order beyond the first adopted improvement, on fresh composed tasks
- **Claim:** Later self-improvement rounds of the search order did not dependably beat the first adopted order on fresh tasks.
- **Scope:** Bit-string tasks built from shared generators. One later round did repay its own cost under repeated workload assumptions.
- **Evidence:** tested On 120 synthetic tasks: 18 solved originally, 55 after round one, 48 after the final round; the study runner for it was not re-run here.
- **Refuted by:** Later rounds solving more than the first adoption across independently generated task populations.
- **Depends on:** A-04
- **Source:** research/round10/README.md; research/round10/transfer.json; research/round7/README.md
- **Origin:** agent-written

### A-01: Closed candidate set assumption that the true case is among the listed interpretations or worlds
- **Claim:** The solver assumes someone has already listed the relevant alternatives, including the true one.
- **Scope:** All exact solver results. When it fails the program can settle wrongly without noticing.
- **Evidence:** untested It cannot be checked from inside the model, and docs/MODEL.md states it as a boundary.
- **Refuted by:** An observation no listed case predicts, or an outcome showing the true case was absent.
- **Depends on:** none
- **Source:** docs/MODEL.md; README.md
- **Origin:** agent-written

### A-02: Supplied acceptable-action sets and losses are correct and complete for each listed case
- **Claim:** People supply which outputs are acceptable and what mistakes cost, and the program takes them as given.
- **Scope:** All solver and planner results.
- **Evidence:** untested The README says a mistaken label can overturn the conclusion.
- **Refuted by:** The person concerned rejecting an output that the supplied set calls acceptable.
- **Depends on:** none
- **Source:** docs/MODEL.md; docs/OBSERVE.md; README.md
- **Origin:** agent-written

### A-03: Deterministic truthful stable answers assumption for the zero-error solver, with questions that do not change the thing being asked about
- **Claim:** Each question has one fixed true answer in each case and asking it changes nothing.
- **Scope:** The `solve` planner. The `observe` planner instead takes a supplied noisy channel.
- **Evidence:** untested docs/MODEL.md lists mistaken answers and changed preferences as effects the exact arithmetic does not repair.
- **Refuted by:** Respondents giving wrong or changing answers, or changing preference because they were asked.
- **Depends on:** none
- **Source:** docs/MODEL.md
- **Origin:** agent-written

### A-04: Assigned prices, case weights and error costs stand in for the real costs and frequencies in every cost comparison
- **Claim:** Units per question, sensor reading, mistake or operation are chosen by the authors and are not measured money or time.
- **Scope:** All cost, payback and saving figures.
- **Evidence:** untested No staff time, battery use or financial saving was measured.
- **Refuted by:** Measured real costs reversing which policy is cheapest.
- **Depends on:** none
- **Source:** research/round5/README.md; research/round10/README.md
- **Origin:** agent-written

### A-05: Conditional independence of separate observation errors given the true case
- **Claim:** The noisy planner treats separate answers as independent unless a shared source is modelled.
- **Scope:** The `observe` planner and noisy studies. Copies treated as independent inflate confidence.
- **Evidence:** refuted It does not hold in general: the repo's own copied-report case cost 44/7 against 25/7 when the shared source was modelled.
- **Refuted by:** Already refuted as a general rule; it remains an input condition to check for each case.
- **Depends on:** none
- **Source:** research/round5/README.md; research/round5/stress.py; docs/OBSERVE.md
- **Origin:** agent-written

### A-06: Archived crowd votes and archived records can stand in for new readers answering the same items
- **Claim:** Sampling from recorded votes is treated as informative about what further readers would do.
- **Scope:** The vote and rewrite replays. The same people may contribute to many items, and no new participants took part.
- **Evidence:** untested Reader independence cannot be measured from label counts.
- **Refuted by:** A prospective study with new readers giving materially different disagreement rates.
- **Depends on:** none
- **Source:** research/round3/README.md; research/round2/README.md
- **Origin:** agent-written

### A-07: Small authored and generated cases are informative enough to suggest which policies are worth testing on real tasks
- **Claim:** Results on constructed cases are used to choose the next real study, not to claim effects in use.
- **Scope:** The research programme as a whole.
- **Evidence:** untested No deployment, field trial or independent user review is reported.
- **Refuted by:** Prospective tasks repeatedly reversing the ranking of policies seen on constructed cases.
- **Depends on:** none
- **Source:** research/PROGRAMME.md; research/round7/README.md
- **Origin:** agent-written

### A-08: The system under study behaves as a deterministic resettable process representable by a bounded state machine or program within the supplied operations
- **Claim:** The learners assume a reset works, repeated trials answer the same way and the behaviour fits the supplied representation.
- **Scope:** Rounds 6 to 10 learners. Runtime versions broke the same-behaviour assumption once for a Python parser.
- **Evidence:** untested Not established for any outside system; one runtime difference was found and handled by keeping both profiles.
- **Refuted by:** A component giving different replies to the same sequence after reset.
- **Depends on:** none
- **Source:** research/round7/README.md; research/round9/README.md
- **Origin:** agent-written
