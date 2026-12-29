# Reproduce the third series

Run from the root of a source checkout. All reported tables are available without signing in. The analysis scripts do not require API keys. No command below recruits participants.

## Offline checks

With Python 3.9 or later, score the shipped answers and rehearse the trial without network or hardware access.

```sh
python3 -m research.round3.compare > /tmp/ambiguity-comparison.json
diff -u research/round3/comparison.json /tmp/ambiguity-comparison.json
python3 -m research.round3.trial > /tmp/ambiguity-rehearsal.json
diff -u research/round3/rehearsal.json /tmp/ambiguity-rehearsal.json
python3 -m unittest discover -s tests -v
```

The [tests](../../tests/test_round3.py) independently enumerate small panels and exercise the CLI with synthetic inputs. They reconstruct both model score tables, check option permutations, verify the measurement trace and audit sensor confusion matrices. Three earlier archive checks are skipped unless the [second series cache](../round2/README.md#reproduce) is explicitly supplied. The original explorer test uses Node.js when available.

## Optional source replays

The [manifest](sources.json) lists each asset, exact URL and SHA-256. Downloads go to the ignored directory `research/round3/cache`. The source reader checks the digest before using a file. Existing mismatched files are rejected. Use `--cache PATH` on each download or analysis command for a separate directory.

The vote replay uses only the standard library. The motion replay requires NumPy. Fresh inference also needs ONNX Runtime and Tokenizers. A local Python 3.12 environment with pinned direct dependencies matches this run. Platform-specific kernels can affect scores close to a tie.

```sh
python3.12 -m venv .venv
. .venv/bin/activate
python -m pip install -r research/round3/requirements.txt
python -m research.round3.sources votes
python -m research.round3.sources motion
python -m research.round3.votes > /tmp/ambiguity-votes.json
python -m research.round3.motion > /tmp/ambiguity-motion.json
diff -u research/round3/humans.json /tmp/ambiguity-votes.json
diff -u research/round3/motion.json /tmp/ambiguity-motion.json
AMBIGUITY_ROUND3=research/round3/cache python -m unittest discover -s tests -v
```

The two vote files total about 1.6 MB. Motion uses a 60 MB nested ZIP read in memory. The result files contain derived counts. The archive is never extracted to the source tree.

## Optional new inference

Download one checkpoint at a time if space is tight. The Small files total about 97 MB, Base about 277 MB. The model runner checks the local assets before constructing the CPU inference sessions. It uses a fixed order seed of 401 and one example per call. Free generation uses a presentation seed of 510. No weights or downloaded application code belong in the repository.

```sh
for model in small base
do
  python -m research.round3.sources "$model"
  python -m research.round3.models "$model" > "/tmp/ambiguity-$model.json"
  python -m research.round3.generate "$model" > "/tmp/ambiguity-greedy-$model.json"
done
```

The primary records store the selected zero-based index, whether the unrestricted highest logit was among the offered letters and the logit margin. Response keys concatenate case ID, condition and the permutation of meanings. Meaning 0 or 1 is a substantive choice, 2 asks for clarification. The first number in the permutation is the meaning printed at A. The free-generation runner compares against the shipped primary file on the same prompt. To compare two new runs, pass the two JSON dictionaries to `research.round3.compare.compare`. If the predictions differ, recompute the free summary with `generate.summarise` against the new primary responses first. Distinguish exact text matches, choices, score totals and environment metadata when investigating differences.

## Optional new physical trace

Only on a Mac exposing the three AppleSmartBattery fields, run the following to make a **new** observation. It reads the device for ten minutes. No administrator credentials, recording devices, display permissions or intentional load are required. The baseline offline tests never start this capture.

```sh
python3 -m research.round3.sampling --capture > /tmp/ambiguity-new-trace.json
```

A repeated capture will vary. Reproduce the archived counts by running the tests against [sensor.json](sensor.json). The script compares reported field equality and publication timestamps. Battery current and voltage values, calendar times, registry metadata and serial numbers are absent from that file.

## Attribution and reuse

* [ChaosNLI, Nie and colleagues](https://github.com/easonnie/ChaosNLI) and the [mirror provenance record](https://huggingface.co/datasets/earino/chaosnli/blob/bf8d66a1d3434ac8b90ffc392b1b5e44bdf7e439/PROVENANCE.md) document the human response data.
* [Human Activity Recognition Using Smartphones, Reyes-Ortiz, Anguita, Ghio, Oneto and Parra](https://doi.org/10.24432/C54S4K) supplies the motion traces. We derived features and aggregate scores from the [UCI release](https://archive.ics.uci.edu/dataset/240/human+activity+recognition+using+smartphones) under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
* [FLAN-T5 Small](https://huggingface.co/google/flan-t5-small) and [Base](https://huggingface.co/google/flan-t5-base) were converted to ONNX by Xenova. The [Small](https://huggingface.co/Xenova/flan-t5-small) and [Base](https://huggingface.co/Xenova/flan-t5-base) checkpoints have separate model cards.

The project's MIT licence applies to project code. Upstream sources retain their own applicable terms. No model weights, source corpora, personal identifiers or human session logs are distributed here.
