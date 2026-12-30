# Invent a representation and test it

The installed `ambiguity-lab` command and `python3 -m ambiguity_lab` both accept `invent`. The study demonstrations run from a checkout. Everything below uses the Python 3.9+ standard library.

## Two explanations of exactly the same observations

The [example](../examples/unknown-language.json) contains the binary responses to every word of length one through three over three anonymous tokens. Only `2`, `020` and `121` were accepted. The learner has no token names or teacher code.

```sh
python3 -m ambiguity_lab invent examples/unknown-language.json --predict '[0,1,0,1,2,0,1,0,1]'
```

The learned program starts with two empty fields separated by 2. One possible step appends 0 to both fields. Another appends 1 to both fields. Repeating those steps generates two identical strings. A competing program appends on the left field and prepends on the right, generating reversals. Each agrees with all 39 observations. The initial prediction uses one provisional winner. The alternatives show where it may be wrong.

The proposed experiment is `[0,1,2,0,1]`. It inserts a 1 at the end of **both** fields of `[0,2,0]`. Copying accepts the new word and reversal rejects it. To replay an actual rejection, add a labelled observation.

```sh
python3 -m ambiguity_lab invent examples/unknown-language.json --given '[[[0,1,2,0,1],false]]' --predict '[0,1,0,1,2,0,1,0,1]'
```

The nine-token prediction changes to false. The feedback above is a worked example. In an investigation, supply the response you actually observed. `binding_0` names the top-ranked binding in the current fit. Always inspect the directions and productions, since ranks can move.

Use `--json` to retain the executable programs, their errors and query tree. `--depth N` limits the proposed experiment to N symbols (default 10, range 1–16). A short limit can hide all disagreements. Stopping means that the current candidate pool offers no further distinction within the limit.

## Run a real evaluator and watch the rules change

```sh
python3 -m research.round8.demo collapse_spaces
python3 -m research.round8.demo sorted --budget 512
python3 -m research.round8.demo reverse --json
python3 -m research.round8.demo json
python3 -m research.round8.twins
python3 -m research.round8.expansions
```

The demo supports 26 local tasks. Run `python3 -m research.round8.demo --help` for the complete inventory. Each run gathers the short examples, keeps 24 checks separate, tries revisions if needed and evaluates the final program on 256 longer matched cases plus 96 uniform cases. `--budget` covers only the additional discovery queries. The JSON includes the query trace and charges for obtaining the checks and evaluation examples. A status such as `query limit` marks an interrupted stage. A nonzero contradiction count is a warning against using that model.

In the space example the system first learns to delete spaces at the beginning and end. That leaves an ambiguity about internal spaces. It asks whether two consecutive spaces between letters become one. After a positive observation, the new grammar has an additional internal replacement. In the reversal example the starting language passes the checks, so the system spends no additional discovery queries.

The JSON demo can retain a learned repetition layer even when the validation scores tie. The replacement must remove all acquired contradictions. The optional `probe_runs` argument to `evolve` allows up to eight extra run extensions within the shared budget. It defaults to zero. It can overgeneralise a top-level length restriction to an inner value.

The `twins` example shows a single measurement selecting opposite grammars for JSON and XML. Run `expansions` to see how additional questions reveal intermediate limits. `None` in a candidate list denotes the original unrestricted grammar. A surviving candidate only wins against those examined.

## Bring a local observation table

Supply a UTF-8 JSON file or use `-` for stdin. The required fields are `width` and `examples`. Each observation is a pair of an integer array and a Boolean. The `checks` field is optional.

```json
{
  "width": 3,
  "examples": [
    [[2], true],
    [[0, 2, 0], true],
    [[1, 2, 1], true],
    [[1, 2, 0], false]
  ],
  "checks": [
    [[1, 0, 0, 2, 0, 0, 1], true],
    [[1, 0, 0, 2, 1, 0, 0], false]
  ]
}
```

Checks select among the proposed programs. They cannot duplicate training or a planned experiment. Save a separate final sample for assessing the selection. The command accepts 1–12 controls, 1–4,096 unique training examples, at most 256 positive examples and 1,500 accepted tokens in total. Examples and file checks use 1–16 tokens. Predictions use up to 96. This is a small-model tool. Runtime depends on the number of distinct substrings, successful examples and candidate programs.

