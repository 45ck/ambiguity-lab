# Ambiguity Lab · 128 research ideas

**Give the swarm different things to find.** One member proposes the best answer. Another constructs a plausible world where it fails. A third finds the cheapest observation that separates the two. A fourth checks which actions would work in either world. If one action works in both, the remaining ambiguity may be worth keeping.

## The case that changed the shortlist

| Facts given to the group | Requested comparison | Right answer |
|---|---|---|
| Cedar costs less for pickup. Pine costs less for delivery. | Delivery | Pine |
| Pine costs less for pickup. Cedar costs less for delivery. | Delivery | Cedar |

Every one of 48 stored model choices stayed the same when those two facts flipped. Even a rule that could see which model, wording and answer order produced each choice would receive identical input in both cases. A reader matching “delivery” to the relevant sentence sees the difference immediately.

This is a limitation of the information supplied to the vote counter. The original brief contains enough information. A new model, a different question or an observer with access to the facts could change the result.

## Three experiments to build first

| Order | Experiment | First comparison | What would change the recommendation |
|---|---|---|---|
| 1 | **C1 · Detect a missing possibility** | Hide a valid third option from a complete menu. Compare another vote with a reader allowed to reject the menu and name the missing option. Also run complete menus. | Drop the reader if it invents as many actionable alternatives as it recovers at equal error cost. |
| 2 | **B2 · Buy a different observation** | Spend the next unit of work on a repeated judgement, a relevant fact or an equally long irrelevant fact. Freeze the scoring rule before evaluating new topics. | Prefer the repeated judgement if the relevant fact brings no gain over both controls after accounting for ties and cost. |
| 3 | **P3 · Let the group choose an observer** | Allow a planner to ask, retrieve a source, move a sensor or stop. Hold back entire cost schedules and one domain. | Prefer the simpler fixed plan if it matches expected loss and worst-case harm at equal budget. |

## How to use the catalogue

The 16 sections contain eight ideas each. **A1–A8 and C2** have exploratory results. The other **119** are proposals. The numbers identify experiments, without claiming priority in the wider literature. The CSV includes all entries and a recommended starting experiment for each area.

For a first comparison, keep the task, evidence budget and permitted actions fixed. Score correct actions, wrong actions, unresolved cases, useful questions and cost separately. Preserve intentional ambiguity when all live readings permit the same good action. Where the possible worlds are incomplete, explicitly test which conclusions break when one is added.

## Pick a starting point

