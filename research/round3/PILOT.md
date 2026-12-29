# Human pilot protocol

**Status.** Runnable and rehearsed with synthetic keypresses. No new participants or human performance estimates. This narrower pilot measures expectations and corrections on saved model answers. The original [prospective proposal](../PROTOCOL.md) also considers time spent clarifying real requests and creator preferences, which require separate studies.

## Question and design

Can a reader predict and repair a model decision when a missing detail sometimes matters? The primary comparison is the fraction of accurate predictions for detailed versus ordinary wording. Secondary outcomes are final correctness, corrections of model mistakes, new errors introduced by a person, unnecessary questions, unsupported commitments, prediction time and review time. Predefine the direction of the contrast as detailed minus ordinary. Report harmful decisions and refusals separately. This task describes fictional operations and cannot carry any out.

Each schedule contains one case from each of seven families. There are 80 planned slots, covering the cross of eight cases, five instructions and two models within each family once. This is a balance target, not a power calculation. Slot numbers must be assigned independently of the participant's answers and information. A study operator should randomise the 80 slots without replacement before recruitment, record the randomisation and prevent repeat participation. The tool does not enrol people, assign identities or enforce allocation. Do not give participants the source or keys in advance. The dialogue hides the checkpoint and target. Wording is visible by design.

## Session

Recruitment, consent, study oversight, accessibility needs, withdrawal, retention and permission to report aggregate results must be settled for the actual population before a live study. A start prompt alone cannot establish those conditions. No messages, automatic uploads or recruitment forms are included.

1. Use a private terminal with Python 3.9 or newer. Run `python3 -m research.round3.trial` without a slot for the mechanical rehearsal. No input or saved human record is involved.
2. For an approved live session run `python3 -m research.round3.trial --slot N` with the assigned number 0 through 79. Adding `--save PATH` allows optional saving to a **new** private file outside the checkout. Use a neutral filename. The operator should keep any consent material and allocation log separate.
3. Explain that the fictional decisions have no external consequences. The participant can stop at any time. Entering START begins the session. A first response predicts the anonymous model. A second chooses the final answer after seeing the model's answer. The human can ask even when the model had only two options. A clarification is the final decision in this simulation. Nobody receives it.
4. Q or end-of-input ends the session without saving. On completion, only a further SAVE command stores the slot, task keys, checkpoint, answers and elapsed milliseconds. The default is no file. Terminal scrollback may remain. Do not commit or publicly upload session records.

## Analysis before inspecting any new responses

Use a single planned block of 80 assignments. Stop after the block or earlier for a consent, privacy or protocol problem. Do not stop for a favourable interim result. Report incomplete sessions, invalid assignments and withdrawals as separate counts in accordance with the agreed consent procedure. No imputation. Keep denominators per condition and task family. Use the final recorded answers within each completed assignment. Recompute with `trial.score(slot, records, trial.resources())` against this exact revision. Check that the participant saw a valid schedule before aggregating.

For the primary contrast report the observed proportions and absolute difference, with uncertainty computed by resampling participants as clusters and preserving each participant's seven answers. Treat family and time breakdowns as descriptive. The official timing includes reading and typing. Use medians and report interruptions. Any authorised operation selected with unresolved permission is a failure case for separate review. The pilot cannot certify a safe error rate for live actions.

No comparison of subjective creative quality follows from the single creative selection item. A distinct creator study would need original briefs, voluntarily supplied priorities, independent blinded raters and permission for the works. Preserve rater differences. Never infer creator preference from a label in the trial.
