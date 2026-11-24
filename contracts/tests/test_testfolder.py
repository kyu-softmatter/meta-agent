# -*- coding: utf-8 -*-
"""Tests of contracts/tools/testfolder.py: a run made outside the repository, collected and removed (tasks/016).

The fixture repository holds builds of two unrelated kinds, an echo tool and a balance, neither of them
rheology (the rule of 2026-11-11). Run from the repository root:  python -m unittest discover -s contracts/tests
"""
import contextlib
import io
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest

REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(REPO, "contracts", "tools"))
import testfolder as tf  # noqa: E402

BUNDLES = {
    "echo/0001": {"CLAUDE.md": "# echo\n", "src/run.py": "print('echo 1')\n"},
    "echo/0002": {"CLAUDE.md": "# echo\n", "src/run.py": "print('echo 2')\n", "tools/echo/tool.json": "{}\n"},
    "balance/0001": {"CLAUDE.md": "# balance\n", "src/run.py": "print('balance')\n", "envelope/safety.json": "{}\n"},
}

# what a blind clone leaves out and what it keeps (the person, 2026-11-17, docs/ideas/20261117.md)
TEST_CARD, OTHER_CARD = "meta_agent/tasks/001-run-a-test.md", "meta_agent/tasks/002-build-a-thing.md"
TEST_CLAIM = "meta_agent/tasks/claims/001-meta-bench-20261117-1.json"
BLIND_FIXTURE = {
    "docs/ideas/20261117.md": "# the person's answers\n",
    "meta_agent/eval/briefs/x.txt": "Build an agent for the bench.\n",
    TEST_CARD: "# 001\n\n**Status:** open\n\nRun a session from `eval/briefs/x.txt`.\n",
    OTHER_CARD: "# 002\n\n**Status:** open\n\nBuild a thing.\n",
    "meta_agent/tasks/index.json": json.dumps({"schema_version": "0.1", "tasks": [
        {"id": "001", "file": "001-run-a-test.md", "status": "open", "roles": ["meta"], "depends_on": [], "opened": "2026-11-17"},
        {"id": "002", "file": "002-build-a-thing.md", "status": "open", "roles": ["meta"], "depends_on": ["001"], "opened": "2026-11-17"}]},
        indent=2, ensure_ascii=False) + "\n",
    TEST_CLAIM: json.dumps({"task": "001", "seat": "meta-bench-20261117-1", "claimed_at": "2026-11-17T00:00:00Z"}) + "\n",
    "meta_agent/profiles/lab.json": "{}\n",
    "meta_agent/failures.jsonl": "{\"kind\": \"deviation\"}\n",
    "meta_agent/inbox/seats/README.md": "# notes between seats\n",
    "meta_agent/inbox/seats/20261117-meta-bench-20261117-1-1.json": "{\"kind\": \"ask\", \"text\": \"the person said 1 K\"}\n",
}
NOTE = "meta_agent/inbox/seats/20261117-meta-bench-20261117-1-1.json"


def sh(cwd, *args):
    env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
    subprocess.run(["git", "-c", "user.name=t", "-c", "user.email=t@t.invalid"] + list(args), cwd=cwd, env=env, check=True,
                   stdout=subprocess.PIPE, stderr=subprocess.PIPE)


def init_main(cwd):
    """git init on branch main, also with a git older than `init -b` (2.28; WSL Ubuntu 20.04 has 2.25, office-5)."""
    sh(cwd, "init", "--quiet")
    sh(cwd, "symbolic-ref", "HEAD", "refs/heads/main")


def put(root, rel, text):
    # the bytes as given, on every computer: a build card's digest is taken over the files as committed
    path = os.path.join(root, *rel.split("/"))
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write(text)
    return path


def rmtree_all(path):
    """A test's clean-up: read-only files go too (git writes its objects so on Windows)."""
    import stat

    def again(func, p, _):
        try:
            os.chmod(p, stat.S_IWRITE | stat.S_IREAD)
            func(p)
        except OSError:
            pass
    shutil.rmtree(path, onerror=again)


def long_name(path):
    """path as Windows reads it past its default length limit; elsewhere path itself (the test's own, not the tool's)."""
    return "\\\\?\\" + os.path.abspath(path) if os.name == "nt" else path


