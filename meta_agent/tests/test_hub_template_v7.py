"""The hub template v7 (hub-11 of meta_agent/failures.jsonl, read from run multiscale/20261201-1, collect-1;
meta_agent/tasks/035, 'hub-11, answered'; the design role's reply 20261201-design-macbook-20261201-1-3), on v6.

- hub-11: a member holds the carry of its own hand-over, true until the carry; once the hub has carried it, under its
  policy or on the person's word, `release --answered-by` may name the envelope of that carry, in the receiver's
  inbox/<thread>/, beside the hand-over with the bytes it states, as the card that answers the entry. The envelope of
  an assignment answers no carry, and one carried on the hub's trigger under no policy of this hub is refused.

Two unrelated kinds: DFT->MD over the repository's builds qe-h2-bond/0004 and hoomd-h2-bond/0004 (the bond carried
under the hub's policy), and three mock engines of a photonic device heated by the light it absorbs (the absorbed power
carried on the person's word). Every build names v7.

Run from the repository root:
    PYTHONUTF8=1 python -m unittest discover -s meta_agent/tests -t .
"""
import json
import os
import shutil
import tempfile
import unittest

from meta_agent.src import cards
from meta_agent.src.build import hubs as hubs_mod
from meta_agent.tests import test_template_v40 as v40
from meta_agent.tests.test_hub_template_v1 import (BUILDS, DFT, MD, PURPOSE, REPO, VALIDATE, WORDS, copy_build, draft,
                                                   lay_out, ok, run)

V7 = "v7"          # each build here names the version, so the test does not depend on contracts/tools as they now are
CARRY = ("the carry of the hand-over to the next agent", "nothing travels between agents by itself",
         "the hub's carry of the hand-over, or the person's word for it")


class TheBuilder(unittest.TestCase):
    def test_v7_builds_as_it_was_made(self):
        tmp = tempfile.mkdtemp(prefix="ma-hub7-")
        self.addCleanup(shutil.rmtree, tmp, True)
        root = os.path.join(tmp, "meta_agent")
        for b in (DFT, MD):
            copy_build(BUILDS, os.path.join(root, "builds"), b)
        out = hubs_mod.build("h2-bond-hub", [DFT, MD], PURPOSE, "lab", "seat", root=root, template=V7)
        self.assertEqual(out["gate"], "pass", out["gate_printed"])
        bundle = os.path.join(root, "builds", "h2-bond-hub", "0001", "bundle")
        self.assertEqual(cards.load_json(os.path.join(bundle, "TEMPLATE.json"))["version"], V7)
        for mine in ("src/bridge.py", "src/hub_rules.py"):
            self.assertEqual(cards.sha256_file(os.path.join(bundle, *mine.split("/"))),
                             cards.sha256_file(os.path.join(hubs_mod.SOURCES[V7], *mine.split("/"))))


