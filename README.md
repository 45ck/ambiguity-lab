# Ambiguity Lab

**Which question would change the answer?** An open research project about the difference between identifying what someone meant and knowing enough to respond well.

A long video earned 1,600 watch hours. A Short earned 90,000 views. Which did better? If watch time matters, one question may settle the ranking. If views matter, the release date and whether Shorts count can change the winner. A different month can make the same question unnecessary.

[Explore the examples](docs/explorer.html) by opening the downloaded HTML file in a browser. It runs locally. The first example changes the context of a single mark. The second lets you change the evidence, generate a controlled English instruction and see every remaining reading.

## Try it in a minute

Python 3.9 or newer. The source runs with the standard library. No keys, account, model or installation required.

```sh
git clone https://github.com/45ck/ambiguity-lab.git
cd ambiguity-lab
python3 -m ambiguity_lab rank examples/video.txt --fixed
python3 -m ambiguity_lab rank examples/video.txt --given '{"Rank by":"June watch hours"}'
python3 -m ambiguity_lab scope
```

The first command starts with eight interpretations. The second leaves four of them open and still resolves the requested title to **Night Train**. The last command finds a scene where every reviewer read some paper yet no single paper was read by everyone.

## Early finding

When should the next question depend on the previous answer? We computed minimum expected question counts for every binary decision on three and four independent fair bits. Each question reveals one bit at unit cost. Every policy must get every answer right.

| Task family | Functions | Adaptive order beats a fixed order with early stopping | Adaptive order still wins when the fixed order can skip irrelevant questions |
|---|---:|---:|---:|
| Three bits | 256 | 24 | 0 |
| Four bits | 65,536 | 35,416 | 13,792 |

In each of those 13,792 four-bit cases the gain over the stronger baseline was exactly **one quarter of a question on average**. The result is exhaustive for these finite models. It makes no prediction about the proportion of real conversations that would benefit.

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

Ambiguity Lab is an exact reference tool for small, explicit cases. People supply the candidate readings, observation model and acceptable outcomes. An omitted reading, mistaken label or noisy answer can overturn the conclusion. The program cannot infer arbitrary intent from free text, confer authority or execute actions. Tests and examples use synthetic data. The research programme distinguishes computed results from hypotheses for future studies.

Released under the [MIT License](LICENSE).
