# -*- coding: utf-8 -*-
"""Check 1 on two shapes landed for task 017's round four (run md-wsl/20261123-1):

  gmx-29  a scientific task whose verdict the person keeps says so (verdict_by person) and carries no tolerance;
  gmx-30  an intake's workflow names a tool called more than once in order at each call, with the inputs that
          tell the calls apart.

The rejected fixtures (check01_*_kept_verdict_with_a_tolerance) show what fails; here, what passes. Two unrelated
kinds: a molecular-dynamics validation report and the echo tool's intake.

Run from the repository root:  python -m unittest discover -s contracts/tests
"""
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest

REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
REJECTED = os.path.join(REPO, "contracts", "examples", "rejected")


def load(fixture, name):
    with open(os.path.join(REJECTED, fixture, name), encoding="utf-8") as f:
        return json.load(f)


class Shapes(unittest.TestCase):
    def judge(self, name, card):
        d = tempfile.mkdtemp(prefix="shapes-")
        self.addCleanup(shutil.rmtree, d, True)
        with open(os.path.join(d, name), "w", encoding="utf-8", newline="\n") as f:
            json.dump(card, f, indent=1, ensure_ascii=False)
        env = dict(os.environ, PYTHONUTF8="1", PYTHONDONTWRITEBYTECODE="1")
        p = subprocess.run([sys.executable, os.path.join(REPO, "contracts", "validate.py"), d, "--checks", "1"],
                           cwd=REPO, env=env, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
        out = p.stdout.decode("utf-8", "replace")
        return [l for l in out.splitlines() if l.startswith("FAIL")], out

    def test_a_kept_verdict_without_a_tolerance_passes(self):
        vr = load("check01_validation_report_kept_verdict_with_a_tolerance", "validation_report.json")
        task = vr["scientific"]["tasks"][0]
        task.update(tolerance=None, verdict="undecided", reason="the person keeps this verdict")
        fails, out = self.judge("validation_report.json", vr)
        self.assertEqual(fails, [], out)
        it = load("check01_intake_kept_verdict_with_a_tolerance", "intake.json")
        it["scientific_tasks"][0]["tolerance"] = None
        fails, out = self.judge("intake.json", it)
        self.assertEqual(fails, [], out)

    def test_a_kept_verdict_is_not_judged_pass_without_a_tolerance(self):
        vr = load("check01_validation_report_kept_verdict_with_a_tolerance", "validation_report.json")
        vr["scientific"]["tasks"][0].update(tolerance=None, verdict="pass")
        self.assertTrue(self.judge("validation_report.json", vr)[0])

    def test_a_workflow_names_a_tool_at_each_of_its_calls(self):
        it = load("check01_intake_kept_verdict_with_a_tolerance", "intake.json")
        it["scientific_tasks"][0]["tolerance"] = None
        it["workflow"] = ["echo", {"tool": "echo", "with": {"stage": "em"}}, {"tool": "echo", "with": {"stage": "nvt"}}]
        fails, out = self.judge("intake.json", it)
        self.assertEqual(fails, [], out)
        it["workflow"] = ["echo", {"tool": "echo"}]                       # a call named twice says what tells it apart
        self.assertTrue(self.judge("intake.json", it)[0])
        it["workflow"] = ["echo", "echo"]                                 # a name alone, twice, says nothing more
        self.assertTrue(self.judge("intake.json", it)[0])


if __name__ == "__main__":
    unittest.main()
