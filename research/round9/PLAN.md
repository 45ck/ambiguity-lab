# Learning how to construct a representation

## Question and boundary

Can a system learn a reusable procedure for deciding which histories become the same state, test that procedure on other tasks, replace an incumbent procedure, and recognise when to go back? Can procedures that survived earlier trials change which procedures the next search can create?

The existing fixed learners in series seven and eight supply controls and an unresolved case. In particular an XML limit at the outermost node is observationally identical to a uniform limit on shallow questions. A uniform counter cannot represent both answers to a change of scope.

The learner will receive finite prefix-closed observations over anonymous input symbols and nonnegative integer outputs. Human investigators choose a vocabulary of sequence operations, a state-machine interpreter, sources of evidence, budgets, a scoring rule and task families. The learner may compose arbitrary bounded pipelines and join their results to form a partition of histories. Each such program is a **builder**. Executing the same program on a new observation table must emit a new state graph with its own transitions and output labels. Discard the builder during prediction. Neither task IDs nor future evaluation words may be used in generation.

## Comparisons and stopping rules

1. Compare synthesis to fixed projections, bounded future-response tables and a greedy state merger. Include the previous active learner where its interface applies. Count unresolved or incomplete predictions as errors. Distinguish an actual contradiction from an unobserved transition. Record search effort separately from labelled calls. A simpler viable solution is a genuine control.
2. Use separate discovery, promotion and final tasks. Perform selection or replacement before loading the final labels. Promote only on a strict reduction in errors with no loss on any promotion case. Keep the old procedure on ties and preserve it for rollback. Test a changed environment, no change, unresolved alternatives and a misleading promotion set. If two candidates disagree, find the shortest separating word by traversing their state pairs. Charge every new observation.
3. Destroy or reorder part of the discovered program and measure the result. Test whether a frozen program builds different transition tables on new alphabets and labels. Include input renamings, longer words and an independent source of behaviour. Renamings measure sensitivity rather than independent replication.
4. Learn new search instructions from successful builders. Compare a constrained search with and without these instructions, a scrambled control and a larger ordinary search. Require a genuinely new program on a fresh target. Report the cost of the earlier searches separately.
5. Replay the original scope failure against the independent parser. Compare the earlier uniform grammar to a learned state machine controlling the scope of a restriction. Show the price of changing the observation interface. Preserve a case where replacing the incumbent is harmful or no additional work is worthwhile.

These are local deterministic software experiments and constructed controls. Freeze the implementation and precise fixture definitions for each panel before evaluating it. Keep development repairs distinguishable from transfer. Check public reproducibility, source-only installation and negative results. No private data or external experiments are involved.

## First three constructions

Development explored binary observations reporting whether a number of events is divisible by three. Events are marked tokens, marked tokens in alternating positions or starts of marked runs. We inspected all three before this freeze, including some three-token controls, and use them to investigate mechanisms. Count every prefix through lengths four, five and six respectively. Use both assignments of the marked binary symbol. The learner receives the resulting integer labels and input widths only.

The expanded search allows six instructions, 1,800 distinct columns and 150,000 attempted partitions. The restricted search allows three instructions, 500 columns and 150,000 attempts. Compare learned shared instructions from the first two builders against no reuse, reversed instruction bodies, single-branch programs, direct reuse of either parent and the larger search. Allow up to two component pipelines. Rank exact total solutions by total states, then instruction count, component count, primitive length and lexical order. Count a missing proposal or unavailable prediction as unresolved. An instruction may unfold to several primitive operations. Report both measures.

Use two new three-token promotion tasks per family, with distinct numeric output codes. Give each procedure the same short observations, then 128 distinct checks of lengths 8–12 per task. The primary incumbent is a greedy prefix-state merger. Keep ties. Commit the chosen builders and search traces before evaluating any final deployment case. A builder eligible for reuse as a source of instructions must have a complete fit and no promotion errors, even if its predecessor tied. A separate task may still reject it. Any follow-up after seeing deployment errors must be labelled as such.

## Transfer after freezing the builders

Use the builders and decisions in `discovery.json` without refitting the selection policy. For each of three operations, test four wider alphabets (four inputs, changed roles and output codes) with an independent implementation. Compute 512 unique longer predictions per task at lengths 15–42 using seeds 71481–71484. Report errors and unavailable predictions separately, including the actual incumbent, the selected procedure, the enlarged search, all ten fixed procedures, and series seven's active learner with the same nonempty budget and depth. Score a component deletion and a length-preserving permutation of the winning construction. No order or method is removed on the basis of test results.

Use an additional adversarial teacher identical through every support word. Continue it according to the incumbent graph. This guarantees a control where retaining the incumbent wins whenever the models disagree. Test one-query recovery against this teacher and the ordinary continuation. Keep the adversarial construction separate from independent evidence. Also test the earlier daily-use functions in a later panel. Treat task families as the units of evidence.

## The learned procedure as an experiment designer

The four-input transfer consumed 5,461 labelled prefixes for the runs task. Test a procedure that asks once for each representative and input pair plus the empty history. A merge predicts that two observed prefixes will have indistinguishable futures. Optionally test this by appending every common continuation of length one or two to each alias and comparing to the fitted machine. Count failed queries, stop on conflicts and do not emit a graph when the requested audit is unfinished.

Replay the four-input panel for cost. Keep the ordinary and deliberately constructed responses separate. Add three new five-input configurations with fresh labels and tests. Charge the four-input incumbent result separately. Use the promoted partition on stride and runs. On count use the validated alternative for this experiment only, with the tie still recorded. Include a hidden late change whose first distinguishing response is at length thirteen. Use 512 new words of length 18–48 for each new configuration with seeds 11970–11972. Compare the compact search and the full search on the runs task. Do not combine new tests with the prior cases. A complete graph is a proposal, even when an audit passes.
