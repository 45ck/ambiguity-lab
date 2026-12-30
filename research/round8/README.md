# Learning languages that generate their own experiments

**A representation was useful when it made a prediction that competing representations could not settle cheaply.** The system learned recursive syntax, equations that change several fields together, conditional emissions and local replacement rules. It turned those rules into experiments, tested them against independent software and sometimes kept the simpler explanation.

On seven fresh software tasks, using learned edits to propose new trials took **1,616 additional queries versus 3,404** when trying the unchanged input first. Both methods missed 228 of 7,168 matched predictions. Including the same short examples and selection checks, the saving fell from 52.5% to **27.8%**. On the whitespace task alone, reusing rules cost more.

[Run the demo](../../docs/INVENT.md) · [96 matched comparisons](results.csv) · [46 exhaustive results](census.csv) · [The parser experiment](#same-evidence-opposite-decisions) · [Study plan and changes](PLAN.md) · [Reproduction](#reproduce)

## A new experiment, step by step

```sh
python3 -m research.round8.demo collapse_spaces
```

The teacher receives two strings separated by an anonymous control. It reports whether normalising whitespace in the first gives the second. The interface supplies tokens, a membership question and a way to reset. The learner never sees the name or implementation of the transformation.

1. It obtains 84 labelled words through length three. A separate set of 24 longer examples is reserved for comparing explanations. The initial winner misses eight checks.
2. Competing ways to extend two linked fields generate new questions. Neither those answers nor a model with memory improves the selection score.
3. The learner derives a program with two rules. Delete a space if it occurs first. Delete a space if it occurs last. These rules agree with all acquired evidence, yet miss two selection examples.
4. The system substitutes a neighbouring token for a boundary condition in its rules. It filters the resulting programs against previous answers and finds a disagreement. Should `"a  a"` produce `"a a"`? The independent answer is yes.
5. The retained program adds a third rule that reduces two adjacent spaces to one. It makes zero errors on 256 fresh matched inputs in the demo. The complete search used 133 extra queries in this ordering, including one for the decisive contrast.

We introduced the context search **after** observing 228 misses on the original whitespace panel. On the [fresh follow-up](context.json) the two-rule model missed 232 of 1,024 predictions across four alphabet orderings. The new model missed zero. This is targeted recovery on a familiar task. Other interfaces were used to test transfer.

## What the system invented

| Investigator-supplied machinery | Discovered executable structure | Independent check |
|---|---|---|
| Concatenation, alternative rules and a chart parser | Substring categories, terminal assignments, binary productions, start symbols and recursive calls | Unseen nested inputs and crossing dependencies |
| An ordered sequence of shared markers and variable-length fields | Markers, number of fields, synchronised updates and direction for each field | Copying, reversal, transformed views and unrolling controls |
| Query construction from learned productions and prediction disagreement | Concrete insertion and substitution operators and a tree of follow-up experiments | Equal query and action caps, ordinary edits, shuffled trials and enumeration |
| Incremental emission of zero to two symbols and grouping by measured signatures | Number of states, access histories, transition structure and emitted fragments | Remove the learned memory while preserving the acquired answers |
| Bounded search over sequences of replacements and guards | Which spans to rewrite, how to replace them, where they apply and in what order | Compare the same synthesis with and without using its interim predictions to acquire examples |
| A way to replace a boundary condition by a local one | Context-sensitive alternatives and the shortest useful contrast within the proposed pool | Wider probes, an unchanged control and a case where the audit hurts |
| Repeated-token reduction, splitting of fragment categories and a counter for self-calls | The repeated symbol, new category partitions, distinguishing experiments and local limits | Exhaustive parser comparisons including hidden ceilings and a limit confined to the outermost level |

We supplied the interpreters and primitives. The programs they construct are serialisable data. The machine chooses specific rules, operands, compositions, queries and whether a candidate improves its checks. Human investigators introduced new search mechanisms in response to failures. The experiments demonstrate invention within a changing set of supplied primitives. We have no evidence that the learner can autonomously replace that entire set, invent sensors or establish a unique causal account.

### Why a new language matters

The 39 observations in [this example](../../examples/unknown-language.json) admit both copying and reversal. Both alternatives fit all words through length three. One inferred program has two empty fields separated by token 2. Each production appends the same symbol to both fields. Another prepends to the second field instead. Applying the learned insertion to `020` gives `01201`. Copying accepts this trial, reversal rejects it. The [tests](../../tests/test_languages.py) check every one of the 4,096 pairs of six-bit strings against both specifications.

There are two distinct claims here.

* **Bounded experimental result.** The new representation extrapolates from small examples. A finite table could represent any finite test set given all its labels. Truncating joint derivations at the minimum depth needed to cover the observations loses predictions on longer words.
* **Formal difference.** With no length bound, the actual two-field program generates precisely `w 2 w` for binary strings `w`. Each derivation appends identical symbols and every binary word has such a derivation. This language lies outside ordinary context-free grammars. Intersect with the regular pattern `0*1*2 0*1*`. In a pumping-lemma witness with four equal blocks of length p, the length-p window cannot touch both copies of either corresponding block. Pumping changes the unique delimiter or breaks at least one equality. This is a property of the rule semantics. The shipped predictor accepts at most 96 tokens.

The [grammar learner](../../ambiguity_lab/languages.py) starts from observed substrings of accepted strings. It merges categories sharing positive contexts unless a measured substitution contradicts the merge. Binary productions come from observed splits. A shared category can recur. Unmeasured substitutions can be wrong. The joint learner tries the shortest accepted word as an invariant sequence of markers, up to four. It discovers the number of intervening fields from the markers, tries directions modulo global reversal and retains observed updates it cannot already derive. A missing marker or several valid outputs can defeat these assumptions.

The [operator compiler](../../ambiguity_lab/invention.py) instantiates substitutions and coordinated insertions on accepted examples. It retains up to 256 unseen proposals. Among training-consistent nonliteral programs, collapse identical prediction vectors on those proposals. For up to ten distinct vectors, dynamic programming minimises total action count under a uniform prior on those vectors. A split costs the trial length times the number of surviving vectors, plus the child costs. Larger pools use a balanced split heuristic. Neither search claims a global optimum outside that candidate pool or prior.

All 63 executed proposed experiments on the first software panel changed their operands in a way that lost the contiguous source word. Repeatedly adding material to either end must preserve that substring. This is a bounded novelty witness against end-only edits. A different general-purpose program can implement the same transformation.

The approach draws on [Clark and Eyraud on substitutable languages](https://www.jmlr.org/papers/volume8/clark07a/clark07a.pdf), [Angluin on queries and counterexamples](https://www.sciencedirect.com/science/article/pii/0890540187900526), and [DreamCoder on reusable abstractions](https://arxiv.org/abs/2006.08381). The [copy-language argument](https://www.cs.utexas.edu/~cline/ear/automata/CS341-Fall-2004-Packet/1-LectureNotes/ContextFree.pdf#page=58) is standard. The studies below evaluate this implementation.

## Evaluation protocol

[Protocol](protocol.py) · [Fixtures](software.py) · [Selection and scoring](study.py) · [Construction of matched examples](tasks.py)

The teacher supplies Boolean membership. Actions are anonymous indices under four permutations. Each reset query costs one request, with its length separately charged as primitive actions. All words through length three form the initial observations. Three-field tasks also get explicit singleton demonstrations because the shortest nonempty updates have five tokens. The tab-stop test adds one singleton showing a two-token emission.

Discovery has no access to the scoring labels. Its first comparison permits four extra queries through length ten. The selector can use 12 valid words and 12 single-substitution near misses of lengths 11–14. It chooses before the test examples are generated. The final panel per run contains 128 valid words paired with 128 one-symbol near misses of lengths 15–28, plus 96 uniformly sampled words. We report errors on the matched examples as primary. The generator knows how to obtain positives. The learner does not. These are synthetic inputs to real software. The four orders share the same physical cases and are sensitivity checks, not four independent populations.

The uniformly sampled first software panel contained **zero positives**. A predictor that always rejects would score perfectly there. The matched results expose that failure. Performance on a deployment distribution remains unknown.

All costs below are logical branch costs. Selection and scoring panels are generated separately, including discarded proposals. In the first software panel generating the shared selection panels took 323 distinct labelled requests and generating the test panels took 4,597. The staged policy prices the 24 supplied checks per run. The JSON preserves generation burdens so readers can price their own access assumptions. The CSV's additional cost columns exclude the common acquisition set. Staged rows include check costs, while the conditional, revision and context rows show discovery costs with selection supplied separately. Audit rows show just the additional audit. Timing depends on hardware. The replay command reports deterministic query, action and candidate counts through the checked files.

### First comparison

The [controls](controls.json) cover copying, reversal, three fields, relabelled outputs, nesting, a boundary predicate and an unseen late shift. Constructed probes reduced 2,864 errors to 936 of 7,168 matched predictions. The previous state learner solved the simple boundary predicate. A staged selector added after that result retained the old learner there, leaving 488 misses on the late shift. No short observation exposes that change.

We [froze the software comparison](https://github.com/45ck/ambiguity-lab/commit/14e8313) before scoring it. The first attempt halted while producing HTML examples. An ampersand was mistaken for an entire encoded token. The [renderer correction](https://github.com/45ck/ambiguity-lab/commit/8cfb97f) takes the longest matching token. The first three tasks had executed in memory. We reran everything without changing the learner, budgets or seeds.

[All 48 runs, decisions, programs and errors](software.json)

| Twelve interfaces, 12,288 matched predictions | Errors | Additional discovery queries | Additional actions |
|---|---:|---:|---:|
| Starting language, training evidence only | 2,508 | 0 | 0 |
| Breadth first | 2,508 | 192 | 768 |
| Fixed two-ended edits | 2,519 | 192 | 864 |
| Earlier loop templates | 2,508 | 192 | 768 |
| Random symbols with the invented length schedule | 2,508 | 63 | 363 |
| Score up to 256 enumerated words per round | 2,016 | 12 | 60 |
| Score up to 4,096 enumerated words per round | 2,016 | 47 | 235 |
| Invent operators from the learned languages | **1,520** | 63 | 363 |

The common starting evidence cost 6,372 queries and 17,664 actions. Enumeration at 4,096 inspected 389,120 candidate words over all rounds. Constructed experiments scored 1,399 distinct proposals across rounds. The equal-action prefix comparisons preserve the error counts in the table. Equal allowances need not produce equal spending. The previous state learner using its own initialisation and budget missed 5,128. It remains competitive on some regular behaviours.

The 988-error gain from invented probes came entirely from deque reversal and simultaneous case-swapped and reversed views. Eight runs improved and 40 tied. The recursive grammar alone missed 3,613. On the 32 runs admitting a joint representation it missed 1,008 using joint rules versus 4,096 with the same rules unrolled only to observed derivation depth. The unrolled programs rejected all longer positive examples.

Independent selection among starting languages missed 1,168. Selection with the new probes missed **824**, with 512 on capitalisation and 312 on grouping. A staged policy skips additional work when a starting model passes all checks. Otherwise it compares the expanded languages and the earlier state learner. It also missed 824 and used 9,192 total labelled calls, including checks and a separately charged state-learner branch. Only four of 48 decisions kept a post-experiment representation. The other 44 retained starting representations. With validation already available, much of the apparent acquisition benefit disappears.

### Learning conditional productions

[Search](../../ambiguity_lab/conditional.py) · [Frozen follow-up](https://github.com/45ck/ambiguity-lab/commit/58df507) · [Results](conditional.json)

The next mechanism learns when the same input must emit different output. It tries a stationary update, tests alternatives after refusals, and uses the vector of observed responses to each possible extension as a new state signature. Each transition consumes one token and emits zero to two. If the transformation changes earlier output, an incremental explanation can fail. Missing extensions, unfinished searches and contradictions prevent adoption.

On revisiting capitalisation and grouping, the system learned two and four states respectively. At the larger cap, 992 matched errors fell to zero. These tasks informed the design.

| Seven fresh behaviours, 7,168 matched predictions | Errors | Additional discovery calls |
|---|---:|---:|
| Best initial representation by checks | 2,888 | 0 |
| Permit 24 more calls per run | 2,504 | 461 |
| Permit 512 more calls per run | 996 | 1,258 |
| Keep those measurements but remove learned memory | 2,884 | Same 1,258 |

The system kept 16 updates in 28 runs at the larger cap. It solved title case, running maxima, leading trim and tab stops in this panel. Swapping case needed no new experiment. It kept the earlier explanation for sorting and trimming both ends. All 996 remaining errors came from those two tasks. The starting language set for these later studies includes all direction variants, so it differs from the first study's training-only choice.

### Revising earlier output and using the revision as a new experimental operator

[Search and adoption](../../ambiguity_lab/revision.py) · [Freeze](https://github.com/45ck/ambiguity-lab/commit/e331c28) · [Results](revision.json)

The next search infers local edits from pairs of accepted inputs and outputs. It strips common prefixes and suffixes, enumerates possible boundary requirements, then searches ordered programs with at most 128 candidate rules, beam width eight and six rules per program. Rules cannot increase length. Cycles and the execution limit cause rejection. The system retains a program only if it explains the observed edit data and improves selection. After learning from two-symbol inputs the interim program proposes the first trial for each three-symbol input. The comparison tries the unchanged input first and otherwise uses the same bounded enumeration. Both branches share the earlier stages of the procedure and have up to 512 additional calls per run.

The two motivating failures fell from 996 to zero errors on a new sample. With reuse disabled, the same allowance left 381. On the next seven fresh tasks, both branches achieved the **same 228 errors** after starting from 2,072. The difference is acquisition cost.

| Additional calls over four orders | Learned proposals | Unchanged input first |
|---|---:|---:|
| Collapse spaces | 568 | **527** |
| Trim trailing symbols | **257** | 442 |
| Stable partition | **249** | 1,485 |
| Unicode composition | **201** | 405 |
| Replace a pair | **201** | 405 |
| Remove one prefix | 140 | 140 |
| Reverse | 0 | 0 |
| **Total** | **1,616** | **3,404** |

Removing stable partition, the largest contributor, leaves 1,367 versus 1,919 extra calls at equal error. Including the supplied observations and checks for those six tasks gives 3,959 versus 4,511, a 12.2% saving.

With 2,352 initial observations and 672 supplied checks in each arm, totals were 4,640 versus 6,428. Additional actions were 9,662 versus 20,171. These are measurements in this panel, with a large contribution from partitioning. They exclude the cost of creating the experimental setup and do not imply a comparable reduction in compute or elapsed time elsewhere.

### A stronger audit can make a correct model worse

[Context operators](../../ambiguity_lab/contexts.py) · [First recovery](context.json) · [Wider audit](audit.json)

A learner can fit all acquired answers and all selection checks while retaining a false rule. In the limit-two control it removed boundary runs but left every interior run intact. The short checks never exposed the error. It missed 72 longer cases in the first follow-up.

The optional audit grows candidate contexts of shortening rules and uses distinguishing predictions to select a new experiment. On a new length-21–40 evaluation panel the wider audit removed 124, 60 and 16 misses across the two-, three- and four-repeat limits respectively. It used eight extra calls per control across four input orders. On an effectively unbounded control it spent those calls without improving prediction. On a control where the correct behaviour also depends on a separate token, it **introduced 70 errors**. The locally distinguishing question cannot rule out unrepresented dependencies.

**Use the new operator when independent checks support its effect and its acquisition price is acceptable.** A successful short contrast justifies distinguishing the hypotheses it tested. Before making a wider intervention automatic, test whether changing unrelated context reverses that decision. In the current implementation the wider audit is opt-in.

## From an apparent perfect fit to a separating experiment

[Repetition layer](lexical.json) · [Category experiment](twins.json) · [Counting grammars](expansions.json) · [46 results on unqueried words](census.csv)

### What the longer tests missed

Running all 26 local demos uncovered a contradiction. The JSON learner passed both longer panels yet accepted `[]1` and `1[]`, two inputs already labelled invalid. It treated the evidence that `11` is valid as permission to put whole values side by side. The long examples mostly tested nesting.

The revised controller searches for a token whose adjacent copies can be reduced to one without erasing an observed distinction. It induces a grammar on the reduced examples and restores the repetition rule at prediction time. When the original grammar contradicts evidence, the controller can break a selection tie in favour of a layer that resolves **all** observed contradictions. This used no new measurements. The selected token followed the digit under all five cyclic renamings.

We enumerated all 97,655 nonempty sequences through length seven over `[`, `{"v":`, `]`, `}` and `1`. Only 44 were valid. Errors fell from 419 to 39. On the previously unexamined seventh length they fell from 288 to 29. Replacing `1` with `0` left the grammar unchanged and gave 45 errors. Short runs of zero already had negative evidence.

A separate optional probe asks about the shortest unknown pure repetition. One or two calls uncovered constructed number limits of three and four digits. A top-level limit fooled the probe. Applying that limit everywhere raised errors from 41 to 43 on the 97,498 inputs unqueried by any arm. The [census](census.csv) excludes all short examples and the union of probe words in each comparison. The full counts above include those words. These findings prompted the following experiment.

### Same evidence, opposite decisions

```sh
python3 -m research.round8.twins
```

Two actual parsers saw different renderings of the same three tokens. They returned identical answers on every nonempty word through length three and 24 longer checks. The learner derived the same categories in both runs. It then constructed a stricter alternative by separating partial fragments while retaining equivalent whole words. Both programs fit all 63 known answers.

The first disagreement was the 65th word in length and token order, `[0,2,2,1]`. The search compared predictions locally. Only this one word required a new measurement. Every shorter word had already been measured, proving minimal token length for these two alternatives at equal token cost.

| Interface | Rendering | Reply | Errors if always keeping | Errors if always splitting | Errors after choosing |
|---|---|---|---:|---:|---:|
| JSON | `[00]` | Reject | 207 | 0 | **0** |
| XML | `<a><x/><x/></a>` | Accept | 0 | 207 | **0** |
| XML with a constructed two-child limit | Same XML | Accept | 150 | 57 | **150** |

Each row covers all 29,483 unqueried words through length nine. Only six of those were valid for JSON, 213 for XML and 63 for the limited variant. Always keeping made false acceptances, while always splitting made false rejections. All six permutations of the alphabet preserved the decisions. The two-child control accepted the decisive word yet required a third representation.

The learned rules explain why. Write `S` for a whole phrase and `L` and `R` for the two learned partial categories. The original record gives `L → 0 | L S`, `R → 1 | S R` and `S → 2 | L R`. Each additional self-call introduces another whole phrase. Expanding both sides therefore permits any number of children between `0` and `1`. Splitting the partial categories leaves `S → 2 | 0 1 | 0 S 1` after substitution. This permits at most one child. The derivation describes the learned programs on this alphabet. Neither program implements a full real-world data format.

On the five-token JSON revisit the same search generated `[[]1]`. One rejection selected the split grammar on top of the repetition layer. It made zero errors over 488,124 unqueried words through length eight, of which 61 were valid. On the new eighth length alone it removed 88 errors across 390,625 inputs. The two earlier studies remain unchanged for comparison.

### How a third representation emerged

The [constructor](../../ambiguity_lab/expansions.py) replaces each partial category with states that count direct self-calls. A binary production combines the child counts and charges one for repeating its own partial category. A whole phrase checks the total and resets the count for its parent. The learner can therefore cap the number of siblings while still allowing deeper nesting. We supplied the counting mechanism and candidate range. The machine found the categories, the rules to count, the distinguishing input at each stage and the surviving limit. The implementation never sees an XML node.

Starting at zero through four plus the original grammar, the system discards candidates contradicted by the examples. It compares the smallest and largest remaining alternatives and tests their shortest disagreement. The default search examines at most 4,096 words per step. A larger budget stops early when only one candidate remains.

| Fixture | Errors with one question | Errors with up to four | Calls used in the second arm |
|---|---:|---:|---:|
| JSON with zero | 0 | 0 | 1 |
| XML | 0 | 0 | 4 |
| Two children | 416 | 0 | 2 |
| Three children | 234 | 0 | 3 |
| Four children | 106 | 0 | 4 |
| Five children | 38 | 38 | 4 |
| Two children at the root only | 318 | 98 | 2 |

Each comparison covers 88,529 common unqueried inputs through length ten. The 59,049 new length-ten words alone exposed 30 false acceptances under the hidden limit of five and 69 false rejections under the root-only limit. All other rows had zero errors on this length. The two-, three- and four-child cases reuse one XML reader with artificial restrictions. Their results measure one mechanism under changed conditions.

**A lone surviving candidate can still be wrong.** The four-question experiment exhausted its finite alternatives before reaching five. A separate [regression test](../../tests/test_expansions.py) recovered five under all six token orders when we included it, allowed five calls and searched all 9,840 words through length eight. The default search prefix missed the distinction under some renamings. The root-only control is different. Nested `[0,0,2,2,2,1,1]` and unnested `[0,2,2,2,1]` have different replies there. Supplying both observations eliminates every common-limit candidate. The API then returns a conflict and no program. If scope may vary, check the same behaviour inside another context before trusting a global rule.

## Reproduce

Run from the repository root with the Python standard library. The command recomputes and compares all nine evidence files, without updating them. The test suite also includes optional archival checks from earlier series.

```sh
python3 -m research.round8.run
python3 -m research.round8.run --study software
python3 -m research.round8.run --emit audit
python3 -m research.round8.table
python3 -m research.round8.census
python3 -m unittest discover -s tests
```

The study uses generated local values. A fresh installation may differ in library or Unicode behaviour. A changed result fails verification and `--emit` prints the locally recomputed data. The [test inventory](../../tests/test_invent_cli.py) checks all options, invalid inputs, corrective feedback and independence of selection. Other tests exercise relabelling, unseen operands, budgets, replay, overlapping contexts, loops and the harmful audit. The renderer correction, all failed transfers and incomplete candidates remain visible. No production deployment, independent human replication or customer outcome was measured.
