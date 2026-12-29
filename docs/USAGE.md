# Modelling a case

This page covers `solve` and `rank`, which require an acceptable outcome in every remaining world. For noisy answers, costs of mistakes or the cheapest evidence against a current choice, see [the observation planner](OBSERVE.md).

A world is one candidate interpretation or underlying situation. Give it a unique ID, a list of acceptable outputs, and one deterministic answer to every question. Set the price of each question in the same units. The names below are arbitrary.

```json
{
  "questions": {"Is it outdoors?": 2},
  "worlds": [
    {"id": "picnic", "actions": ["map", "route sketch"], "answers": {"Is it outdoors?": "yes"}},
    {"id": "tour", "actions": ["map"], "answers": {"Is it outdoors?": "yes"}},
    {"id": "seminar", "actions": ["room plan"], "answers": {"Is it outdoors?": "no"}}
  ]
}
```

Pass the object as a local UTF-8 file to `python3 -m ambiguity_lab solve case.json`. With `--given '{"Is it outdoors?":"yes"}'`, the program returns “map”. The picnic and tour remain indistinguishable. Requiring `--goal identity` exposes this gap. To try an existing file, use [fieldwork.json](../examples/fieldwork.json).

## Input contract

- Exactly two top-level keys, `questions` and `worlds`. An empty question object is valid. Include at least one world.
- Question costs and optional world weights are positive integers. Weights default to 1 and are normalised over surviving worlds. A weight of 1 still keeps an exceptional case binding, however unlikely.
- IDs, questions, answers and actions are nonempty printable strings without outer whitespace. IDs and per-world action labels must be unique. Labels are case-sensitive. Duplicate JSON keys are rejected.
- Every world must supply exactly the listed answers. An omitted observation in `--given` stays unknown. The string “unknown” inside an answer table is an observable reply shared by every world that returns it. If a source is unavailable, remove the question from every row and the cost map.
- Each action label denotes a complete acceptable result. Encode “return both tied titles” as one output, not two interchangeable choices. An empty action list means no acceptable result exists in that world. A common fallback such as “defer” will make the planner stop early. Only include it if deferral fully meets the goal.
- No assumptions about real permissions are built in. Supply admissible outputs from a trusted process. Separate quoted content, intended outcome, permission and evidence.

## Commands

| Option | Meaning |
|---|---|
| `--json` | Return all branches, costs and an ambiguity diagnosis. Rational means use strings such as `"7/4"`. |
| `--goal action` | Stop with all results accepted by every remaining world. Default. |
| `--goal identity` | Stop only at a single world. Leaf labels are world IDs. The diagnosis still describes action overlap. |
| `--policy expected` | Minimise mean cost with exact rational arithmetic. Default. |
| `--policy worst` | Minimise maximum cost. |
| `--policy entropy` | Greedily maximise answer entropy per cost. Uses floating point and lexical tie-breaking. |
| `--fixed` | Also optimise a set of questions that must all be asked. Returns cost and names, or null if impossible. Action goal only. |
| `--limit N` | Cap adaptive states and, separately, fixed subsets visited. Default 50,000. This does not bound file size, time or memory. |
| `--given JSON` | Condition on a JSON object. Only future questions contribute to cost. |

Exit 0 means solved or a requested calculation was produced. Exit 1 means no complete policy exists for the chosen goal. Exit 2 means invalid input, a missing file or an exhausted search budget. A contradiction in supplied observations is an input error. Never equate it with agreement. Use `-` in place of a filename for standard input.

The plain output shows the next question and one layer of consequences. To continue, add an observed answer to the evidence object and run again. Use the JSON tree to inspect all possible responses.

## Six-line language

The file [video.txt](../examples/video.txt) uses the complete grammar below. Select one alternative for each line. Exact spelling, punctuation and order matter. Each line ends in a full stop.

| Line begins | Permitted remainder before the full stop |
|---|---|
| Use | June original / June with Tide Pool rising / June with Night Train leading |
| Consider | both formats / long videos / unresolved |
| Allow | any release date / June releases only / unresolved |
| Rank by | June views / June watch hours / unresolved |
| Return | every leader |
| Show | titles / titles and scores |

All three tables cover June 2026 UTC. Allow restricts release time. Rank by measures activity within the period. Ties return the complete set of leaders. Explicitly unresolved clauses expand into every supported completion. Only unresolved clauses become questions. The [data and compiler](../ambiguity_lab/ranking.py) define this narrow dialect.

```sh
python3 -m ambiguity_lab rank examples/video.txt --compile | python3 -m ambiguity_lab solve - --json
python3 -m ambiguity_lab scope --reviewers 3 --papers 2
```

The scope command varies domain sizes for a single family of quantified statements, up to 16 possible reviewer–paper pairs. It tests two explicit logical forms. It does not parse arbitrary sentences.

## Python

```python
from pathlib import Path
from ambiguity_lab import Problem
from ambiguity_lab.ranking import compile_case

model = Problem(compile_case(Path("examples/video.txt").read_text()))
plan = model.solve()
print(plan.question, plan.expected, plan.worst)
print(model.diagnose({"Rank by": "June watch hours"}))
print(model.fixed())
```

`plan.record()` produces the JSON-compatible tree. An impossible case returns a witness in `plan.obstruction` and null costs. `Limit` is a subclass of `ValueError`. Use small trusted inputs. Exhaustive search can take exponential time.
