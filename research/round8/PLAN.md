# Inventing a language and its experiments

[Series 7](../round7/README.md) learned tests inside a fixed finite-state representation. Our question is whether a learner can construct reusable executable syntax and operations from small observations, then decide whether using them is worth the cost.

## Claims and ways to lose

1. Supply anonymous token indices, a binary response to each reset trial, a small initial sample, computation limits and general induction machinery. Withhold task names, meanings of tokens and the evaluator implementation from the learner. Infer categories, productions, dependencies between slots and their direction. Keep the resulting programs inspectable and runnable on new words.
2. Test whether recursion and simultaneous updates do more than rename examples. Compare exact lookup, a regular predictor, the previous active learner, expansion to observed depth only, the induced grammar, and the new coupled representation. Find an explicit pair a simpler representation collapses. Test extrapolation and variable renaming. Any claim about a restricted language needs a stated bound or an argument independent of the benchmark.
3. Invent transformations of earlier queries. A program can reuse a learned constituent in a new context or change several parts of a word at once. Test programs on new inputs. Compare with breadth, fixed edits, prior procedures, a broken binding control and ablations. Count each distinct request, primitive actions, independent selection labels and time spent on discovery separately. Compare at shared resource limits.
4. Separate acquisition, selection and final testing. Selection may reject both inventions. Preserve per-task score changes, ties, errors and regressions. Include a simpler regular case and a rule whose first exception is outside discovery. Never expose final outcomes to induction or selection. Keep failed experiments. A useful task-specific procedure is different from a universally better discovery method.

## Evaluation sequence

Develop on constructed repetition, nesting, mirror, copying and finite controls. Freeze the learner and evaluation design in Git before scoring the real panel. Include distinct larger alphabets, several action permutations, unseen compositions and longer words. Independently implemented library behaviours will include data formats, structural parsing and text transformations. All inputs will be local synthetic values. No network requests, user data or external effect belongs in a teacher. Read-only observations of software support claims about those interfaces only.

Use a separate labelled panel of short new examples to select between the models. In a second comparison, price selecting among acquisition strategies by charging for all tried branches. Use disjoint longer sequences for final evaluation. Score positive and negative trials separately, including near misses. Repeated alphabets and words for a task do not constitute independent systems. Preserve the boundary between investigator-designed mechanisms and the actual discovered rules. A human extension after seeing the final scores needs a new test panel.

## Freeze before running the software tasks

Use all observations through length three. For three-field systems the initial sample also includes singleton demonstrations since a minimal nonempty example needs five tokens. Cap extra discovery at four queries through length ten. Compare the same training-only selection under each acquisition schedule and at prefixes capped by the invention branch's actual questions or actions. Truncate recursive tuple derivations at the minimum depth sufficient for all positive observations as an expressivity control.

Use four alphabet orderings per task. Hold 12 valid words and 12 single-substitution near misses of lengths 11–14 for selection. On each task freeze all decisions before generating 128 new matched pairs of lengths 15–28 and 96 uniform trials. Seed 708217 with offset 100 for final labels. Primary comparison is errors on matched pairs. Report uniform errors separately and the number of calls needed to find examples. The two distributions answer different questions.

After the initial controls exposed a simple regular task, we added a staged selector. Keep the best starting language if it has zero validation errors. Otherwise compare the original and post-experiment representations and allow the previous state learner to win outright. Charge the extra branches even when discarded. This selector is exploratory on the seven controls. Freeze it before measuring the twelve systems in `software.py`. Record the behaviour of the previous learner separately. The code specifies the fixtures, short training examples, case generators, budgets and every tie rule.

The novelty comparison asks whether prepending and appending fixed material can reproduce the observed experiment on the given operand. This is a deliberately limited test. Distinctness from every possible general program is outside scope.

The first prospective run halted while constructing the HTML selection examples. The renderer split a complete encoded entity at its leading ampersand and could not represent the remaining letters. No aggregate result was produced. The first three tasks had run in memory. Fix the renderer to prefer the longest matching token, preserve the task, seeds, budgets, learner and evaluator, then rerun the full panel. This is an evaluation fixture correction after the freeze.

## Conditional rules after the first software results

Both capitalisation and run grouping defeated uniform updates. Add a second induction procedure after seeing this result. When the initial language fails a check, infer states from the output changes required by each possible one-token extension. Measure proposed edits, try replacements on rejection and merge equal emission signatures. Permit zero to two output tokens per new input token. Only replace the starting program if the new model strictly reduces selection errors. Withhold any incomplete or contradicted candidate.

The two motivating tasks are revisits. Freeze seven other behaviours for separate scoring. Include prefix-dependent and non-prefix operations, a one-to-many case and a simple transformation. Compare an additional allowance of 24 versus 512 calls. Score a control using the same measurements with state changes removed. Keep the same short, selection and test length separation with new seeds. The comparison includes the cost of checks and all rejected attempts.

## Learning to revise earlier output

The conditional system could not account for trimming both ends or sorting. A new procedure infers local replacements and optional boundary conditions from observed changes. Use a bounded beam of eight programs through six rules, retaining only complete fits. After induction on two-symbol inputs, let the best program predict the next trial on three-symbol inputs. In the control, try the unchanged input as output first and then use the same enumeration, rule search and selection procedure.

