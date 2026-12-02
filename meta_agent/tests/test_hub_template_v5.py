"""The hub template v5 and its builder (meta_agent/tasks/035; the person, 2026-12-01, docs/ideas/20261201.md:
"The hub is the only carrier (Recommended)", "A fixed rule you set (Recommended)", "Hold it and ask you
(Recommended)", each rendered in English, and "Yes, as recommended").

- The build writes hub_policy.json from the person's words, each found in its record, with the carry rule's four
  conditions, list tell_and_go, release answered_by_card and ceiling_mode null unless the person's words name one; the
  settings deny its edit; src/bridge.py and src/hub_rules.py are contracts/tools' bytes.
- handover with no words carries a hand-over between two members on the hub's trigger where every condition holds, the
  envelope naming the policy; one that fails is held, recorded under sessions/asks/ with the card quoted and what
  failed, and crosses on the person's word.
- tell and go: the hub goes ahead with a list after telling the person; go before tell, and stop, refuse.
- release --answered-by: the hub releases a held entry another card answers, naming and quoting it; a card of the
  holder, words the card does not hold, and an entry that waits on a tolerance are refused.
- open: while no ceiling is written it asks the person's words; with one it refuses a mode above it.
- needed: the agents whose builds hand over to one another work on one question and need a hub.

Two unrelated kinds: DFT->MD over the repository's builds qe-h2-bond/0004 and hoomd-h2-bond/0004 (their scripts run;
the engines do not: the tool results are written by the test), and three mock engines of a photonic device heated by
the light it absorbs, the FDTD engine handing the absorbed power to the heat engine.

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
                                                   fake_claude, lay_out, ok, run)

V5 = "v5"          # each build here names the version, so the test does not depend on contracts/tools as they now are
ASKS = "run your engine; this assignment carries no setting"
KT = "for the MD run the thermostat kT is 1"


def stands_in(word, ideas):
    """A policy word stands in its record: verbatim where the person said it in English, by its section where it is an
    English rendering of words said in another language (the person, 2026-12-01: no Korean in the repository's files)."""
    section = word["recorded_in"].split(", ", 1)[1]
    if word["words"].endswith(hubs_mod.RENDERED):
        return ("## " + section) in ideas
    return word["words"] in ideas and ("## " + section) in ideas


def envelope_of(folder, carried):
    return cards.load_json(os.path.join(folder, carried["envelope"] if "envelope" in carried else carried))


class TheBuilder(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp(prefix="ma-hub5-")
        self.addCleanup(shutil.rmtree, self.tmp, True)
        self.root = os.path.join(self.tmp, "meta_agent")
        for b in (DFT, MD):
            copy_build(BUILDS, os.path.join(self.root, "builds"), b)

    def test_v5_builds_as_it_was_made_and_writes_the_persons_policy(self):
        # v5 was the latest when this test was written; each build here names v5 and compares with v5's own src/ copies,
        # as 5dfb130 did for v2 to v4 (the design role's ask 20261201-design-macbook-20261201-1-2)
        out = hubs_mod.build("h2-bond-hub", [DFT, MD], PURPOSE, "lab-kyu-softmatter", "meta-macbook-20261201-1",
                             root=self.root, template=V5)
        self.assertEqual(out["gate"], "pass", out["gate_printed"])
        bundle = os.path.join(self.root, "builds", "h2-bond-hub", "0001", "bundle")
        for mine in ("src/bridge.py", "src/hub_rules.py"):
            self.assertEqual(cards.sha256_file(os.path.join(bundle, *mine.split("/"))),
                             cards.sha256_file(os.path.join(hubs_mod.SOURCES[V5], *mine.split("/"))))
        self.assertEqual(cards.sha256_file(os.path.join(bundle, "units.json")),             # the registry as the build found it
                         cards.sha256_file(os.path.join(REPO, "contracts", "units.json")))
        self.assertEqual(cards.load_json(os.path.join(bundle, "TEMPLATE.json"))["version"], V5)
        pol = cards.load_json(os.path.join(bundle, "hub_policy.json"))
        self.assertEqual((pol["list"], pol["release"], pol["ceiling_mode"]), ("tell_and_go", "answered_by_card", None))
        self.assertEqual(pol["hub"], {"agent": "h2-bond-hub", "build": "h2-bond-hub/0001"})
        ideas = cards.read_text(os.path.join(REPO, "docs", "ideas", "20261201.md"))
        self.assertTrue(pol["person_words"] and all(stands_in(w, ideas) for w in pol["person_words"]))
        deny = cards.load_json(os.path.join(bundle, ".claude", "settings.json"))["permissions"]["deny"]
        self.assertIn("Edit(hub_policy.json)", deny)
        self.assertIn("Write(hub_policy.json)", deny)
        card = cards.load_json(os.path.join(self.root, "builds", "h2-bond-hub", "0001", "build.json"))
        self.assertIn(pol["id"], card["note"])
        c, printed = run(REPO, VALIDATE, os.path.join(self.root, "builds", "h2-bond-hub", "0001"), "--checks", "1,B2,B20")
        self.assertIn("VERDICT PASS", printed.strip().splitlines()[-1], printed)

    def test_a_ceiling_is_the_persons_words_and_never_one_that_asks_nothing(self):
        for bad in (("dontAsk", "the person's words", "2026-12-01"), ("auto", "", "2026-12-01"),
                    ("auto", "the person's words", "today")):
            with self.assertRaises(ValueError):
                hubs_mod.build("h2-bond-hub", [DFT, MD], PURPOSE, "lab", "seat", root=self.root, ceiling=bad,
                               template=V5)
        self.assertFalse(os.path.exists(os.path.join(self.root, "builds", "h2-bond-hub")))
        with self.assertRaises(ValueError):                                   # v4 carries no policy, so no ceiling
            hubs_mod.build("h2-bond-hub", [DFT, MD], PURPOSE, "lab", "seat", root=self.root, template="v4",
                           ceiling=("plan", "the person's words", "2026-12-01"))
        out = hubs_mod.build("h2-bond-hub", [DFT, MD], PURPOSE, "lab", "seat", root=self.root, template=V5,
                             ceiling=("acceptEdits", "the person's words naming it", "2026-12-01"))
        pol = cards.load_json(os.path.join(self.root, "builds", "h2-bond-hub", "0001", "bundle", "hub_policy.json"))
        self.assertEqual(pol["ceiling_mode"], {"mode": "acceptEdits", "words": "the person's words naming it",
                                               "said_at": "2026-12-01"})
        self.assertEqual(out["gate"], "pass")

    def test_a_policy_quotes_only_words_its_record_holds(self):
        ideas = os.path.join(self.tmp, "ideas.md")
        cards.write_text(ideas, "# 2026-12-01\n\nnothing the person said\n")
        with self.assertRaises(ValueError) as e:
            hubs_mod.policy_card("h2-bond-hub", "h2-bond-hub/0001", "seat", "2026-12-01T12:00:00Z", ideas=ideas)
        self.assertIn("are not in", str(e.exception))

    def test_the_latest_refuses_rules_that_are_not_contracts_tools(self):
        # the builder's refusal alone: the bridge is the latest version's own copy, and the rules a changed copy of it
        latest = hubs_mod.SOURCES[hubs_mod.LATEST]
        changed = os.path.join(self.tmp, "hub_rules.py")
        shutil.copyfile(os.path.join(latest, "src", "hub_rules.py"), changed)
        with open(changed, "a") as f:
            f.write("# a line the rules gained after this version was made\n")
        self.addCleanup(setattr, hubs_mod, "RULES", hubs_mod.RULES)
        self.addCleanup(setattr, hubs_mod, "BRIDGE", hubs_mod.BRIDGE)
        hubs_mod.RULES, hubs_mod.BRIDGE = changed, os.path.join(latest, "src", "bridge.py")
        with self.assertRaises(ValueError) as e:
            hubs_mod.build("h2-bond-hub", [DFT, MD], PURPOSE, "lab", "seat", root=self.root)
        self.assertIn("hub_rules.py", str(e.exception))
        out = hubs_mod.build("h2-bond-hub", [DFT, MD], PURPOSE, "lab", "seat", root=self.root, template=V5)
        self.assertEqual(out["gate"], "pass", out["gate_printed"])

    def test_needed_names_the_agents_that_work_on_one_question(self):
        c, out = run(REPO, "-m", "meta_agent.src.build.hubs", "needed", "--root", self.root)
        self.assertEqual(c, 4, out)                                           # two agents hand over, and no hub is there
        g = json.loads(out)["groups"]
        self.assertEqual([(x["agents"], x["needs_a_hub"]) for x in g], [(["hoomd-h2-bond", "qe-h2-bond"], True)])
        hubs_mod.build("h2-bond-hub", [DFT, MD], PURPOSE, "lab", "seat", root=self.root, template=V5)
        self.assertEqual(hubs_mod.needed(self.root)[0]["hub"], "h2-bond-hub/0001")
        c, out = run(REPO, "-m", "meta_agent.src.build.hubs", "needed", "--root", self.root)
        self.assertEqual(c, 0, out)


class DftThenMd(unittest.TestCase):
    """The first kind: the hub tells the person its list and goes ahead; the DFT agent's bond crosses on the hub's
    trigger under the rule, a copy naming a value the MD agent does not take is held and asked; the DFT agent's held
    MD temperature is released by the hub on the person's value in the question."""

    def setUp(self):
        self.tmp = tempfile.mkdtemp(prefix="ma-hub5-dftmd-")
        self.addCleanup(shutil.rmtree, self.tmp, True)
        root = os.path.join(self.tmp, "meta_agent")
        for b in (DFT, MD):
            copy_build(BUILDS, os.path.join(root, "builds"), b)
        hubs_mod.build("h2-bond-hub", [DFT, MD], PURPOSE, "lab-kyu-softmatter", "meta-macbook-20261201-1", root=root,
                       template=V5)
        self.run_dir, self.hub = lay_out(self, self.tmp, "h2-bond-hub/0001", {
            DFT: os.path.join(BUILDS, "qe-h2-bond", "0004", "bundle"), MD: os.path.join(BUILDS, "hoomd-h2-bond", "0004", "bundle")})
        self.dft = os.path.join(self.run_dir, "qe-h2-bond-0004")
        self.md = os.path.join(self.run_dir, "hoomd-h2-bond-0004")

    def test_the_hub_carries_under_the_rule_holds_what_fails_and_releases_what_a_card_answers(self):
        hub = self.hub
        self.assertEqual(ok(self, hub, "src/hub.py", "policy")["list"], "tell_and_go")
        q = ok(self, hub, "src/hub.py", "question", "--draft", draft(os.path.join(self.tmp, "d.json"), {
            "question": "the bond of H2 from DFT, and an MD run of H2 gas with it",
            "done_when": [{"id": "dw-bond", "what": "the bond from DFT"}, {"id": "dw-md", "what": "the MD run's temperature"}],
            "assignments": [
                {"to": "qe-h2-bond", "asks": "fit the harmonic bond of H2", "answers_items": ["dw-bond"],
                 "returns": [{"card": "result"}, {"card": "handover", "to": "hoomd-h2-bond"}], "done_when": "the bond"},
                {"to": "hoomd-h2-bond", "asks": "run H2 gas with the bond handed to you", "answers_items": ["dw-md"],
                 "returns": [{"card": "result"}], "done_when": "the temperature the engine reports"}]}))
        qid = os.path.basename(q["written"])[:-5]
        a_dft, a_md = [x["id"] for x in q["list"]]
        ok(self, hub, "src/hub.py", "carry", "--assignment", a_dft, "--session", "hub-s", code=3)   # nothing agreed yet
        ok(self, hub, "src/hub.py", "go", "--question", qid, code=3)                               # not told yet
        told = ok(self, hub, "src/hub.py", "tell", "--question", qid)
        self.assertEqual([x["id"] for x in told["tell_the_person"]], [a_dft, a_md])
        went = ok(self, hub, "src/hub.py", "go", "--question", qid)
        self.assertEqual((went["agreed"]["by"], went["agreed"]["policy"]), ("hub", "hub_policy.json"))
        ok(self, hub, "src/hub.py", "go", "--question", qid, code=3)                               # once
        p = ok(self, hub, "src/hub.py", "carry", "--assignment", a_dft, "--session", "hub-s")
        # no ceiling is written: open asks the person's words, and refuses what asks nothing or is unknown
        refused = ok(self, hub, "src/hub.py", "open", "--assignment", a_dft, "--model", "m", "--effort", "high",
                     "--permission-mode", "auto", code=3)["refused"]
        self.assertIn("no ceiling_mode", refused)
        for mode in ("dontAsk", "bypassPermissions", "yolo"):
            ok(self, hub, "src/hub.py", "open", "--assignment", a_dft, "--model", "m", "--effort", "high",
               "--permission-mode", mode, "--words", "the person's words", code=3)
        rec = ok(self, hub, "src/hub.py", "open", "--assignment", a_dft, "--model", "m", "--effort", "high",
                 "--permission-mode", "auto", "--words", "the person's words naming them", env=fake_claude(self.tmp))
        self.assertEqual(rec["chosen_by"], {"by": "the person", "words": "the person's words naming them"})
        # the DFT agent fits, hands its bond over and holds the MD agent's temperature
        os.makedirs(os.path.join(self.dft, "runs"))
        scan = {"run_dir": "runs/scan", "energy_curve": [[1.3, -2.2945], [1.4, -2.3000], [1.5, -2.2952]],
                "printed_conditions": {"xc": "PBE"}, "program_version": "test", "points": []}
        cards.write_json(os.path.join(self.dft, "runs", "scan.json"), scan)
        c, out = run(self.dft, "src/run_skill.py", "harmonic_well_fit@v1", "--record", "runs/fit.json",
                     stdin=json.dumps({"points": scan["energy_curve"]}).encode())
        self.assertEqual(c, 0, out)
        ho = ok(self, self.dft, "src/handover.py", "write", "--record", "runs/fit.json", "--runs", "runs/scan.json")
        res = ok(self, self.dft, "src/handover.py", "result", "--assignment", p["envelope"], "--handover", ho["written"],
                 "--held", "the MD run's thermostat temperature", "it is the MD agent's input, not this agent's",
                 "the person's value for the MD agent", code=4)
        self.assertEqual(res["card"]["state"], "partly_held")
        ok(self, hub, "src/hub.py", "collect", "--session", "hub-s")
        # the MD agent's assignment waits for the bond
        ok(self, hub, "src/hub.py", "carry", "--assignment", a_md, "--session", "hub-s", code=3)
        # a copy of the hand-over naming a value the MD agent does not take: held, and put to the person
        bad = cards.load_json(os.path.join(self.dft, ho["written"]))
        bad["id"] = bad["id"] + "-other"
        bad["numbers"][0]["name"] = "h2_bond_dissociation_energy"
        bad_rel = os.path.join(os.path.dirname(ho["written"]), "handover-h2-other.json")
        cards.write_json(os.path.join(self.dft, bad_rel), bad)
        held = ok(self, hub, "src/hub.py", "handover", "--card", "../qe-h2-bond-0004/" + bad_rel, "--to", "hoomd-h2-bond",
                  "--session", "hub-s", code=3)
        self.assertTrue(held["held"])
        self.assertTrue(any(f.startswith("declared:") for f in held["ask"]["failed"]), held)
        self.assertEqual(held["ask"]["quoted"][0]["name"], "h2_bond_dissociation_energy")   # the card quoted
        self.assertFalse(os.path.isdir(os.path.join(self.md, "inbox", bad["thread"])))
        st = ok(self, hub, "src/hub.py", "status")
        self.assertEqual([a["file"] for a in st["asks"]], ["sessions/asks/ask-1.json"])
        waits = {h["card"]: h["waits_for"] for h in st["handovers"]}
        self.assertIn("the person's word", waits["../qe-h2-bond-0004/" + bad_rel])
        self.assertIn("under its policy", waits["../qe-h2-bond-0004/" + ho["written"]])
        # the bond crosses on the hub's trigger, under the policy
        car = ok(self, hub, "src/hub.py", "handover", "--card", "../qe-h2-bond-0004/" + ho["written"], "--to",
                 "hoomd-h2-bond", "--session", "hub-s")
        env = envelope_of(hub, car)
        self.assertEqual((env["trigger"], env["released_by"]), ("hub", "hub"))
        self.assertEqual(env["rule"]["conditions"], ["declared", "registry_unit", "not_held", "not_e6"])
        self.assertEqual(env["rule"]["sha256"], "sha256:" + cards.sha256_file(os.path.join(hub, "hub_policy.json")))
        # the held copy crosses on the person's word only
        crossed = ok(self, hub, "src/hub.py", "handover", "--card", "../qe-h2-bond-0004/" + bad_rel, "--to", "hoomd-h2-bond",
                     "--session", "hub-s", "--words", "let that one cross too")
        self.assertEqual(envelope_of(hub, crossed)["trigger"], "human")
        # the hub releases the DFT agent's held temperature on the person's value, quoting the question
        st = ok(self, hub, "src/hub.py", "status")["questions"][0]
        copy = [b for a in st["assignments"] for b in a["results_here"]][0]["copy"]
        w = ok(self, hub, "src/hub.py", "words", "--question", qid, "--words", KT)
        ok(self, hub, "src/hub.py", "release", "--result", copy, "--held", "0", "--answered-by", w["written"],
           "--quote", "kT is 2", code=3)                                                           # not its words
        ok(self, hub, "src/hub.py", "release", "--result", copy, "--held", "0", "--answered-by", copy,
           "--quote", "thermostat", code=3)                                                        # the holder's own card
        r = ok(self, hub, "src/hub.py", "release", "--result", copy, "--held", "0", "--answered-by", w["written"],
               "--quote", "kT is 1")
        self.assertEqual((r["release"]["by"], r["release"]["answered_by"]["card"], r["release"]["answered_by"]["quote"]),
                         ("hub", w["written"], "kT is 1"))
        st = ok(self, hub, "src/hub.py", "status")["questions"][0]
        self.assertEqual(st["items"][0]["answered_by"], [copy])
        self.assertEqual(st["released"][0]["released_by"], "hub")
        # the MD agent's assignment, then its answer
        r2 = ok(self, hub, "src/hub.py", "round", "--assignment", a_md, "--asks",
                "run the hydrogen gas with the bond handed to you, at the thermostat the person's words quoted here give",
                "--quote", str(cards.load_json(os.path.join(hub, w["written"]))["revision"]), "0", "kT is 1")["card"]
        p2 = ok(self, hub, "src/hub.py", "carry", "--assignment", r2["id"], "--session", "hub-s")
        os.makedirs(os.path.join(self.md, "runs"), exist_ok=True)
        cards.write_json(os.path.join(self.md, "runs", "md.json"), {
            "hoomd_version": "test", "steps_run": 10, "bond_energy": 0.1, "potential_energy": 0.1,
            "kinetic_temperature": 0.0259, "series": {}, "run_dir": "runs/md"})
        ok(self, self.md, "src/handover.py", "result", "--assignment", p2["envelope"], "--report", "run_h2_md",
           "kinetic_temperature", "runs/md.json")
        ok(self, hub, "src/hub.py", "collect", "--session", "hub-s")
        self.assertTrue(ok(self, hub, "src/hub.py", "status")["questions"][0]["solved"])
        c, out = run(REPO, VALIDATE, self.run_dir, "--checks", "1,2,25")
        self.assertEqual(c, 0, out)
        self.assertIn("VERDICT PASS", out.strip().splitlines()[-1])

    def test_the_person_stops_a_list_the_hub_told(self):
        hub = self.hub
        q = ok(self, hub, "src/hub.py", "question", "--draft", draft(os.path.join(self.tmp, "d.json"), {
            "question": "the bond of H2 from DFT", "done_when": [{"id": "dw-bond", "what": "the bond"}],
            "assignments": [{"to": "qe-h2-bond", "asks": "fit the harmonic bond of H2", "answers_items": ["dw-bond"],
                             "returns": [{"card": "result"}], "done_when": "the bond"}]}))
        qid = os.path.basename(q["written"])[:-5]
        ok(self, hub, "src/hub.py", "tell", "--question", qid)
        ok(self, hub, "src/hub.py", "stop", "--question", qid, "--words", "stop, not this one")
        ok(self, hub, "src/hub.py", "go", "--question", qid, code=3)
        self.assertEqual(ok(self, hub, "src/hub.py", "status")["stopped"][0]["words"], "stop, not this one")


class ThreeEnginesOneHub(unittest.TestCase):
    """The second kind: the FDTD engine's absorbed power crosses to the heat engine on the hub's trigger, a held copy
    is put to the person; the person's ceiling bounds the heat engine's session; the hub releases what the FDTD card
    answers, and what waits on a tolerance stays the person's."""

    NAMES = ("mpb-waveguide-mode", "meep-waveguide-absorption", "fenics-waveguide-heat")
    CEILING = "member sessions may run up to acceptEdits"

    def setUp(self):
        self.tmp = tempfile.mkdtemp(prefix="ma-hub5-photonic-")
        self.addCleanup(shutil.rmtree, self.tmp, True)
        root = os.path.join(self.tmp, "meta_agent")
        self.bundles = {}
        for n in self.NAMES:
            b = v40.compose(os.path.join(root, "builds"), n, "engine")
            cards.write_json(os.path.join(os.path.dirname(b), "build.json"),
                             {"card": "build", "bundle_path": b, "bundle_sha256": cards.sha256_tree(b)})
            self.bundles[n + "/0001"] = b
        out = hubs_mod.build("waveguide-heating-hub", [n + "/0001" for n in self.NAMES], PURPOSE, "lab", "seat", root=root,
                             template=V5, ceiling=("acceptEdits", self.CEILING, "2026-12-01"))
        self.assertEqual(out["gate"], "pass", out["gate_printed"])
        self.run_dir, self.hub = lay_out(self, self.tmp, "waveguide-heating-hub/0001", self.bundles)
        self.meep = os.path.join(self.run_dir, "meep-waveguide-absorption-0001")
        self.heat = os.path.join(self.run_dir, "fenics-waveguide-heat-0001")
        # the heat agent's build declares the row that takes the absorbed power (as a v32 build writes it)
        hp = os.path.join(self.heat, "envelope", "handovers.json")
        h = cards.load_json(hp) if os.path.isfile(hp) else {}
        h["takes"] = [{"row": "heat_source_power", "name": "absorbed_power", "thread": "thr-absorbed-power",
                       "from_agent": "meep-waveguide-absorption"}]
        cards.write_json(hp, h)

    def answer(self, folder, envelope, held=()):
        c, out = run(folder, "src/run_tool.py", "run_mock", stdin=b"{}")
        os.makedirs(os.path.join(folder, "runs"), exist_ok=True)
        rp = os.path.join("runs", "call-%d.json" % len(os.listdir(os.path.join(folder, "runs"))))
        with open(os.path.join(folder, rp), "w") as f:
            f.write(out)
        argv = ["src/handover.py", "result", "--assignment", envelope, "--report", "run_mock", "kinetic_temperature", rp]
        for h in held:
            argv += ["--held"] + list(h)
        return ok(self, folder, *argv, code=4 if held else 0)

    def handover_card(self, ident, status="draft"):
        c = v40.card("handover", ident, "meep-waveguide-absorption", thread="thr-absorbed-power", status=status,
                     **{"from": {"agent": "meep-waveguide-absorption", "build": "meep-waveguide-absorption/0001"},
                        "to": {"agent": "fenics-waveguide-heat", "build": "fenics-waveguide-heat/0001"},
                        "numbers": [{"name": "absorbed_power", "value": 0.0012, "unit": "W",
                                     "source": "computed:skill flux_absorbed_power@v1, runs/0001/record.json",
                                     "grade": "E4", "value_kind": "computed", "uncertainty": None,
                                     "conditions": {"engine": "meep", "structure": "the waveguide with an absorbing "
                                                                                   "section, test geometry"}}],
                        "produced_by": {"skill": "flux_absorbed_power@v1", "record": "runs/0001/record.json"},
                        "what": "the power absorbed in the section, for the heat agent's source term"})
        rel = os.path.join("outbox", "handover-%s.json" % ident)
        cards.write_json(os.path.join(self.meep, rel), c)
        return "../meep-waveguide-absorption-0001/" + rel

    def test_the_hub_carries_the_absorbed_power_and_its_ceiling_bounds_the_heat_session(self):
        hub = self.hub
        items = [{"id": "dw-%d" % i, "what": w} for i, w in enumerate(("the effective index", "the power absorbed",
                                                                         "the temperature rise"))]
        q = ok(self, hub, "src/hub.py", "question", "--draft", draft(os.path.join(self.tmp, "d.json"), {
            "question": "how much does the waveguide heat?", "done_when": items,
            "assignments": [
                {"to": self.NAMES[0], "asks": ASKS, "answers_items": ["dw-0"], "returns": [{"card": "result"}],
                 "done_when": "the value"},
                {"to": self.NAMES[1], "asks": ASKS, "answers_items": ["dw-1"],
                 "returns": [{"card": "result"}, {"card": "handover", "to": self.NAMES[2]}], "done_when": "the value"},
                {"to": self.NAMES[2], "asks": ASKS, "answers_items": ["dw-2"], "returns": [{"card": "result"}],
                 "done_when": "the value"}]}))
        qid = os.path.basename(q["written"])[:-5]
        ids = [x["id"] for x in q["list"]]
        ok(self, hub, "src/hub.py", "agree", "--question", qid, "--words", WORDS)   # the person may agree in words
        envs = {n: ok(self, hub, "src/hub.py", "carry", "--assignment", aid, "--session", "hub-s")["envelope"]
                for aid, n in zip(ids[:2], self.NAMES[:2])}
        ok(self, hub, "src/hub.py", "carry", "--assignment", ids[2], "--session", "hub-s", code=3)  # waits for the power
        self.answer(os.path.join(self.run_dir, self.NAMES[0] + "-0001"), envs[self.NAMES[0]])
        self.answer(self.meep, envs[self.NAMES[1]])
        held_card = self.handover_card("ho-absorbed-power-held", status="held")
        held = ok(self, hub, "src/hub.py", "handover", "--card", held_card, "--to", self.NAMES[2], "--session", "hub-s",
                  code=3)
        self.assertEqual([f.split(":")[0] for f in held["ask"]["failed"]], ["not_held"])
        good = self.handover_card("ho-absorbed-power-001")
        car = ok(self, hub, "src/hub.py", "handover", "--card", good, "--to", self.NAMES[2], "--session", "hub-s")
        self.assertEqual(envelope_of(hub, car)["rule"]["id"], "hp-waveguide-heating-hub-001")
        heat_env = ok(self, hub, "src/hub.py", "carry", "--assignment", ids[2], "--session", "hub-s")["envelope"]
        # the person's ceiling: above it is refused, at or below it the hub chooses
        refused = ok(self, hub, "src/hub.py", "open", "--assignment", ids[2], "--model", "m", "--effort", "high",
                     "--permission-mode", "auto", code=3)["refused"]
        self.assertIn("above the ceiling acceptEdits", refused)
        ok(self, hub, "src/hub.py", "open", "--assignment", ids[2], "--model", "m", "--effort", "high",
           "--permission-mode", "dontAsk", code=3)
        rec = ok(self, hub, "src/hub.py", "open", "--assignment", ids[2], "--model", "m", "--effort", "high",
                 "--permission-mode", "acceptEdits", env=fake_claude(self.tmp))
        self.assertEqual((rec["chosen_by"]["by"], rec["chosen_by"]["ceiling"], rec["chosen_by"]["ceiling_words"]),
                         ("hub", "acceptEdits", self.CEILING))
        # the heat agent holds the source power, which the FDTD card answers, and a tolerance, which stays the person's
        self.answer(self.heat, heat_env, held=(
            ("the source term's power", "it is the FDTD agent's output, not this agent's", "the FDTD agent's value"),
            ("the agreement with a measured rise", "no tolerance was given", "the person's tolerance")))
        ok(self, hub, "src/hub.py", "collect", "--session", "hub-s")
        st = ok(self, hub, "src/hub.py", "status")["questions"][0]
        copy = st["assignments"][2]["results_here"][0]["copy"]
        in_heat = "../fenics-waveguide-heat-0001/" + car["carried"].split("fenics-waveguide-heat-0001/")[-1] \
            if "fenics-waveguide-heat-0001/" in car["carried"] else car["carried"]
        refused = ok(self, hub, "src/hub.py", "release", "--result", copy, "--held", "1", "--answered-by", in_heat,
                     "--quote", "the power absorbed in the section", code=3)["refused"]
        self.assertIn("tolerance", refused)                                                       # the person's
        r = ok(self, hub, "src/hub.py", "release", "--result", copy, "--held", "0", "--answered-by", in_heat,
               "--quote", "the power absorbed in the section")
        self.assertEqual(r["release"]["answered_by"]["id"], "ho-absorbed-power-001")
        st = ok(self, hub, "src/hub.py", "status")["questions"][0]
        self.assertFalse(st["solved"])
        self.assertEqual([h["what"] for h in st["held"]], ["the agreement with a measured rise"])
        w = ok(self, hub, "src/hub.py", "words", "--question", qid, "--words", "release the agreement, it is not asked")
        rev = str(cards.load_json(os.path.join(hub, w["written"]))["revision"])
        ok(self, hub, "src/hub.py", "release", "--result", copy, "--held", "1", "--quote", rev, "0",
           "release the agreement")
        self.assertTrue(ok(self, hub, "src/hub.py", "status")["questions"][0]["solved"])
        shutil.rmtree(os.path.join(self.tmp, "meta_agent"))
        c, out = run(REPO, VALIDATE, self.run_dir, "--checks", "1,2,25")
        self.assertEqual(c, 0, out)
        self.assertIn("VERDICT PASS", out.strip().splitlines()[-1])


if __name__ == "__main__":
    unittest.main()
