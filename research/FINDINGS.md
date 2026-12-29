# What does choosing the next question buy?

Run `python3 -m ambiguity_lab studies` and compare with [results.json](results.json). The code is in [studies.py](../ambiguity_lab/studies.py) and [ordering.py](../ambiguity_lab/ordering.py). Every result below is a calculation on stipulated examples. No human responses or model calls enter the results.

## A stronger baseline changes the result

A decision function assigns either 0 or 1 to each binary input. Give every input equal probability and every question a cost of one. A question reveals one coordinate. Stop only when all remaining rows have the same output. For n bits there are 2ⁿ inputs and 2^(2ⁿ) functions. Each function gets its own best strategy under each constraint. The outer averages weight functions equally.

| Strategy | Three bits, mean questions | Four bits, mean questions |
|---|---:|---:|
| Identify the whole input | 3 | 4 |
| Best fixed order, stop at a constant answer | 133/64 | 49471/16384 |
| Best fixed order, also skip irrelevant coordinates | 65/32 | 187/64 |
| Best adaptive tree | 65/32 | 23505/8192 |

A **fixed prefix** must consume the next coordinate until the answer is settled. A **skipping order** visits the same sequence but can advance for free past a bit if flipping it never changes the answer on the current subtable. This rule uses the known function and answers already observed. An **adaptive tree** may reorder the remaining relevant questions after each reply. Computation itself costs nothing in all three comparisons.

- On three bits, adaptation beats a fixed prefix in 24 of 256 functions. All 24 gains disappear with skipping.
- On four bits, adaptation beats a fixed prefix in 35,416 of 65,536 functions. It beats the best skipping order in 13,792, by exactly 1/4 of a question on average for each such function. They tie on the other 51,744.
- Across all four-bit functions, the adaptive gain over skipping averages only 431/8192 of a question. Building a complex planner may cost more than the information it saves.

### Why three bits are special

After an optimal first bit, at most two bits remain. For a constant function stop. For a function depending on only one bit, skip the other. A two-bit function depending on both bits either has one exceptional cell (or its complement), giving mean cost 1.5 in either order, or it is parity (or its complement), giving cost 2 in either order. Consequently one fixed tail with skipping works optimally on both branches. This argument uses fair independent bits and equal costs.

For example, if a is true use b, otherwise use c. The adaptive tree asks a and then the relevant bit. The fixed order a,b,c with early stopping takes 2.5 questions on average. Allow skipping and the cost is 2. This function is mask 202 with a as the most significant bit.

### The first four-bit witness

Try `python3 -m ambiguity_lab solve examples/order-361.json --json`. Mask 361 assigns 1 to input indices 0, 3, 5 and 8. Its adaptive cost is 25/8, versus 27/8 with the best skipping order. One optimal tree asks b first. When b is zero it asks c next. When b is one it asks a next. [Inspect the 16 rows](../examples/order-361.json).

### How to audit the enumeration

The order solver indexes truth tables by an integer mask, with bit i holding the output for input i. It fixes each possible coordinate, evaluates smaller tables and accumulates costs before dividing by input count. The independent [certificate](../tests/test_ordering.py) groups masks under coordinate permutations, bit flips and output complementation. These preserve the fair prior and unit costs. There are 14 classes on three bits and 222 on four. For each representative it enumerates all 12 or 576 full trees without repeated path questions, prunes constant subtables and separately scores every fixed order. It compares the result to the implementation on **every mask**. This is an independent calculation in the same project, not external replication.

On three bits, the generic planner also beats a fixed **set** without early stopping on 240 functions and the world-entropy heuristic on 136. All unused coordinates have the same answer entropy here, so the latter comparison depends on how ties are broken. It cannot establish a general advantage over information-based methods. The [tree tests](../tests/test_core.py) check the generic means, worst costs and matching tie order, plus 343 triples of overlapping action sets.

## Nine other experiments

| Question | Computation | Result and limitation |
|---|---|---|
| Can we answer without fully understanding? | Eight video-ranking readings, three tables, two output contracts | Mean questions for the title are 7/4, 9/4 and 0. Request the score on the last table and the cost rises to 1. Identifying the reading always costs 3. |
| Can a sentence expose its own counterexample? | Enumerate all 16 relations for two reviewers and two papers | Seven satisfy both readings, seven neither and two only the distributed reading. Shared implies distributed here. |
| Does the best next question need immediate value? | Predict parity of two fair bits, with a reward of 1 for correct, 0 otherwise and cost 1/10 per bit | Expected net reward for zero, one or two observations is 1/2, 2/5 and 4/5. A one-step improvement rule misses the best pair. Only this study allows guessing. |
| Does learning the dictionary resolve reference? | Two colours, two shapes and four possible pairs of token bijections | Two grounded observations lower dictionary uncertainty from 2 to 1 to 0 bits. A colour token still leaves 1 bit about the object. All four dictionaries induce the same ungrounded pair distribution under uniform independent features. |
| When can a smaller vocabulary work? | Enumerate every one-token code for four objects and a listener with side information | Minimum alphabet sizes are 4 with no side information, 2 with one feature and 1 with both. A single mandatory symbol conveys zero bits. This is code search, not language evolution. |
| Can a short handover hide a harmful exception? | Replay 16 combinations of old, draft, linked and pinned | Omitting both protections adds three incorrect inclusions. A rule that always holds misses the single eligible case. Two examples distinguish the reference from all three specified mutants. |
| Can a second view recover causality? | Two toy models copy a fair root bit in opposite directions | Observed pairs are identical. Setting X to 1 gives P(Y=1) of 1 or 1/2. The intervention is simulated inside the two models. |
| What does overconstraint remove? | Enumerate eight draft descriptions with narrator, chronology and factual fidelity | Keeping the facts permits six distinct unordered pairs. Fix both stylistic choices and none remain. Variety is a count, not aesthetic quality. |
| What if a reading is missing? | Add amber to a model in which warm had only meant red | An apparently settled conclusion becomes unresolved. This is a model change, not an update within a fixed candidate set. |

## What could overturn the practical recommendation?

[The second series](round2/README.md) now tests dependence, unequal costs, omitted alternatives, repeated errors and conditional responses. Its outcomes are specific to the stated models and archived tasks.

Question costs may depend on who answers. Correlated attributes can change which order is good. An agent may fail to propose a key interpretation. A user may prefer two conditional answers over any interruption. Evaluate total correction time, wrong commitments and useful completions in the [proposed study](PROTOCOL.md) before claiming an improvement in real use.
