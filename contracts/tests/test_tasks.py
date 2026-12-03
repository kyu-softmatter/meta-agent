# -*- coding: utf-8 -*-
"""Tests of contracts/tools/tasks.py: the task index, claims and what check 20 refuses (tasks/009, part 4).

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
sys.path.insert(0, os.path.join(REPO, "contracts", "tools"))
import seats  # noqa: E402
import tasks  # noqa: E402

SEATS = {
    "machines": {"office": "a computer"},
    "roles": {"design": {"paths": ["*"], "excludes": [], "owns": []}, "meta": {"paths": ["meta_agent/"], "excludes": [], "owns": []}},
    "seats": [seats.entry_for({"roles": {"design": {"paths": ["*"]}, "meta": {"paths": ["meta_agent/"]}}}, n, "the person")
              for n in ("design-office-20261029-1", "design-office-20261109-1", "meta-office-20261029-1", "meta-office-20261109-1")],
}
D1, D2, M1, M2 = (s["seat"] for s in SEATS["seats"])


class Tree(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.mkdtemp(prefix="tasks-")
        self.addCleanup(shutil.rmtree, self.dir, True)
        self.tdir = os.path.join(self.dir, "meta_agent", "tasks")
        os.makedirs(os.path.join(self.tdir, "claims"))
        self.rows = []
        self.task("001", "done", ["meta"], done_commit="abc1234")
        self.task("002", "open", ["design", "meta"], ["001"], design_part="landed")
        self.task("003", "open", ["meta"], ["002"])

    def task(self, tid, status, roles, deps=(), **extra):
        name = "%s-a-task.md" % tid
        with open(os.path.join(self.tdir, name), "w", encoding="utf-8") as f:
            f.write("# %s\n\n**Status:** %s, 2026-11-09.\n" % (tid, status))
        row = dict({"id": tid, "file": name, "status": status, "roles": roles, "depends_on": list(deps), "opened": "2026-11-09"}, **extra)
        self.rows = [r for r in self.rows if r["id"] != tid] + [row]
        self.index()

    def index(self):
        with open(os.path.join(self.tdir, "index.json"), "w", encoding="utf-8") as f:
            json.dump({"tasks": self.rows}, f)

    def claim(self, tid, seat, released=False):
        name = "%s-%s%s.json" % (tid, seat, "-released" if released else "")
        data = {"task": tid, "seat": seat}
        data.update({"released_at": "t", "why": "the session ended"} if released else {"claimed_at": "t"})
        with open(os.path.join(self.tdir, "claims", name), "w", encoding="utf-8") as f:
            json.dump(data, f)

    def problems(self):
        return [m for _, m in tasks.problems(self.dir, SEATS)]

    def test_a_clean_queue(self):
        self.assertEqual(self.problems(), [])
        self.assertEqual(tasks.next_task(self.dir, SEATS, "meta"), "002")
        self.assertEqual(tasks.next_task(self.dir, SEATS, "design"), "002")

    def test_a_claim_takes_the_role_and_leaves_the_other(self):
        self.claim("002", M1)
        self.assertEqual(self.problems(), [])
        self.assertIsNone(tasks.next_task(self.dir, SEATS, "meta"))        # 003 waits for 002
        self.assertEqual(tasks.next_task(self.dir, SEATS, "design"), "002")
        self.claim("002", D1)
        self.assertEqual(self.problems(), [])
        self.assertIsNone(tasks.next_task(self.dir, SEATS, "design"))

    def test_a_second_seat_of_the_same_role_is_refused_until_a_release(self):
        self.claim("002", M1)
        self.claim("002", M2)
        self.assertTrue(any("one seat holds a task's role" in m for m in self.problems()))
        self.claim("002", M1, released=True)
        self.assertEqual(self.problems(), [])
        self.assertEqual(sorted(tasks.holders(tasks.read(self.dir))["002"]), [M2])

    def test_what_else_is_refused(self):
        self.claim("003", M1)
        self.assertTrue(any("claimed before 002 is done" in m for m in self.problems()))
        os.remove(os.path.join(self.tdir, "claims", "003-%s.json" % M1))
        self.claim("002", "meta-office-20261109-9")
        self.assertTrue(any("not an active seat" in m for m in self.problems()))
        os.remove(os.path.join(self.tdir, "claims", "002-meta-office-20261109-9.json"))
        self.task("004", "open", ["design"])
        self.claim("004", M1)
        self.assertTrue(any("is a meta seat" in m for m in self.problems()))
        os.remove(os.path.join(self.tdir, "claims", "004-%s.json" % M1))
        self.claim("002", M1, released=True)
        self.assertTrue(any("a release without its claim" in m for m in self.problems()))

    def test_index_and_files_must_agree(self):
        with open(os.path.join(self.tdir, "005-no-row.md"), "w", encoding="utf-8") as f:
            f.write("**Status:** open\n")
        self.assertTrue(any("no row in index.json" in m for m in self.problems()))
        os.remove(os.path.join(self.tdir, "005-no-row.md"))
        self.rows[1]["status"] = "done"
        self.rows[1]["done_commit"] = "abc1234"
        self.index()
        self.assertTrue(any("Status line says 'open'" in m for m in self.problems()))
        self.rows[1].pop("done_commit")
        self.index()
        self.assertTrue(any("done without done_commit" in m for m in self.problems()))

    def test_the_other_roles_wait_for_the_design_part(self):
        self.task("002", "open", ["design", "meta"], ["001"], design_part="open")
        self.assertEqual(self.problems(), [])
        self.assertIsNone(tasks.next_task(self.dir, SEATS, "meta"))
        self.assertEqual(tasks.next_task(self.dir, SEATS, "design"), "002")
        self.claim("002", D1)
        self.assertEqual(self.problems(), [])
        self.claim("002", M1)
        self.assertTrue(any("before its design part has landed" in m for m in self.problems()))
        [r for r in self.rows if r["id"] == "002"][0].pop("design_part")
        self.index()
        self.assertTrue(any("says design_part" in m for m in self.problems()))

    def test_a_claim_is_committed_by_its_own_seat(self):
        path = "meta_agent/tasks/claims/002-%s.json" % M1
        self.assertIsNone(tasks.claim_committer_problem(path, "A", M1 + "@seat.invalid"))
        self.assertIn("not by", tasks.claim_committer_problem(path, "A", D1 + "@seat.invalid"))
        self.assertIsNone(tasks.claim_committer_problem("meta_agent/tasks/index.json", "M", D1 + "@seat.invalid"))


class TheRepositorysQueue(unittest.TestCase):
    def test_it_is_clean(self):
        self.assertEqual(tasks.problems(REPO, seats.load()), [])


def git_in(cwd, *args, who=("t", "t@t.invalid")):
    env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
    env.update(GIT_AUTHOR_NAME=who[0], GIT_AUTHOR_EMAIL=who[1], GIT_COMMITTER_NAME=who[0], GIT_COMMITTER_EMAIL=who[1])
    p = subprocess.run(["git", "-c", "commit.gpgsign=false"] + list(args), cwd=cwd, env=env, check=True,
                       stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    return p.stdout.decode("utf-8").strip()


class DoneCommitWhereTheHistoryCanHoldIt(Tree):
    """A done row's done_commit is a commit of the tree's history, wherever that history can hold it: a blind
    clone begins at testfolder.py's one commit and a shallow clone at its cut, so neither holds a done task's
    commit (meta_agent/failures.jsonl office-19; gmx-36, the person's "One commit (Recommended)" of 2026-11-23).
    Two unrelated cuts, the tool's one commit and git's shallow clone, and two histories that hold everything."""

    def commit_all(self, message, who=("t", "t@t.invalid")):
        git_in(self.dir, "add", "-A", who=who)
        git_in(self.dir, "commit", "-q", "-m", message, who=who)
        return git_in(self.dir, "rev-parse", "HEAD")

    def judged(self, where=None):
        exists = tasks.commit_exists_in(where or self.dir)
        return [m for _, m in tasks.problems(self.dir, SEATS, commit_exists=exists)]

    def setUp(self):
        super().setUp()
        self.addCleanup(rmtree_writable, self.dir)      # git writes its objects read-only on Windows
        git_in(self.dir, "init", "-q")

    def test_a_full_history_must_hold_the_done_commit(self):
        self.commit_all("tasks: the queue")
        self.assertTrue(any("done_commit abc1234 is not a commit here" in m for m in self.judged()))
        self.assertIsNone(tasks.history_cut(self.dir))
        sha = git_in(self.dir, "rev-parse", "HEAD")
        self.task("001", "done", ["meta"], done_commit=sha[:7])
        self.commit_all("tasks: 001 done")
        self.assertEqual(self.judged(), [])

    def test_a_blind_clone_cannot_hold_it_and_is_not_refused_for_it(self):
        self.commit_all("testfolder: a blind clone (the person, 2026-11-17, \"A test clone is blind\")\n\nMade from x.",
                        who=tf_label())
        self.assertIn("blind", tasks.history_cut(self.dir))
        self.assertEqual(self.judged(), [])
        self.rows[0].pop("done_commit")                 # what the clone holds is still judged
        self.index()
        self.assertTrue(any("done without done_commit" in m for m in self.judged()))

    def test_a_commit_by_the_label_alone_is_not_a_blind_clone(self):
        self.commit_all("tasks: the queue", who=tf_label())
        self.assertIsNone(tasks.history_cut(self.dir))
        self.assertTrue(any("is not a commit here" in m for m in self.judged()))

    def test_a_seats_root_beside_the_blind_one_keeps_the_check(self):
        self.commit_all("testfolder: a blind clone (the person, 2026-11-17, \"A test clone is blind\")", who=tf_label())
        first = git_in(self.dir, "rev-parse", "--abbrev-ref", "HEAD")
        git_in(self.dir, "checkout", "-q", "--orphan", "other")
        self.commit_all("tasks: another root")
        git_in(self.dir, "checkout", "-q", "-f", first)
        git_in(self.dir, "merge", "-q", "--allow-unrelated-histories", "-m", "merge", "other")
        self.assertIsNone(tasks.history_cut(self.dir))
        self.assertTrue(any("is not a commit here" in m for m in self.judged()))

    def test_a_shallow_clone_cannot_hold_it(self):
        first = self.commit_all("tasks: the queue")
        self.task("001", "done", ["meta"], done_commit=first[:7])
        self.commit_all("tasks: 001 done")
        shallow = os.path.join(self.dir, "shallow")
        source = "file:///" + self.dir.replace(os.sep, "/").lstrip("/")
        git_in(self.dir, "clone", "-q", "--depth", "1", source, shallow)
        self.assertIn("shallow", tasks.history_cut(shallow))
        self.assertEqual([m for _, m in tasks.problems(shallow, SEATS, commit_exists=tasks.commit_exists_in(shallow))], [])


def rmtree_writable(path):
    import stat

    def again(func, p, _):
        try:
            os.chmod(p, stat.S_IWRITE | stat.S_IREAD)
            func(p)
        except OSError:
            pass
    shutil.rmtree(path, onerror=again)


def tf_label():
    import testfolder                                   # the tool's own label, so that the two cannot drift apart
    assert testfolder.BLIND_LABEL[1] == tasks.BLIND_EMAIL
    return testfolder.BLIND_LABEL


if __name__ == "__main__":
    unittest.main()
