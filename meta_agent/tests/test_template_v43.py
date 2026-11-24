"""Template v43 and the builder, the office computer's v40 (8b7f304) brought onto v42 after the merge
e965a63: the grade table in a bundle (the meta part of dft-14, bundle check B19; the person,
2026-11-23, "Yes, carry a copy (Recommended)" and "prior_run (Recommended)", docs/ideas/20261123.md), and two faults of
task 017's round four (meta_agent/failures.jsonl gmx-28, gmx-32; run md-wsl/20261123-1).

- The build copies the builder's grade table into envelope/grades.json, which bundle check B19 passes, and
  src/grade.py derives a grade from it, the worst of the table's and the inputs' for a computed value, and refuses what
  the table refuses: shown on a plane-wave DFT engine's bundle (a maker's reference output, prior_run and computed) and
  an optical spectrometer's (the maker's specification, a run of its own, a model's number).
- src/engine_wait.py takes stdin_path, a file of the run's folder the engine reads as its terminal input, and names it
  in its record: shown on a molecular-dynamics module that asks for the group to replace and on a mesher that asks
  whether to write its mesh. Under v42, run() takes no such input and the engine reads nothing.
- src/validate_tasks.py gives a scientific task of several fields each field's agreement (agreement_by_field) and no
  one headline across their units, and an exact tolerance still judges it: shown on a minimisation's energy, steps and
  force, and a spectrum's peak wavelength and counts. Under v42 the headline is the largest difference whatever its
  unit.

Watched failing with v42's tree in v43's place. Run from the repository root:
    PYTHONUTF8=1 python -m unittest discover -s meta_agent/tests -t .
"""
import importlib.util
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest

from meta_agent.src import cards
from meta_agent.src.build import bundle as bundle_mod
from meta_agent.src.build import template as template_mod
from meta_agent.src.parameters import GRADES_PATH
from meta_agent.src.validate import gate as gate_mod

OLD_V, NEW_V = template_mod.SOURCES["v42"], template_mod.SOURCES["v43"]
REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


VALIDATE = load(os.path.join(REPO, "contracts", "validate.py"), "contracts_validate_for_v43")

# each kind: a mock tool, its output, and for the several-field task what a source states for that output
KINDS = {
    "dft": {"tool": "run_scf_mock", "output": {"total_energy_ry": -15.85521263, "iterations": 9},
            "grades": [("prior_run:qe-examples/reference/si.scf.out@7.5", "computed", [], "E3"),
                       ("computed:sci-1#agreement", "computed", ["E3"], "E4"),
                       ("measured:runs/20261123T220000Z", "measured", [], "E1")],
            "refused": [("model:a session's reckoning", "model_generated"), ("hearsay:a colleague", "measured")]},
    "spectrometer": {"tool": "read_spectrum_mock", "output": {"peak_nm": 532.1, "counts": 41250},
                     "grades": [("spec:the maker's datasheet", "measured", [], "E3"),
                                ("computed:the peak's width", "computed", ["E1", "E3"], "E4"),
                                ("measured:runs/20261123T221500Z", "measured", [], "E1")],
                     "refused": [("model:a guess at the peak", "model_generated"), ("spec:the maker's datasheet", "computed")]},
}

# the several-field tasks: a minimisation's results (an energy, a count, a force) and a spectrum's (a wavelength, a count)
FIELDS = {
    "minimisation": {"tool": "run_em_mock", "output": {"potential_kj_mol": -588143.5, "steps": 812, "max_force": 951.4},
                     "stated": {"potential_kj_mol": -588000.0, "steps": 800, "max_force": 951.4}},
    "spectrum": {"tool": "read_peak_mock", "output": {"peak_nm": 532.1, "counts": 41250},
                 "stated": {"peak_nm": 532.1, "counts": 41250}},
}


def contract(name, output):
    props = {k: {"type": "integer" if isinstance(v, int) else "number", "description": "what was read"} for k, v in output.items()}
    return {"artifact": "tool_contract", "schema_version": "0.1", "name": name, "description": "a mock that returns its output",
            "inputs": {"type": "object", "properties": {}, "required": []},
            "outputs": {"type": "object", "properties": props, "required": sorted(props)},
            "errors": ["invalid_input", "execution_failure"], "side_effects": "none",
            "safety_gate": {"required": False, "place": "a mock touches nothing"}, "idempotent": True, "timeout_s": None}


def compose(tmp, name, tool, output, template, scientific=()):
    path = os.path.join(tmp, name, "0001", "bundle")
    os.makedirs(os.path.dirname(path))
    fill = {"agent_name": name, "template": "agent@test", "rid": "req-%s" % name, "purpose": "p", "science_task": "t",
            "tools_section": bundle_mod.tools_section([contract(tool, output)]), "must_not": bundle_mod.must_not_section([]),
            "skills_section": bundle_mod.skills_section([]), "seat_form": "x-<machine>-<YYYYMMDD>-<n>"}
    bundle_mod.compose(template, path, fill, [{"name": tool, "contract": contract(tool, output),
                                               "adapter_source": "def run(payload):\n    return %r\n" % (output,), "errors": []}],
                       {"tool": tool, "held": []}, {"safety": {}, "parameters": {"rows": []}}, [], list(scientific), [],
                       skills=[], simulation=False)
    return path