## Connect an independent reader in Python

```python
from itertools import product
from ambiguity_lab import compile_language, evolve

# This function alone knows the system being studied.
def read(w):
    if w.count(2) != 1:
        return False
    i = w.index(2)
    return tuple(sorted(w[:i])) == w[i + 1:]

initial = [(w, read(w)) for n in (1, 2, 3) for w in product(range(3), repeat=n)]
inputs = [(1, 0, 1, 0, 1), (0, 1, 1, 0, 0), (1, 1, 0, 1, 0)]
checks = []
for x in inputs:
    for y in (tuple(sorted(x)), x):
        w = x + (2,) + y
        checks.append((w, read(w)))

run = evolve(3, initial, checks, read, budget=512)
predict = compile_language(run["program"])
print(run["selected"], run["selection_errors"], run["queries"])
print(predict([1, 0, 0, 1, 0, 1, 2, 0, 0, 0, 1, 1, 1]))
```

Use a deterministic, safe-to-repeat function of a tuple. Every call must return a Boolean. The controller asks for words through length ten, caches replies, and selects with 1–1,024 distinct checks longer than ten tokens. These checks can change both the choice of program and when discovery stops. They do not measure future accuracy. The controller cannot limit arbitrary work or effects inside a callback. Supply only a reader you are authorised to run.

| API | What it does |
|---|---|
| `induce(width, examples)` | Construct literal, adjacent-pair, recursive and applicable multi-field programs |
| `compile_language(program)` | Turn an induced record into a membership predicate |
| `design_language(width, examples)` | Invent candidate query operations and a branching decision procedure, without an evaluator |
| `apply_operator(operator, source)` | Reapply an induced insertion or substitution to another word |
| `experiment(width, examples, read)` | Execute the decision tree with a query budget and optional action budget |
| `conditions(width, examples, read)` | Search for context-dependent emissions. Return no candidate if unfinished |
| `adopt(width, examples, checks, read)` | Run conditional search only when selection errors remain |
| `evolve(width, examples, checks, read)` | Progress through contrasts, conditions, inferred edits and local contexts with a shared cache. Set `reuse=False` or `extend=False` for the study ablations |
| `refine_categories(program, known, read)` | Keep or split fragment categories using at most one additional call. Accepts a learned grammar or a layered grammar. Check `status` before use |
| `count_expansions(model, limit)` | Build a grammar with a local budget of zero to eight repetitions of learned partial categories |
| `test_expansions(model, known, read)` | Compare a grammar to limited versions. Defaults to `largest=4`, `budget=4` and `search=4096`. A known conflict gives `program=None` |
| `ambiguity_lab.contexts.audit_edits(program, examples, read)` | Optional search for longer local contexts of a previously learned shortening rule. Supply all relevant observations. Stop on incompatibility |

For both category searches, pass every relevant measured pair as `known`, including earlier acquisitions and selection checks. The optional searches have separate budgets. The search examines words in length and then token order through length ten. A cap may truncate a length, so renaming the tokens can change which questions are reachable. The following example runs using the installed package and a local parser.

```python
import json
from itertools import product
from ambiguity_lab import induce, refine_categories, test_expansions

def observe(word):
    try:
        json.loads("".join("[]0"[i] for i in word))
        return True
    except ValueError:
        return False

known = [(w, observe(w)) for n in range(1, 4) for w in product(range(3), repeat=n)]
grammar = induce(3, known)["grammar"]
choice = refine_categories(grammar, known, observe)
print(choice["status"], choice["trace"])
known += [(tuple(e["word"]), e["answer"]) for e in choice["trace"]]
limits = test_expansions(grammar, known, observe)
print(limits["remaining"])
```

The rejected `[00]` selects the split grammar. Reusing the recorded answer rules out every tested count except one without a second call. Keep an independent evaluation sample untouched until both choices are final.

Use program records produced by this package. They are data structures, with no generated Python evaluated. Use the optional audit only when testing a particular family of wider contexts is worth extra calls. On one control it introduced 70 new errors because a rule that worked between two characters depended on another part of the string.

[Results, counterexamples and costs](../research/round8/README.md) · [Rerun the nine studies](../research/round8/run.py)