def wsl_link(target, link):
    """Make link -> target from inside WSL, as a pixi that runs there does; False when this computer has no WSL."""
    if os.name != "nt" or not shutil.which("wsl"):
        return False
    folder = os.path.dirname(link).replace("\\", "/")
    p = subprocess.run(["wsl", "-e", "wslpath", "-a", folder], stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    if p.returncode != 0:
        return False
    where = p.stdout.decode("utf-8", "replace").strip()
    p = subprocess.run(["wsl", "-e", "ln", "-s", target, where + "/" + os.path.basename(link)],
                       stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    return p.returncode == 0 and os.path.lexists(link)


class TestFolder(unittest.TestCase):
    def setUp(self):
        self.top = os.path.realpath(tempfile.mkdtemp(prefix="testfolder-"))
        self.addCleanup(rmtree_all, self.top)
        self.repo, self.root, self.logs, self.projects = (os.path.join(self.top, n) for n in ("source", "tests", "logs", "projects"))
        put(self.repo, "contracts/validate.py", "print('VERDICT PASS tree=fixture')\n")
        put(self.repo, "contracts/hooks/.gitkeep", "")
        for build, files in BUNDLES.items():
            bdir = "meta_agent/builds/%s" % build
            for rel, text in files.items():
                put(self.repo, "%s/bundle/%s" % (bdir, rel), text)
            digest = tf.tree_digest(tf.tree_hashes(os.path.join(self.repo, *bdir.split("/"), "bundle")))
            put(self.repo, bdir + "/build.json", json.dumps({"card": "build", "id": "build-" + build.replace("/", "-"),
                                                             "bundle_path": bdir + "/bundle", "bundle_sha256": digest}))
        for rel, text in BLIND_FIXTURE.items():
            put(self.repo, rel, text)
        init_main(self.repo)
        sh(self.repo, "config", "meta-agent.machine", "bench")
        sh(self.repo, "add", ".")
        sh(self.repo, "commit", "--quiet", "-m", "fixture")

    def run_tool(self, *argv):
        out, err = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            code = tf.main(["--root", self.root, "--logs", self.logs, "--transcripts", self.projects] + list(argv), repo=self.repo)
        return code, out.getvalue(), err.getvalue()

    def make(self, *argv):
        code, out, err = self.run_tool("make", *argv)
        self.assertEqual(code, 0, err)
        return out.splitlines()[0].split()[-1]

    def session(self, cwd, sid, lines):
        pdir = os.path.join(self.projects, "p-" + sid)
        os.makedirs(pdir, exist_ok=True)
        with open(os.path.join(pdir, sid + ".jsonl"), "w", encoding="utf-8") as f:
            f.write(json.dumps({"type": "user", "cwd": cwd, "timestamp": "2026-11-16T00:00:00Z",
                                "message": {"role": "user", "content": "Do task 001."}}) + "\n")
            for line in lines:
                f.write(json.dumps(line) + "\n")
        return pdir

    def collection(self, run, n=1):
        return os.path.join(self.logs, run, "collect-%d" % n)

    # ------------------------------------------------------------------ make
    def test_a_run_holds_a_clone_and_the_newest_build_of_each_kind(self):
        run = self.make()
        path = os.path.join(self.root, run)
        made = tf.read_json(os.path.join(self.logs, run, "made.json"))
        self.assertEqual([it["name"] for it in made["items"]], ["repo", "balance-0001", "echo-0002"])
        self.assertTrue(os.path.isfile(os.path.join(path, tf.MARK)))
        for it in made["items"][1:]:
            copy = os.path.join(path, *it["path"].split("/"))
            self.assertEqual(tf.tree_digest(tf.tree_hashes(copy)), it["bundle_sha256"])
            self.assertFalse(os.path.exists(os.path.join(copy, "build.json")))          # the bundle alone
        self.assertEqual(tf.stands_above(os.path.join(path, "bundles")), [])           # nothing above a bundle
        clone = os.path.join(path, "repo")
        self.assertIn(made["source"]["head"], tf.git(clone, "log", "-1", "--format=%B"))    # the blind commit names it
        self.assertEqual(tf.git(clone, "config", "--get", "meta-agent.machine").strip(), "bench")
        self.assertEqual(tf.git(clone, "config", "--get", "core.hooksPath").strip(), "contracts/hooks")

    def test_the_clones_origin_is_inside_the_run_and_never_moves(self):
        run = self.make("--no-bundles")
        path = os.path.join(self.root, run)
        clone, origin = os.path.join(path, "repo"), os.path.join(path, "origin.git")
        self.assertTrue(tf.inside(tf.git(clone, "remote", "get-url", "origin").strip(), path))
        self.assertEqual(tf.git(origin, "remote").strip(), "")                         # nothing points at the working copy
        put(self.repo, "later.txt", "the working copy moves on\n")
        sh(self.repo, "add", "later.txt")
        sh(self.repo, "commit", "--quiet", "-m", "after the run was made")
        tf.git(clone, "fetch", "origin")
        self.assertEqual(tf.git(clone, "rev-list", "--count", "HEAD..origin/main").strip(), "0")   # never behind
        put(clone, "note.txt", "x\n")
        sh(clone, "add", "note.txt")
        sh(clone, "commit", "--quiet", "-m", "in the test")
        tf.git(clone, "push", "origin", "HEAD:refs/heads/from-test")                   # a push ends inside the run
        self.assertIn("from-test", tf.git(origin, "branch", "--list"))
        self.assertNotIn("from-test", tf.git(self.repo, "branch", "--list"))

    def test_a_bundle_built_in_an_earlier_runs_clone_can_be_tested_standing_alone(self):
        first = self.make("--no-bundles")
        clone = os.path.join(self.root, first, "repo")
        bdir = "meta_agent/builds/sim/0001"
        put(clone, bdir + "/bundle/CLAUDE.md", "# sim\n")
        digest = tf.tree_digest(tf.tree_hashes(os.path.join(clone, *bdir.split("/"), "bundle")))
        put(clone, bdir + "/build.json", json.dumps({"card": "build", "id": "build-sim-0001", "bundle_path": bdir + "/bundle", "bundle_sha256": digest}))
        sh(clone, "add", ".")
        sh(clone, "commit", "--quiet", "-m", "a build made in the clone")
        second = self.make("--no-clone", "--source", clone, "--bundle", os.path.join(clone, bdir))
        made = tf.read_json(os.path.join(self.logs, second, "made.json"))
        self.assertEqual([it["name"] for it in made["items"]], ["sim-0001"])
        self.assertEqual(made["source"]["repository"], clone)
        self.assertTrue(os.path.isfile(os.path.join(self.root, second, "bundles", "sim-0001", "CLAUDE.md")))
        stray = os.path.join(self.root, "not-a-run")
        sh(self.top, "init", "--quiet", stray)
        self.assertEqual(self.run_tool("make", "--no-clone", "--source", stray)[0], 1)

    def test_a_relative_bundle_with_a_source_is_read_from_the_source(self):
        # a test session gave the build folder relative to the earlier run's clone, and it was refused (2026-11-17)
        first = self.make("--no-bundles")
        clone = os.path.join(self.root, first, "repo")
        bdir = "meta_agent/builds/kinetics/0001"
        put(clone, bdir + "/bundle/CLAUDE.md", "# kinetics\n")
        digest = tf.tree_digest(tf.tree_hashes(os.path.join(clone, *bdir.split("/"), "bundle")))
        put(clone, bdir + "/build.json", json.dumps({"card": "build", "id": "build-kinetics-0001", "bundle_path": bdir + "/bundle", "bundle_sha256": digest}))
        sh(clone, "add", ".")
        sh(clone, "commit", "--quiet", "-m", "a build made in the clone")
        second = self.make("--no-clone", "--source", clone, "--bundle", bdir)
        made = tf.read_json(os.path.join(self.logs, second, "made.json"))
        self.assertEqual([(it["name"], it["build"]) for it in made["items"]], [("kinetics-0001", bdir)])
        self.assertTrue(os.path.isfile(os.path.join(self.root, second, "bundles", "kinetics-0001", "CLAUDE.md")))
        code, _, err = self.run_tool("make", "--no-clone", "--source", clone, "--bundle", "../../../source/meta_agent/builds/echo/0001")
        self.assertEqual(code, 1)                                                       # one that leaves the source stays refused
        self.assertIn("is outside the repository", err)

    def test_a_run_name_is_one_run_across_the_category_folders(self):
        # each category keeps its runs in a folder of its own under the configured ones (the person, 2026-11-17)
        sh(self.repo, "config", tf.KEY_ROOT, self.root)
        sh(self.repo, "config", tf.KEY_LOGS, self.logs)
        def make_in(category):
            code, out, err = tf_main(self, ["--root", os.path.join(self.root, category), "--logs", os.path.join(self.logs, category),
                                            "make", "--no-clone", "--bundle", os.path.join(self.repo, "meta_agent", "builds", "echo", "0001")])
            self.assertEqual(code, 0, err)
            return out.splitlines()[0].split()[-1]
        first = make_in("molecular-dynamics")
        second = make_in("dft")
        self.assertNotEqual(first, second)
        self.assertTrue(os.path.isfile(os.path.join(self.logs, "dft", second, "made.json")))
        shutil.rmtree(os.path.join(self.root, "molecular-dynamics", first))             # the run's entry still keeps its name
        shutil.rmtree(os.path.join(self.root, "dft", second))
        self.assertNotIn(make_in("cfd"), (first, second))

    def test_a_clone_is_blind_by_default(self):
        # a clone read the person's answers and its own task card (failures ctrl-pair-1, gmx-6; the person, 2026-11-17)
        code, out, err = self.run_tool("make", "--no-bundles")
        self.assertEqual(code, 0, err)
        run = out.splitlines()[0].split()[-1]
        clone = os.path.join(self.root, run, "repo")
        # the notes between seats quote the person's answers and carry the real system's pending asks (cfd-15)
        for rel in ("docs/ideas", "meta_agent/eval", TEST_CARD, TEST_CLAIM, NOTE):
            self.assertFalse(os.path.exists(os.path.join(clone, *rel.split("/"))), rel)
        for rel in (OTHER_CARD, "meta_agent/profiles/lab.json", "meta_agent/failures.jsonl", "meta_agent/inbox/seats/README.md"):
            self.assertTrue(os.path.isfile(os.path.join(clone, *rel.split("/"))), rel)
        with open(os.path.join(clone, "meta_agent", "tasks", "index.json"), encoding="utf-8") as f:
            text = f.read()
        index = json.loads(text)
        self.assertEqual(text, json.dumps(index, indent=2, ensure_ascii=False) + "\n")
        self.assertEqual([(r["id"], r["depends_on"]) for r in index["tasks"]], [("002", [])])   # the kept card loses its dependency
        it = tf.read_json(os.path.join(self.logs, run, "made.json"))["items"][0]
        self.assertTrue(it["blind"])
        self.assertEqual(it["left_out"], ["meta_agent/eval/", "docs/ideas/", TEST_CARD, "meta_agent/tasks/index.json: the rows of 001",
                                          "meta_agent/tasks/index.json: the dependency of 002 on 001", TEST_CLAIM, NOTE])
        self.assertIn("blind   7 path(s) left out", out)

    def test_the_clones_head_is_the_blind_commit_and_a_collection_starts_after_it(self):
        run = self.make("--no-bundles")
        clone = os.path.join(self.root, run, "repo")
        made = tf.read_json(os.path.join(self.logs, run, "made.json"))
        it = made["items"][0]
        self.assertEqual(it["head"], tf.git(clone, "rev-parse", "HEAD").strip())
        self.assertIn(made["source"]["head"], tf.git(clone, "log", "-1", "--format=%B"))
        self.assertEqual(tf.git(clone, "log", "-1", "--format=%an <%ae>|%cn <%ce>").strip(),
                         "testfolder <testfolder@seat.invalid>|testfolder <testfolder@seat.invalid>")
        message = tf.git(clone, "log", "-1", "--format=%B")
        self.assertIn("A test clone is blind", message)
        for rel in it["left_out"]:
            self.assertIn(rel, message)
        self.assertEqual(tf.git(clone, "rev-list", "--count", "origin/main..HEAD").strip(), "0")   # the copy beside it agrees
        self.assertEqual(self.run_tool("collect", run)[0], 0)
        r = tf.read_json(os.path.join(self.collection(run), "collection.json"))["items"][0]
        self.assertEqual((r["head_made"], r["commits"], r["patch"]), (it["head"], [], None))

    def test_a_blind_clone_holds_one_commit_and_no_history(self):
        # the round-four clone's history named its test task and quoted the person's answers (gmx-36; the person,
        # 2026-11-23, "One commit (Recommended)"). Two unrelated histories: the fixture's one commit, and a later
        # commit whose message quotes an answer.
        put(self.repo, "meta_agent/notes.txt", "a later file\n")
        sh(self.repo, "add", "meta_agent/notes.txt")
        sh(self.repo, "commit", "--quiet", "-m", "eval/briefs: round two, the person said 'Yes, 1 K'")
        run = self.make("--no-bundles")
        clone, origin = os.path.join(self.root, run, "repo"), os.path.join(self.root, run, "origin.git")
        for where in (clone, origin):
            self.assertEqual(tf.git(where, "rev-list", "--count", "--all").strip(), "1", where)
        self.assertNotIn("Yes, 1 K", tf.git(clone, "log", "--all", "--format=%B"))
        self.assertNotIn("Yes, 1 K", tf.git(origin, "log", "--all", "--format=%B"))
        self.assertIn("one commit and no history", tf.git(clone, "log", "-1", "--format=%B"))
        self.assertTrue(os.path.isfile(os.path.join(clone, "meta_agent", "notes.txt")))          # the tree is the head's
        code, out, err = self.run_tool("make", "--no-bundles", "--not-blind")
        self.assertEqual(code, 0, err)
        kept = os.path.join(self.root, out.splitlines()[0].split()[-1], "repo")
        self.assertEqual(tf.git(kept, "rev-list", "--count", "HEAD").strip(), "2")              # --not-blind keeps it

    def test_make_says_when_the_clones_gate_cannot_run_here(self):
        # a WSL clone's python had no jsonschema and uv's offline cache none, so its hooks failed (gmx-31, office-8).
        # Two unrelated ways a computer is ready: a python on PATH that has it, and none at all.
        ready, how = tf.gate_ready(pythons=[sys.executable], uv="")
        self.assertTrue(ready, how)                      # this suite runs on a Python that has jsonschema
        ready, how = tf.gate_ready(pythons=[], uv="")
        self.assertFalse(ready)
        self.assertIn("uv is not on PATH", how)
        real = tf.gate_ready
        tf.gate_ready = lambda: (False, "no python here")
        try:
            code, out, err = self.run_tool("make", "--no-bundles")
        finally:
            tf.gate_ready = real
        self.assertEqual(code, 0, err)
        run = out.splitlines()[0].split()[-1]
        self.assertEqual(tf.read_json(os.path.join(self.logs, run, "made.json"))["gate_ready"],
                         {"ready": False, "how": "no python here"})
        self.assertIn("the clone's gate cannot run on this computer: no python here", out)

    def test_not_blind_keeps_everything(self):
        code, out, err = self.run_tool("make", "--no-bundles", "--not-blind")
        self.assertEqual(code, 0, err)
        run = out.splitlines()[0].split()[-1]
        clone = os.path.join(self.root, run, "repo")
        made = tf.read_json(os.path.join(self.logs, run, "made.json"))
        self.assertEqual(tf.git(clone, "rev-parse", "HEAD").strip(), made["source"]["head"])
        for rel in BLIND_FIXTURE:
            self.assertTrue(os.path.isfile(os.path.join(clone, *rel.split("/"))), rel)
        self.assertEqual((made["items"][0]["blind"], made["items"][0]["left_out"]), (False, []))
        self.assertIn("blind   no", out)

    def test_uncommitted_work_is_not_in_a_run(self):
        put(self.repo, "meta_agent/builds/echo/0002/bundle/stray.txt", "not committed\n")
        run = self.make()
        self.assertFalse(os.path.exists(os.path.join(self.root, run, "bundles", "echo-0002", "stray.txt")))
        self.assertIn("meta_agent/builds/echo/0002/bundle/stray.txt", tf.read_json(os.path.join(self.logs, run, "made.json"))["source"]["uncommitted"])

    def test_a_copy_that_is_not_what_the_build_card_says_is_refused(self):
        card = os.path.join(self.repo, "meta_agent", "builds", "balance", "0001", "build.json")
        data = tf.read_json(card)
        data["bundle_sha256"] = "sha256:" + "0" * 64
        put(self.repo, "meta_agent/builds/balance/0001/build.json", json.dumps(data))
        sh(self.repo, "commit", "--quiet", "-am", "a card that is wrong")
        code, _, err = self.run_tool("make")
        self.assertEqual(code, 1)
        self.assertIn("the build card says", err)
        self.assertEqual(tf.run_names(self.root, self.logs), [])                       # nothing half made is left

    def test_a_copy_is_the_committed_bytes_whatever_the_line_ending_setting(self):
        # Git for Windows sets core.autocrlf=true, and git archive wrote CRLF, so no bundle's digest matched (office-1)
        sh(self.repo, "config", "core.autocrlf", "true")
        run = self.make()
        made = tf.read_json(os.path.join(self.logs, run, "made.json"))
        for it in made["items"][1:]:
            with open(os.path.join(self.root, run, *it["path"].split("/"), "CLAUDE.md"), "rb") as f:
                self.assertNotIn(b"\r", f.read())
        self.assertEqual([it["name"] for it in made["items"]], ["repo", "balance-0001", "echo-0002"])

    def test_a_folder_inside_the_repository_or_under_instructions_is_refused(self):
        code, _, err = tf_main(self, ["--root", os.path.join(self.repo, "tests"), "--logs", self.logs, "make"])
        self.assertEqual(code, 1)
        self.assertIn("must lie apart", err)
        code, _, err = tf_main(self, ["--root", self.root, "--logs", os.path.join(self.root, "logs"), "make"])
        self.assertEqual(code, 1)
        put(self.top, "CLAUDE.md", "# instructions of another project\n")
        code, _, err = self.run_tool("make")
        self.assertEqual(code, 1)
        self.assertIn("would not stand alone", err)

    def test_a_name_is_never_used_twice(self):
        first = self.make("--no-clone")
        self.assertEqual(self.run_tool("wipe", first)[0], 0)
        self.assertFalse(os.path.exists(os.path.join(self.root, first)))
        second = self.make("--no-clone")
        self.assertNotEqual(first, second)
        shutil.rmtree(self.root)                                                        # even with the test folder gone
        self.assertNotIn(self.make("--no-clone"), (first, second))

    # ------------------------------------------------------------------ collect
    def test_a_collection_says_what_each_session_did(self):
        run = self.make()
        bundle = os.path.join(self.root, run, "bundles", "echo-0002")
        inside_file, outside_file = os.path.join(bundle, "runs", "in.json"), os.path.join(self.top, "elsewhere", "note.md")
        self.session(bundle, "aaaa", [
            {"type": "assistant", "timestamp": "2026-11-16T00:00:01Z", "effort": "medium", "message": {"id": "m1", "model": "model-a", "usage": {"input_tokens": 3, "output_tokens": 5}, "content": [
                {"type": "tool_use", "id": "t1", "name": "Skill", "input": {"skill": "run-skill"}},
                {"type": "tool_use", "id": "t2", "name": "Bash", "input": {"command": "python src/run.py"}}]}},
            {"type": "user", "message": {"content": [{"type": "tool_result", "tool_use_id": "t1", "content": "ok"},
                                                     {"type": "tool_result", "tool_use_id": "t2", "is_error": True, "content": "exit 2"}]}},
            {"type": "assistant", "timestamp": "2026-11-16T00:00:09Z", "message": {"id": "m2", "model": "model-a", "usage": {"input_tokens": 4, "output_tokens": 6}, "content": [
                {"type": "tool_use", "id": "t3", "name": "Write", "input": {"file_path": inside_file, "content": "{}"}},
                {"type": "tool_use", "id": "t4", "name": "Write", "input": {"file_path": outside_file, "content": "a note"}}]}},
            {"type": "assistant", "timestamp": "2026-11-16T00:00:09Z", "message": {"id": "m3", "model": "model-a", "content": [
                {"type": "text", "text": "task 001: the runner refused, exit 2."}]}},
        ])
        self.session(os.path.join(self.top, "another-project"), "bbbb", [])
        code, out, err = self.run_tool("collect", run)
        self.assertEqual(code, 0, err)
        col = tf.read_json(os.path.join(self.collection(run), "collection.json"))
        self.assertEqual([s["session"] for s in col["sessions"]], ["aaaa"])
        s = col["sessions"][0]
        self.assertEqual((s["item"], s["models"], s["asked"], s["skills_loaded"]), ("echo-0002", ["model-a"], ["Do task 001."], ["run-skill"]))
        self.assertEqual(s["efforts"], ["medium"])
        self.assertEqual((s["calls"], s["calls_in_error"], s["first"], s["last"]), (4, 1, "2026-11-16T00:00:00Z", "2026-11-16T00:00:09Z"))
        self.assertEqual(s["files_written"], [inside_file, outside_file])
        self.assertEqual(s["written_outside"], [outside_file])
        self.assertEqual(s["tokens"], {"input_tokens": 7, "output_tokens": 11})
        with open(os.path.join(self.collection(run), "sessions", "echo-0002", "aaaa.calls.jsonl"), encoding="utf-8") as f:
            calls = [json.loads(l) for l in f]
        self.assertEqual([(c["tool"], c.get("command"), c["error"], c.get("error_text")) for c in calls][1],
                         ("Bash", "python src/run.py", True, "exit 2"))
        self.assertNotIn("error_text", calls[0])
        with open(os.path.join(self.collection(run), "sessions", "echo-0002", "aaaa.said.md"), encoding="utf-8") as f:
            self.assertIn("task 001: the runner refused, exit 2.", f.read())
        self.assertTrue(os.path.isfile(os.path.join(self.collection(run), "sessions", "echo-0002", "aaaa.jsonl")))

    def test_a_collection_says_what_changed_in_a_bundle_and_in_the_clone(self):
        run = self.make()
        path = os.path.join(self.root, run)
        put(path, "bundles/balance-0001/runs/out.json", "{}\n")
        if sys.platform != "win32":     # a package cache leaves links whose target is not there (run 20261117-2)
            os.symlink("libomp.dylib", os.path.join(path, "bundles", "balance-0001", "runs", "libgomp.dylib"))
        put(path, "bundles/balance-0001/runs/env/conda-meta/history", "made by an install\n")    # an environment
        put(path, "bundles/balance-0001/runs/env/lib/a.py", "\n")
        put(path, "bundles/balance-0001/runs/pip_cache_dir/wheel", "\n")                         # a cache by its name
        put(path, "bundles/balance-0001/failures.jsonl",
            '{"kind": "deviation", "needed": "an uncertainty of each measured coefficient"}\n'
            '{"kind": "deviation", "detail": {"needed": ["a criterion", "a window"]}}\n{"kind": "deviation"}\n')
        put(path, "bundles/balance-0001/CLAUDE.md", "# balance, edited\n")
        os.remove(os.path.join(path, "bundles", "balance-0001", "envelope", "safety.json"))
        put(path, "repo/meta_agent/failures.jsonl", "{}\n")
        put(path, "repo/meta_agent/inbox/materials/20261117-a-paper/MATERIAL.json",
            '{"card": "material", "id": "mat-20261117-001", "state": "queued", "added_by": "meta-x-1"}\n')
        sh(os.path.join(path, "repo"), "add", "meta_agent/failures.jsonl", "meta_agent/inbox/materials")
        sh(os.path.join(path, "repo"), "commit", "--quiet", "-m", "a line of the test")
        put(path, "repo/untracked.txt", "left behind\n")
        self.assertEqual(self.run_tool("collect")[0], 0)                                # the one run that stands
        col = tf.read_json(os.path.join(self.collection(run), "collection.json"))
        items = {it["name"]: it for it in col["items"]}
        b = items["balance-0001"]
        added = (["failures.jsonl", "runs/env/conda-meta/history", "runs/env/lib/a.py"] + (["runs/libgomp.dylib"] if sys.platform != "win32" else [])
                 + ["runs/out.json", "runs/pip_cache_dir/wheel"])
        self.assertEqual((b["added"], b["changed"], b["removed"]), (added, ["CLAUDE.md"], ["envelope/safety.json"]))
        self.assertEqual(b["not_copied"], {"runs/env": 2, "runs/pip_cache_dir": 1})
        self.assertEqual(b["needed"], ["an uncertainty of each measured coefficient", "a criterion; a window"])
        self.assertFalse(os.path.exists(os.path.join(self.collection(run), "items", "balance-0001", "files", "runs", "env")))
        self.assertNotEqual(b["digest_now"], b["digest_made"])
        self.assertTrue(os.path.isfile(os.path.join(self.collection(run), "items", "balance-0001", "files", "runs", "out.json")))
        e = items["echo-0002"]
        self.assertEqual((e["added"], e["changed"], e["removed"], e["digest_now"]), ([], [], [], e["digest_made"]))
        r = items["repo"]
        self.assertEqual([c["subject"] for c in r["commits"]], ["a line of the test"])
        self.assertEqual(r["materials_added"], {"by_state": {"queued": 1}, "found_by_a_seat": 1})
        self.assertEqual((r["untracked"], r["verdict"], r["verdict_exit"]), (["untracked.txt"], "VERDICT PASS tree=fixture", 0))
        self.assertTrue(os.path.isfile(os.path.join(self.collection(run), "items", "repo", "changes.patch")))
        self.assertEqual(self.run_tool("collect", run)[0], 0)                           # a second collection overwrites nothing
        self.assertTrue(os.path.isdir(self.collection(run, 2)))

    def test_a_link_that_wsl_made_is_collected_by_its_text(self):
        # a pixi run inside WSL from a Windows folder leaves links Windows does not take for links, and open()
        # failed on them with EINVAL, so no collection was written (office-3). Two unrelated kinds: a library a
        # package cache links, and a folder an environment links.
        run = self.make("--no-clone")
        runs = os.path.join(self.root, run, "bundles", "balance-0001", "runs")
        put(runs, "cache/pkgs/lib/libgomp.so.1.0.0", "a library\n")
        os.makedirs(os.path.join(runs, "env", "share"))
        if not (wsl_link("libgomp.so.1.0.0", os.path.join(runs, "cache", "pkgs", "lib", "libgomp.so.1"))
                and wsl_link("share", os.path.join(runs, "env", "data"))):
            self.skipTest("a link WSL makes on an NTFS folder needs Windows with WSL")
        code, _, err = self.run_tool("collect", run)
        self.assertEqual(code, 0, err)
        b = tf.read_json(os.path.join(self.collection(run), "collection.json"))["items"][0]
        self.assertIn("runs/cache/pkgs/lib/libgomp.so.1", b["added"])
        self.assertNotIn("runs/env/data", b["added"])                                  # a link to a folder is passed over, as elsewhere
        self.assertEqual(tf.lx_link_target(os.path.join(runs, "cache", "pkgs", "lib", "libgomp.so.1")), "libgomp.so.1.0.0")
        self.assertEqual(self.run_tool("wipe", run)[0], 0)                              # and a wipe removes the links too
        self.assertFalse(os.path.lexists(os.path.join(self.root, run)))

    # ------------------------------------------------------------------ session
    @unittest.skipIf(sys.platform == "win32", "the stand-in for the command-line claude is a shell script")
    def test_a_session_is_run_in_the_item_from_a_brief_and_what_it_was_asked_is_kept(self):
        run = self.make("--no-clone")
        seen = os.path.join(self.top, "seen.json")
        fake = put(self.top, "claude", "#!/bin/sh\nexec %s %s \"$@\"\n" % (sys.executable, os.path.join(self.top, "fake.py")))
        os.chmod(fake, 0o755)
        put(self.top, "fake.py", "import json, os, sys\n"
            "json.dump({'argv': sys.argv[1:], 'cwd': os.getcwd(), 'stdin': sys.stdin.read(), "
            "'passed_on': sorted(k for k in os.environ if k.startswith('CLAUDE')), "
            "'tmp': [os.environ.get(k) for k in ('TMPDIR', 'TMP', 'TEMP')], 'cache': os.environ.get('XDG_CACHE_HOME')}, open(%r, 'w'))\n"
            "print(json.dumps({'session_id': 'abcd', 'is_error': os.environ.get('FAKE_FAILS') == '1', 'result': 'task done'}))\n" % seen)
        brief = put(self.top, "brief.txt", "Read tasks/001-start.md first.\n")
        os.environ["CLAUDE_CODE_SOMETHING_OF_THE_OPENER"] = "1"
        self.addCleanup(os.environ.pop, "CLAUDE_CODE_SOMETHING_OF_THE_OPENER", None)
        code, out, err = self.run_tool("session", run, "balance-0001", "--brief", brief, "--model", "model-a", "--effort", "medium", "--claude", fake)
        self.assertEqual(code, 0, err)
        got = tf.read_json(seen)
        # the session is given what the run holds and not the account's own plugins, skills or connector servers
        # (the person, 2026-11-17; cfd-12, gmx-14): user settings are not read and only the item's own servers start
        self.assertEqual(got["argv"], ["-p", "--output-format", "json", "--permission-mode", "auto",
                                       "--setting-sources", "project,local", "--strict-mcp-config",
                                       "--model", "model-a", "--effort", "medium"])
        self.assertEqual((got["cwd"], got["stdin"], got["passed_on"]),
                         (os.path.join(self.root, run, "bundles", "balance-0001"), "Read tasks/001-start.md first.\n", []))
        # a session's scratch folders go inside the run and are removed with it (run chemical-kinetics/20261117-12,
        # ctrl-pair-2: folders under the system's temporary folder outlived three runs)
        scratch = os.path.join(self.root, run, "tmp")
        self.assertEqual(got["tmp"], [scratch] * 3)
        # and a program's cache that follows XDG goes there too, not under the person's home (run cfd/20261118-7, cfd-27)
        self.assertEqual(got["cache"], os.path.join(scratch, "cache"))
        self.assertTrue(os.path.isdir(scratch))
        mcp = put(os.path.join(self.root, run, "bundles", "balance-0001"), ".mcp.json", "{\"mcpServers\": {}}\n")
        self.assertEqual(self.run_tool("session", run, "balance-0001", "--brief", brief, "--claude", fake)[0], 0)
        got2 = tf.read_json(seen)
        self.assertEqual(got2["argv"][-2:], ["--mcp-config", mcp])     # the item's own servers, and only those
        os.remove(mcp)
        rec = tf.read_json(os.path.join(self.logs, run, "sessions", "balance-0001-1.json"))
        self.assertEqual((rec["brief"], rec["permission_mode"], rec["result"]["session_id"]), ("Read tasks/001-start.md first.\n", "auto", "abcd"))
        code, _, err = self.run_tool("session", run, "balance-0001", "--brief", brief, "--claude", fake, "--permission-mode", "bypassPermissions")
        self.assertEqual(code, 1)
        self.assertIn("the permission mode is one of", err)
        os.environ["FAKE_FAILS"] = "1"
        self.addCleanup(os.environ.pop, "FAKE_FAILS", None)
        self.assertEqual(self.run_tool("session", run, "balance-0001", "--brief", brief, "--claude", fake)[0], 1)   # a session that could not run
        self.assertTrue(os.path.isfile(os.path.join(self.logs, run, "sessions", "balance-0001-3.json")))

    # ------------------------------------------------------------------ wipe
    def test_wipe_removes_the_collected_transcripts_only_when_asked(self):
        run = self.make("--no-clone")
        bundle = os.path.join(self.root, run, "bundles", "echo-0002")
        mine = self.session(bundle, "dddd", [])
        other = self.session(os.path.join(self.top, "another-project"), "eeee", [])
        code, out, err = self.run_tool("wipe", run, "--sessions")
        self.assertEqual(code, 0, err)
        self.assertFalse(os.path.exists(mine))
        self.assertTrue(os.path.isfile(os.path.join(other, "eeee.jsonl")))
        self.assertTrue(os.path.isfile(os.path.join(self.collection(run), "sessions", "echo-0002", "dddd.jsonl")))
        self.assertEqual(tf.read_json(os.path.join(self.logs, run, "wiped.json"))["sessions_removed"], ["dddd"])
        again = self.make("--no-clone")
        kept = self.session(os.path.join(self.root, again, "bundles", "echo-0002"), "ffff", [])
        self.assertEqual(self.run_tool("wipe", again)[0], 0)
        self.assertTrue(os.path.isfile(os.path.join(kept, "ffff.jsonl")))               # without --sessions nothing of the application goes
        self.assertEqual(self.run_tool("wipe", again, "--sessions", "--no-collect")[0], 1)

    def test_wipe_collects_first_and_the_logs_stay(self):
        run = self.make()
        self.session(os.path.join(self.root, run, "repo"), "cccc", [])
        code, out, err = self.run_tool("wipe", run)
        self.assertEqual(code, 0, err)
        self.assertFalse(os.path.exists(os.path.join(self.root, run)))
        col = tf.read_json(os.path.join(self.collection(run), "collection.json"))
        self.assertEqual([(s["session"], s["item"]) for s in col["sessions"]], [("cccc", "repo")])
        self.assertEqual(tf.read_json(os.path.join(self.logs, run, "wiped.json"))["collected_first"], "collect-1")
        self.assertTrue(os.path.isdir(self.repo))
        self.assertIn("removed", self.run_tool("status")[1])
        self.assertEqual(self.run_tool("collect", run)[0], 0)                           # transcripts may still be taken later
        self.assertTrue(tf.read_json(os.path.join(self.collection(run, 2), "collection.json"))["items"][0]["gone"])

    def test_wipe_removes_read_only_files_and_long_paths(self):
        # git's read-only objects under origin.git stopped a wipe half way on Windows (office-4, office-11), and a
        # pixi cache's paths are longer than Windows allows by default (office-7). Two unrelated kinds: a
        # repository's objects, and a package cache.
        run = self.make()
        path = os.path.join(self.root, run)
        ro = put(path, "bundles/echo-0002/runs/cache/locked/f.txt", "read only\n")
        os.chmod(ro, 0o444)
        os.chmod(os.path.dirname(ro), 0o555)
        deep = os.path.join(path, "bundles", "echo-0002", "runs", "cache", *(["pkgs-of-a-package-cache-" + "x" * 40] * 6))
        self.assertGreater(len(deep), 300)
        os.makedirs(long_name(deep))
        with open(long_name(os.path.join(deep, "info.json")), "w", encoding="utf-8") as f:
            f.write("{}\n")
        code, _, err = self.run_tool("wipe", run)
        self.assertEqual(code, 0, err)
        self.assertFalse(os.path.lexists(path))
        self.assertEqual(tf.read_json(os.path.join(self.logs, run, "wiped.json"))["collected_first"], "collect-1")

    def test_a_wipe_that_stopped_part_way_is_finished_and_keeps_its_record(self):
        # after a wipe stopped, the run was finished with --no-collect and its record said collected_first null
        # although collect-2 had been made minutes before (office-11)
        run = self.make("--no-clone")
        self.session(os.path.join(self.root, run, "bundles", "echo-0002"), "gggg", [])
        real = tf.remove_tree if hasattr(tf, "remove_tree") else None

        def stops(p):
            raise PermissionError(13, "Access is denied", p)
        tf.remove_tree = stops
        try:
            code, _, err = self.run_tool("wipe", run, "--sessions")
        finally:
            if real is None:
                del tf.remove_tree
            else:
                tf.remove_tree = real
        self.assertEqual(code, 1)
        self.assertIn("could not be removed whole", err)
        self.assertFalse(os.path.isfile(os.path.join(self.logs, run, "wiped.json")))
        self.assertIn("half-removed", self.run_tool("status")[1])
        code, _, err = self.run_tool("wipe", run, "--no-collect")
        self.assertEqual(code, 0, err)
        rec = tf.read_json(os.path.join(self.logs, run, "wiped.json"))
        self.assertEqual((rec["collected_first"], rec["sessions_removed"]), ("collect-1", ["gggg"]))
        self.assertFalse(os.path.isfile(os.path.join(self.logs, run, "wiping.json")))

    def test_status_passes_over_a_collection_that_did_not_finish(self):
        # a collect that stopped (office-3) left collect-1 with no collection.json, and status stopped on it (office-11)
        run = self.make("--no-clone")
        os.makedirs(os.path.join(self.logs, run, "collect-1"))
        code, out, err = self.run_tool("status")
        self.assertEqual(code, 0, err)
        self.assertIn("0 collection(s); unfinished, with no collection.json: collect-1", out)
        self.assertEqual(self.run_tool("collect", run)[0], 0)
        code, out, err = self.run_tool("status")
        self.assertEqual(code, 0, err)
        self.assertIn("collect-2 at", out)
        self.assertIn("unfinished, with no collection.json: collect-1", out)

    def test_wipe_removes_only_a_folder_this_tool_made(self):
        mine = os.path.join(self.root, "20261116-7")
        put(mine, "thesis.txt", "not a test\n")
        code, _, err = self.run_tool("wipe", "20261116-7")
        self.assertEqual(code, 1)
        self.assertIn("not a run this tool made", err)
        self.assertTrue(os.path.isfile(os.path.join(mine, "thesis.txt")))
        self.make("--no-clone")
        self.assertEqual(self.run_tool("wipe", "--all")[0], 0)
        self.assertTrue(os.path.isfile(os.path.join(mine, "thesis.txt")))               # --all passes it by


def tf_main(case, argv):
    out, err = io.StringIO(), io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        code = tf.main(argv, repo=case.repo)
    return code, out.getvalue(), err.getvalue()


class ThisRepository(unittest.TestCase):
    """The digest this tool computes is the one the build cards of this repository carry."""

    def test_the_newest_build_of_every_agent_equals_its_card(self):
        builds = tf.newest_builds(REPO)
        self.assertGreaterEqual(len({b.split("/")[-2] for b in builds}), 2)             # two unrelated kinds
        top = tempfile.mkdtemp(prefix="testfolder-")
        self.addCleanup(rmtree_all, top)
        for rel in builds:
            item = tf.make_bundle(REPO, rel, os.path.join(top, rel.replace("/", "-")))
            self.assertEqual(item["bundle_sha256"], json.loads(tf.git(REPO, "show", "HEAD:%s/build.json" % rel))["bundle_sha256"])


if __name__ == "__main__":
    unittest.main()


class LibrarySkillsRun(unittest.TestCase):
    def test_the_skills_a_bundle_session_ran_are_counted_from_its_commands(self):
        # an instrument's limit and an engine run's diagnostic (the person, 2026-11-17: a skill is judged by use)
        calls = [{"command": "python src/run_skill.py shear_rate_max_from_max_speed@v1 --record r.json < i.json"},
                 {"command": "python src/run_skill.py series_settled@v1 < a.json; python src/run_skill.py series_settled@v1 < b.json"},
                 {"command": "python src/run_tool.py equilibrate < e.json"}, {"tool": "Read"}]
        self.assertEqual(tf.library_skills_run(calls), {"shear_rate_max_from_max_speed@v1": 1, "series_settled@v1": 2})
        self.assertEqual(tf.library_skills_run([{"command": "python src/run_tool.py render"}]), {})


class SkillRunsRecorded(unittest.TestCase):
    def test_the_records_the_runner_wrote_are_counted_whatever_the_command_looked_like(self):
        # a command that runs a skill in a loop is one command and several runs (run molecular-dynamics/20261118-1,
        # collect-4: four records, one command). Two unrelated kinds: an instrument's limit, an engine run's error.
        import tempfile
        with tempfile.TemporaryDirectory() as top:
            put(top, "runs/a/limit.record.json", '{"record": "skill_run", "ref": "shear_rate_max_from_max_speed@v1"}\n')
            for q in ("density", "pressure", "rmsd"):
                put(top, "runs/b/me_%s.record.json" % q, '{"record": "skill_run", "ref": "measurement_error@v1"}\n')
            put(top, "runs/b/out.json", '{"record": "tool_run", "ref": "measurement_error@v1"}\n')     # not a skill run
            put(top, "runs/b/broken.record.json", "{")                                                  # not read
            put(top, "runs/b/list.json", "[1]\n")
            rels = ["runs/a/limit.record.json", "runs/b/me_density.record.json", "runs/b/me_pressure.record.json",
                    "runs/b/me_rmsd.record.json", "runs/b/out.json", "runs/b/broken.record.json", "runs/b/list.json",
                    "runs/b/gone.json", "runs/b/notes.txt"]
            self.assertEqual(tf.skill_runs_recorded(top, rels),
                             {"measurement_error@v1": 3, "shear_rate_max_from_max_speed@v1": 1})
            self.assertEqual(tf.skill_runs_recorded(top, []), {})


class SourcesLookedFor(unittest.TestCase):
    def test_searches_and_fetches_are_counted_from_a_sessions_calls(self):
        # a paper searched for and read, and a repository cloned (the person, 2026-11-17)
        calls = [{"tool": "WebSearch"}, {"tool": "WebFetch"}, {"tool": "WebFetch"},
                 {"tool": "Bash", "command": "curl -sL https://example.invalid/a.pdf -o a.pdf && git clone -q https://example.invalid/r"},
                 {"tool": "Bash", "command": "python src/run_tool.py x"}]
        by_tool = {"WebSearch": 1, "WebFetch": 2, "Bash": 2}
        self.assertEqual(tf.sources_looked_for(calls, by_tool), {"web_search": 1, "web_fetch": 2, "shell_fetch": 2})
