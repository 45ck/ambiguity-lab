# Discover a variable by trying to break an explanation

Run this from a checkout with Python 3.9 or later. The installed `ambiguity-lab` command also works. The demonstration uses disposable files, in-memory databases and standard library objects. It accepts no external target, network address or file path.

```sh
python3 -m ambiguity_lab explore reader --predict 00000 --check
```

The reader contains four identical bytes. Control 0 reads one, 1 rewinds and 2 skips ahead. The learner gets three indices and the last reply after each reset. It starts by predicting that control 0 always returns `b'a'`. Five reads in a row disprove that prediction.

Try four reads from the start and four after one earlier read. The last outputs are `b'a'` and `b''`. The learner can now distinguish those two histories without anyone giving it a position variable. It repeats this process until it has five predictive states. Four questions distinguish them. The answers agree with a position that saturates at end of file. The experiment cannot tell how the file was implemented internally.

## Check whether a revision helped

```sh
python3 -m ambiguity_lab explore groups --policy revised --compare
```

On the recorded reference run, two refinements led to a nine-state explanation. All 36 pairwise checks on those states succeeded. Yet the latest model missed 128 out of 417 longer trials. On a separate set of 24 sequences, the original model missed four, the next missed seven and the latest missed six. Keeping the original reduced misses to 19 on the 417 trials. Spending the extra 24 queries on more discovery left 128 errors. The comparison costs extra because it runs both strategies and scores them.

| Option | Behaviour |
|---|---|
| `--budget N` | At most N distinct discovery sequences of up to ten actions each, from 3 through 512. Default 96. A partial revision leaves the previous complete model available. |
| `--policy breadth` | Try shorter words first in index order. |
| `--policy local` | Infer loops from the current failures. Start with breadth-first search. |
| `--policy learned` | Start with the two learned loop templates from [calibration](../research/round7/methods.json). Also infer local loops. Default. |
| `--policy revised` | Interleave those experiments with edits derived from actual software contrasts. This sometimes performs worse. |
| `--check` | Spend 24 extra length-ten queries on selecting a version. Break ties in favour of the latest. Reports selection errors, which are optimistic as estimates of future performance. |
| `--compare` | Includes checks, a separate branch with 24 extra training requests and 417 length-fourteen evaluation sequences. All stages reuse identical replies. Look at total distinct requests and actions. |
| `--predict WORD` | Predict the final output after 1 to 128 digits drawn from 0, 1 and 2. This request never forces a measurement. The experiment log shows if the word has already been tried. |
| `--json` | Emit the trace, revisions, pending contradiction, models, costs, chosen version and requested comparisons. Versions start at zero. |

A warning about contradicted readings means at least one observation conflicts with the latest model. A clean trace still leaves room for unobserved behaviour. The `signature` demonstration can fit all 96 observations and fail on longer sequences. On `stateless`, the original explanation suffices.

## Available systems

Each query starts fresh. The controls below are for interpreting results. Their semantics are withheld from the learner.

| System | 0 | 1 | 2 |
|---|---|---|---|
| `reader` | Read one byte | Rewind | Advance one byte |
| `inspector` | Rewind | Advance one byte | Peek at current byte. Starts at end |
| `newline` | Feed carriage return | Feed line feed | Feed x |
| `signature` | Feed EF | Feed BB | Feed BF to a UTF-8 signature decoder |
| `transaction` | Insert one unique row | Roll back | Query row count |
| `cursor` | Start a four-row query | Fetch one | Fetch up to two |
| `stateless` | Uppercase a | Uppercase b | Uppercase c |
| `lines` | Read line | Read character | Rewind |
| `shorten` | Read byte | Truncate at position | Rewind |
| `groups` | Advance to next group | Consume one member | Consume remainder |
| `unicode_le` | Feed 00 | Feed D8 | Feed DC to a little-endian UTF-16 decoder |
| `markup` | Feed opening angle bracket | Feed a | Feed closing angle bracket |
| `constant` | Return 0 | Return 1 | Return 4 |

The markup observation is the list of text callbacks on the final feed. Its behaviour varies across installations. Run `python3 -m research.round7.profiles --verify` from the checkout to identify and compare the local behaviour with the two recorded panels. The six-step probe identifies a difference between those two records. The full check rejects other responses in the 3,279 short trials. Unseen differences can survive both checks.

## Supply your own independent evaluator

The Python API accepts a resettable function of an action sequence. Use a local system you control. Identical inputs must have deterministic responses. A reset and a read must be safe to repeat. External effects and noisy systems need their own experimental design.

```python
from ambiguity_lab import challenge, explore, predict_sequence, separating_tests
from ambiguity_lab.methods import adaptive

def read(actions):
    stack = []
    return_value = "-"
    for a in actions:
        if a == 0:
            stack.append("x")
        elif a == 1:
            stack.clear()
        else:
            return_value = "empty" if not stack else "occupied"
    return return_value if actions[-1] == 2 else "-"

history = explore(3, read, budget=60, depth=5, proposals=adaptive([], 3, 5))
validation = challenge(history, read, [(0, 0, 1, 0, 0, 2), (1, 0, 0, 0, 1, 2)])
model = history["versions"][validation["selected"]]["model"]
print(separating_tests(model))
print(predict_sequence(model, [0, 0, 2]))
```

The space of possible explanations is a deterministic machine with a learned number of predictive states. The machine does not get access to the stack. It can infer the distinction between occupied and empty. No action here can reveal the exact number of elements once the stack is occupied.

Each new query counts once. `read` receives a tuple and must return a nonempty, printable string with no surrounding whitespace. `explore` accepts 1 to 32 controls, a depth from 1 through 128, a query cap at least as large as the alphabet and an optional proposal cap. Custom proposal functions receive only completed counterexample sequences and return an iterable of words. Without a callback, supply a fixed iterable or use the default breadth-first policy. Use finite, inexpensive generators. Search bounds cannot interrupt arbitrary code inside callbacks. The defaults serve small laboratory problems.

[Evidence, controls and limitations](../research/round7/README.md) · [Learner](../ambiguity_lab/progression.py) · [Adapters](../ambiguity_lab/components.py)
