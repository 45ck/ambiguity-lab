"""Optional cross-implementation comparison with the offline browser calculation."""

import json
import shutil
import subprocess
import unittest
from fractions import Fraction
from pathlib import Path

from ambiguity_lab import Problem
from ambiguity_lab.ranking import compile_case

ROOT = Path(__file__).resolve().parents[1]


class Explorer(unittest.TestCase):
    @unittest.skipUnless(shutil.which("node"), "Node.js needed only for the optional JavaScript comparison")
    def test_all_controls_against_python(self):
        source = (ROOT / "docs/explorer.html").read_text(encoding="utf8")
        # Only the published page's pure calculation functions, before DOM setup.
        js = source.split("<script>")[1].split("const get =")[0]
        checks = """
        for (const [index, data] of cases.entries())
          for (const a of [-1,0,1]) for (const b of [-1,0,1]) for (const c of [-1,0,1])
            for (const scores of [false,true]){
              const choices=[a,b,c], rows=enumerate(data,choices,scores);
              const outputs=rows.map(r=>r.titles.join(' + ')+(scores?' | '+
                  r.score.replace(/,/g,'').replace(' ',' June '):'')).sort();
              console.log(JSON.stringify([describe(index,choices,scores),outputs,solve(rows)]));
            }
        """
        run = subprocess.run(["node", "-"], input=js + checks, text=True, capture_output=True,
                             timeout=20, check=True)
        reports = [json.loads(line) for line in run.stdout.splitlines()]
        self.assertEqual(len({text for text, _, _ in reports}), 162)
        for text, outputs, js_plan in reports:
            model = Problem(compile_case(text))
            tree = model.solve()
            self.assertEqual(sorted(a for w in model.worlds for a in w.actions), outputs, text)
            self.assertEqual(tree.expected, Fraction(js_plan["mean"]), text)
            self.assertEqual(tree.worst, js_plan["worst"], text)
