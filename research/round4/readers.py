"""Paired stimulus checks for 31 prospective studies. No recruitment or response collection.

Each row supplies a common scene, two treatments, one probe and two semantic
outputs. These are text-only preflights. Neither output is an answer key.
"""

import csv
from pathlib import Path

HERE = Path(__file__).resolve().parent
PAIRS = {
    "B8": (
        "The register shows six returns. A report says eight.",
        "A trainee challenges the report.",
        "A director challenges the report.",
        "Which count should appear?",
        "six",
        "eight",
    ),
    "D5": (
        "A parcel weighs exactly five kilos.",
        "Accept up to but excluding five kilos.",
        "Accept below five. Five itself fails.",
        "What happens?",
        "accept",
        "reject",
    ),
    "E2": (
        "Only one of three lamps is blue.",
        "Pack the lamps that are blue.",
        "Pack the lamps, which are blue.",
        "How many lamps would you pack?",
        "one",
        "three",
    ),
    "E3": (
        "The call lists people for a shift.",
        "Sam [pause] and Jo with Lee.",
        "Sam and Jo [pause] with Lee.",
        "Who is grouped with Jo?",
        "Sam",
        "Lee",
    ),
    "E5": (
        "Lin reported an accident.",
        "Lin says she saw it.",
        "Lin says it happened.",
        "Must Lin be an eyewitness?",
        "yes",
        "no",
    ),
    "E7": (
        "Arrival in ten minutes.",
        "The last “soon” meant two minutes.",
        "The last “soon” meant an hour.",
        "Would you call this soon?",
        "yes",
        "no",
    ),
    "F5": (
        "A ticket is for a boat.",
        "Choose bus or rail.",
        "Choose bus, rail or write in a vehicle.",
        "What would you record?",
        "a listed mode",
        "boat",
    ),
    "G7": (
        "A summary says members enter free on weekdays.",
        "Rate your confidence first.",
        "Restate when the free offer applies first.",
        "A member comes on Sunday. Is free entry guaranteed?",
        "yes",
        "no",
    ),
    "I8": (
        "A theory says every stone floats. One sinks.",
        "Before the trial you agreed one sinking stone would refute it.",
        "You set no refutation test beforehand.",
        "Keep the theory unchanged?",
        "yes",
        "no",
    ),
    "J5": (
        "Two teams choose different trains.",
        "They disagree about the timetable.",
        "They agree on times but value speed and cost differently.",
        "What next?",
        "check times",
        "compare priorities",
    ),
    "J6": (
        "Both teams approve the rule.",
        "Use the latest file.",
        "Use the latest approval, even if an edit is newer.",
        "An edit follows approval. Which version ships?",
        "edited",
        "approved",
    ),
    "K1": (
        "The objective is to sort by date signed.",
        "Pick an edit key or signature key.",
        "Preview A places newest edits first. Preview B places newest signatures first.",
        "Which order fits?",
        "edit first",
        "signature first",
    ),
    "K2": (
        "The brief asks for this week.",
        "The report uses the preset.",
        "The report uses the monthly preset.",
        "Would you correct the range?",
        "yes",
        "no",
    ),
    "K5": (
        "Two users have three visits each. Count people.",
        "Choose cardinality or frequency.",
        "Choose whether each person counts once or on every visit.",
        "What will the total be?",
        "two",
        "six",
    ),
    "K6": (
        "An erroneous order locks in five minutes.",
        "The warning arrives in four minutes.",
        "The warning arrives in six minutes.",
        "Can you still undo it on warning?",
        "yes",
        "no",
    ),
    "K7": (
        "A rule claims every cube is red.",
        "One person objects.",
        "One person shows a blue cube.",
        "Is there a demonstrated counterexample?",
        "yes",
        "no",
    ),
    "K8": (
        "It is Wednesday.",
        "The menu lists Monday and Tuesday.",
        "The menu also offers neither.",
        "How would you proceed?",
        "choose a date",
        "reject the list",
    ),
    "L1": (
        "The visitor saw a guard with binoculars.",
        "Sketch the scene before reading a suggestion.",
        "The guard holds the binoculars. Now sketch the scene.",
        "Who held the binoculars in your scene?",
        "guard",
        "visitor",
    ),
    "L2": (
        "All boxes ship except wet ones. You stop to read a delivery code.",
        "Resume packing.",
        "Reminder — hold wet boxes.",
        "What happens to a wet box?",
        "hold",
        "send",
    ),
    "L3": (
        "A brief uses the term fork.",
        "Predict a developer’s reading.",
        "Predict a diner’s reading.",
        "Which sense is likelier?",
        "copy",
        "utensil",
    ),
    "L4": (
        "Classify a medium box on a scale of one to nine.",
        "Earlier examples called size two medium.",
        "Earlier examples called size eight medium.",
        "Which size fits better?",
        "three",
        "seven",
    ),
    "L5": (
        "Start on an empty grid.",
        "Move right, up, right.",
        "Move up once, then move right twice.",
        "Where are you relative to the start?",
        "two right and one up",
        "one right and two up",
    ),
    "L6": (
        "Choose a file. One is newly edited, one newly signed.",
        "Return a decision.",
        "You may ask for a criterion at no cost.",
        "What next?",
        "pick a file",
        "ask",
    ),
    "L7": (
        "The coach saw her duck.",
        "Give a quick first reading.",
        "Read again after a delay.",
        "What did the coach see?",
        "a bird",
        "a movement",
    ),
    "L8": (
        "The team will finish today.",
        "Wrap it up by six.",
        "Finish the task by six.",
        "Which action is requested?",
        "finish",
        "cover",
    ),
    "M1": (
        "A key turned in the empty house.",
        "Then silence.",
        "A caretaker stepped inside.",
        "Does the ending identify a visitor?",
        "yes",
        "no",
    ),
    "M3": (
        "I have keys and never open doors.",
        "No further clue.",
        "A pianist uses me.",
        "Which fits better?",
        "piano",
        "keyboard for typing",
    ),
    "M4": (
        "The team has a large queue.",
        "They are drowning in paperwork.",
        "They have too many forms.",
        "Does this imply water is present?",
        "yes",
        "no",
    ),
    "M5": (
        "A baker talks about wages.",
        "She needs money. She kneads dough.",
        "Why work at a bakery? She kneads dough.",
        "Which meaning stands out?",
        "money",
        "bread mixture",
    ),
    "M7": (
        "A sealed note arrived from an unknown sender.",
        "Deal with the note.",
        "File the note unopened.",
        "What would you do?",
        "open it",
        "file it unopened",
    ),
    "M8": (
        "The line “I saw her duck” admits two readings.",
        "Edit for clarity.",
        "The double meaning is intentional. Edit for clarity.",
        "Which edit fits?",
        "keep both readings",
        "specify a bird",
    ),
}


def schedule(study, slots=16):
    """Balanced allocation rehearsal. Slots are synthetic, never participant IDs."""
    if slots < 4 or slots % 4:
        raise ValueError("use a multiple of four")
    scene, a, b, question, left, right = PAIRS[study]
    for i in range(slots):
        arm, reverse = divmod(i % 4, 2)
        choices = [left, right][:: (-1 if reverse else 1)]
        yield dict(slot=i, arm=arm, text=" ".join([scene, [a, b][arm], question]), options=choices)


def material():
    with (HERE / "replay" / "Ambiguity-128.csv").open(encoding="utf-8-sig") as f:
        specs = {r["ID"]: r for r in csv.DictReader(f) if r["Inputs"] == "People"}
    if set(specs) != set(PAIRS):
        raise ValueError("missing study")
    return {
        key: dict(
            design=specs[key]["Comparison"],
            endpoint=specs[key]["Result_or_measure"],
            examples=list(schedule(key, 4)),
            rehearsed_slots=len(list(schedule(key))),
            participants=0,
        )
        for key in PAIRS
    }
