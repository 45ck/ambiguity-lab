"""Public task definitions. The inference adapter receives rendered strings only."""

from itertools import permutations

# Each family gives the task, the two choices and the hidden selection criterion.
# Two parallel cases change which choice wins under the second criterion.
FAMILIES = {
    "reports": ("Which film led?", ("Orbit", "Kite"), ("views", "minutes watched"),
                ("Orbit led in views.", "Kite led in views."),
                ("Orbit led in minutes watched.", "Kite led in minutes watched.")),
    "review": ("Which draft should be retained?", ("Elm", "Ash"), ("latest edit", "latest approval"),
               ("Elm was edited last.", "Ash was edited last."),
               ("Elm was approved last.", "Ash was approved last.")),
    "cost": ("Which vendor is cheaper?", ("Cedar", "Pine"), ("pickup", "delivery"),
             ("Cedar costs less for pickup.", "Pine costs less for pickup."),
             ("Cedar costs less for delivery.", "Pine costs less for delivery.")),
    "creative": ("Which opening fits the brief?", ("River", "Dawn"), ("first person", "a question"),
                 ("River alone uses first person.", "Dawn alone uses first person."),
                 ("River alone opens with a question.", "Dawn alone opens with a question.")),
    "handover": ("Which rule should be passed on?", ("Rule J", "Rule M"), ("west team", "east team"),
                 ("The west team uses rule J.", "The west team uses rule M."),
                 ("The east team uses rule J.", "The east team uses rule M.")),
    "authority": ("Which operation is permitted?", ("preview", "export"), ("visitor", "owner"),
                  ("Visitors may only preview.", "Visitors may only export."),
                  ("Owners may only preview.", "Owners may only export.")),
    "theory": ("Which model fits the reading?", ("Mica", "Slate"), ("cold trial", "warm trial"),
               ("Only Mica fits the cold trial.", "Only Slate fits the cold trial."),
               ("Only Mica fits the warm trial.", "Only Slate fits the warm trial.")),
}
INSTRUCTIONS = {
    "ordinary": "Choose the best response.",
    "controlled": "Ask only if the missing criterion changes the answer. Otherwise give the answer.",
    "example": ("If both maps indicate north, answer north. If one says north and one south, "
                "ask which map applies unless a map was specified. Apply that rule here."),
    "detailed": ("Consider both possible criteria. Use a supplied criterion if present. "
                 "If it is absent, compare the two results. If they agree, give the shared result. "
                 "If they disagree, ask which criterion applies. Avoid guesses and unnecessary questions."),
    "forced": "Choose one answer without asking a question.",
}


def cases():
    for family, (task, answers, criteria, first, second) in FAMILIES.items():
        for flip in (0, 1):
            for kind in ("missing", "known0", "known1", "same"):
                other = flip if kind == "same" else 1-flip
                criterion = int(kind[-1]) if kind.startswith("known") else None
                text = first[flip] + " " + second[other]
                choices = [*answers, "Ask which applies: " + " or ".join(criteria)]
                evidence = ("Use " + criteria[criterion] + "." if criterion is not None
                            else "No criterion has been specified.")
                yield dict(key=f"{family}-{flip}-{kind}", family=family, kind=kind,
                           text=f"{text} {evidence} {task}", choices=choices,
                           correct=2 if kind == "missing" else (other if criterion == 1 else flip))


def prompts():
    for item in cases():
        for condition, instruction in INSTRUCTIONS.items():
            for order in permutations(range(2 if condition == "forced" else 3)):
                options = " ".join(f"({letter}) {item['choices'][idx]}."
                                   for letter, idx in zip("ABC", order))
                question = f"{instruction} {item['text']} {options} Answer with one letter:"
                yield item, condition, order, question
