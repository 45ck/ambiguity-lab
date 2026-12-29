# The whole, the view and the decision

A mark can complete both an alphabetic row and a numerical column. A crop of one sequence may make a reader more certain while concealing a legitimate second reading. Seeing the whole can clarify why both readings work. The [offline explorer](explorer.html) lets you switch between those views.

That example asks what counts as a reading. A different question arises when a circular outline could be a projection of a sphere or a cylinder. The object may be definite while the available view cannot identify it. We use a common mathematical representation for some tasks in both domains, while keeping their causes separate.

| Phenomenon | Diagnostic question | Appropriate operation |
|---|---|---|
| Several licensed readings | Which interpretations fit the sign and convention? | Contrast paraphrases or logical forms. |
| Incomplete view | Which underlying states fit this observation? | Find a distinguishing observation. |
| Vagueness | Where is the boundary of “near” or “old”? | Give borderline cases and justify a threshold if needed. |
| Missing evidence | Is the agreed measurement available? | Retrieve it within scope or report the gap. |
| Value choice | What makes an outcome better? | Present trade-offs to the decision maker. |
| Delegated judgement | Which options are deliberately acceptable? | Preserve alternatives within stated constraints. |
| Conflict | Can any option satisfy all requirements? | Exhibit a conflicting subset. |

The first row is close to the linguistic sense discussed by [Sennet](https://plato.stanford.edu/entries/ambiguity/). The second relates to [underdetermination](https://plato.stanford.edu/entries/scientific-underdetermination/). The interaction between parts and wholes has a longer history in [hermeneutics](https://plato.stanford.edu/entries/hermeneutics/). These distinctions matter because a dictionary, another observation and a value judgement solve different problems.

## Fixed candidates

Let W be a finite set of candidate worlds. A world may stand for an intended rule, an object or an interpretation. Each available question q has a deterministic answer q(w) and a positive cost c(q). An observation restricts W to the compatible rows S. Every world has positive weight and a set A(w) of acceptable outputs.

The outputs that can be defended across the entire view are

```text
D(S) = intersection of A(w) over all w in S.
```

If D(S) is nonempty, all of its members are valid within the model. No ordering between them is assumed. Comparing pairs can fail. The three sets {A,B}, {B,C} and {A,C} overlap in pairs and have empty intersection. Try [overlap.json](../examples/overlap.json).

**Feasibility.** Group worlds by their full vectors of observable answers. A zero-error policy exists exactly when every such group has a common output. Necessity follows because no sequence of available questions can separate identical answer vectors. Sufficiency follows by asking every question. For identity, each group must be a singleton. The planner checks this first and returns one inclusion-minimal conflicting group when the goal is impossible. Removing any one member of that witness eliminates that particular conflict. Another conflict may remain elsewhere.

**Optimal cost.** A question q splits S into nonempty cells Sᵥ by answer v. Let m be total weight. For the expected-cost policy,

```text
V(S) = 0                                                    if D(S) is nonempty
V(S) = min over splitting q of
       c(q) + sum over v of [m(Sᵥ) / m(S)] V(Sᵥ)         otherwise.
```

Non-splitting queries cannot improve a deterministic policy with positive costs. Every child is smaller. Induction on the surviving set proves the recursion optimal by conditioning on the first question and taking an optimal continuation in each branch. Replace the weighted sum with a maximum to optimise worst cost. Local ties use the other cost, then question name. Identity uses singleton termination instead. The implementation caches solved subsets.

**What the numbers mean.** World entropy measures uncertainty over identities under the supplied weights. It can be high when all worlds support one response. No probability over actions follows automatically when multiple responses are permissible. The entropy baseline chooses the question with greatest answer entropy per unit cost. It has no guarantee of minimum decision cost.

**Two meanings of more context.** With fixed W and truthful deterministic evidence, filtering cannot add candidates. It can expand the common action set. Discovering a new hypothesis instead changes W, and may overturn an earlier answer. The omitted-world study demonstrates this. A second perspective can also change the question itself. “Read the row” and “explain the puzzle” have different output contracts.

## Boundaries

A finite decision table assumes someone has found the relevant alternatives. A uniform prior over rows gives extra weight to duplicated interpretations. A lossy summary can erase an exception. A mistaken answer can remove the actual world. Asking a question can change the respondent’s preference. None of these effects is repaired by exact arithmetic. The solver treats answers as costed observations of a stable world. It has no hidden channel to the author's intent and no authority to commit an action.

For related work on equivalent hypotheses and overlapping decision regions, see [Golovin, Krause and Ray](https://arxiv.org/abs/1010.3091) and [Javdani and colleagues](https://proceedings.mlr.press/v33/javdani14.html). The implementation is a small exhaustive reference. It does not implement their approximation algorithms or inherit their guarantees for other settings.
