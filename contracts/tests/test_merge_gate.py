# -*- coding: utf-8 -*-
"""Tests of what the pre-commit gate judges when the commit is a merge (meta_agent/failures.jsonl merge-gate-1):
a path that stands as one parent's line committed it is that line's, judged by its own gate when it was
committed; only what the merge itself writes is the merging seat's. In a temporary repository with the
real hook, two seats' lines merged as the macbook's and the office's are.

Run from the repository root:  python -m unittest discover -s contracts/tests
"""
import json
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from test_seat_commit import DESIGN, META, TempRepo, run  # noqa: E402

LOG = "meta_agent/failures.jsonl"
BASE = '{"at": "2026-12-01T00:00:00Z", "kind": "deviation", "task": "000", "detail": {"fault": "base-1"}}\n'
OFFICE = '{"at": "2026-12-02T01:00:00Z", "kind": "deviation", "task": "000", "detail": {"fault": "office-1"}}\n'
MACBOOK = '{"at": "2026-12-02T00:00:00Z", "kind": "deviation", "task": "000", "detail": {"fault": "macbook-1"}}\n'


def env_of(seat):
    return dict(os.environ, GIT_COMMITTER_NAME="seat:" + seat, GIT_COMMITTER_EMAIL=seat + "@seat.invalid")


class MergeGate(TempRepo):
    def read(self, relpath):
        with open(os.path.join(self.dir, relpath), "r", encoding="utf-8") as f:
            return f.read()

    def commit(self, seat, *paths):
        p = self.tool(seat, *paths)
        self.assertEqual(p.returncode, 0, p.stdout + p.stderr)

    def two_lines(self):
        """main (the design seat's line) and office (a meta seat's), each appending to the log after a
        common base; the office line also writes a file of its own and asks the design role a note."""
        self.write(LOG, BASE)
        self.commit(DESIGN, LOG)
        self.git("branch", "office")
        self.git("checkout", "-q", "office")
        self.write("meta_agent/work.txt", "the meta seat's own work\n")
        self.write(LOG, BASE + OFFICE)
        p = run(self.dir, sys.executable, "contracts/tools/notes.py", "ask", "--seat", META, "--to", "design",
                "please read meta_agent/work.txt")
        self.assertEqual(p.returncode, 0, p.stdout + p.stderr)
        self.commit(META, "meta_agent/work.txt", LOG, "meta_agent/inbox/seats/")
        self.git("checkout", "-q", "main")
        self.write("docs/plan.md", "the design seat's own work\n")
        self.write(LOG, BASE + MACBOOK)
        self.commit(DESIGN, "docs/plan.md", LOG)

    def merge(self, seat, branch):
        """git merge --no-commit as the seat; returns whether git left conflicts."""
        p = run(self.dir, "git", "merge", "--no-ff", "--no-commit", branch, env=env_of(seat))
        return p.returncode != 0

    def finish(self, seat):
        return run(self.dir, "git", "commit", "-q", "--no-edit", env=env_of(seat))

    def test_a_merge_of_two_seats_lines_is_judged_by_what_the_merge_writes(self):
        self.two_lines()
        self.assertTrue(self.merge(DESIGN, "office"), "the log conflicts, as the two lines' did on 2026-12-16")
        self.write(LOG, BASE + OFFICE + MACBOOK)              # the resolution keeps every line of both parents
        self.git("add", LOG)
        n = self.count()
        p = self.finish(DESIGN)
        self.assertEqual(p.returncode, 0, p.stdout + p.stderr)
        self.assertEqual(self.count(), n + 2)                 # the merge and the office line's commit
        self.assertEqual(len(self.git("log", "-1", "--format=%P").split()), 2)

    def test_what_the_merging_seat_writes_outside_its_role_is_still_refused(self):
        self.two_lines()
        self.merge(DESIGN, "office")
        self.write(LOG, BASE + OFFICE + MACBOOK)
        self.write("meta_agent/work.txt", "the meta seat's work, edited during the merge\n")   # neither parent's
        self.git("add", LOG, "meta_agent/work.txt")
        n = self.count()
        p = self.finish(DESIGN)
        out = p.stdout + p.stderr
        self.assertNotEqual(p.returncode, 0, out)
        self.assertRegex(out, r"FAIL\s+check 6\s+merge index .*: A meta_agent/work.txt is outside seat " + DESIGN)
        self.assertNotRegex(out, r"FAIL\s+check (7|21)")      # the note and the log stand as the parents wrote them
        self.assertEqual(self.count(), n)

    def test_a_resolution_that_drops_a_parents_log_line_is_refused(self):
        self.two_lines()
        self.merge(DESIGN, "office")
        self.write(LOG, BASE + MACBOOK + '{"at": "2026-12-03T00:00:00Z", "kind": "deviation", "task": "000", '
                   '"detail": {"fault": "merge-1"}}\n')       # grows from the first parent; the office line is lost
        self.git("add", LOG)
        p = self.finish(DESIGN)
        self.assertNotEqual(p.returncode, 0)
        self.assertRegex(p.stdout + p.stderr, r"FAIL\s+check 7\s+merge index .*a line parent 2 appended")

    def test_a_seat_entry_brought_in_with_other_work_is_the_parents(self):
        # the first try of 2026-12-16: the merging seat registered itself on the line being merged in, in a
        # commit of its own, and the table the merge leaves is the union of the two lines' tables
        self.git("branch", "macbook")
        p = run(self.dir, sys.executable, "bootstrap.py", "seat", "meta", "--write")
        self.assertEqual(p.returncode, 0, p.stdout + p.stderr)
        meta_today = p.stdout.split()[1]
        self.commit(meta_today, "contracts/seats.json")
        self.write("meta_agent/work.txt", "the meta seat's own work\n")
        self.commit(meta_today, "meta_agent/work.txt")
        self.git("checkout", "-q", "macbook")
        p = run(self.dir, sys.executable, "bootstrap.py", "seat", "design", "--write")
        self.assertEqual(p.returncode, 0, p.stdout + p.stderr)
        design_today = p.stdout.split()[1]
        self.commit(design_today, "contracts/seats.json")
        self.write("docs/plan.md", "the design seat's own work\n")
        self.commit(design_today, "docs/plan.md")
        mine = json.loads(self.read("contracts/seats.json"))
        self.git("checkout", "-q", "main")
        self.assertTrue(self.merge(design_today, "macbook"), "both lines appended an entry to the table")
        theirs = json.loads(self.git("show", "HEAD:contracts/seats.json"))
        theirs["seats"] += [s for s in mine["seats"] if s not in theirs["seats"]]
        self.write("contracts/seats.json", json.dumps(theirs, indent=2, ensure_ascii=False) + "\n")
        self.git("add", "contracts/seats.json")
        p = self.finish(design_today)
        self.assertEqual(p.returncode, 0, p.stdout + p.stderr)


if __name__ == "__main__":
    unittest.main()
