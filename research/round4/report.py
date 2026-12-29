"""Build the reading index and machine-friendly register from scored records."""

import csv
import io
from .inference import HERE
from .readers import PAIRS


def register(rows, specs):
    lines = (HERE / "findings.txt").read_text(encoding="utf-8").splitlines()
    findings = dict(line.split(" ", 1) for line in lines)
    if set(findings) != set(rows) - set(PAIRS) or len(findings) != len(lines):
        raise ValueError("check findings coverage")
    out = io.StringIO()
    writer = csv.writer(out, lineterminator="\n")
    writer.writerow(
        [
            "ID",
            "Area",
            "Idea",
            "Original comparison",
            "Evidence",
            "Finding",
            "Method and limits",
            "Original result or proposed endpoint",
            "Code",
        ]
    )
    areas = {k[0]: v["Area"] for k, v in specs.items()}
    header = [
        "# All 128 studies",
        "",
        "The [original catalogue](replay/Ambiguity-128.csv) preserves the proposed comparisons. This index gives the outcome of each implemented check. [Download the register](register.csv) for methods and limits by row. The [full results](results.json) use the same IDs. The highlighted findings are descriptive selections from the complete output.",
        "",
        "A constructed example tests a rule under its stated assumptions. A reader preflight tests how two model checkpoints reacted to a text prompt. No new reader outcomes were collected. See the [study materials](READERS.md).",
        "",
        " · ".join(f"[{k}](#area-{k.lower()})" for k in areas),
        "",
    ]
    docs = [
        "# Reader studies awaiting human evidence",
        "",
        "The 31 paired examples below are draft materials. Neither option is designated correct in the model preflight. The [allocation rehearsal](reader-materials.json) cycles through two treatments and two option orders four times per study. It contains no people, responses or timing. A text description of a pause, delay, modality or interface does not reproduce that experience.",
        "",
        "For a prospective study, use several independently written items per contrast, randomise condition and answer order, and keep each participant from seeing both variants of the same item unless a repeated decision is the endpoint. Include unchanged control items. Allow a free alternative, uncertainty and withdrawal. With voluntary participation, specify consent, access, data retention, exclusions, the primary outcome and sample size before collection. Keep raw responses private. Analyse paired differences with uncertainty over readers and items. Report attrition and unintended interpretations separately.",
        "",
        "The examples expose possible flaws in the measurement. They do not establish whether the intended manipulation works. Audio, accessibility, timing, bilingual, interface and team studies need their actual study conditions.",
        "",
    ]
    for k, r in rows.items():
        spec = specs[k]
        area = k[0]
        if k[1] == "1":
            header.extend(
                [
                    "## Area " + area,
                    "",
                    "**" + areas[area] + "**",
                    "",
                    "| Study | Evidence | Finding |",
                    "|---|---|---|",
                ]
            )
        if k in PAIRS:
            source = "readers.py"

            def flips(metric):
                return sum(r["metrics"][model]["contrast"][metric] for model in ("small", "base"))

            text = f"Changing the treatment switched {flips('arm_flips')}/4 choices. Reversing the answer order switched {flips('order_flips')}/4. Human outcome open."
            scene, a, b, q, left, right = PAIRS[k]
            docs.extend(
                [
                    "## " + k,
                    "",
                    "**" + r["idea"] + "**",
                    "",
                    spec["Comparison"],
                    "",
                    "| Element | Example |",
                    "|---|---|",
                    f"| Common text | {scene} |",
                    f"| First variant | {a} |",
                    f"| Second variant | {b} |",
                    f"| Probe | {q} |",
                    f"| Options | {left} / {right} |",
                    "",
                    "**Model check.** " + text,
                    "",
                    "**Prospective measure.** " + spec["Result_or_measure"],
                    "",
                ]
            )
        else:
            text = findings[k]
            source = {
                "A": "replay/README.md",
                "B": "finite.py",
                "C": "finite.py",
                "D": "finite.py",
                "E": "decisions.py",
                "F": "decisions.py",
                "G": "decisions.py",
                "H": "measurement.py",
                "I": "measurement.py",
                "J": "decisions.py",
                "K": "decisions.py",
                "M": "instruments.py",
                "N": "systems.py",
                "O": "systems.py",
                "P": "systems.py",
            }[area]
            if r["evidence"] == "Model probe":
                source = "inference.py"
            source = {
                "B2": "ninth.py",
                "C2": "replay/panel.py",
                "H7": "instruments.py",
                "H8": "instruments.py",
            }.get(k, source)
        if not (HERE / source).is_file():
            raise FileNotFoundError(source)
        link = source if k not in PAIRS else "READERS.md#" + k.lower()
        header.append(f"| [{k}]({link}) · {r['idea']} | {r['evidence']} | {text} |")
        if k[1] == "8":
            header.append("")
        writer.writerow(
            [
                k,
                areas[area],
                r["idea"],
                spec["Comparison"],
                r["evidence"],
                text,
                r["method"],
                spec["Result_or_measure"],
                source,
            ]
        )
    return {
        "INDEX.md": "\n".join(header),
        "READERS.md": "\n".join(docs),
        "register.csv": out.getvalue(),
    }