class DftThenMd(unittest.TestCase):
    """The first kind: the DFT agent holds the carry of its bond; the hub carries it under its policy and releases the
    entry naming the envelope of that carry."""

    def setUp(self):
        self.tmp = tempfile.mkdtemp(prefix="ma-hub7-dftmd-")
        self.addCleanup(shutil.rmtree, self.tmp, True)
        root = os.path.join(self.tmp, "meta_agent")
        for b in (DFT, MD):
            copy_build(BUILDS, os.path.join(root, "builds"), b)
        hubs_mod.build("h2-bond-hub", [DFT, MD], PURPOSE, "lab", "seat", root=root, template=V7)
        self.run_dir, self.hub = lay_out(self, self.tmp, "h2-bond-hub/0001", {
            DFT: os.path.join(BUILDS, "qe-h2-bond", "0004", "bundle"), MD: os.path.join(BUILDS, "hoomd-h2-bond", "0004", "bundle")})
        self.dft = os.path.join(self.run_dir, "qe-h2-bond-0004")

    def test_the_envelope_of_the_carry_answers_the_held_carry(self):
        hub = self.hub
        q = ok(self, hub, "src/hub.py", "question", "--draft", draft(os.path.join(self.tmp, "d.json"), {
            "question": "the bond of H2 from DFT, handed to the MD agent",
            "done_when": [{"id": "dw-bond", "what": "the bond from DFT"}],
            "assignments": [{"to": "qe-h2-bond", "asks": "fit the harmonic bond of H2", "answers_items": ["dw-bond"],
                             "returns": [{"card": "result"}, {"card": "handover", "to": "hoomd-h2-bond"}],
                             "done_when": "the bond"}]}))
        qid = os.path.basename(q["written"])[:-5]
        ok(self, hub, "src/hub.py", "tell", "--question", qid)
        ok(self, hub, "src/hub.py", "go", "--question", qid)
        p = ok(self, hub, "src/hub.py", "carry", "--assignment", q["list"][0]["id"], "--session", "hub-s")
        os.makedirs(os.path.join(self.dft, "runs"))
        scan = {"run_dir": "runs/scan", "energy_curve": [[1.3, -2.2945], [1.4, -2.3000], [1.5, -2.2952]],
                "printed_conditions": {"xc": "PBE"}, "program_version": "test", "points": []}
        cards.write_json(os.path.join(self.dft, "runs", "scan.json"), scan)
        c, out = run(self.dft, "src/run_skill.py", "harmonic_well_fit@v1", "--record", "runs/fit.json",
                     stdin=json.dumps({"points": scan["energy_curve"]}).encode())
        self.assertEqual(c, 0, out)
        ho = ok(self, self.dft, "src/handover.py", "write", "--record", "runs/fit.json", "--runs", "runs/scan.json")
        ok(self, self.dft, "src/handover.py", "result", "--assignment", p["envelope"], "--handover", ho["written"],
           "--held", *CARRY, code=4)
        ok(self, hub, "src/hub.py", "collect", "--session", "hub-s")
        st = ok(self, hub, "src/hub.py", "status")["questions"][0]
        copy = st["assignments"][0]["results_here"][0]["copy"]
        self.assertEqual(st["items"][0]["answered_by"], [])
        car = ok(self, hub, "src/hub.py", "handover", "--card", "../qe-h2-bond-0004/" + ho["written"], "--to",
                 "hoomd-h2-bond", "--session", "hub-s")
        env = car["envelope"]
        # the envelope of the assignment carried to the DFT agent answers no carry
        ok(self, hub, "src/hub.py", "release", "--result", copy, "--held", "0", "--answered-by",
           "../qe-h2-bond-0004/" + p["envelope"], "--quote", "assignment", code=3)
        # an envelope that does not hold the words quoted
        ok(self, hub, "src/hub.py", "release", "--result", copy, "--held", "0", "--answered-by", env,
           "--quote", "a word it does not hold", code=3)
        payload_id = cards.load_json(os.path.join(hub, env))["payload"]["id"]
        r = ok(self, hub, "src/hub.py", "release", "--result", copy, "--held", "0", "--answered-by", env,
               "--quote", payload_id)
        self.assertEqual((r["release"]["by"], r["release"]["answered_by"]["path"]), ("hub", env))
        self.assertIn("under hub_policy.json", r["release"]["note"])
        st = ok(self, hub, "src/hub.py", "status")["questions"][0]
        self.assertEqual(st["items"][0]["answered_by"], [copy])
        self.assertTrue(st["solved"])
        c, out = run(REPO, VALIDATE, self.run_dir, "--checks", "1,2,25")
        self.assertEqual(c, 0, out)
        self.assertIn("VERDICT PASS", out.strip().splitlines()[-1])


