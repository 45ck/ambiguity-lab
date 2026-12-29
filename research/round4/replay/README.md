# What a group of votes can miss

Two briefs ask for the cheaper delivery option. One says Cedar costs less for pickup and Pine for delivery. The other swaps those facts. The correct answer flips. **All 48 model choices stay identical, in the same order.** See the two entries named cost-0-known1 and cost-1-known1 in cases.json and ballots.csv.

Whatever voting rule we use, if it can only see this vector of choices, it must produce the same output on both inputs or use the same distribution over outputs. A deterministic rule cannot answer both correctly. A reader matching “delivery” to the relevant sentence distinguishes the briefs. Other information such as logit margins, source text or fresh observations could distinguish them too.

This exploratory analysis reuses existing constrained first-token choices on synthetic tasks. It covers catalogue entries A1–A8 and C2. There were **two checkpoints, 56 cases, 2,688 saved choices and no new inference or human participants**. Every count below depends on those same cases. The number of possible groups adds no independent observations.

## 1. Does a bigger group recover the right action?

A member is a combination of one FLAN-T5 checkpoint (Small or Base) and one instruction (ordinary, controlled, example or detailed). A member sees one of six possible orders for the three options. The two direct options are always identified by meaning, as is the option to ask which criterion applies. A tie for first is unresolved. A question is a scored action, correct only when the criterion is missing and changes the answer.

Each of eight members can sit out or take one order. This gives 7⁸ − 1 = 5,764,800 nonempty assignments per case. Across 56 cases the calculation accounts for **322,828,800** group decisions by combining counts. For size k, every subset and order assignment has equal weight, giving C(8,k) × 6ᵏ groups per case. Dynamic programming carries forward the option counts for each possible subset and order, including an absence branch. Counts for different sizes are reported separately.

| Members | Correct | Wrong | Tie | Required questions asked |
|---:|---:|---:|---:|---:|
| 1 | 36.05% | 63.95% | 0.00% | 28.27% |
| 2 | 13.36% | 21.01% | 65.63% | 8.26% |
| 3 | 29.96% | 48.87% | 21.17% | 19.79% |
| 4 | 29.65% | 48.07% | 22.28% | 19.71% |
| 5 | 25.94% | 39.31% | 34.75% | 14.78% |
| 6 | 31.54% | 48.56% | 19.90% | 18.85% |
| 7 | 32.37% | 49.30% | 18.33% | 18.98% |
| 8 | 29.91% | 43.51% | 26.59% | 15.92% |

The first three percentages use all assignments of that size. The last column uses assignments on the 14 cases requiring a question. Rounding can affect sums. Eight voters reduce outright errors and correct actions together. Whether unresolved outcomes are worth that trade depends on their cost.

### Three controls

* **Common order.** All eight members see the same order. Of 336 outcomes, 98 were correct, 169 wrong and 69 tied. There were 54 unanimous results, including 33 errors. In creative-1-missing, River has the opening question and Dawn uses first person. The criterion is absent. Showing River first and the clarification last produced eight votes for River. Swapping the names on the ballot produced eight for Dawn. Both groups should have asked.
* **Exactly balanced order.** Give six members one different order each. Across 1,128,960 assignments, 29.49% were correct, 40.63% wrong and 29.88% tied. Compared with independently assigned orders at size six, this cuts errors and increases ties. For a synthetic member who always picks the first option, exact balancing produces a three-way tie every time.
* **Use all orders.** Count all 48 choices per case. There were 30 correct, 19 wrong and seven tied. Among 14 required questions, only two were asked, ten were missed by direct answers and two ended in ties. The 48-choice result spends six times the ballot budget of an eight-member group. A fixed first or second direct choice gets 21 of 56 correct.

## 2. What information survives counting?

Group the 56 cases by the information given to the decision rule. For each group subtract the frequency of the most common correct label from the group size. Sum these losses. This is the smallest possible number of errors for a deterministic lookup forced to answer every item, even if it could learn the table in hindsight.

| Information available | Distinct observations | Minimum errors on the 56 |
|---|---:|---:|
| Winner of the 48 votes, with a separate tie value | 4 | 23 |
| Counts for the three options | 39 | 9 |
| Each of the 48 identified choices | 55 | 1 |
| Identified choices plus output of the text reader | 56 | 0 |

The final row only shows that a lookup can distinguish all items in this set. It provides no estimate of performance on new material.

## 3. Can a cheap reader add the missing fact?

The reader in witness.py was written after looking at the examples. It expects four sentences, checks which candidate each of the first two names, then looks for their shared answer, a fixed missing-criterion cue or a literal word match with a “Use” instruction. It defers when it cannot decide. It receives only task text and the two names. A deferral is separate from choosing to ask the user.

