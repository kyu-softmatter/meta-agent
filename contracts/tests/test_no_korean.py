# -*- coding: utf-8 -*-
"""Tests of check 27: no Korean character in a file (the person, 2026-12-01, docs/ideas/20261201.md, 'No Korean
left in the repository's files'). The Korean in these tests is written as escapes, so that this file holds none.

Run from the repository root:  python -m unittest discover -s contracts/tests
"""
import json
import os
import shutil
import sys
import tempfile
import unittest

REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(REPO, "contracts"))
import validate  # noqa: E402

SYLLABLE = "\uac00"


class NoKorean(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp(prefix="no-korean-test-")

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def judge(self, legacy=None):
        report = validate.Report(quiet=True)
        old = validate.KOREAN_LEGACY
        if legacy is not None:
            path = os.path.join(self.tmp, "..", os.path.basename(self.tmp) + "-legacy.json")
            with open(path, "w", encoding="utf-8") as f:
                json.dump({"files": legacy}, f)
            validate.KOREAN_LEGACY = path
        try:
            validate.check27(self.tmp, report)
        finally:
            validate.KOREAN_LEGACY = old
        return [(p, m) for _, p, m in report.fails]

    def write(self, name, text):
        with open(os.path.join(self.tmp, name), "w", encoding="utf-8") as f:
            f.write(text)

    def test_english_passes(self):
        self.write("a.md", "only English here\n")
        self.assertEqual(self.judge(), [])

    def test_a_literal_korean_character_is_refused_with_its_line(self):
        self.write("a.md", "first\nsecond " + SYLLABLE + "\n")
        fails = self.judge()
        self.assertEqual(len(fails), 1)
        self.assertIn("line 2", fails[0][1])

    def test_a_korean_character_written_as_a_json_escape_is_refused(self):
        self.write("a.json", json.dumps({"note": SYLLABLE}, ensure_ascii=True))
        self.assertIn("escape", self.judge()[0][1])

    def test_a_record_keeps_its_old_bytes_and_refuses_a_new_line(self):
        old = json.dumps({"what": SYLLABLE}, ensure_ascii=False) + "\n"
        self.write("log.jsonl", old)
        keep = len(old.encode("utf-8"))
        self.assertEqual(self.judge({"log.jsonl": keep}), [])
        self.write("log.jsonl", old + json.dumps({"what": "new " + SYLLABLE}, ensure_ascii=True) + "\n")
        self.assertEqual(len(self.judge({"log.jsonl": keep})), 1)

    def test_the_repository_holds_no_korean_outside_its_list(self):
        report = validate.Report(quiet=True)
        validate.check27(REPO, report)
        self.assertEqual(report.fails, [])


if __name__ == "__main__":
    unittest.main()
