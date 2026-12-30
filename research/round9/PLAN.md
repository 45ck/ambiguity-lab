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