| Policy on the original cases | Correct | Wrong | Unresolved |
|---|---:|---:|---:|
| Vote using all 48 choices | 30 | 19 | 7 |
| Reader alone | 48 | 0 | 8 |
| Reader then vote on deferrals | 52 | 3 | 1 |
| Reader then first direct option | 52 | 4 | 0 |
| Reader then second direct option | 52 | 4 | 0 |

The vote adds no correct answers over either fixed fallback. It trades one error for one tie. A cost for deferrals would change the comparison.

**Where the reader breaks.** Reversing the two facts preserved the score. Changing “Use” to “Choose by” made it defer on all 28 supplied-criterion cases. Adding a page heading repeating the criterion to either fact produced 28 correct, eight wrong and 20 unresolved across 56 variants. These changes test only the reader. There are no new model choices for modified text.

## 4. How small can a group be?

There are 1,029 unordered case pairs requiring different actions. For each pair, list the observations whose values differ. A panel preserves all available distinctions when it contains at least one observation from every nonempty list. Empty lists are blind spots. Each model observation here is one specific model, wording and order. A panel may use multiple orders from one member. The reader has four possible outputs including deferral.

The search in panel.py removes redundant supersets of lists. It branches over the witnesses of a shortest unsatisfied list. Disjoint remaining lists bound the number of additional observations required. It keeps every tied minimum. This minimises column count, with no claim that every column costs the same.

| Available observations | Different-action pairs left indistinguishable | Smallest panel | Number of smallest panels |
|---|---:|---:|---:|
| 48 ballots | 1 | 9 | 123 |
| 48 ballots and text reader | 0 | 3 | 6 |

One three-observation solution uses the reader, Small with ordinary wording in order 102, and Small with controlled wording in order 012. The two model choices can help label the reader’s deferrals by matching a stored pattern. They need not be valid explanations.

### Does lookup transfer to unseen topics?

Each time, leave out all eight cases of one topic. Pick the minimum panel again on the remaining 48 cases. Map each observed training pattern to its unique correct label. Defer on conflicting or unseen patterns. Use the first tied optimum by source order in the code. Repeat across all seven topics.

| Lookup inputs | Right | Wrong | Unseen pattern | Conflicting training pattern |
|---|---:|---:|---:|---:|
| Model choices alone | 10 | 17 | 29 | 0 |
| Model choices and reader | 46 | 4 | 6 | 0 |

Giving equal weight to all minimum panels within each fold changes the sums of expected correct answers to 7.21 and 48.00 respectively. The reader alone got 48 right directly. **The extra votes have not shown a reliable gain over the reader.** Only subset selection and the lookup table were refitted inside each fold. The reader itself was designed with all topic templates visible. The held-out comparison is exploratory. It needs independent tasks with unfamiliar language.

## Reproduce offline

Use Python 3.9 or later in the unzipped directory. No libraries beyond the standard library, network, keys or model weights are needed.

~~~sh
python3 -B swarm.py
python3 -B witness.py
python3 -B panel.py
python3 -B -m unittest -v
~~~

The scripts regenerate results.json, witness.json and panels.json. The ten tests include direct enumeration through three members for every case, all shared orders, one complete eight-member case, an always-first control, malformed input, the contradictory delivery pair, the fallback comparison, a check of every full-data minimum panel and comparison with brute force on 80 small generated tables.

The input table maps p102 to semantic options 1, 0, 2 in presented order. A recorded position of 0 therefore selects semantic option 1. Option 2 means ask. The answer key comes from cases.json. The source study also has 224 forced binary choices without an ask option. Those are excluded.

As a separate check on the input, grouping by case, model and wording while hiding order makes at least 1,501 of the 2,688 individual selections impossible to match with one value per group. Retaining order yields 2,688 singleton groups. The latter supplies no replication evidence.

**Provenance.** The [public source files](https://github.com/45ck/ambiguity-lab/tree/83a4f5abdbac2d52219584ab92656fad2b4323c0/research/round3) include the case generator, both stored response tables and the original study methods. The MIT licence is included. To rebuild the CSV and case list optionally run the following against a trusted checkout at that revision. The extractor checks the three source files against the Git revision before loading the case generator.

~~~sh
python3 -B extract.py /path/to/ambiguity-lab
~~~

The pinned CSV digest is in swarm.py. The member order is Small then Base, each ordinary, controlled, example and detailed. Each uses the six lexicographic orders of 012. All generated cases and checks are local to this study.
