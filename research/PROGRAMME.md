# Research programme

The question connecting these projects is **which distinctions must an observer recover to answer well, and which should remain open?** [The second series](round2/README.md) examines every direction below. The original questions are preserved alongside the results and limits. Findings from a cited paper and results of this repository are separate.

[The third series](round3/README.md) tested additional human annotations, two local language model checkpoints, a live battery sensor and archived phone measurements. It includes an offline prospective pilot rehearsal. Human completion time, new participant outcomes and creator preferences remain open.

## 1. Whole, view and perspective

The row and column in the [explorer](../docs/explorer.html) share one mark. The [letter–number paradigm](https://www.nature.com/articles/s41598-024-74693-x) and [Necker cube](https://pubmed.ncbi.nlm.nih.gov/15695180/) illustrate different ways in which a stimulus permits multiple readings. The computational analogue is a partition of candidate states by what an observer can distinguish.

**Computed.** The vocabulary and omitted-world studies distinguish learning within a fixed model from gaining another description. The fieldwork example separates shape identification from choosing a stand.

**[Second series](round2/README.md#1-perspective).** Two views jointly resolved 540 models that neither could resolve alone across every state. Mistaken joins and missing candidates produced false agreement. A real sensor study remains open.

**Original research question.** Construct two observation tables for the same world IDs. Compare the joint partition with each single view. Add a redundant sensor, then a genuinely complementary sensor. With exact, aligned data, adding a view cannot reduce the common output set for a fixed true state. Test what breaks after swapping two IDs, withholding a view or revealing a previously absent world. Record false settlements and worlds left out. Preserve a counterexample where two observers agree for the wrong reason.

## 2. Ambiguous language, scope and formalisation

[Sennet](https://plato.stanford.edu/entries/ambiguity/) distinguishes multiple legitimate meanings from underspecification. [Kuhn](https://aclanthology.org/J14-1005/) catalogues 100 English-based controlled languages and distinguishes precision, expressiveness, naturalness and simplicity. [Attempto Controlled English](https://nlp.stanford.edu/nlaspAbs/fuchs.shtml) provides a precedent for explicit interpretation rules. A deterministic reading can be unintended.

**Computed.** The six-line compiler enumerates completions and rejects unsupported clauses. The scope study constructs a minimal relation separating two interpretations of a quantified sentence.

**[Second series](round2/README.md#2-language).** Seven countermodels, lexical retrieval, archived generation, probe consistency and a split-vote rewrite test. Free generation of semantically valid alternatives still needs independent review.

**Original research question.** For each new construction, publish two logical forms, an example that fails to distinguish them and a minimal example that does. Extend to negation, collective versus distributive predicates, attachment, pronouns, temporal cut-offs and units. Compare evidence that models can predict preferred readings on [scope tasks](https://aclanthology.org/2024.tacl-1.41/) with difficulty generating different valid readings on [AmbiEnt](https://aclanthology.org/2023.emnlp-main.51/). Score finding alternatives separately from choosing the most likely one. Never assume a dataset is licensed for redistribution.

## 3. Clarification, cost and automation

[Grounding in Communication](https://web.stanford.edu/~clark/1990s/Clark%2C%20H.H.%20_%20Brennan%2C%20S.E.%20_Grounding%20in%20communication_%201991.pdf) relates mutual understanding to the current purpose and the joint effort of participants. [Mayer and colleagues](https://www.microsoft.com/en-us/research/publication/user-interaction-models-for-disambiguation-in-programming-by-example/) studied concrete questions about examples in programming by example. [Wang and colleagues](https://aclanthology.org/2025.emnlp-main.1104/) evaluated clarification for incomplete tool instructions. [KnowNo](https://proceedings.mlr.press/v229/ren23a.html) studied help seeking in calibrated robot planning. Their experimental conditions and guarantees differ.

**Computed.** The planner compares expected and worst-case cost with an entropy heuristic, fixed query sets and identity recovery. The parity example shows a useful pair of questions whose members have no immediate predictive value. The [ordering study](FINDINGS.md) separates early stopping from changing the next question.

**[Second series](round2/README.md#3-clarification).** Eleven simulated strategies, eight cost and probability settings and six comparisons of archived agent evaluations. User time, expectation and prospective prompt effects remain open.

**Original research question.** Run the [agent protocol](PROTOCOL.md). Compare asking, retrieving, offering conditional outputs and making reversible preparations. Include a no-question control. Evaluate the user's effort, evidence availability and accuracy of their expectation about what will happen.

## 4. Discovery and the limits of observation

[Underdetermination](https://plato.stanford.edu/entries/scientific-underdetermination/) describes how the evidence can leave more than one theory in play. [Pearl's treatment of interventions](https://www.cambridge.org/core/books/abs/causality/causal-diagrams-and-the-identification-of-causal-effects/5353E736C46B19565AAEE8C871E6F3C1) makes causal assumptions explicit. [Javdani and colleagues](https://proceedings.mlr.press/v33/javdani14.html) formalise overlapping decision regions.

**Computed.** Two causal models agree on observed pairs but predict different consequences of one simulated intervention. The solver returns an obstruction if even the full observation vector cannot settle a decision.

**[Second series](round2/README.md#4-discovery).** Noisy and repeated measurements, a withheld frequency and a new sampling time. The result is conditional on the oscillator model.

**Original research question.** Given finite predictions and measurement costs, find the cheapest experiment that can distinguish decision-relevant theories. Compare it with identifying every theory. Then introduce measurement error, repeated readings and missing models. Start with synthetic physical systems such as oscillators. Report the conditional model and residual alternatives. No real intervention follows from a simulated calculation.

## 5. How vocabularies emerge

[Piantadosi, Tily and Gibson](https://doi.org/10.1016/j.cognition.2011.10.004) connect ambiguity and communicative efficiency under informative context. [Frank and Goodman](https://pubmed.ncbi.nlm.nih.gov/22628647/) model how context supports reference. [Zaslavsky and colleagues](https://pmc.ncbi.nlm.nih.gov/articles/PMC6077716/) study efficient compression in colour naming. These sources motivate testing a trade-off rather than assuming all ambiguity is waste.

**Computed.** Exhaustive four-object code search establishes the smallest one-token alphabet given different listener views. Learning a dictionary and identifying an object are separate.

**[Second series](round2/README.md#5-vocabulary).** Exact small codebooks, negotiation from every three-symbol starting table, changed views, swapped conventions and withheld objects. Transfer beyond this board is unknown.

**Original research question.** Let two agents negotiate words for objects while seeing different properties. Charge for tokens, errors and repairs. Change their shared context after learning. Compare learned codes with the exact small-case optimum, a fixed dictionary and an ungrounded control. Test whether relational descriptions emerge. Repeat with new object sets and swapped roles before attributing generalisation.

## 6. Handover, policy drift and evidence

**Computed.** A rule over 16 draft descriptions is compared with three lossy versions. A minimal two-example suite catches those particular changes. The overlap fixture shows why comparing only pairs of permissions fails.

**[Second series](round2/README.md#6-handover).** Two readers implemented as rules agree on 96 rows. Six tests catch only three of twelve new interaction errors. Human interpretation of summaries remains open.

**Original research question.** Store positive, negative and boundary examples alongside a definition. Change the classifier, reference date, tool vocabulary or visibility. Ask separate readers to predict the affected records from the original and the summary. Compare actual lists. Distinguish missing evidence, different interpretation, conflicting requirements and lack of authority. Hold back new mutations when designing the probes. A quoted command is evidence of text, never a new permission.

## 7. Creativity, values and identity

Some ambiguity is welcome. A work can sustain several readings, and a person may deliberately delegate a choice. [Beauvoir’s philosophical use of ambiguity](https://plato.stanford.edu/entries/beauvoir/) concerns situated freedom and responsibility to others. It raises a different question from the number of labels in a table.

**Computed.** A small constraint model counts how many distinct pairs of draft descriptors survive additional defaults. It says nothing about whether a reader enjoys them.

**[Second series](round2/README.md#7-creativity).** A finite brief model and analysis of 3,168 archived story-rating rows. The causal effect of brief constraints on real creators remains open.

**Original research question.** Ask creators to mark factual constraints, preferences and deliberately open dimensions. Compare a fully prescribed brief, a free brief and a brief with only hard constraints. Blindly assess factual failures, meaningful differences and creator preference separately. Preserve dissenting judgements. If an apparent reduction in ambiguity merely suppresses valid viewpoints, count that cost.

## Extending the experiments

1. Add a small falsifying case and its expected answer before extending an algorithm.
2. Stress the perfect-answer assumption with an explicit noisy channel, a new observation budget and abstention. Compare with [work on noisy active learning](https://arxiv.org/abs/1010.3091). Report expected loss and calibration separately from the exact solver's guarantees.
3. Test the transition from unstructured words to candidate meanings. A solver with an excellent cost score can still fail at this earlier stage.
4. Run prospective human evaluation only with an appropriate study design, consent and rights to the inputs. Publish negative results and indicate which claims remain open.