class TheBundleCarriesTheGradeTable(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp(prefix="ma-v43-g-")
        self.addCleanup(shutil.rmtree, self.tmp, True)

    def grade(self, bundle, *args):
        p = subprocess.run([sys.executable, os.path.join(bundle, "src", "grade.py")] + list(args), capture_output=True,
                           text=True, cwd=bundle)
        return p.returncode, (json.loads(p.stdout) if p.stdout.strip().startswith("{") else p.stdout)

    def test_the_copy_is_the_builder_s_table_and_b19_passes(self):
        for kind, k in KINDS.items():
            path = compose(os.path.join(self.tmp, kind), kind, k["tool"], k["output"], NEW_V)
            self.assertEqual(cards.load_json(os.path.join(path, "envelope", "grades.json")), cards.load_json(GRADES_PATH), kind)
            report = VALIDATE.Report(quiet=True)
            VALIDATE.checkB19(path, kind, report)
            VALIDATE.checkB15(path, kind, report)    # run-skill alone names the script that derives a grade
            self.assertEqual(report.fails, [], kind)

    def test_a_grade_is_derived_and_a_computed_one_is_no_better_than_its_worst_input(self):
        for kind, k in KINDS.items():
            path = compose(os.path.join(self.tmp, kind), kind, k["tool"], k["output"], NEW_V)
            for source, value_kind, inputs, want in k["grades"]:
                code, out = self.grade(path, source, value_kind, *(["--inputs"] + inputs if inputs else []))
                self.assertEqual((code, out.get("grade")), (0, want), (kind, source, out))
                self.assertEqual(out["rule"]["source_kind"], source.split(":", 1)[0], kind)

    def test_what_the_table_refuses_is_refused(self):
        for kind, k in KINDS.items():
            path = compose(os.path.join(self.tmp, kind), kind, k["tool"], k["output"], NEW_V)
            for source, value_kind in k["refused"]:
                code, out = self.grade(path, source, value_kind)
                self.assertEqual(code, 2, (kind, source, out))
                self.assertNotIn("grade", out, kind)
                self.assertTrue(out.get("refused"), kind)

    def test_the_text_says_a_grade_is_derived_here(self):
        text = cards.read_text(os.path.join(NEW_V, "CLAUDE.md"))
        self.assertIn("python src/grade.py <source> <value_kind>", text)
        self.assertNotIn("the table it is derived from is not in this directory", text)
        skill = cards.read_text(os.path.join(NEW_V, ".claude", "skills", "classify-knowledge", "SKILL.md"))
        self.assertIn("prior_run:<the maker's examples>@<the engine's version>", skill)
        self.assertNotIn("This directory holds no copy of that table", skill)
        self.assertNotIn("src/grade.py", skill)
        self.assertIn("python src/grade.py <source> <value_kind>",
                      cards.read_text(os.path.join(NEW_V, ".claude", "skills", "run-skill", "SKILL.md")))
        deny = cards.load_json(os.path.join(NEW_V, ".claude", "settings.json"))["permissions"]["deny"]
        self.assertIn("Write(envelope/grades.json)", deny)

    def test_under_the_old_version_the_bundle_carried_the_table_and_nothing_read_it(self):
        # v42 copies the table under grades_file (the macbook's line, b100e43) but has no script that derives a grade
        for kind, k in KINDS.items():
            path = compose(os.path.join(self.tmp, "old-" + kind), kind, k["tool"], k["output"], OLD_V)
            self.assertEqual(cards.load_json(os.path.join(path, "envelope", "grades.json")), cards.load_json(GRADES_PATH), kind)
            self.assertFalse(os.path.exists(os.path.join(path, "src", "grade.py")), kind)


# two programs that ask on their terminal: a module asking for the group to replace, and a mesher asking whether to write
ASKS = {
    "md": ("Select a group: ", "SOL\n"),
    "mesh": ("Write the mesh? [y/n] ", "y\n"),
}
ASKER = r'''
import sys
sys.stdout.write(sys.argv[1]); sys.stdout.flush()
line = sys.stdin.readline()
print("answered %r" % line.strip())
'''


class AnEngineIsAnsweredFromAFile(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp(prefix="ma-v43-s-")
        self.addCleanup(shutil.rmtree, self.tmp, True)
        self.asker = os.path.join(self.tmp, "asker.py")
        cards.write_text(self.asker, ASKER)

    def engine_wait(self, template, tag):
        sys.path.insert(0, os.path.join(template, "src"))
        self.addCleanup(sys.path.remove, os.path.join(template, "src"))
        return load(os.path.join(template, "src", "engine_wait.py"), "engine_wait_v43_%s" % tag)

    def test_the_answer_file_is_read_and_named_in_the_record(self):
        ew = self.engine_wait(NEW_V, "new")
        for kind, (question, answer) in ASKS.items():
            run = os.path.join(self.tmp, kind)
            os.makedirs(run)
            given = os.path.join(run, "answer.txt")
            cards.write_text(given, answer)
            r = ew.run([sys.executable, self.asker, question], cwd=run, stdin_path=given, poll_s=0.1)
            self.assertEqual(r["returncode"], 0, (kind, r))
            self.assertIn("answered %r" % answer.strip(), r["stdout"], kind)
            self.assertEqual(r["stdin_path"], given, kind)

    def test_with_no_file_the_engine_reads_nothing_and_a_missing_file_starts_nothing(self):
        ew = self.engine_wait(NEW_V, "none")
        for kind, (question, _) in ASKS.items():
            r = ew.run([sys.executable, self.asker, question], cwd=self.tmp, poll_s=0.1)
            self.assertIn("answered ''", r["stdout"], kind)
            self.assertIsNone(r["stdin_path"], kind)
            with self.assertRaises(FileNotFoundError):
                ew.run([sys.executable, self.asker, question], cwd=self.tmp, stdin_path=os.path.join(self.tmp, "none.txt"))

    def test_under_the_old_version_run_takes_no_answer_file(self):
        ew = self.engine_wait(OLD_V, "old")
        for kind, (question, _) in ASKS.items():
            with self.assertRaises(TypeError):
                ew.run([sys.executable, self.asker, question], cwd=self.tmp, stdin_path=os.path.join(self.tmp, "x"))


def several(kind, tolerance=None):
    f = FIELDS[kind]
    t = {"id": "sci-1", "name": "the %s's results against a source" % kind, "call": {"tool": f["tool"], "input": {}},
         "measure": {"stated": dict(f["stated"])}, "reference": {"kind": "source", "ref": "a test's reference"},
         "expected_verdict": "undecided" if tolerance is None else "pass"}
    if tolerance is not None:
        t["tolerance"] = tolerance
    return t


class ATaskOfSeveralFieldsHasNoHeadlineAcrossUnits(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp(prefix="ma-v43-h-")
        self.addCleanup(shutil.rmtree, self.tmp, True)

    def judged(self, kind, template, tolerance=None, tag=""):
        f = FIELDS[kind]
        path = compose(os.path.join(self.tmp, template[-3:] + tag), kind, f["tool"], f["output"], template,
                       scientific=[several(kind, tolerance)])
        report = gate_mod.run_bundle(path)
        return report["validate"]["scientific"]["tasks"][0], path

    def test_each_field_keeps_its_own_agreement_and_none_stands_for_the_task(self):
        for kind, f in FIELDS.items():
            t, path = self.judged(kind, NEW_V)
            self.assertNotIn("agreement", t, kind)
            self.assertEqual(sorted(t["agreement_by_field"]), sorted(f["stated"]), kind)
            p = subprocess.run([sys.executable, os.path.join(path, "src", "validate_tasks.py")], capture_output=True, text=True,
                               cwd=path)
            self.assertIn("agreement by field", p.stdout, (kind, p.stdout))

    def test_an_exact_tolerance_still_judges_every_field(self):
        exact = {"value": 0, "unit": "1", "chosen_by": "human"}
        t, _ = self.judged("spectrum", NEW_V, exact, "-exact")
        self.assertEqual(t["verdict"], "pass", t)
        t, _ = self.judged("minimisation", NEW_V, exact, "-exact")
        self.assertEqual(t["verdict"], "fail", t)

    def test_under_the_old_version_the_headline_was_the_largest_difference_whatever_its_unit(self):
        t, _ = self.judged("minimisation", OLD_V)
        self.assertIn("agreement", t)
        self.assertNotIn("agreement_by_field", t)


class TheVersion(unittest.TestCase):
    def test_v43_is_the_latest_and_changes_what_it_says(self):
        self.assertEqual(template_mod.LATEST, "v43")
        self.assertEqual(sorted(set(cards.tree_files(NEW_V)) - set(cards.tree_files(OLD_V))),
                         ["envelope/grades.json", "src/grade.py"])
        self.assertEqual(sorted(set(cards.tree_files(OLD_V)) - set(cards.tree_files(NEW_V))), [])
        both = set(cards.tree_files(OLD_V)) & set(cards.tree_files(NEW_V))
        changed = sorted(r for r in both if cards.sha256_file(os.path.join(OLD_V, r)) != cards.sha256_file(os.path.join(NEW_V, r)))
        self.assertEqual(changed, [".claude/settings.json", ".claude/skills/classify-knowledge/SKILL.md",
                                   ".claude/skills/run-skill/SKILL.md", "CLAUDE.md",
                                   "TEMPLATE.json", "src/engine_wait.py", "src/validate_tasks.py"])
        card = cards.load_json(os.path.join(NEW_V, "TEMPLATE.json"))
        self.assertEqual((card["version"], card["grades_file"], card["grade_script"]), ("v43", "envelope/grades.json", "src/grade.py"))
        self.assertNotIn("grade_table", card)            # the copy is made under grades_file, as v40 to v42 make it


if __name__ == "__main__":
    unittest.main()
