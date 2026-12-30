# Discovering variables and experiments from observations

**A system can learn useful new measurements and procedures inside a supplied experimental interface.** It can discover that two histories it treated as identical require different predictions. It can then construct a new test, rebuild its explanation and reuse that experiment elsewhere. Our evidence for improving the discovery procedure itself is mixed.

The strongest example came from running the same experiment on two installations. The learner had collected **96 identical observations** on each. Comparing the actual responses to further experiments uncovered a six-action test that separated them. Reusing that test on one installation led to the same 21-state explanation in **317 queries instead of 673**. The other installation needed no repair. Finding the test in the first place cost 6,558 queries.

[Try the command](../../docs/EXPLORE.md) · [Study plan and changes](PLAN.md) · [Learner](../../ambiguity_lab/progression.py) · [Reproduce](#reproduce)

## What came from the learner

| Object | Supplied by the investigator | Learned from responses |
|---|---|---|
| Variable | The ability to reset and try action sequences | Which histories need different predictions, including a file position distinction |
| Concept | Equality of outputs and a way to concatenate actions | An executable future test such as four successive reads. A state groups histories with the same measured answers |
| Explanation | Deterministic state transitions as the representation | The number of states, paths to them, transitions, outputs and successive revisions |
| Experiment | Available controls, limits and a way to propose words | Concrete action sequences, counterexamples and follow-up contrasts |
| Discovery method | Anonymous loops, a scoring procedure and later an edit operation | Loop bodies and context from failures, their selected combination, then 11 executable rewrite rules from software behaviour |

The learner sees opaque indices and the final response to each sequence. It cannot inspect the implementation or the labels used for scoring. We wrote the adapters, chose the components, supplied the languages for measurements and programs, and introduced the second kind of program after reviewing the first results. There is no evidence here of unrestricted invention of scientific methods, physical sensors or objectives. A predictive state need not correspond to a unique internal cause.

## Two installations that looked identical

The [markup adapter](../../ambiguity_lab/components.py) feeds one of three characters per action into Python's standard HTML parser and records the text callbacks during the final action. In the original order, all 96 discovery queries, their replies, the refinements and the fitted model were identical. The longer evaluation scores were different. This was an unplanned finding during reproduction.

1. [Record both response panels](profiles.json). Each contains every nonempty sequence through length seven. The installed Python 3.9.6 and 3.12.16 environments gave different responses on 72 of 3,279 sequences. Those version numbers identify the two runs. Other builds can behave differently.
2. [Find the shortest distinction](profiles.py). No sequence through length five separated them. The first shortest word in lexicographic order was `010021`. On its last action one parser delivered the letter a and one delivered no text. We call these observed profiles `echo` and `silent`. The probe distinguishes those two records only.
3. [Challenge the explanation](shift.py). The shared model predicted a. On the silent profile ordinary search through 384 queries left 118 errors on 2,048 fresh length-15 sequences. Inserting the diagnostic exposed a contradiction. With the original ten-action limit, the repair stopped after 204 queries, still contradicting 29 readings. Detection alone left the same 118 errors.
4. Allow up to 24 actions for follow-up measurements. On a **different** set of 2,048 length-26 sequences, both methods started with 142 errors. At 384 queries ordinary search still made 142 errors. Reuse of the diagnostic reduced this to 56. By 768 queries ordinary search caught up. Both methods made zero errors on the echo profile throughout.

| Silent profile, same final model | First completed 21-state model | Actions through that version | Misses at 384 queries | Misses at 768 |
|---|---:|---:|---:|---:|
| Ordinary search | 673 queries | 4,148 | 142 | 56 |
| Reuse the diagnostic | 317 queries | 2,359 | 56 | 56 |

The comparison uses the same initial transcript. The 384-query runs cost 1,790 and 2,623 actions respectively. At the first completed 21-state model both queries and actions were lower with the diagnostic. The separate **6,558 queries and 42,648 actions** for discovering it exceed the saving on one reuse. A user who already has the comparison can run one six-action test. We did not measure repeated demand or the cost of finding two relevant evaluators.

[Ten-step limit](shift.json) · [Extended search](extended.json) · [Other installation](extended-echo.json) · [Automatic retry](frontier.py) · [Costs and all seeds](frontier.json)

The [final follow-up](frontier.json) expanded the horizon only when a pending correction hit the length limit. It reused every reading. The diagnostic triggered a retry after 204 queries and ordinary search after 560. On a fresh length-27 panel both missed 49 of 2,048 cases at 768 and 1,536 queries. Random proposals at 1,536 queries missed 14 to 107 cases across six seeds. All six ended with at least five contradicted observations, some with hundreds. Selecting the most favourable seed after testing would exaggerate progress. The [echo runs](frontier-echo.json) stayed at three states with no errors in this panel.

**Practical rule.** If a failed prediction is still pending when the sequence limit is reached, allow longer follow-ups before spending more on short probes. If a fitted model has no known contradictions, reserve some trials that were never used to build it. Both checks have costs and neither guarantees correctness.

## How a missing variable appears

A query is a finite word of action indices. Its cost in actions is its length. The teacher resets before each query and returns the final output. An experiment is committed before the output is read. The learner starts with one state and a prediction for each final control.

Suppose a trial contradicts that prediction. Walk along the predicted path, replacing longer prefixes of the trial with the short histories representing their proposed states. At one end the output is observed truth and at the other it is the failed prediction. Some adjacent replacements must therefore disagree. They expose two histories assigned to the same state and one common continuation that produces different replies. Add that continuation to the list of tests. Rebuild the state table from measured signatures, then check all earlier observations again. A budget interruption preserves the last complete model and the unresolved witness.

On the four-byte reader, the original model treats starting fresh and having already read once as equivalent. Four further reads yield a byte in the first case and an empty result in the second. The discovered tests use four, three, two and one read respectively. Deleting any one of them merges two of the five represented states. In contrast, one test in the cursor example can be dropped without merging any represented state. Dropping a test here means deleting a column of the observed signature table. It does not prove an equivalent learner could have been trained without it.

| Synthetic control | Errors after each completed version on all 26,244 length-8 and length-9 sequences |
|---|---|
| Memoryless | 0 |
| Retains previous setting | 4,373 → 0 |
| Delayed response after four steps | 4,536 → 163 → 163 → 0 |
| Response outside the six-step horizon | 4,374 → 1 |

The last machine is indistinguishable from a retaining control through the training horizon. Its final remaining error is a genuine unobserved distinction. [Executable controls](controls.py) · [State tables and witnesses](controls.json)

This approach is related to [Angluin's learning by queries and counterexamples](https://www.sciencedirect.com/science/article/pii/0890540187900526) and [Vaandrager's account of active model learning](https://www.labri.fr/perso/anca/Games/Bib/vaandrager-model-learning.pdf). We use bounded experiments in place of an oracle that can certify equivalence. Learning reusable procedures also has precedents in [DreamCoder](https://arxiv.org/abs/2006.08381) and [program search with an evaluator](https://www.nature.com/articles/s41586-023-06924-6). This implementation uses deterministic search and seeded controls. We claim no new general learning theorem.

## Can it improve how it looks for evidence?

### Learning procedures on controls

[Program construction](../../ambiguity_lab/methods.py) · [Calibration](methods.py) · [Initial scores](initial.json) · [Frozen library, lineage and full search](methods.json)

The program extractor renames controls by first appearance, finds repeated adjacent blocks, and allows the number of repeats and assignment of roles to change. A failure with the form `ABBC` can produce `ABⁿC`, with distinct A, B and C. Rebinding the roles generates tests on a different interface without knowing which control means rewind or inspect. The predefined list contained repetition, alternation and repetition followed by a different control.

Seven sources supplied training failures. We obtained 19 candidate generators. A forward search added a program only when it reduced errors on a separate five-task calibration set. The initial calibration gave very little weight to rare events. Both lists selected simple repetition, making 13 errors in 1,740 cases against 22 with local construction alone.

We kept that result and gave both searches 48 extra known-trigger trials per calibration task. This is a human change to the evaluation distribution. The learned portfolio then selected `ABⁿC` followed by `Aⁿ` and missed 109 of 1,980 cases. The selected fixed list missed 157 and local construction missed 189. We [froze both runs](https://github.com/45ck/ambiguity-lab/commit/60c9845) before running the first transfer panel. Responses were cached by task and sequence. Mining took 2,452 queries and 11,288 actions. The second calibration added 3,276 distinct requests and 33,189 actions, including the scoring examples. These costs cover the retained fit. The exploratory first fit is recorded separately.

### Transfer to real software

[Trial harness](transfer.py) · [Results, per-order costs and example logs](transfer.json)

The first panel contains a file reader, a separate file inspector, two streaming text decoders, a SQLite transaction, a SQLite cursor and a memoryless control. Each of the six input permutations receives the same physical evaluation sequences. Each run allows 96 distinct training queries of length at most ten, followed by 243 seeded random and 105 structured length-13 trials. Structured examples include periodic words and changes of control. The totals are descriptive. The **14,616 predictions** include repeated physical cases across permutations. They do not represent 14,616 independent environments.

| Method | Random misses | Structured misses | Total misses | Training actions on targets | Misses at common action cutoff |
|---|---:|---:|---:|---:|---:|
| Breadth first | 294 | 192 | 486 | 14,105 | 486 |
| Construct locally | 304 | 192 | 496 | 14,839 | 496 |
| Selected fixed method | 329 | 86 | 415 | 17,403 | 540 |
| Use all three fixed methods | 1,260 | 288 | 1,548 | 22,110 | 1,800 |
| Learned portfolio | 55 | 6 | **61** | 20,770 | 417 |

The cutoff uses the last finished version affordable at the smallest observed action allowance for each task. It is a retrospective comparison. At 96 queries the portfolio improved on breadth in 14 runs, tied in 27 and lost in one. Against its one-state starting point, 3,648 errors fell to 61. Restricting the portfolio to the first completed refinement left 927 errors. This truncation tests the value of later revisions without retraining a separate one-test policy.

Fresh calls confirmed both predicted outputs for 241 of 247 shortest state contrasts. Two unfinished inspector revisions accounted for 20 known contradictions. The UTF-8 signature decoder made 51 longer-sequence errors across six orders despite matching all acquired readings. The memoryless control gained nothing. The harness independently repeated each of 5,964 distinct physical input words across the panel before sharing replies.

One of 12 shuffled program assignments tied the selected method at 61 errors. Several shuffled choices beat it at the common action cutoff. Breadth given the retained method's amortised training allowance reached **114** errors at 232 requests per run. This allowance divides 5,728 by 42, rounds down and omits the exploratory fit. It is a comparison of query counts, with no assumption that training and target calls have the same real price.

### Learning again from real failures

[Edit induction](revise.py) · [11 executable rules and sources](edits.json) · [Recursive application](../../ambiguity_lab/rewrites.py) · [Second panel](second.json)

We introduced an edit language. The algorithm learned substitutions from unequal-length history contrasts and from cases where deleting one action restored a correct prediction. It can recursively substitute a longer experiment for a matching suffix, preserving shared control roles. It used the seven original identity-order transcripts and 466 further queries. The original test labels were excluded. The [rules were frozen](https://github.com/45ck/ambiguity-lab/commit/e2389a0) before a second panel of six new interfaces.

On the silent profile, ordinary search, the earlier learned loops and the combined revision all missed **732 of 12,528** trials. Edits alone missed 745. Seven of twelve shuffled edit libraries did better than the combined revision. The best shuffled result was 491. Breadth with amortised training credit missed only 194. All 650 pairs of states in the combined revision passed their replay checks, even though six runs got worse than the initial explanation. The [echo profile](second-echo.json) gave 624 misses for each of the three tied methods.

**The second generation failed to show a general improvement.** The new tasks included line reading, truncation, grouping, a UTF-16 decoder, markup callbacks and a second memoryless control. Some families are related to the earlier tasks. An independently chosen population would be a stronger test.

### Deciding when to keep an earlier explanation

[Selection code](selection.py) · [Silent results](selection.json) · [Echo results](selection-echo.json)

After seeing the grouping regression, we compared the current explanation with previous versions using 24 unused length-ten trials. We selected the lowest error count and favoured the latest on ties. A separate branch spent the same 24 queries on continued learning. Both were evaluated on the same fresh 417 length-fourteen trials per run. These interfaces were already familiar, so this is exploratory.

| Across 78 runs | Queries | Actions | Silent misses | Echo misses |
|---|---:|---:|---:|---:|
| Latest after 96 | 7,488 | 35,691 | 1,253 | 1,133 |
| Use 24 checks | 9,360 | 54,411 | 611 | 491 |
| Use 24 more training queries | 9,360 | 46,622 | 1,229 | 1,109 |

Selection changed seven decisions. All six gains came from six orderings of the **same grouping interface**. One truncation case regressed. On the inspector, spending the extra queries on training eliminated errors that selection retained. These data do not establish a universal preference for checking.

## Physical observations

[Sensor experiment](motion.py) · [All selected measurements, costs and controls](motion.json) · [Pinned source](../round3/sources.json)

We used raw total acceleration from [UCI Human Activity Recognition Using Smartphones, Anguita and colleagues](https://archive.ics.uci.edu/dataset/240/human+activity+recognition+using+smartphones). The official split has 7,352 training windows from 21 people and 2,947 evaluation windows from nine different people. Earlier series used this archive. This is an exploratory reanalysis of recorded movement. The system never intervened on a person or collected new physical data.

Each axis is discretised by its training quartiles. Begin with 12 counts of individual symbols. Extend each surviving pattern by one sample on the same axis, count overlapping occurrences and rank candidates by association with the current classifier's residuals. Keep up to eight per round with support in at least ten windows. Refit a regularised linear classifier. The full model contains 52 measurements through length six. All models are fitted before loading the evaluation windows.

| Measurement | Correct of 2,947 |
|---|---:|
| Last triaxial reading | 1,529 |
| Unordered symbol counts | 2,016 |
| Mean, standard deviation and range on each axis | 2,222 |
| Through length two | 2,259 |
| Through length three or four | 2,288 |
| Through length five | 2,285 |
| Through length six | 2,282 |
| Shuffle time before learning and evaluating | 2,152 |
| Shuffle only evaluation time | 1,861 |

The full model corrected 389 errors and introduced 123 relative to unordered counts. Eight people gained and one lost. Twelve random collections of 52 measurements averaged 2,188 correct and the best tied the learned collection. Six label permutations gave 391 to 1,030 correct. The unusually high first shuffled result is retained. Single windows are correlated within people. The counts do not establish a new best classifier, and discovering longer patterns did not keep improving accuracy. Each full-window comparison reads 384 scalars. This experiment changes how readings are combined, without saving sensor measurements.

## Reproduce

From the project root, the first two commands need Python 3.9+ with SQLite. They use only local components. The second verifies the full matching profile, all generated controls, both method fits, the packaged procedures, both transfers, model selection and the runtime follow-ups. Unknown runtime behaviour fails verification. The `--write` option replaces generated files and is unnecessary for checking.

```sh
python3 -m research.round7.profiles --verify
python3 -m research.round7.run
python3 -m unittest discover -s tests
```

For the optional physical replay, install NumPy and obtain the pinned UCI archive. The fetch command is the only network step in this sequence. It stores data outside Git. A reference run used Python 3.12.16 and NumPy 2.3.5.

```sh
python3 -m research.round3.sources motion
python3 -m research.round7.run --raw research/round3/cache
```

The stored source panels can be recreated with `python3 -m research.round7.profiles --capture` in the two environments. Regenerating only one panel cannot establish the contrast. The physical archive, private records and workstation metadata are excluded from the results.

## Verification and remaining uncertainty

The CLI inventory covers 13 systems, four policies, query limits, prediction, checking, comparison, JSON and invalid input. Tests also cover repeated proposals, cancellation by limits, measured contrast replay, cache conservation after a restart, control renaming and an independently generated collection of small state machines. The first cross-runtime replay failed on the markup results. Preserving both profiles and checking local responses fixed the mistaken assumption that the standard library behaved identically. Rebuilding and testing the installed wheel checks that the learned procedures travel with the code.

The highest-value next test is a prospective comparison on independently selected components with the cost of obtaining references included. In particular, test a rule that decides when to reopen a short search or spend a query on a previous explanation. Keep one group of environments hidden until that rule is frozen. The current results give reasons to try it and counterexamples against always doing it. There is no evidence yet about deployment, user adoption or open-ended autonomous science.
