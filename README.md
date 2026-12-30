# Ambiguity Lab

**Which question would change the answer?** An open research project about the difference between identifying what someone meant and knowing enough to respond well.

A long video earned 1,600 watch hours. A Short earned 90,000 views. Which did better? If watch time matters, one question may settle the ranking. If views matter, the release date and whether Shorts count can change the winner. A different month can make the same question unnecessary.

[Explore the examples](docs/explorer.html) by opening the downloaded HTML file in a browser. It runs locally. The first example changes the context of a single mark. The second lets you change the evidence, generate a controlled English instruction and see every remaining reading.

## Learn when to change the search

Two programs fit every example up to four bits. At five bits one remembers the whole sequence and the other starts over. The learner invents a growing memory, tests the difference and uses its new instruction in a larger program.

```sh
python3 -m ambiguity_lab evolve examples/loop.json --baseline --predict 10101
python3 -m ambiguity_lab evolve examples/loop.json --predict 10101
```

The learner can also change how it searches for the next search order. On 120 fresh tasks the original order solved 18, the first learned order solved 55 and the final recursive order solved 48. The [study](research/round10/README.md) shows when another round earned back its cost and why keeping the earlier order often won.

[Retrain from scratch](docs/EVOLVE.md#watch-a-search-retrain-and-solve-a-new-task) · [Run your own cases](docs/EVOLVE.md) · [Compare outcomes](research/round10/results.csv) · [Reproduce the experiments](research/round10/README.md#reproduce)

## Learn a better way to build a model

Two 14-state models give opposite answers on the same input. The new learner observes how a calendar changes, turns its transitions into an operation and combines that operation with another rule. It tests the resulting procedure on separate tasks before using it to build a model on a new alphabet.

```sh
python3 -m ambiguity_lab rebuild examples/builder.json --baseline --predict '[1,0,1,0,1,0,1,0,1,0,1,0,1]'
python3 -m ambiguity_lab rebuild examples/builder.json --predict '[1,0,1,0,1,0,1,0,1,0,1,0,1]'
```

The first answer is 0. The second is 1, the correct answer after seven advances. Across eight ordinary software tasks the learner kept the existing procedure every time. The [report](research/round9/README.md) shows where the extra search helps, how a skipped search affects later work, and why passing every check can still hide an error.

[Use your own observations](docs/REBUILD.md) · [Compare results](research/round9/results.csv) · [Study plan](research/round9/PLAN.md)

## Invent a language and an experiment

Two explanations accept exactly the same short examples. One copies a string. The other reverses it. The learner constructs both programs, then invents an experiment on which they disagree.

```sh
python3 -m ambiguity_lab invent examples/unknown-language.json --predict '[0,1,0,1,2,0,1,0,1]'
python3 -m research.round8.demo collapse_spaces
python3 -m research.round8.twins
```

In the second example the system tries its own rules against live software. An experiment with two spaces between letters exposes a missing rule. In another study, using learned edits to propose the next experiments took 1,616 additional queries across 28 runs. Trying the unchanged input first took 3,404 for the same final prediction score.

The third example starts with two parsers that agree on all 63 known inputs. A single four-token question leads the system to keep its original grammar for XML and split categories for JSON. An artificial limit of two children defeats that decision. The [follow-up](research/round8/README.md#how-a-third-representation-emerged) shows how the learner builds and tests intermediate grammars.

[Try a local evaluator](docs/INVENT.md) · [Read the full study](research/round8/README.md) · [Compare results by interface](research/round8/results.csv)

## Discover a missing variable

A fresh file returns the same byte four times. On the fifth read the prediction fails. Give the learner only control numbers and the last output from each experiment. It discovers five distinguishable histories and generates tests that separate them.

```sh
python3 -m ambiguity_lab explore reader --predict 00000 --check
python3 -m ambiguity_lab explore groups --policy revised --compare
```

The second command shows why more detail can hurt. A nine-state model missed 128 of 417 longer sequences. Checking earlier explanations recovered a simpler one that missed 19.

[Try 13 systems or connect a local evaluator](docs/EXPLORE.md) · [Read the discovery experiments](research/round7/README.md) · [See the two runtime behaviours](research/round7/profiles.py)

## Discover an experiment when no one supplied a list of questions

Suppose an instrument returned 1 at setting 0 and 3 at setting 1. You need its output at 6, but you cannot measure there. Which setting should you try?

```sh
python3 -m ambiguity_lab discover examples/forecast.json --given '[{"at":{"x":0},"reading":1},{"at":{"x":1},"reading":3}]'
```

Three formulas in the specified family still fit. The program generates an experiment at **2**. A reading of 5 predicts 13 at the target, 7 predicts 43, and 9 predicts 73. No one specified those questions or answers. The formula family and feasible range are explicit inputs.

* [Design a probe, challenge a model or learn numeric questions](docs/DISCOVERY.md)
* [Read the seven studies](research/round6/README.md) covering generated questions, uncertain priors, missing explanations, search cost, real measurements, feedback and transfer.
* [Try a sentence](examples/scope-probe.json) or [inspect the questions learned on handwriting and motion data](research/round6/field.json).

## Find the cheapest observation that could change a decision

```sh
python3 -m ambiguity_lab observe examples/inspection.json --compare
```

A one-unit screen can change the decision from dispatch to rework. The result that does it occurs 14% of the time in [this model](examples/inspection.json). A four-unit bench test has the lowest expected total cost. With just one unit to spend, the screen becomes the best choice.

The `observe` command prices individual answers and combinations, reports when a switch is guaranteed, and recommends a next observation or a stopping action. Supply possible situations, losses, prices and how reliable each observation is. The command runs locally with Python 3.9+.

[Use your own case](docs/OBSERVE.md) · [Check the experiments](research/round5/README.md) · [See a case that needs two answers](examples/paired.json)

## 128 studies of ambiguity

[Browse the fourth series](research/round4/README.md) or [jump to the results by idea](research/round4/INDEX.md). Every proposal has a computational check. Thirty-one are preliminary tests of materials for future reader studies. No new human participants were enrolled.

* **When does new evidence change a vote?** Across 84 matched comparisons per model, a ninth informed vote never made the panel correct under both opposing criteria. Even a perfect ninth vote could do so in only eight comparisons.
* **What can a local view hide?** Among 65,536 four-by-four grids, 670 groups shared the same local patches but disagreed about a crossing path. In 624 groups one carefully chosen cell settled the question.
* **Which readings get missed?** On 155 of 542 archived AmbiEnt rows, nine votes together missed at least one label in the reference interpretations.

Run `python3 -B -m research.round4.run` from a checkout to verify the scores offline. [Full reproduction instructions](research/round4/REPRODUCE.md) include the source data, model and timing procedures.

## Fresh model runs, human judgements and sensor measurements

[The third series](research/round3/README.md) tests what changes when we leave a perfect-answer simulator.

* Changing answer order changed the selected meaning on 55 of 56 ordinary FLAN-T5 Small cases and all 56 Base cases. The effect of longer instructions differed between models.
* In 311,300 archived human judgements, an initial disagreement helped identify items likely to divide two other readers. A [prospective pilot](research/round3/PILOT.md) is ready for evaluation with new participants. Only its scripted rehearsal has run.
* A live ten-minute battery trace contained 12 updates in 121 polls. Joining recorded phone sensors helped at one sampling rate and hurt at another.

[Reproduce the scores offline](research/round3/REPRODUCE.md) or run `python3 -m research.round3.compare` from the checkout. Downloading weights is optional.

## Results across seven research directions

[Read the second series](research/round2/README.md) for the experiments, counterexamples and remaining questions. The project now includes seven offline studies and reanalyses of AmbiEnt, Learning to Ask and HANNA.

* **Where to rewrite.** In a replay of 542 annotation rows, rewriting when three votes disagreed produced 75.27% agreement on the other votes. Random selection at the same rewrite rate gave 72.92% in expectation. This measures agreement and can reward a shared mistake.
* **When to ask.** On 50 archived requests with missing information, one tool agent succeeded on 25 with the clarification method and 13 without it. Recorded steps rose from 132 to 187.
* **When to change the observation.** Two frequencies gave the same signs at every original sample time. Measuring at a different time resolved the ambiguity in the noiseless model.

From a checkout, run `python3 -m research.round2.run` for all seven offline experiments. See [public input pins and reproduction instructions](research/round2/README.md#reproduce) to repeat the archival analysis.

## Try it in a minute

Python 3.9 or newer. The exact solvers run with the standard library. Learning numeric questions with `induce` uses optional NumPy. No keys, account, model or installation required.

```sh
git clone https://github.com/45ck/ambiguity-lab.git
cd ambiguity-lab
python3 -m ambiguity_lab rank examples/video.txt --fixed
python3 -m ambiguity_lab rank examples/video.txt --given '{"Rank by":"June watch hours"}'
python3 -m ambiguity_lab scope
```

The first command starts with eight interpretations. The second leaves four of them open and still resolves the requested title to **Night Train**. The last command finds a scene where every reviewer read some paper yet no single paper was read by everyone.

## First series

When should the next question depend on the previous answer? We computed minimum expected question counts for every binary decision on three and four independent fair bits. Each question reveals one bit at unit cost. Every policy must get every answer right.

| Task family | Functions | Adaptive order beats a fixed order with early stopping | Adaptive order still wins when the fixed order can skip irrelevant questions |
|---|---:|---:|---:|
| Three bits | 256 | 24 | 0 |
| Four bits | 65,536 | 35,416 | 13,792 |

In each of those 13,792 four-bit cases the gain over the stronger baseline was exactly **one quarter of a question on average**. The result is exhaustive for these finite models. [Unequal probabilities change the three-bit result](research/round2/README.md#3-clarification). It makes no prediction about the proportion of real conversations that would benefit.

[Read the calculation, independent check and limits](research/FINDINGS.md) or [inspect the machine-readable results](research/results.json).

## Use your own case

List plausible interpretations, the answers each would give to available questions and all outputs acceptable under each interpretation. An output can be a report, a classification or a permitted next step. Keep all relevant exceptions. The planner only returns labels.

```sh
python3 -m ambiguity_lab solve examples/fieldwork.json --json
python3 -m ambiguity_lab solve examples/fieldwork.json --policy worst
python3 -m ambiguity_lab solve examples/order-361.json --fixed
python3 -m ambiguity_lab solve examples/overlap.json
```

The final example intentionally exits with status 1. Every pair of briefs shares an acceptable draft, yet no draft works for all three. Even all available observations cannot separate them. The program shows the conflicting group instead of choosing a draft.

- [Case format, supported grammar and Python API](docs/USAGE.md)
- [What counts as ambiguity?](docs/MODEL.md)
- [Research programme and reading list](research/PROGRAMME.md)
- [Test a clarification strategy with people or agents](research/PROTOCOL.md)
- [Contribute a counterexample](CONTRIBUTING.md)

## Reproduce

```sh
python3 -m unittest discover -s tests -v
python3 -m ambiguity_lab studies > reproduced.json
diff -u research/results.json reproduced.json
```

An optional Node.js test checks the offline explorer against Python. All other tests run without Node. In a virtual environment, `python -m pip install .` adds the `ambiguity-lab` command using setuptools. A source checkout is sufficient for reproducing the studies.

## Scope

Ambiguity Lab is an exact reference tool for small, explicit cases. People supply the decision problem and either a model, a bounded space of programs or labelled training examples. An omitted reading, mistaken label or noisy answer can overturn the conclusion. The program cannot infer arbitrary intent from free text, confer authority or execute actions. The offline solver examples are synthetic. The second series separately analyses archived judgements. The research programme distinguishes computed results from hypotheses for future studies.

Released under the [MIT License](LICENSE).
