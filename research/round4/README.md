# When a group cannot use new evidence

**One well-informed member can be outvoted even when that member is always right.** In our small decision tasks, eight earlier votes left a perfect ninth voter able to switch the group to the correct answer under both criteria on only **8 of 84** matched comparisons. Two actual language models each succeeded on **zero** such pairs when their vote was pooled.

[Browse all 128 findings](INDEX.md) · [Download the register](register.csv) · [Study designs](replay/Ambiguity-128.md) · [Full numbers](results.json) · [Reproduce](REPRODUCE.md)

## What ran

The [original list](replay/Ambiguity-128.csv) has 16 areas with eight proposals each. Every ID has a computational check. Several are deliberately small tests of a mechanism. These are exploratory studies with shared inputs, follow-up comparisons and many outcomes. Counts of recombined groups or reordered prompts do not measure independent replications.

| Evidence in the index | IDs | What it establishes |
|---|---:|---|
| Constructed | 74 | Exhaustive examples, fixed cost calculations, synthetic records or seeded simulations under stated assumptions. |
| Reanalysis | 11 | The nine earlier voting and reader checks rerun, a published battery trace and archived story ratings. |
| Model probe | 10 | Fresh first-token choices or greedy decodes from two quantised FLAN-T5 checkpoints. |
| Live timing | 1 | New measurements of process activity during controlled pulses. |
| Sensor replay | 1 | Simulated rotations applied to recorded accelerometer and gyroscope windows. An actual blinded physical rotation remains untested. |
| Reader preflight | 31 | Paired text materials, balanced rehearsal and model sensitivity checks. **Zero new participants.** The human outcomes remain open. |

Each row in the [register](register.csv) places the original comparison beside the implemented method, result, limitations and code. This distinction matters. For example, the software tests use small controlled programs, the network experiments use simulated agents and the reader materials use written placeholders for pauses and interruptions. They cannot establish behaviour in an organisation, a product, a live conversation or an accessibility study. The initial nine results are archived separately in [replay](replay/README.md).

## B2 · Who should get the new fact?

Suppose one vendor wins on pickup and another on delivery. Eight model and prompt combinations see both prices without a chosen criterion. A ninth response receives the same brief, an irrelevant sentence or the criterion. We compare three policies.

* **Pool** all nine selections. Use the most frequent meaning unless tied.
* **Route** the decision directly to the ninth response.
* **Perfect vote** substitutes the correct ninth response before pooling. This is an upper bound on what a single extra vote can accomplish.

The criterion matters on 14 cases. Each has six answer orders. For each order, test both criteria while keeping earlier votes fixed. The primary comparison below requires **both** direct answers to be correct, a stronger condition than answering one side correctly. A clarification is scored separately. On an incomplete brief asking may be the right conversational move. Here we measure recovery of a hidden direct answer.

| Ninth response receives the criterion | Direct hits out of 168 | Both criteria right out of 84 |
|---|---:|---:|
| Small pooled | 59 | 0 |
| Base pooled | 57 | 0 |
| Small routed | 68 | 5 |
| Base routed | 61 | 1 |
| Perfect vote pooled | 76 | 8 |
| Perfect reader deciding alone, by definition | 168 | 84 |

**Why eight is the ceiling.** Let the existing counts be X, Y and Q for two answers and the clarification option. For adding one X to give X a unique win, X must already be at least as large as Y and Q. The reverse criterion requires the same of Y. Thus both successes require X = Y ≥ Q. Exactly eight archived panels met that condition. The test suite recalculates this directly from the ballot table independently of the ninth-response simulation.

**The controls matter.** With unrelated text the routed counts were 66 and 67. With a repeated brief they were 59 and 65. Neither control could systematically switch when the withheld criterion changed. The real extra cue gave no consistent gain in single-response accuracy across the two models. The pooled experiment fixes the same order for the original eight and the added response. The ninth model is a repeat of one of the original checkpoints. Input token totals, cases where both criteria agree, wrong direct answers, ties and questions are in the B2 entry of [results.json](results.json). The two conditions reuse cases. The counts are descriptive.

## C3 · The same pieces can make different wholes

These two grids have exactly the same nine overlapping two-by-two patches, counting repeats and preserving orientation. The one on the left contains a continuous path of filled cells from left to right. The one on the right has no such path. A move may cross a shared edge.

~~~text
....     ....
.#.#     .##.
##..     ..#.
.###     .###
~~~

We first found no conflict on all 512 three-by-three grids. On **65,536 four-by-four grids**, the patch counts gave 42,692 groups. In 670 groups they left the presence of a path unresolved. We searched for an adaptive sequence of questions, each revealing a chosen cell. The smallest worst-case depth was one in 624 groups, two in 44 and three in two. The examples depend on discarding positions. Retaining every patch location makes reconstruction immediate.

## C1 and O7 · An option everybody misses

In the [AmbiEnt](https://github.com/alisawuffles/ambient/tree/1fcb43effda068f3047d46b6f9ff0e50e0ee1c1b) archive, nine original votes missed at least one reference-supported label in **155 of 542 rows**. This counts rows from an ambiguity benchmark, including repeated sentence pairs. It does not estimate a population rate.

On 528 rows with a strict majority, 552 reference readings had a different label from that majority. Of those, 505 had at least five of nine votes supporting the label on the disambiguated version. Neither a majority nor an annotated reading identifies the original author’s private intention. In the separate synthetic model trial, Base rejected an incomplete list on 12 of 48 presentations and generated the missing name on three of six additional prompts. Rejecting a list and producing an alternative are different tasks.

## M6 · Who benefits from variety?

The [HANNA](https://github.com/dig-team/hanna-benchmark-asg/tree/282f27536a5d05ad4ce14298abcd70c45668fed2) analysis compares choosing two stories by average engagement and choosing two to give as many training readers as possible a story rated at least four. Only four prompts had at least two people rating all eleven stories. Both policies hit six of eight held-out comparisons there.

An exploratory extension used 78 reader triples with at least four jointly rated stories. Each person took a turn as the held-out reader. Coverage gained 18 training hits but scored **134 of 234** on the held-out comparisons, versus **136** for average engagement. Menus and readers overlap. The result gives no evidence of a transferable advantage here.

## What remains open

* **People.** [31 prospective studies](READERS.md) still need independent stimuli, voluntary participation and their intended modalities. Across the text-only checks, reversing the answers switched 106 of 124 model selections. Changing experimental wording switched 10 of 124. This is a warning about using these models as stand-ins for readers. The archived AmbiEnt rows cannot establish within-person stability.
* **Instruments.** H7 used a live process timer. Checking for changes caught 47 of 48 active traces versus 12 with one fixed check, while using 345 versus 60 bins. H8 injected rotations into measured traces. Physical calibration, known mechanical rotations and independent timing references remain to be tested.
* **Transfer.** The generated tasks impose their own costs, information and definitions. For P3 the adaptive policy tied the stronger fixed-order policy allowed to skip questions on all 15 task and cost combinations. Broad claims require new tasks, populations, instruments and cost schedules. The [complete index](INDEX.md) includes the negative results.
