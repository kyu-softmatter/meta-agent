# -*- coding: utf-8 -*-
"""Tests of contracts/tools/ledger.py and check 28: the tests' summaries shared through git (tasks/038).

Run from the repository root:  python -m unittest discover -s contracts/tests
"""
import contextlib
import io
import json
import os
import shutil
import sys
import tempfile
import unittest

REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(REPO, "contracts", "tools"))
sys.path.insert(0, os.path.join(REPO, "contracts"))
import ledger  # noqa: E402
import validate  # noqa: E402

EXAMPLES = os.path.join(REPO, "contracts", "examples", "ledger")


class Ledger(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.mkdtemp(prefix="ledger-")
        self.addCleanup(shutil.rmtree, self.dir, True)
        self.ldir = os.path.join(self.dir, *ledger.LEDGER_REL.split("/"))
        os.makedirs(self.ldir)
        for name in sorted(os.listdir(EXAMPLES)):
            shutil.copy(os.path.join(EXAMPLES, name), self.ldir)

    def example(self, name):
        with open(os.path.join(EXAMPLES, name), encoding="utf-8") as f:
            return json.load(f)

    def test_an_entry_is_named_for_the_computer_and_the_run(self):
        self.assertEqual(ledger.entry_name("office", "multiscale/20261204-1"), "office-multiscale-20261204-1.json")

    def test_the_latest_revision_is_read(self):
        e = self.example("office-example-20261203-1.json")
        e.update(revision=2, stopped={"because": "finished", "detail": "a later reading"})
        with open(os.path.join(self.ldir, "v2_office-example-20261203-1.json"), "w", encoding="utf-8") as f:
            json.dump(e, f)
        got = {x["run"]: x for x in ledger.read(self.dir)}
        self.assertEqual(len(got), 2)
        self.assertEqual(got["example/20261203-1"]["stopped"]["because"], "finished")

    def test_the_stages_gone_alone_stop_at_the_first_that_was_not(self):
        e = self.example("office-example-20261203-1.json")
        self.assertEqual(ledger.last_alone(e), "S1")
        e["stages"][0]["reached"] = "with_person"
        self.assertIsNone(ledger.last_alone(e))

    def test_list_and_stops_print_one_line_per_test_and_per_reason(self):
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            ledger.main(["--tree", self.dir, "list"])
            ledger.main(["--tree", self.dir, "stops"])
        text = out.getvalue()
        self.assertIn("alone to S1", text)
        self.assertIn("person_word", text)
        self.assertIn("finished", text)
        self.assertIn("2 test(s)", text)

    def test_check_28_passes_the_examples_and_refuses_a_misnamed_entry(self):
        c = validate.Contracts()
        cards = [(os.path.join(EXAMPLES, n), self.example(n)) for n in sorted(os.listdir(EXAMPLES))]
        r = validate.Report(quiet=True)
        validate.check28(cards, c, r, REPO)
        self.assertEqual(r.fails, [])
        path = os.path.join(self.ldir, "office-another-run.json")
        r = validate.Report(quiet=True)
        validate.check28([(path, self.example("office-example-20261203-1.json"))], c, r, REPO)
        self.assertTrue(any("is named" in m for _, _, m in r.fails), r.fails)


if __name__ == "__main__":
    unittest.main()