class ThreeEnginesOneHub(unittest.TestCase):
    """The second kind: the FDTD agent holds the carry of its absorbed power, which is held by the rule (the heat agent
    declares no row for it) and crosses on the person's word; the hub releases the entry naming that envelope."""

    NAMES = ("mpb-waveguide-mode", "meep-waveguide-absorption", "fenics-waveguide-heat")

    def setUp(self):
        self.tmp = tempfile.mkdtemp(prefix="ma-hub7-photonic-")
        self.addCleanup(shutil.rmtree, self.tmp, True)
        root = os.path.join(self.tmp, "meta_agent")
        bundles = {}
        for n in self.NAMES:
            b = v40.compose(os.path.join(root, "builds"), n, "engine")
            cards.write_json(os.path.join(os.path.dirname(b), "build.json"),
                             {"card": "build", "bundle_path": b, "bundle_sha256": cards.sha256_tree(b)})
            bundles[n + "/0001"] = b
        out = hubs_mod.build("waveguide-heating-hub", [n + "/0001" for n in self.NAMES], PURPOSE, "lab", "seat", root=root,
                             template=V7)
        self.assertEqual(out["gate"], "pass", out["gate_printed"])
        self.run_dir, self.hub = lay_out(self, self.tmp, "waveguide-heating-hub/0001", bundles)
        self.meep = os.path.join(self.run_dir, "meep-waveguide-absorption-0001")

    def test_the_envelope_of_a_carry_on_the_persons_word_answers_the_held_carry(self):
        hub = self.hub
        q = ok(self, hub, "src/hub.py", "question", "--draft", draft(os.path.join(self.tmp, "d.json"), {
            "question": "how much power does the section absorb?", "done_when": [{"id": "dw-1", "what": "the power"}],
            "assignments": [{"to": self.NAMES[1], "asks": "run your engine; this assignment carries no setting",
                             "answers_items": ["dw-1"],
                             "returns": [{"card": "result"}, {"card": "handover", "to": self.NAMES[2]}],
                             "done_when": "the value"}]}))
        qid = os.path.basename(q["written"])[:-5]
        ok(self, hub, "src/hub.py", "agree", "--question", qid, "--words", WORDS)
        env_in = ok(self, hub, "src/hub.py", "carry", "--assignment", q["list"][0]["id"], "--session", "hub-s")["envelope"]
        c, out = run(self.meep, "src/run_tool.py", "run_mock", stdin=b"{}")
        os.makedirs(os.path.join(self.meep, "runs"), exist_ok=True)
        with open(os.path.join(self.meep, "runs", "call-0.json"), "w") as f:
            f.write(out)
        ok(self, self.meep, "src/handover.py", "result", "--assignment", env_in, "--report", "run_mock",
           "kinetic_temperature", "runs/call-0.json", "--held", *CARRY, code=4)
        ho = v40.card("handover", "ho-absorbed-power-001", self.NAMES[1], thread="thr-absorbed-power",
                      **{"from": {"agent": self.NAMES[1], "build": self.NAMES[1] + "/0001"},
                         "to": {"agent": self.NAMES[2], "build": self.NAMES[2] + "/0001"},
                         "numbers": [{"name": "absorbed_power", "value": 0.0012, "unit": "W",
                                      "source": "computed:skill flux_absorbed_power@v1, runs/0001/record.json",
                                      "grade": "E4", "value_kind": "computed", "uncertainty": None,
                                      "conditions": {"engine": "meep", "structure": "test geometry"}}],
                         "produced_by": {"skill": "flux_absorbed_power@v1", "record": "runs/0001/record.json"},
                         "what": "the power absorbed in the section, for the heat agent's source term"})
        cards.write_json(os.path.join(self.meep, "outbox", "handover-absorbed-power.json"), ho)
        card = "../meep-waveguide-absorption-0001/outbox/handover-absorbed-power.json"
        held = ok(self, hub, "src/hub.py", "handover", "--card", card, "--to", self.NAMES[2], "--session", "hub-s", code=3)
        self.assertTrue(any(f.startswith("declared:") for f in held["ask"]["failed"]))
        crossed = ok(self, hub, "src/hub.py", "handover", "--card", card, "--to", self.NAMES[2], "--session", "hub-s",
                     "--words", "let the power cross")
        ok(self, hub, "src/hub.py", "collect", "--session", "hub-s")
        copy = ok(self, hub, "src/hub.py", "status")["questions"][0]["assignments"][0]["results_here"][0]["copy"]
        r = ok(self, hub, "src/hub.py", "release", "--result", copy, "--held", "0", "--answered-by", crossed["envelope"],
               "--quote", "ho-absorbed-power-001")
        self.assertIn("on the person's word", r["release"]["note"])
        self.assertTrue(ok(self, hub, "src/hub.py", "status")["questions"][0]["solved"])
        shutil.rmtree(os.path.join(self.tmp, "meta_agent"))
        c, out = run(REPO, VALIDATE, self.run_dir, "--checks", "1,2,25")
        self.assertEqual(c, 0, out)
        self.assertIn("VERDICT PASS", out.strip().splitlines()[-1])


if __name__ == "__main__":
    unittest.main()
