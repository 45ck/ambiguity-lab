# Reproduce the fourth series

Work from the root of a source checkout. The installed CLI does not include research files. Use Python 3.9 or later with an IANA time-zone database for America/New_York. The offline analysis needs only the standard library. Commands to download optional public assets, run the two models and measure new timings are separate.

## Offline analysis

~~~sh
python3 -B -m research.round4.run
python3 -B -m unittest discover -s tests -v
(
  cd research/round4/replay
  python3 -B swarm.py
  python3 -B panel.py
  python3 -B witness.py
  python3 -B -m unittest -v
  shasum -a 256 -c SHA256SUMS
)
~~~

The default command computes all 128 records, checks coverage against the original designs and compares regenerated outputs with committed files. Use the following to update derived files in a working copy.

~~~sh
python3 -B -m research.round4.run --write
~~~

The [register](register.csv) lists the method for every ID. [findings.txt](findings.txt) contains the 97 editorial summaries and [report.py](report.py) computes the remaining 31 from recorded selections. Recheck written interpretations when changing the inputs. The original catalogue preserves its earlier plan and the nine exploratory findings known when it was written. [replay/README.md](replay/README.md) documents those counts and the exact source revision. The new default command reads the existing replay tables. The subshell above regenerates them separately.

## Optional reanalysis of upstream data

The [second series](../round2/sources.json) pins AmbiEnt and HANNA. The [third series](../round3/sources.json) pins the UCI smartphone archive and model assets. The fetchers require network access and reject changed digests. The example uses ignored cache directories and a temporary output directory. In a fresh Python 3.12 environment install the [pinned direct dependencies](../round3/requirements.txt).

~~~sh
python3.12 -m venv .venv
. .venv/bin/activate
python -m pip install -r research/round3/requirements.txt
out=$(mktemp -d)
r=research/round4
a=research/round2/cache
b=research/round3/cache
python -m research.round2.evidence --fetch > "$out/round2.json"
python -m research.round3.sources motion
python -m research.round3.sources votes
python -m research.round4.annotations "$a" > "$out/annotations.json"
python -m research.round4.instruments curation "$a" > "$out/curation.json"
python -m research.round4.instruments rotations "$b" > "$out/rotations.json"
for name in annotations curation rotations
do
  diff -u "$r/$name.json" "$out/$name.json"
done
AMBIGUITY_ARCHIVE="$a" AMBIGUITY_ROUND3="$b" python -m unittest discover -s tests -v
~~~

M6 initially required complete eleven-story ratings. Its second analysis uses intersections of at least four stories shared by three readers. Menus are fixed before examining the held-out score. Ties on coverage prefer higher summed engagement, then the first pair in sorted string ID order. The aggregate export omits story text and reader IDs. C1 and O7 compare original label coverage with annotation sets and rewritten votes. The L7 archive check matches repeated sentence pairs only. Reader identities across time are unavailable.

H8 compares the test windows with their own aligned pre-change references. Each channel receives additive Gaussian noise with standard deviation 0.02 in its own recorded units. Root mean squared change greater than 0.04 flags a moved channel. The same numerical threshold has different physical meanings across channels. The four matrix rows and columns are unchanged, accelerometer only, gyroscope only, both. Each row contains 2,947 windows. Both rotated is a proxy for reference motion. There is no mechanical calibration in this replay. Adjacent windows can overlap.

## Optional fresh inference

Use the same environment and variables. The recorded trials were run on CPU using quantised FLAN-T5 Small and Base with Python 3.12.16, NumPy 2.3.5, ONNX Runtime 1.22.1 and Tokenizers 0.21.4. The study uses no hosted model. Kernel or platform differences can affect predictions.

~~~sh
for name in small base
do
  python -m research.round3.sources "$name"
  python -m research.round4.inference "$name" "$b" > "$out/$name.json"
  diff -u "$r/$name.json" "$out/$name.json"
done
python -m research.round4.ninth "$b" > "$out/ninth.json"
diff -u "$r/ninth.json" "$out/ninth.json"
~~~

[The prompt generator](inference.py) fixes every scene and option order. Each model sees 1,084 constrained choices, including 124 reader-material probes, and generates 82 texts. The 82 comprise 16 creative requests, six write-ins and twelve five-step summaries. Generation stops on the end token or after 40 steps. Success of a creative line measures noun presence, length and completion only. For summaries the next call receives only the last generated text. No human or model evaluator judges artistic quality or preservation of meaning.

Each entry in picks is a zero-based position in the order yielded by prompts(). The score maps the selected first-token logit among the offered letters back to the option meaning. This forces a choice even when the unrestricted model would produce something else. [The ninth-response follow-up](ninth.py) records another 1,008 position and input-token pairs per checkpoint in generator order. The eight earlier choices are pulled from the third series at the same case and order. A repeat must match its archived counterpart. All 4,184 constrained responses and 164 free generations across these runs are correlated observations from two related models.

## Optional timing measurement

~~~sh
python3 -B -m research.round4.instruments capture > new-pulse.json
python3 -B -c "import json; from research.round4.instruments import detect; print(detect(json.load(open('new-pulse.json'))))"
~~~

This starts a short series of idle periods and CPU pulses in the test process. It does not measure other processes. The saved values are process time divided by elapsed time in ten relative bins. A busy bin exceeds 0.5. Scheduling noise will change the readings. The recorded run in pulse.json provides the offline reference.

## Source credits

The original terms of upstream sources continue to apply. The project MIT licence covers the project code. Only model responses, synthetic prompts, relative timing ratios and derived scores are included in this series. Raw foreign datasets, account information and model weights are excluded.

* [AmbiEnt authors and archive](https://github.com/alisawuffles/ambient/tree/1fcb43effda068f3047d46b6f9ff0e50e0ee1c1b) and [HANNA authors and archive](https://github.com/dig-team/hanna-benchmark-asg/tree/282f27536a5d05ad4ce14298abcd70c45668fed2) provide the original language and story judgements. See the [second series](../round2/README.md) for provenance and selection.
* [Human Activity Recognition Using Smartphones](https://doi.org/10.24432/C54S4K) by Reyes-Ortiz, Anguita, Ghio, Oneto and Parra, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Changes include injected rotations and noise, threshold detection and aggregation.
* [Small](https://huggingface.co/Xenova/flan-t5-small) and [Base](https://huggingface.co/Xenova/flan-t5-base) are Xenova ONNX conversions of Google FLAN-T5. See [third-series provenance](../round3/REPRODUCE.md) for checkpoint information.
