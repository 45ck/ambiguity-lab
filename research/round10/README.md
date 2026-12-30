# Recursive search, missing operations and the value of another attempt

**Keep the first good search order.** Letting the learner choose how to search for its next ordering helped against a frozen search. On fresh tasks, stopping after the first round did even better. A later successor did earn back its own cost in a repeated workload calculation. Several others made things worse.

The clearest gain came from learning an operation the original language could never express. From 31 pairs of bit strings the learner inferred a growing memory and an instruction to emit its updated contents. It reused that instruction successfully in all 20 composition tests. A finite explanation compatible with all the same pairs failed every longer test case.

[Try the command](../../docs/EVOLVE.md) · [Plan and follow-ups](PLAN.md) · [3,367 comparison rows](results.csv) · [Replay](#reproduce)

## What changed inside the search

In [series nine](../round9/README.md), search could invent a builder and reuse instructions. Its ordering was fixed. Here a single [search routine](../../ambiguity_lab/recursive.py) expands a queue of partial programs at two levels.

1. Inside, a program transforms bit strings. Start at the input and extend a pending program by one operation. Fit only the examples, keeping the shortest path seen to each vector of training outputs. Stop on the first exact match or on budget exhaustion. The score uses separate checks after search.
2. Outside, a program computes the priority of a pending program. Its instructions add or subtract depth, fraction of misses, size gap, distance, change in distance or cost. Repeated terms can express integer weights. A smaller sum goes first. The search tests a proposed ordering by actually solving a pack of tasks. Its own pending proposals receive analogous scores derived from those trials.
3. Present the best new candidate to a separate set of tasks. Require strictly lower loss without more failed tasks there. The winner orders **both** the next inner searches and the remaining outer proposals. Earlier measurements stay in the queue. There is no cross-task solution cache. The learner cannot change its interpreter, features, scoring tests, budgets or adoption rule.

For example, the first winner balanced depth against distance. In the next round it chose to expand `change` and `depth + distance`. Starting from the identical stored frontier, the original order chose `miss` and `gap`. These searches can now see different proposals. [History and same-frontier forks](learning.json) include every score and decision.

### A successor that helped and a stopping rule that beat it

Twenty-four development tasks and six gates of twelve tasks produced three adoptions. The [fresh panel](transfer.json) had 120 different compositions. Each used all 31 inputs through length four for fitting and 32 longer inputs for evaluation. A solved task requires every answer to be correct.

| Order on the fresh panel | Solved | Wrong on some input | No answer | Work including checks |
|---|---:|---:|---:|---:|
| Initial breadth first | 18 | 4 | 98 | 4,023,335 |
| Fixed distance | 34 | 3 | 83 | 3,568,852 |
| Frozen outer order, learned inner order | 44 | 6 | 70 | 3,517,435 |
| Randomized outer order | 40 | 6 | 74 | 3,393,367 |
| First adoption, round 1 | **55** | 5 | 60 | 3,416,201 |
| Second adoption, round 4 | 44 | 4 | 72 | 3,298,317 |
| Third adoption, round 5 and final | 48 | 6 | 66 | 3,485,326 |

Round five found `3 × change + depth + gap`. This found, for example, the three-step program `odd → flip → sort` where its parent timed out. A frozen fork from that same frontier retained the parent. The new policy solved four more tasks overall and gave incorrect answers on two more. At 300,000 units per failure, this saves 1,012,991 units per comparable panel. Buying that round cost 10,886,444. Its first net win over the parent is **11 panels**, or **27** when wrong answers cost twice as much as abstentions. The frozen fork cost 6,080,242 more to run than the adaptive step. Both the fork and the adaptive step started after the same sunk work.

Continuing all the way from the first adoption spent another 66,516,110 and increased loss by 2,169,125 per panel. There is **no payback over stopping early** at that price. Starting from scratch, the first adoption recovers its cost versus breadth first in three such panels. These are projections on repeated workloads with fresh solves. If the same answers can simply be cached, this calculation overstates the benefit. [Accounting and price sensitivity](accounting.json)

The three outer searches each tried 144 extensions. Deduplication left 111 evaluated policies for recursion, 83 for the frozen order and 111 for random ordering. Training and gates cost 96,111,333, 145,045,778 and 373,015,380 respectively. The diagnostic forks used another 86,732,667. The full four-instruction library cost 6,198 to infer. Five random inner programs solved between 0 and 32 cases. Capping each inner search at 26,000 units gave 45 successes for the first adoption, 40 for recursion and 37 for the frozen outer order.

## Which gains depend on the new instructions?

We learned streaming state tables from observed pairs for tab expansion, a change indicator and repeated ones. The last family, repeating every other position, was withheld from policy training. We learned its instruction from separate examples before testing new compositions. Thus the unseen part is how to use the instruction. The algorithm was given short examples of its behaviour.

The [stream learner](../../ambiguity_lab/streams.py) tries to remove reversible context. It extracts the new output implied by each extra input bit, groups histories by their observable future increments and refines until a complete deterministic table fits. It can decline. Separate [specifications](cases.py) agreed with all four learned tables on every reachable state pair. This proves equivalence to those finite specifications before implementation limits. The software tests themselves cover only the sampled calls.

| Source family, 24 tasks each | First adoption | Final | Frozen outer | Final with source removed |
|---|---:|---:|---:|---:|
| Stock | 9 | 9 | 8 | 9 |
| Tabs | 7 | 4 | 4 | 0 |
| Change indicator | 14 | 14 | 12 | 0 |
| Repeated ones | 13 | 10 | 9 | 1 |
| Repeated alternate positions | 12 | 11 | 11 | 2 |

With no learned instructions the final policy solved 12 tasks. Corrupting the tables gave 19. A source operation can occur in a program yet have no effect. Removing it changed at least one observed answer in 93 of the 96 non-stock tasks. On these 93, the first policy solved 43, the last 36 and the last without the respective operation zero. This deletion test checks contribution. A different program might still work. On 48 tasks, actual output growth rules out **every** stock composition by induction on program length. The first policy solved 24 of those.

Dropping the change-indicator group, the largest source of final successes, leaves 41 for the first adoption, 34 for the final and 32 for frozen. The ordering of these three survives each single-family deletion. Cases share operators, inputs and generators. They are correlated tests.

## Learning how much search to fund

[Eight replications](replication.json) used disjoint short-example signatures and 32 fresh tasks each. Later cohorts face a different mix as the generator excludes earlier signatures. The cohorts are ordered stress tests. The first adoption solved 58 of 256, full recursion 49, frozen outer search 37, distance 31 and breadth first 14. At the same 50 million outer allowance per cohort, recursion solved 45 against 43 for frozen. The capped comparison reads the last fully completed round and charges the entire allowance.

For each of 15 price and volume combinations we picked the cheapest strategy on cohorts one through four, then scored that choice on five through eight. It chose distance for small work volumes and one search round for larger ones. It matched the cheapest method in **14 of 15** settings. The miss occurred at 10,000 units per failure and 10,000 uses, where frozen search won. Those settings reuse four test cohorts. The calibration comparisons themselves cost 719,869,729 units including shared work once. The forecasts include each method's setup and application costs. The survey cost is separate.

### Follow-up after the regression

We [rechecked past proposals](routers.json) on all their promotion cases. A learned threshold could route each new task to one of two retained policies. On [160 additional tasks](retention.json), this solved 31 versus 28 for a single pooled winner, 28 for the last order and 29 for one round per cohort. Reusing the primary study's first policy directly solved **42**. That option needs no new policy training. Its original 29,595,223 units remain an investment. This follow-up reused earlier histories and tried a remedy suggested by the first results.

## When to invent an operation

A separate [paired experiment](calibration.json) trained depth-two trees on 92 generated tasks. After three expansions without a fit, a tree can decide to fund induction using only simple properties of the observed pairs. The training process sees the outcome of both options. The deployed tree cannot see the answers to later checks.

On [41 distinct software and control cases](economics.json), nine base matches needed no invention. Always attempting a stream on the remainder solved 17 more. At 50,000 per failure and one use, the learned tree bought 20 attempts and solved 15 more. It lost two answers but avoided 12 attempts. Its total loss was 2,023,186 against 2,089,035 for always trying. The training and fitting cost takes 69 similar panels to recover against the best simple competitor. At 300,000 per failure, always trying was better. The learned rule strictly beat all three simple alternatives in just **two of 15** settings. The oracle used outcomes in hindsight. The software generators include Python string operations, regular expressions and constructed controls. [Definitions](economics.py)

For deployment we added a cheaper logical check after these comparisons. If an example grows and the library is empty, the stock search cannot help. On [42 paired runs](bypass.json) this skipped 25 searches, preserved all programs and decisions and cut search and invention work from 2,791,793 to 819,865. When the check cannot rule out a fit it costs extra. Supplying any learned instruction disables it.

## A primitive that exceeds every fixed streaming pipeline

For input `101` return `1` followed by `10` followed by `101`. The system receives examples, without an operation named for prefixes. It searches expressions for two actions per input bit. One updates a string register. The other emits an expression of the old register and bit. The atoms are the register, its reversal, the bit, its complement and two constants. Output differences eliminate inconsistent programs. The [synthesizer](../../ambiguity_lab/registers.py) found `state + bit` for both actions.

Every stock operation is nonexpanding. Every fixed streaming table emits at most a constant number of bits per input bit. A finite composition therefore has output length at most `C n` for some constant `C`. The inferred loop emits `n(n+1)/2`. No such fixed pipeline expresses that function for all lengths. This is a statement about the mathematical languages. The runnable interpreter stops at 4,096 bits. For this loop length 90 fits and 91 does not.

A 15-state rival resets every fourth symbol. Both programs fit all 31 short examples. A breadth-first comparison finds `00000`, where they emit 15 and 11 zeroes. Either reply could have been the true continuation before the extra observation. In [20 compositions](memory.json) with the stock operations, the learned loop solved all 20. The finite rival fitted every training table and was wrong on longer inputs in all 20. Removing both yielded no fits. Two compositions coincide, leaving 19 distinct behaviours through length six. All 20 share the same loop.

[Another 71 practice tasks](loop_calibration.json) trained the decision to pay for this richer search. On 12 new tasks, induction solved five. The chosen rules were unconditional. At low prices they skipped every attempt, and at higher prices they tried all. This experiment supports price sensitivity only. It found no useful task-specific selector.

## Reproduce

```sh
python3 -m research.round10.run
python3 -m research.round10.run --study replication
python3 -m research.round10.table | cmp research/round10/results.csv -
python3 -m research.round10.example | cmp examples/loop.json -
python3 -m unittest discover -s tests -v
```

The [runner](run.py) compares every record to a fresh calculation. Later stages read the frozen earlier records, which the full run also verifies. Use `--emit NAME` to inspect one calculation. The CSV compares methods within panels and excludes one-time search training. The JSON records include setup and the complete diagnostic branches for the primary study.

Work counts instrumented reads, writes, comparisons, proposals, ranks and selected intermediate operations. It includes failed attempts. It excludes reference construction, test generation, Python object management and unmetered verification of the four specifications. Prices are illustrative. The assumption scan found that identical failure counts and work can give different losses when prices differ. Tests recompute loss with both price and uses. A separate check caught overlapping stage counters being overwritten in the CLI detail. They are now summed and reconciled against the total. No human pilot or user performance is inferred.