Run the entire progression with a shared cache and at most 512 new calls. Use strict validation improvement and stop at zero validation errors. Compare the two earlier failures and seven unseen tasks separately with seeds 82732 and 82733 and the same selection, final test and permutation design. Test prediction errors, disagreement with acquired answers, additional questions and actions, and the cost of the proposed edits relative to the unchanged-input control. Reversing the input is a control that the earlier language should already handle.

## A context that short training missed

The edit language removed edge spaces but missed 228 cases with repeated internal spaces. When selection errors persist, try replacing a required boundary in a learned edit by a neighbouring symbol. Eliminate variants inconsistent with the logged acquisition. Generate a new question from competing outputs for sources up to length four. Allow up to four additional queries inside the same discovery budget and accept only strict improvement.

Leave the preceding comparison frozen with this step disabled. Use a fresh selection panel and longer evaluation sequences for the motivating example. Add controls that keep interior runs, collapse them to one, or allow two repetitions. These controls deliberately test the length limit. Their short responses through three source symbols are identical. This is a mechanism check after seeing the earlier failure.

## Challenging a perfect fit

The limit-two control had no selection errors. Test a separate optional audit on an apparently consistent edit program. Invent progressively wider local contexts by repeating the source of a learned shortening rule, preserve those context tokens, and ask about differing predictions between flanking symbols. Use one, two or four context levels and at most eight additional trials per arm. Retain the old program on incomplete separation. Require compatibility with the available training and selection readings. Only include probes through length 16.

Use the previous selection seed for reconstruction, then test lengths 21 to 40 with a new seed 74159. Include run limits two through five, an effectively unbounded case, and a case where the rule depends on the presence of a different token. These are deliberately constructed controls to find a stopping failure, not new independent software systems. This audit is outside the earlier comparisons and is opt-in.

## When the winner contradicts a measurement

A post hoc run of all 26 demos found two errors on acquired inputs for the JSON interface despite zero misses on both longer panels. The old grammar also failed at lengths four through six. Try a two-stage language. Search for a symbol whose observed repetitions can be contracted before inducing syntax. Keep it only if every acquired label is consistent and selection errors do not increase. Keep all earlier experiments frozen. The new default spends no extra measurements.

Test an optional experiment generated by the new representation. Compare repetition without a limit against the longest consecutively accepted pure run. Ask about the first unknown extension and repeat with allowances of one or two questions. Refit the limit only when the result fits all observed answers and preserves selection performance.

Compare the original, two-stage and both probing variants on every nonempty word of lengths one through seven. Count the full census separately from the common unqueried subset. Only length seven was unexamined during the original JSON diagnosis. Use the digit zero as an ordinary JSON control. Include constructed teachers that allow three or four digits and one that limits only the top-level number. These probe whether the same available observations can support incompatible predictions in other contexts. They are related variants of one parser. Keep these census results separate from the matched-pair CSV.

## Separating two parsers that agree on every starting example

The lexical repair still accepted `[[]1]` and 38 other errors on the five-token JSON census. Try a second interpretation of the learned categories. Preserve the equivalence of whole accepted words but split the categories of partial fragments. Recompile the productions and check every known answer. Test at most one new word, the shortest disagreement in length then token order among the first 4,096 nonempty words. If the candidate contradicts known answers or the search runs out, retain the original and report why.

Use JSON with `[`, `]`, `0` and XML with `<a>`, `</a>`, `<x/>`. Supply every nonempty word through length three and the same twelve deeper nesting examples and twelve damaged versions. Check equality of all starting answers before learning. Include a constructed XML variant limiting each element to two children. This variant can defeat a single experiment. Enumerate all words through length nine after freezing the choice. Report each parser and count both false positives and false negatives, excluding any known or measured words from the fresh score. Compare always keeping, always splitting and choosing from the measured answer. For the original five-token JSON revisit, repeat the census and add length eight as the new test. This is a targeted design after inspecting the earlier failures.

## Languages between the two extremes

A two-child control failed after the original and split grammars agreed with all measurements except one. The original grammar can repeat some of its nonterminal expansions indefinitely. Test a new constructor that replaces a partial category by several states counting direct self-calls within the current complete constituent. Each complete constituent resets the count. No rule names, delimiter roles or token identities are supplied to the constructor.

Try finite counts from zero through four against the unchanged grammar. Eliminate candidates contradicted by starting answers. Ask the shortest separating word in length then token order for the smallest remaining count, charging each answer once. Stop on a decisive answer, a conflict or the query limit. Keep the broad grammar provisionally when the measurements have not exposed a ceiling. Compare one and four questions. Track which candidate counts remain possible. Use the matched JSON and XML tasks, revisit the two-child case, add constructed limits three through five and a root-only ceiling of two. The last challenges the assumption of a common bound. Reuse the starting examples and deeper checks. Enumerate through length ten, withhold the union of measurements from the common score and show the previously unexamined length ten separately. These trials extend a diagnosed mechanism and do not constitute independent replications of the XML interface.
