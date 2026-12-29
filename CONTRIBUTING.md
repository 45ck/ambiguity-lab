# Contributing to Ambiguity Lab

A good first contribution is a small situation where two plausible readings disagree. A counterexample to a reported result is especially useful.

1. Describe what the observer can see, what is hidden and which output matters.
2. Supply a minimal synthetic fixture and expected result. Keep personal records, account details, third-party content without redistribution rights and live operations out of examples.
3. Add a test that fails if the distinction disappears. Include a nearby case in which the distinction should make no difference.
4. Run `python3 -m unittest discover -s tests -v`. If a change is supposed to affect the studies, recompute `python3 -m ambiguity_lab studies`, explain the difference and update the result snapshot in the same change.
5. State what the experiment establishes, what it leaves open, and the strongest reasonable alternative explanation.

Use the [research programme](research/PROGRAMME.md) to place a new idea. Contributions are submitted under the repository’s MIT licence. Please disclose external dependencies, data rights and material limitations. Open an issue for a proposed study or a pull request for a working case. Never attach private logs.

For work on the [second series](research/round2/README.md), compare both JSON snapshots using the documented commands. Keep the source pins explicit and check affected comparisons for dropped or repeated observations. Record any change of reference, the original result and the replacement. Never commit the download cache or participant records. New proposals that need people should describe the procedure separately from any completed runs.
