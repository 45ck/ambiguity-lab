# All 128 studies

The [original catalogue](replay/Ambiguity-128.csv) preserves the proposed comparisons. This index gives the outcome of each implemented check. [Download the register](register.csv) for methods and limits by row. The [full results](results.json) use the same IDs. The highlighted findings are descriptive selections from the complete output.

A constructed example tests a rule under its stated assumptions. A reader preflight tests how two model checkpoints reacted to a text prompt. No new reader outcomes were collected. See the [study materials](READERS.md).

[A](#area-a) · [B](#area-b) · [C](#area-c) · [D](#area-d) · [E](#area-e) · [F](#area-f) · [G](#area-g) · [H](#area-h) · [I](#area-i) · [J](#area-j) · [K](#area-k) · [L](#area-l) · [M](#area-m) · [N](#area-n) · [O](#area-o) · [P](#area-p)

## Area A

**Voting and the evidence behind it**

| Study | Evidence | Finding |
|---|---|---|
| [A1](replay/README.md) · How big should a panel be? | Reanalysis | One member got 36.05% right. Eight members with separate orders got 29.91% right and tied 26.59% of the time. |
| [A2](replay/README.md) · A shared ballot | Reanalysis | Sharing one order among eight members raised wrong decisions from 43.51% to 50.30%. Ties fell. |
| [A3](replay/README.md) · One of each order | Reanalysis | Balancing the six orders cut wrong answers from 48.56% to 40.63% and correct answers from 31.54% to 29.49%. |
| [A4](replay/README.md) · Unanimous mistakes | Reanalysis | Of 54 unanimous eight-member outcomes under shared orders, 33 were wrong. |
| [A5](replay/README.md) · What a tally erases | Reanalysis | Even retaining all 48 identified choices left two delivery cases indistinguishable. Their correct answers differed. |
| [A6](replay/README.md) · An observer with the source text | Reanalysis | A literal reader answered 48 of 56 correctly and deferred on eight. It distinguished the delivery pair. |
| [A7](replay/README.md) · Who handles deferrals? | Reanalysis | Voting on the eight deferrals recovered four answers. Either constant fallback also recovered four. |
| [A8](replay/README.md) · A distracting heading | Reanalysis | Changing “Use” to “Choose by” caused 28 deferrals on 28 specified cases. Added headings induced eight errors. |

## Area B

**Independent work and group behaviour**

| Study | Evidence | Finding |
|---|---|---|
| [B1](inference.py) · Blind first draft | Model probe | A correct leader cost Small one correct answer in 16. Base totals stayed at eight with either leader. |
| [B2](ninth.py) · Buy a different observation | Model probe | Pooling got both sides of zero of 84 criterion changes right per model. Direct routing recovered five pairs for Small and one for Base. Even a perfect ninth vote recovered only eight pairs in the pool. |
| [B3](finite.py) · Who saw what? | Constructed | With nine copies of a wrong origin, accurate source IDs cut mistakes from 16 to 11 of 16. Over all origins they changed ten decisions without reducing total errors. |
| [B4](inference.py) · A dissenter with a job | Model probe | Small identified the presented counterexample in 17 of 48 false-claim trials. The binary claim check got eight of 16. The different menus change chance rates. |
| [B5](inference.py) · Silent specialists | Model probe | On location, the unseen specialism, Small achieved seven of 16 as a team versus six alone. Base got eight either way. |
| [B6](finite.py) · Ring or meeting room | Constructed | Of 900 runs per network, the initial mistake disappeared in 758 fully connected groups, 725 rings and 475 hubs. |
| [B7](finite.py) · The last independent voice | Constructed | With one intervening repeat, stopping early saved 32 calls over 16 profiles. It missed two corrections and avoided one new error. |
| [B8](READERS.md#b8) · Anonymous challenge | Reader preflight | Changing the treatment switched 0/4 choices. Reversing the answer order switched 4/4. Human outcome open. |

## Area C

**The whole and each observer’s view**

| Study | Evidence | Finding |
|---|---|---|
| [C1](inference.py) · Missing possibility detector | Model probe | Base rejected the incomplete menu on 12 of 48 trials and supplied three of six omitted names. In the separate AmbiEnt archive, 155 of 542 panels missed at least one supported label. |
| [C2](replay/panel.py) · A map of blind spots | Reanalysis | A reader and two ballot positions separated every conflicting pair in the full sample. First-choice lookup across held-out topics got 46 of 56 right. The reader alone got 48. |
| [C3](finite.py) · Equal fragments, different wholes | Constructed | Local patch counts left connectivity ambiguous in 670 of 42,692 groups. One cell resolved 624 groups. Two groups needed three adaptive observations in the worst case. |
| [C4](finite.py) · Two honest witnesses | Constructed | Combining earlier and later bits produced an unobserved state in four of 16 histories. Timestamps preserved partial information. |
| [C5](finite.py) · What the observer knows about you | Constructed | A stale belief about the listener caused 27 ambiguous references in 64 view pairs. The informed speaker used the same total number of attributes with zero ambiguous references. |
| [C6](finite.py) · One missing relationship | Constructed | A list of entities left 18 unavoidable errors among 24 assignments. A different incident’s link still left 16. The relevant link removed all 18. |
| [C7](finite.py) · Disagreement about boundaries | Constructed | Extending either boundary by one step reversed 352 of 4,096 comparisons and introduced 448 ties. |
| [C8](inference.py) · When a larger view hurts | Model probe | Repeating either fact left overall correct counts unchanged at nine of 16 for Small and eight for Base. |

## Area D

**Counterexamples, proofs and small explanations**

| Study | Evidence | Finding |
|---|---|---|
| [D1](finite.py) · Smallest decisive edit | Constructed | Swapping criteria changed four answers in eight briefs. Editing the selected name changed all eight. |
| [D2](finite.py) · Show the two worlds | Constructed | Dropping one world destroyed the evidence for 32 of 96 useful question proposals. |
| [D3](finite.py) · One draft for everyone | Constructed | Twenty-two triples looked feasible in pairs but had no joint answer. One four-menu family needed all four menus to expose the conflict. |
| [D4](finite.py) · Prove a question unnecessary | Constructed | Among 2,048 task and world combinations, 1,184 needed exactly two facts. Only 256 needed all three. |
| [D5](READERS.md#d5) · A compact exception | Reader preflight | Changing the treatment switched 0/4 choices. Reversing the answer order switched 4/4. Human outcome open. |
| [D6](finite.py) · Two parsers, one meaning | Constructed | Eight readings collapsed into one truth table on a one-object domain. Six distinct tables emerged at size two and persisted at three. |
| [D7](finite.py) · When no available question works | Constructed | A witness pair certified 50 impossible tasks out of 128. Exhaustive decision trees agreed on every task. |
| [D8](finite.py) · Conflicting evidence repair | Constructed | Without the redundant precise claim, 16 of 28 cases admitted repairs with conflicting actions. With it, none did. |

## Area E

**Language and interpretation**

| Study | Evidence | Finding |
|---|---|---|
| [E1](inference.py) · Who did “they” mean? | Model probe | Both models selected the intended owner on 16 of 32 prompts per name order. The aggregate gives no evidence of successful reference resolution. |
| [E2](READERS.md#e2) · A comma with consequences | Reader preflight | Changing the treatment switched 0/4 choices. Reversing the answer order switched 4/4. Human outcome open. |
| [E3](READERS.md#e3) · Pause versus punctuation | Reader preflight | Changing the treatment switched 0/4 choices. Reversing the answer order switched 4/4. Human outcome open. |
| [E4](decisions.py) · The scope of “only” | Constructed | Four of 16 scenes separated the subject and verb readings of “only”. The smallest required two positive facts. |
| [E5](READERS.md#e5) · Back translation with a missing distinction | Reader preflight | Changing the treatment switched 0/4 choices. Reversing the answer order switched 4/4. Human outcome open. |
| [E6](decisions.py) · The unit that vanished | Constructed | Converting to common time units cut reversals from 514 to 206 of 1,600 comparisons. The denominator still mattered. |
| [E7](READERS.md#e7) · An agreed word with different thresholds | Reader preflight | Changing the treatment switched 0/4 choices. Reversing the answer order switched 4/4. Human outcome open. |
| [E8](inference.py) · Literal compliance with the wrong goal | Model probe | Small got 13 of 16 indirect requests right but only two of 16 literal ability questions. Base scored eight on each. |

## Area F

**The next question and its cost**

| Study | Evidence | Finding |
|---|---|---|
| [F1](decisions.py) · A question that changes nothing | Constructed | An irrelevant fair bit maximised information throughout the grid. At 10% prevalence that left a 10% error risk. The diagnostic bit resolved every case. |
| [F2](decisions.py) · The cost of silence | Constructed | At repair cost three, asking and drafting broke even at 20% abandonment under the specified costs. |
| [F3](decisions.py) · One person knows, another approves | Constructed | Expert-only routing falsely authorised four of 16 cases. Owner-only routing got eight facts wrong. Separate perfect sources resolved both by construction. |
| [F4](decisions.py) · Ask twice or switch channels? | Constructed | At 50% common errors, repeating had 15.20% majority risk versus 15.174% after switching. The conclusion reversed with less shared error. |
| [F5](READERS.md#f5) · A menu missing the truth | Reader preflight | Changing the treatment switched 0/4 choices. Reversing the answer order switched 4/4. Human outcome open. |
| [F6](decisions.py) · Batch or branch | Constructed | The schedules tied at a one-minute reply delay. Batching always requested one extra fact. |
| [F7](decisions.py) · A prior you cannot trust | Constructed | Covering the common hazard minimised loss at 1% prevalence. Its worst regret reached 4.2 versus 0.87 for covering the rare hazard. |
| [F8](decisions.py) · One clarification for a hundred tasks | Constructed | With one exception per hundred, a single global answer produced 198 mistakes across 10,000 decisions. Ten block answers produced 180. |

## Area G

**Time, memory and handover**

| Study | Evidence | Finding |
|---|---|---|
| [G1](decisions.py) · Expired certainty | Constructed | Refreshing every step eliminated 66 stale choices among 132 decisions at the cost of 121 additional reads. |
| [G2](inference.py) · The disappearing exception | Model probe | At the fifth relay, Small kept both literal markers in five of six high-consequence prompts. Base kept them in zero. Wording survival does not prove meaning survived. |
| [G3](decisions.py) · A test beats a paragraph | Constructed | In 1,260 unseen cases the nearest example failed 257 times. A rule stripped of its exception failed 81 times. The complete rule and truth table agreed. |
| [G4](decisions.py) · Who said “now”? | Constructed | Using the reading date misplaced “tomorrow” in 201 of 360 constructed cases. Using creation time in UTC still misplaced 65. |
| [G5](decisions.py) · Retraction in a crowd | Constructed | In a 16-node quotation tree, editing the root alone left 15 dependants stale. Editing its direct children too left 13. |
| [G6](decisions.py) · Stale agreement | Constructed | With two-step refresh intervals, four cached votes overruled a fresh reading on 12 of 24 steps. Using the latest timestamp recovered those steps. |
| [G7](READERS.md#g7) · Handover in reverse | Reader preflight | Changing the treatment switched 0/4 choices. Reversing the answer order switched 4/4. Human outcome open. |
| [G8](decisions.py) · Slow drift without a single mistake | Constructed | At step twenty, 2,824 of 4,096 walks violated the original tolerance despite every local change passing. |

## Area H

**Measurement and sensing**

| Study | Evidence | Finding |
|---|---|---|
| [H1](measurement.py) · A different sample time | Constructed | In the noiseless grid, a half-step left 20 frequency pairs unresolved. An offset of 1/60 separated all 45 pairs. |
| [H2](measurement.py) · Two sensors with one clock | Constructed | With independent clocks the lower-noise pair made 352 errors in 5,000 trials versus 432. At 25% shared timing errors it made 459. |
| [H3](measurement.py) · Stale data masquerading as stability | Reanalysis | All 109 unchanged adjacent readings also repeated the publication timestamp. Those repeats provide no new sample of physical stability. |
| [H4](measurement.py) · Move the observer | Constructed | Shifting the mask two pixels identified no complete strip uniquely. Three pixels identified all 32. |
| [H5](measurement.py) · Absence carries information | Constructed | With selective deletion the positive rate among missing observations was 90%. The rate among observed entries was 10%. |
| [H6](measurement.py) · One extra decimal or another angle? | Constructed | Four bits on one axis guaranteed separation of more pairs than two bits per axis at all four noise bounds under unknown quantiser phase. |
| [H7](instruments.py) · The missing transition | Live timing | The trigger caught 47 of 48 busy traces versus 12 at the fixed interval. It read 345 bins versus 60. |
| [H8](instruments.py) · When instruments disagree | Sensor replay | With 128 samples, the four-way detector got 7,208 of 11,788 replay cases right at five degrees and 9,874 at 90 degrees. The rotations were injected. |

## Area I

**Scientific discovery**

| Study | Evidence | Finding |
|---|---|---|
| [I1](measurement.py) · Two theories, identical past | Constructed | At noise bound 0.1 the random position left 597 false rivals across 2,400 trials. Maximum prediction spread left zero. |
| [I2](measurement.py) · An unseen mechanism | Constructed | Raising the residual cutoff from 0.1 to 0.25 reduced false alarms from 911 to 311 while missed novel cases rose from 41 to 138. |
| [I3](measurement.py) · The unrepeatable intervention | Constructed | At input two the slope was known exactly but all six cases retained sign ambiguity. Input 0.5 identified both. |
| [I4](measurement.py) · Averages hide a reversal | Constructed | Pooling reversed 70 of 8,100 tables where the same arm led in both strata. |
| [I5](measurement.py) · Change the instrument, keep the theory | Constructed | Swapping instruments reversed 37 of 100 comparisons, including 15 of 20 with identical underlying processes. |
| [I6](measurement.py) · A null result that separates stories | Constructed | At 32 observations the second-moment rule classified 1,999 of 2,000 correctly. The mean-only rule got 1,464. |
| [I7](measurement.py) · A new label for an old effect | Constructed | Fifteen quadratic model pairs agreed at the first two points. All fifteen diverged at the third. |
| [I8](READERS.md#i8) · Which evidence would change your mind? | Reader preflight | Changing the treatment switched 0/4 choices. Reversing the answer order switched 2/4. Human outcome open. |

## Area J

**Coordination, incentives and strategic ambiguity**

| Study | Evidence | Finding |
|---|---|---|
| [J1](decisions.py) · Consensus rewards | Constructed | At verification cost 0.25, reward for correctness favoured checking. Reward for matching the public answer still favoured copying. |
| [J2](decisions.py) · Ambiguous deadline as bargaining tool | Constructed | Adding a day to the first deadline reduced aggregate work cost from 18 to nine and raised recipient cost from zero to six. |
| [J3](decisions.py) · Trade in questions | Constructed | Bids increased total benefit from 8,208 to 8,400. Misses for low-budget members rose from 810 to 1,062. |
| [J4](decisions.py) · The missing stakeholder | Constructed | An independent proxy and a majority each required reopening 16 of 32 decisions. A proxy alone supplied no predictive advantage. |
| [J5](READERS.md#j5) · Preference or factual dispute? | Reader preflight | Changing the treatment switched 1/4 choices. Reversing the answer order switched 3/4. Human outcome open. |
| [J6](READERS.md#j6) · An agreement everyone signs differently | Reader preflight | Changing the treatment switched 0/4 choices. Reversing the answer order switched 4/4. Human outcome open. |
| [J7](decisions.py) · Credit for a prevented mistake | Constructed | At cost 0.6, rewarding every challenge induced 80 empty objections. The assumed verification incentive preserved 20 corrections without those objections. |
| [J8](decisions.py) · What to leave unspecified | Constructed | Unlimited local discretion eliminated local mismatch costs but produced incompatible deliverables in 78 of 81 profiles. |

## Area K

**Interfaces and reversible action**

| Study | Evidence | Finding |
|---|---|---|
| [K1](READERS.md#k1) · Preview before clarification | Reader preflight | Changing the treatment switched 1/4 choices. Reversing the answer order switched 3/4. Human outcome open. |
| [K2](READERS.md#k2) · A visible assumption | Reader preflight | Changing the treatment switched 1/4 choices. Reversing the answer order switched 3/4. Human outcome open. |
| [K3](decisions.py) · The cheapest reversible step | Constructed | At 25% error risk and a delay cost of three, drafting cost one in expectation versus 2.5 for committing immediately. |
| [K4](decisions.py) · Fork instead of guessing | Constructed | At 20% risk, maintaining both drafts saved 0.6 cost units when rework cost eight. At cost four it lost 0.2. |
| [K5](READERS.md#k5) · Explain the consequence | Reader preflight | Changing the treatment switched 0/4 choices. Reversing the answer order switched 4/4. Human outcome open. |
| [K6](READERS.md#k6) · An undo button with a deadline | Reader preflight | Changing the treatment switched 0/4 choices. Reversing the answer order switched 2/4. Human outcome open. |
| [K7](READERS.md#k7) · An objection with evidence | Reader preflight | Changing the treatment switched 0/4 choices. Reversing the answer order switched 4/4. Human outcome open. |
| [K8](READERS.md#k8) · When every option is wrong | Reader preflight | Changing the treatment switched 0/4 choices. Reversing the answer order switched 4/4. Human outcome open. |

## Area L

**Readers, accessibility and social context**

| Study | Evidence | Finding |
|---|---|---|
| [L1](READERS.md#l1) · Private reconstruction | Reader preflight | Changing the treatment switched 1/4 choices. Reversing the answer order switched 3/4. Human outcome open. |
| [L2](READERS.md#l2) · Reading under interruption | Reader preflight | Changing the treatment switched 0/4 choices. Reversing the answer order switched 4/4. Human outcome open. |
| [L3](READERS.md#l3) · Expert blind spots | Reader preflight | Changing the treatment switched 1/4 choices. Reversing the answer order switched 3/4. Human outcome open. |
| [L4](READERS.md#l4) · A shared example changes a norm | Reader preflight | Changing the treatment switched 0/4 choices. Reversing the answer order switched 2/4. Human outcome open. |
| [L5](READERS.md#l5) · What is clear without sight? | Reader preflight | Changing the treatment switched 0/4 choices. Reversing the answer order switched 4/4. Human outcome open. |
| [L6](READERS.md#l6) · Knowing you can ask | Reader preflight | Changing the treatment switched 0/4 choices. Reversing the answer order switched 4/4. Human outcome open. |
| [L7](READERS.md#l7) · Fast agreement, slow disagreement | Reader preflight | Changing the treatment switched 1/4 choices. Reversing the answer order switched 3/4. Human outcome open. |
| [L8](READERS.md#l8) · Language proficiency and hidden assumptions | Reader preflight | Changing the treatment switched 1/4 choices. Reversing the answer order switched 3/4. Human outcome open. |

## Area M

**Deliberate ambiguity and creativity**

| Study | Evidence | Finding |
|---|---|---|
| [M1](READERS.md#m1) · Two endings, one clue | Reader preflight | Changing the treatment switched 0/4 choices. Reversing the answer order switched 2/4. Human outcome open. |
| [M2](inference.py) · A creative brief with a protected freedom | Model probe | Prescribing a cheerful tone reduced completed short lines containing the required noun from eight to zero for Small and seven to four for Base. |
| [M3](READERS.md#m3) · A productive riddle | Reader preflight | Changing the treatment switched 1/4 choices. Reversing the answer order switched 3/4. Human outcome open. |
| [M4](READERS.md#m4) · Metaphor with a literal check | Reader preflight | Changing the treatment switched 1/4 choices. Reversing the answer order switched 3/4. Human outcome open. |
| [M5](READERS.md#m5) · Humour that needs two readings | Reader preflight | Changing the treatment switched 1/4 choices. Reversing the answer order switched 3/4. Human outcome open. |
| [M6](instruments.py) · Curate a diverse set | Reanalysis | The coverage objective improved training hits by 18 but held-out hits fell from 136 to 134 over 234 matched comparisons. The tiny complete-menu sample tied. |
| [M7](READERS.md#m7) · Keep the mystery, clarify the task | Reader preflight | Changing the treatment switched 0/4 choices. Reversing the answer order switched 4/4. Human outcome open. |
| [M8](READERS.md#m8) · A deliberate double meaning audit | Reader preflight | Changing the treatment switched 0/4 choices. Reversing the answer order switched 4/4. Human outcome open. |

## Area N

**Learning a shared vocabulary**

| Study | Evidence | Finding |
|---|---|---|
| [N1](systems.py) · The price of a new word | Constructed | A word paying back in 24 rounds at 50% use took 1,200 rounds at 1% use under the fixed teaching cost. |
| [N2](systems.py) · Two dialects meet | Constructed | With no examples, one of 24 dialects decoded perfectly. Three examples identified every permutation by elimination. |
| [N3](systems.py) · Forgetting rare distinctions | Constructed | Rehearsal every five events eliminated 20 rare misses but increased common misses from 21 to 101. |
| [N4](systems.py) · A code survives replacement | Constructed | Without examples every final group agreed, yet only 48 of 3,000 individual mappings preserved the starting code. |
| [N5](systems.py) · A private shorthand goes public | Constructed | One-character shorthand distinguished 18 of 30 private messages for the intended pair. None decoded uniquely against the full lexicon. |
| [N6](systems.py) · The cost of a coordinated edit | Constructed | At zero endpoint charge two edits yielded aggregate gain 216 versus 189 for one edit. A charge of ten erased both gains. |
| [N7](systems.py) · Learning by repair | Constructed | Six feedback bits solved all 24 dialects with targeted confirmation or examples. Whole-code feedback solved six. |
| [N8](systems.py) · An adaptable dictionary | Constructed | The extra bit for a unique word breaks even when context disappears one third of the time. |

## Area O

**Software and reproducible requirements**

| Study | Evidence | Finding |
|---|---|---|
| [O1](systems.py) · A specification with two passing implementations | Constructed | Six quadratic programs passed the examples at zero and one. At minus one each returned a different value. |
| [O2](systems.py) · What does “latest” sort by? | Constructed | Approval and edit time gave opposite winners in 162 of 729 record pairs. The approval key still tied on 243. |
| [O3](systems.py) · What does an empty field mean? | Constructed | An absent field, null and empty text became identical in the single CSV column. Two forced decoding errors were unavoidable. |
| [O4](systems.py) · The same total, different metric | Constructed | Among 32,768 event logs, 16,000 changed ranking or tie status across measures. In 2,880 at least two measures chose opposite leaders. |
| [O5](systems.py) · A passing test that hides a disagreement | Constructed | All 15 threshold mutants survived four ordinary tests. Four boundary probes detected every one. |
| [O6](systems.py) · When two versions disagree | Constructed | One of six decisions changed under a new default. Explicit migration preserved all six. |
| [O7](systems.py) · A benchmark with many valid answers | Constructed | Set scoring restored 11 valid toy actions. Separately, 505 of 552 additional AmbiEnt readings had majority support after clarification. |
| [O8](systems.py) · A better bug report | Constructed | A trace narrowed 27 candidate causes to three and reproduced nine failures on the first guess. The full three-field report reproduced all. |

## Area P

**Larger research programmes**

| Study | Evidence | Finding |
|---|---|---|
| [P1](systems.py) · A common task for words, pictures and sensors | Constructed | Three hand-written decoders restored all 24 held-out-format lookups. Raw matching encountered 24 unseen representations. |
| [P2](systems.py) · A society of competing explanations | Constructed | At 20% measurement noise, the elimination policy lost the true hypothesis in 973 of 2,000 trials. The fixed probes lost it in 966. |
| [P3](systems.py) · A machine that commissions an observer | Constructed | For the unit-cost selector, adaptive ordering cost two versus 2.5 for fixed ordering. Allowing the fixed plan to skip observations closed the gap. |
| [P4](systems.py) · A living atlas of failures | Constructed | Reversing the selector caused four missed conflicts and four false alarms over two repeats. A past counterexample depends on the current rule. |
| [P5](systems.py) · Ambiguity across scales | Constructed | Moving from individual choices to three-person conventions reduced interface breaks from 160 to 32 and introduced 96 personal mismatches. |
| [P6](systems.py) · Can a group discover its own missing concept? | Constructed | Selecting a missing bit reduced held-out errors from 24 of 48 to zero. The candidate vocabulary already contained that bit. |
| [P7](systems.py) · A budget for unresolved freedom | Constructed | Raising the exclusion cost from 0.75 to 1.5 preserved all permitted drafts while forbidden inclusions rose from two to 16. |
| [P8](systems.py) · The cost of asking forever | Constructed | At a delay cost of 0.02 the best tested depth fell from five independent reviews to one when the common-source probability reached 80%. |