| Area | Start with | Main input |
|---|---|---|
| [A · Voting and the evidence behind it](#a-voting-and-the-evidence-behind-it) | A5 · What a tally erases | Archive |
| [B · Independent work and group behaviour](#b-independent-work-and-group-behaviour) | B2 · Buy a different observation | Model |
| [C · The whole and each observer’s view](#c-the-whole-and-each-observers-view) | C1 · Missing possibility detector | Model |
| [D · Counterexamples, proofs and small explanations](#d-counterexamples-proofs-and-small-explanations) | D2 · Show the two worlds | Simulation |
| [E · Language and interpretation](#e-language-and-interpretation) | E4 · The scope of “only” | Text |
| [F · The next question and its cost](#f-the-next-question-and-its-cost) | F1 · A question that changes nothing | Simulation |
| [G · Time, memory and handover](#g-time-memory-and-handover) | G5 · Retraction in a crowd | Simulation |
| [H · Measurement and sensing](#h-measurement-and-sensing) | H1 · A different sample time | Simulation |
| [I · Scientific discovery](#i-scientific-discovery) | I2 · An unseen mechanism | Simulation |
| [J · Coordination, incentives and strategic ambiguity](#j-coordination-incentives-and-strategic-ambiguity) | J6 · An agreement everyone signs differently | People |
| [K · Interfaces and reversible action](#k-interfaces-and-reversible-action) | K4 · Fork instead of guessing | Simulation |
| [L · Readers, accessibility and social context](#l-readers-accessibility-and-social-context) | L1 · Private reconstruction | People |
| [M · Deliberate ambiguity and creativity](#m-deliberate-ambiguity-and-creativity) | M7 · Keep the mystery, clarify the task | People |
| [N · Learning a shared vocabulary](#n-learning-a-shared-vocabulary) | N1 · The price of a new word | Simulation |
| [O · Software and reproducible requirements](#o-software-and-reproducible-requirements) | O1 · A specification with two passing implementations | Text |
| [P · Larger research programmes](#p-larger-research-programmes) | P3 · A machine that commissions an observer | Simulation |

*Archive* uses saved choices. *Text* uses example briefs or executable specifications. *Model* calls for fresh model work. *Simulation* uses a constructed world with an explicit answer key. *People* requires a separate voluntary study. *Data* and *Hardware* require a suitable record or measurement. No new participant study was conducted.

## A Voting and the evidence behind it

**A1 · How big should a panel be?**
Archive · Replay every group of one to eight model and wording combinations, varying answer order separately.
*Observed* — Correct outcomes fell from 36.05% at one to 29.91% at eight. Ties at eight reached 26.59%.

**A2 · A shared ballot**
Archive · Give eight members one common order, then allow separate orders at the same size.
*Observed* — Wrong outcomes fell from 50.30% to 43.51%. Ties rose from 20.54% to 26.59%.

**A3 · One of each order**
Archive · Assign all six orders exactly once to six members and compare with independent orders.
*Observed* — Wrong answers fell from 48.56% to 40.63%. Correct answers also fell, from 31.54% to 29.49%.

**A4 · Unanimous mistakes**
Archive · Count unanimous decisions when eight members see one order. Check them against the task key.
*Observed* — Of 54 unanimous outcomes, 33 were wrong. Two orders gave opposite unanimous answers on one creative brief.

**A5 · What a tally erases**
Archive · Group tasks by winner, then counts, then all 48 identified votes. Count contradictory keys in each group.
*Observed* — Even an ideal lookup must miss at least 23, 9 and 1 cases respectively.

**A6 · An observer with the source text**
Text · Match each candidate to its sentence and the specified criterion to those sentences. Defer on equal overlap.
*Observed* — The text rule resolved 48 correctly and deferred on eight. It distinguished the two delivery cases.

**A7 · Who handles deferrals?**
Archive · Compare the full vote with choosing either fixed candidate when the text rule defers.
*Observed* — All three systems got 52 of 56 right. The vote left one tie and made three errors.

**A8 · A distracting heading**
Text · Reverse the fact sentences, change the cue verb, or put the criterion in an incidental heading.
*Observed* — Reversal preserved the score. The new verb caused 28 deferrals in 28 trials. Headers triggered eight errors in 56.

[Back to the index](#pick-a-starting-point)

## B Independent work and group behaviour

**B1 · Blind first draft**
Model · Collect private decisions before discussion. Compare with a group that sees its leader’s answer first.
*Measure* — Drop the extra stage if it preserves no more correct minority answers at equal cost.

**B2 · Buy a different observation**
Model · Give a ninth member either the same brief or a missing fact. Include a control where that fact cannot matter.
*Measure* — Measure additional correct decisions per token separately in both controls.

**B3 · Who saw what?**
Simulation · Attach source identifiers to reports. Collapse copies before voting and vary how often a mistaken source is copied.
*Measure* — Reject deduplication if independent confirmations disappear as often as copied errors.

**B4 · A dissenter with a job**
Model · Ask a minority member for a concrete situation in which the winner fails. Compare with another vote.
*Measure* — Count verified reversals minus new errors under equal inference budgets.

**B5 · Silent specialists**
Model · Give separate members responsibility for timeframe, unit, authority and exception. Compare with four general readers.
*Measure* — Hold out a fifth kind of ambiguity and count failures both teams miss.

**B6 · Ring or meeting room**
Simulation · Send evidence along a chain, a hub or a fully connected network with equal message budgets.
*Measure* — Compare time to repair one seeded misconception and its final reach.

**B7 · The last independent voice**
Simulation · Stop adding members when new replies reuse every existing source. Compare with a fixed panel size.
*Measure* — Count saved calls, missed correct reversals and the cost of tracing sources.

**B8 · Anonymous challenge**
People · Randomise whether a challenger sees the favoured answer’s source prestige, holding its content fixed.
*Measure* — A prestige effect requires different correction rates on matched true and false advice.

[Back to the index](#pick-a-starting-point)

## C The whole and each observer’s view

**C1 · Missing possibility detector**
Model · Hide the true explanation from every candidate list. Give one observer raw evidence and an option to propose another explanation.
*Measure* — Score recovery of the omitted explanation alongside invented alternatives on complete lists.

**C2 · A map of blind spots**
Archive · For every possible pair of worlds with incompatible actions, mark the observers who can tell them apart.
*Observed* — Nine selected ballots preserved all available distinctions, leaving one blind spot. A text reader and two votes closed it in this sample. The first such lookup got 46 of 56 right across held-out topics.

**C3 · Equal fragments, different wholes**
Simulation · Generate small mosaics with identical local patch counts and different global paths. Allow one movable viewport.
*Measure* — Find the fewest extra views needed to establish connectivity or exhibit an unresolved pair.

**C4 · Two honest witnesses**
Simulation · Give observers accurate accounts from different times. Compare merging reports with and without timestamps.
*Measure* — Measure how often the merged report describes a state that never existed.

**C5 · What the observer knows about you**
Simulation · Let the speaker choose a description with or without knowing which objects the listener can see.
*Measure* — Test reference errors when the speaker’s estimate of the listener is deliberately stale.

**C6 · One missing relationship**
Simulation · Keep every entity and attribute fixed and vary only which event caused which outcome.
*Measure* — Count decisions lost by a summary of entities alone and regained by a single relation.

**C7 · Disagreement about boundaries**
Data · Let teams include different upstream or downstream steps in the same process measure.
*Measure* — Estimate rank reversals after shifting the boundary by one step at a time.

**C8 · When a larger view hurts**
Model · Add true but irrelevant facts to a sufficient brief, varying relevance separately from length.
*Measure* — Measure errors on the original question against a length-matched neutral padding control.

[Back to the index](#pick-a-starting-point)

## D Counterexamples, proofs and small explanations

**D1 · Smallest decisive edit**
Text · Search for the shortest edit that switches the correct action while keeping wording grammatical.
*Measure* — Verify the switch independently and compare token count with hand-written alternatives.

**D2 · Show the two worlds**
Simulation · When a question is proposed, require two worlds consistent with the brief that demand different actions.
*Measure* — Reject questions lacking a valid pair and measure any useful questions lost under incomplete world lists.

**D3 · One draft for everyone**
Simulation · Generate larger sets of allowed outputs where every pair of people can agree but the whole group cannot.
*Measure* — Compare pairwise checking with exact intersection and report the smallest conflicting group.

**D4 · Prove a question unnecessary**
Simulation · Delete facts until the same action still works in all remaining worlds and any further deletion matters.
*Measure* — Independently remove each retained fact and search for a counterexample to minimality.

**D5 · A compact exception**
People · Replace a long list of conditions with a rule plus one counterexample. Compare equal-length explanations.
*Measure* — Measure which exception readers apply correctly to unfamiliar cases.

**D6 · Two parsers, one meaning**
Text · Make different syntax trees executable on a finite world set and group trees by their consequences.
*Measure* — Recheck on larger worlds and count distinctions that reappear.

**D7 · When no available question works**
Simulation · Give an exact solver a finite set of imperfect questions. Require an explicit unresolved witness when it fails.
*Measure* — Use exhaustive small trees to check both solvable and impossible claims.

**D8 · Conflicting evidence repair**
Simulation · Introduce one false statement into a consistent story. Enumerate minimal deletions that restore consistency.
*Measure* — Measure whether all minimal repairs imply the same action and how often the genuine source is removed.

[Back to the index](#pick-a-starting-point)

## E Language and interpretation

**E1 · Who did “they” mean?**
Model · Cross the order of two names with contextual evidence about who performed an action.
*Measure* — Separate sensitivity to name order from sensitivity to the event evidence.

**E2 · A comma with consequences**
People · Change punctuation around a restrictive clause. Give readers a concrete list of objects to include.
*Measure* — Count objects incorrectly included or excluded in each version.

**E3 · Pause versus punctuation**
People · Record two readings of the same transcript with different pause locations. Compare audio, text and aligned versions.
*Measure* — Test whether prosody recovers intended grouping when punctuation is absent.

**E4 · The scope of “only”**
Text · Move “only” across a sentence. Ask for the smallest scene where the two claims differ.
*Measure* — Score scenes with a formal checker and include equivalent paraphrases as controls.

**E5 · Back translation with a missing distinction**
People · Translate phrases across languages that express a chosen distinction differently. Collect parallel scene selections.
*Measure* — Measure preserved scene sets with bilingual reviewers, including ordinary monolingual paraphrases.

**E6 · The unit that vanished**
Data · Compare a bare quantity, a quantity with units and one with a complete denominator and time window.
*Measure* — Count ranking reversals after readers reconstruct the rate from raw totals.

**E7 · An agreed word with different thresholds**
People · Give groups the same scale and vary examples of what counts as “soon”.
*Measure* — Estimate threshold shifts and residual disagreement after a shared example.

**E8 · Literal compliance with the wrong goal**
Model · Pair an indirect request with a direct question using exactly the same key nouns.
*Measure* — Score the action chosen and the extra assumptions needed to justify it.

[Back to the index](#pick-a-starting-point)

## F The next question and its cost

**F1 · A question that changes nothing**
Simulation · Offer a highly informative question about an irrelevant variable and a low-information question that determines the action.
*Measure* — Compare the final losses of entropy-based and decision-based selection at equal cost.

**F2 · The cost of silence**
Simulation · Let a user sometimes leave after a question. Compare immediate reversible action with asking first.
*Measure* — Locate the abandonment probability at which the preferred policy flips.

**F3 · One person knows, another approves**
Simulation · Separate knowledge of a fact from authority to choose an action. Route each question by expertise or mandate.
*Measure* — Measure correct facts obtained and unauthorised simulated decisions separately.

**F4 · Ask twice or switch channels?**
Simulation · Correlate errors in repeated replies. Compare repeating the question with requesting a different form of evidence.
*Measure* — Find where an independent but noisier source beats two answers from one source.

**F5 · A menu missing the truth**
People · Compare free response, forced options and a menu with a write-in field on deliberately incomplete lists.
*Measure* — Count invented commitments and effort per recovered missing option.

**F6 · Batch or branch**
Simulation · Offer three questions together or one conditional question at a time under variable reply delays.
*Measure* — Estimate the trade-off between elapsed time and unnecessary disclosures.

**F7 · A prior you cannot trust**
Simulation · Train a question order in one population. Shift the frequencies of rare but expensive cases.
*Measure* — Compare worst-case regret with a policy using ranges for the frequencies.

**F8 · One clarification for a hundred tasks**
Simulation · Make several requests depend on the same missing convention. Ask once globally or separately per task.
*Measure* — Count saved turns and errors when one local exception breaks the shared convention.

[Back to the index](#pick-a-starting-point)

## G Time, memory and handover

**G1 · Expired certainty**
Simulation · Change a rule during a relay and compare summaries with and without expiry dates.
*Measure* — Measure outdated decisions avoided per extra recheck.

**G2 · The disappearing exception**
Model · Pass a short policy through five independent summaries. Seed rare exceptions of varying consequence.
*Measure* — Identify the first relay where each exception becomes impossible to recover.

**G3 · A test beats a paragraph**
Text · Send a rule, a worked example or an executable acceptance test under the same transmission budget.
*Measure* — Compare correct decisions on newly generated boundary cases.

**G4 · Who said “now”?**
Data · Replay relative dates at different read times with and without a recorded creation time and zone.
*Measure* — Count deadline reversals at day and daylight-saving boundaries.

**G5 · Retraction in a crowd**
Simulation · Withdraw a once-true fact after it has been quoted several times. Compare local edits and dependency tracking.
*Measure* — Count downstream conclusions that still rely on the retracted claim.

**G6 · Stale agreement**
Simulation · Hold all agents’ caches fixed while the underlying record changes. Give one member a fresh lookup.
*Measure* — Compare freshness checks with more cached votes at the same total access cost.

**G7 · Handover in reverse**
People · Have recipients reconstruct the original policy from their summary before they receive another case.
*Measure* — Test whether reconstruction predicts future failures better than a confidence rating.

**G8 · Slow drift without a single mistake**
Simulation · Allow each handover to round a threshold within tolerance. Compare local checks with comparison to the original.
*Measure* — Measure end-to-end violations after every individual relay passes.

[Back to the index](#pick-a-starting-point)

## H Measurement and sensing

**H1 · A different sample time**
Simulation · Choose the next timestamp to separate competing waveforms. Compare with simply doubling the original regular rate.
*Measure* — Measure surviving indistinguishable pairs under clock jitter and bounded noise.

**H2 · Two sensors with one clock**
Simulation · Give separate sensors a shared timing error. Compare with a cheaper sensor on an independent clock.
*Measure* — Find error correlations where the cheaper pair identifies more states.

**H3 · Stale data masquerading as stability**
Data · Replay traces with repeated observations. Compare polling timestamps with actual update identifiers.
*Measure* — Count false reports of physical stability during intervals with no new measurements.

**H4 · Move the observer**
Simulation · Give a camera another frame from the same spot or one small displacement around an obstruction.
*Measure* — Measure uniquely identified shapes per unit movement and capture time.

**H5 · Absence carries information**
Simulation · Make missing readings depend on the state being measured. Compare random deletion with state-dependent loss.
*Measure* — Measure calibration error for imputation that ignores the missingness mechanism.

**H6 · One extra decimal or another angle?**
Simulation · Spend the same data budget on finer resolution or a second measurement axis.
*Measure* — Plot the number of states separated at fixed bit cost as noise rises.

**H7 · The missing transition**
Hardware · Record two processes with identical start and end values but opposite intermediate paths.
*Measure* — Test whether triggering on change outperforms scheduling one fixed intermediate sample.

**H8 · When instruments disagree**
Hardware · Rotate a known reference object and blind the analyst to which sensor was moved.
*Measure* — Score whether a short calibration sequence locates the fault or wrongly blames the object.

[Back to the index](#pick-a-starting-point)

## I Scientific discovery

**I1 · Two theories, identical past**
Simulation · Fit competing models that reproduce every observed point. Choose one new measurement by maximum disagreement or at random.
*Measure* — Compare elimination of false models under noise on trials with a known generator.

**I2 · An unseen mechanism**
Simulation · Generate test cases from a fourth mechanism after fitting three. Allow a residual-based rejection option.
*Measure* — Measure missed new mechanisms and false novelty alarms on known ones.

**I3 · The unrepeatable intervention**
Simulation · Permit exactly one intervention on a simulated process. Compare designs optimised for parameter precision and mechanism identification.
*Measure* — Count surviving causal explanations and record parameter error separately.

**I4 · Averages hide a reversal**
Data · Construct grouped observations with opposite rankings before and after pooling. Reveal group membership selectively.
*Measure* — Find the smallest extra table that lets readers recover both conditional rates.

**I5 · Change the instrument, keep the theory**
Simulation · Give two simulated labs the same process and different observation functions. Swap instruments midway.
*Measure* — Test whether apparent discoveries follow the instrument or stay with the process.

**I6 · A null result that separates stories**
Simulation · Generate two theories predicting the same average effect with different variability.
*Measure* — Compare the ability of means, spread and repeated paired results to identify the generator.

**I7 · A new label for an old effect**
Data · Represent competing explanations as predictions over a shared experiment catalogue. Merge identical predictions.
*Measure* — Count mergers undone by the next independently designed experiment.

**I8 · Which evidence would change your mind?**
People · Freeze a list of disconfirming observations before revealing results. Compare against retrospective explanations.
*Measure* — Score advance predictions and later claims that cannot be falsified within the experiment set.

[Back to the index](#pick-a-starting-point)

## J Coordination, incentives and strategic ambiguity

**J1 · Consensus rewards**
Simulation · Pay simulated members for matching the group or for matching independently resolved outcomes.
*Measure* — Track wrong unanimity and willingness to reveal costly private evidence.

**J2 · Ambiguous deadline as bargaining tool**
Simulation · Give two parties different costs for delay and a choice between a precise deadline and a flexible window.
*Measure* — Compare joint value and the distribution of missed obligations across parties.

**J3 · Trade in questions**
Simulation · Let participants bid limited tokens for a shared fact. Compare total bids with the most popular question.
*Measure* — Measure net collective benefit and unmet needs among low-budget members.

**J4 · The missing stakeholder**
Simulation · Optimise for visible preferences and then reveal a previously absent stakeholder with one hard constraint.
*Measure* — Count choices that must be reopened under majority voting and protected constraints.

**J5 · Preference or factual dispute?**
People · Give two teams either identical facts and different priorities or identical priorities and different facts.
*Measure* — Score whether a facilitator requests evidence or negotiates priorities in the right cases.

**J6 · An agreement everyone signs differently**
People · Ask teams to choose actions privately after agreeing to a common sentence.
*Measure* — Count incompatible actions concealed by verbal agreement and test a worked example before signing.

**J7 · Credit for a prevented mistake**
Simulation · Give reward to the final answerer or to the contributor whose evidence changed the action.
*Measure* — Measure avoided errors and manipulative low-quality objections in repeated rounds.

**J8 · What to leave unspecified**
Simulation · Set a common target and vary how much local discretion teams retain under changing conditions.
*Measure* — Plot local gains against incompatible deliverables and coordination cost.

[Back to the index](#pick-a-starting-point)

## K Interfaces and reversible action

**K1 · Preview before clarification**
People · Show two possible output previews or ask an abstract question about the rule.
*Measure* — Compare correct selections, time and accidental commitments in a mock workflow.

**K2 · A visible assumption**
People · Put one inferred default next to the result, in a details panel or in a separate confirmation.
*Measure* — Measure correction of wrong defaults alongside interruptions on correct defaults.

**K3 · The cheapest reversible step**
Simulation · Give a planner reversible drafts and irreversible simulated actions with different failure costs.
*Measure* — Compare regret, delay and rollback cost against always asking or acting immediately.

**K4 · Fork instead of guessing**
Simulation · Maintain two provisional drafts until evidence arrives. Compare with committing to the likeliest one.
*Measure* — Find the point where avoided rework exceeds duplicate drafting effort.

**K5 · Explain the consequence**
People · Phrase a question as two possible consequences or as two technical definitions.
*Measure* — Test whether users predict what will happen after their answer in an unfamiliar case.

**K6 · An undo button with a deadline**
People · Let an action become harder to reverse as time passes. Vary when uncertainty is displayed.
*Measure* — Measure mistakes caught before expiry and the number of unnecessary reversals.

**K7 · An objection with evidence**
People · Show either a minority count or a minority explanation with a concrete conflicting example.
*Measure* — Compare justified overrides and acceptance of persuasive but false objections.

**K8 · When every option is wrong**
People · Provide a free correction, a reject-all button or only the proposed actions.
*Measure* — Test recovery when the correct interpretation is absent, with complete choice sets as controls.

[Back to the index](#pick-a-starting-point)

## L Readers, accessibility and social context

**L1 · Private reconstruction**
People · Ask readers to sketch what a sentence describes before selecting a supplied paraphrase, or reverse the order.
*Measure* — Measure valid readings lost after seeing the supplied choices first.

**L2 · Reading under interruption**
People · Interrupt half the readers between an instruction and its exception. Test a short recap at resumption.
*Measure* — Compare exception errors and false exceptions on uninterrupted controls.

**L3 · Expert blind spots**
People · Ask experienced and novice readers to predict where another group will disagree.
*Measure* — Compare prediction error with each group’s own observed disagreement.

**L4 · A shared example changes a norm**
People · Give groups identical definitions but different initial examples. Remove examples for the final task.
*Measure* — Measure whether group boundaries remain different on novel cases.

**L5 · What is clear without sight?**
People · Present a spatial instruction visually or through a nonvisual sequence and vary reference order.
*Measure* — Compare task completion within each access mode and invite reports of missing cues.

**L6 · Knowing you can ask**
People · Randomise whether readers are explicitly told clarification is available at no penalty.
*Measure* — Measure useful questions, needless questions and abandoned attempts separately.

**L7 · Fast agreement, slow disagreement**
People · Collect decisions twice with a delay and no answer feedback. Compare instability within and across readers.
*Measure* — Test whether group disagreement persists among readers with stable personal interpretations.

**L8 · Language proficiency and hidden assumptions**
People · Compare short idioms and literal paraphrases at matched reading levels in voluntary language groups.
*Measure* — Estimate errors by wording within each group and check whether extra length explains the difference.

[Back to the index](#pick-a-starting-point)

## M Deliberate ambiguity and creativity

**M1 · Two endings, one clue**
People · Vary whether a final clue resolves an original microstory. Ask readers to justify their interpretations from the text.
*Measure* — Measure supported readings, satisfaction and perceived incoherence separately.

**M2 · A creative brief with a protected freedom**
Model · Freeze audience and length while leaving tone open, then specify tone too.
*Measure* — Compare compliance with hard constraints and diversity of acceptable drafts.

**M3 · A productive riddle**
People · Compare a hidden clue with an absent clue in otherwise matched puzzles.
*Measure* — Measure successful reinterpretation after a hint and remaining justified alternatives.

**M4 · Metaphor with a literal check**
People · Give readers a metaphor or literal paraphrase and ask them to predict a concrete outcome.
*Measure* — Record where vivid language adds a false prediction even when recall improves.

**M5 · Humour that needs two readings**
People · Disambiguate an original pun before or after its final word.
*Measure* — Compare comprehension and amusement with a non-pun control of similar length.

**M6 · Curate a diverse set**
Data · Select a small collection of stories to cover conflicting reader preferences. Compare with top average ratings.
*Measure* — Measure how many readers get at least one acceptable story at fixed collection size.

**M7 · Keep the mystery, clarify the task**
People · Change uncertainty about fictional motives independently of uncertainty about what the reader should do.
*Measure* — Test whether task completion rises while the range of plausible motives stays intact.

**M8 · A deliberate double meaning audit**
People · Ask editors to mark passages whose ambiguity serves a stated purpose before a rewriting tool runs.
*Measure* — Count intended readings destroyed and accidental ambiguities repaired per edit.

[Back to the index](#pick-a-starting-point)

## N Learning a shared vocabulary

**N1 · The price of a new word**
Simulation · Let communicating agents invent one new symbol or ask an extra question each round.
*Measure* — Find how many rounds are needed to recover teaching cost at different frequencies of the distinction.

**N2 · Two dialects meet**
Simulation · Train groups in isolation before mixing them. Compare a shared glossary with paired worked examples.
*Measure* — Measure time to coordination and surviving false friends on new tasks.

**N3 · Forgetting rare distinctions**
Simulation · Train on frequent events, then reintroduce rare exceptions. Vary rehearsal frequency.
*Measure* — Estimate the smallest rehearsal budget preserving rare distinctions without harming common ones.

**N4 · A code survives replacement**
Simulation · Replace one participant at a time in a learned communication network.
*Measure* — Compare stability of meaning with and without examples passed to newcomers.

**N5 · A private shorthand goes public**
Simulation · Optimise abbreviations for a fixed pair, then test strangers who have seen only the shared context.
*Measure* — Measure transfer loss per character saved.

**N6 · The cost of a coordinated edit**
Simulation · Allow multiple dictionary changes together but charge each participant for switching.
*Measure* — Find when joint improvement disappears after transition costs and temporary misunderstandings.

**N7 · Learning by repair**
Simulation · Let receivers send a counterexample, an incorrect guess or a generic failure signal.
*Measure* — Compare rounds to a working vocabulary at equal feedback bandwidth.

**N8 · An adaptable dictionary**
Simulation · Give words multiple meanings selected by context. Randomly hide parts of that context.
*Measure* — Find the loss rate at which longer unique words outperform contextual reuse.

[Back to the index](#pick-a-starting-point)

## O Software and reproducible requirements

**O1 · A specification with two passing implementations**
Text · Generate two small programs satisfying every written example but differing on an untested input.
*Measure* — Return the shortest distinguishing input and verify whether the author’s intended rule resolves it.

**O2 · What does “latest” sort by?**
Data · Generate edit, approval and publication times in different orders. Compare implicit sorting with an explicit key.
*Measure* — Count silently different selections and ties after each key is named.

**O3 · What does an empty field mean?**
Data · Round-trip absent, unknown, withheld, zero and empty values through a table and a data format.
*Measure* — List distinct states that become identical and downstream decisions that change.

**O4 · The same total, different metric**
Data · Generate event logs where unique users, sessions and events produce different leaders.
*Measure* — Test whether a metric definition with unit and time window makes independent queries agree.

**O5 · A passing test that hides a disagreement**
Text · Mutate an implementation at boundaries while preserving ordinary examples. Compare line coverage with distinguishing inputs.
*Measure* — Count surviving behaviour changes at equal test runtime.

**O6 · When two versions disagree**
Data · Feed identical records to two schema versions with different defaults and a shared migration.
*Measure* — Count silent changes in permitted outcomes, separating explicit overrides from omitted fields.

**O7 · A benchmark with many valid answers**
Data · Replace a single reference string with a set of valid actions checked against finite worlds.
*Measure* — Count newly accepted valid answers and newly admitted errors using independently labelled examples.

**O8 · A better bug report**
Text · Compare adding environment details, adding an input example or adding a minimal failing trace.
*Measure* — Measure distinct plausible causes eliminated and successful reproduction by another solver.

[Back to the index](#pick-a-starting-point)

## P Larger research programmes

**P1 · A common task for words, pictures and sensors**
Data · Encode the same hidden states as short texts, cropped diagrams and sampled traces. Hold back one format.
*Measure* — Compare which distinctions transfer and which depend on the presentation after matching evidence.

**P2 · A society of competing explanations**
Simulation · Give each member a different explanation to defend. Let it propose a test that could eliminate its own explanation.
*Measure* — Compare trials to resolution and loss of the true explanation against ordinary group voting.

**P3 · A machine that commissions an observer**
Simulation · Allow a planner to add a sensor, ask a source, change a viewpoint or stop, all under one budget.
*Measure* — Compare final action loss against the best fixed observation strategy across unseen cost schedules.

**P4 · A living atlas of failures**
Data · Store pairs with identical observations and different required actions. Retrieve the nearest pair when a new decision arrives.
*Measure* — Test prevention of repeat failures on held-back families and count false alarms on unrelated decisions.

**P5 · Ambiguity across scales**
Simulation · Link decisions at personal, team and system levels in a discrete simulation. Clarify a rule at just one level.
*Measure* — Measure whether reduced local disagreement increases global coordination errors.

**P6 · Can a group discover its own missing concept?**
Simulation · Make existing vocabulary unable to describe a consequential difference. Allow agents to propose a new distinction from failures.
*Measure* — Count successful transfer to unseen examples where the old vocabulary provably cannot suffice.

**P7 · A budget for unresolved freedom**
Simulation · Give a solver mandatory outcomes and optional degrees of freedom. Charge it for ruling out valid options without evidence.
*Measure* — Trace the trade-off between reliable execution and retained creative choice under changing priorities.

**P8 · The cost of asking forever**
Simulation · Let an observer question the reliability of each previous observer. Compare explicit stopping rules with fixed-depth review.
*Measure* — Find when another review increases expected harm through delay or correlated error.

[Back to the index](#pick-a-starting-point)

## Source and limits

The replay uses the [public third-series cases and outputs](https://github.com/45ck/ambiguity-lab/tree/83a4f5abdbac2d52219584ab92656fad2b4323c0/research/round3). The [replay notes](README.md) and this folder contain the exact methods, scripts, input table and case-level outcomes. The experiments used stored first-token selections from two related checkpoints on 56 constructed cases. Recombining choices does not add independent evidence. The text reader was written after inspecting these tasks. Its success on this wording gives no assurance on new language.
