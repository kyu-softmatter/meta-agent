# -*- coding: utf-8 -*-
"""Tests of the hub's carry rule (meta_agent/tasks/035; the person, 2026-12-01, docs/ideas/20261201.md): a hub
carries a hand-over between two of its members by itself where every condition of its hub_policy.json holds,
and holds it for the person's word where one does not (contracts/tools/hub_rules.py, read by check 25); a hub of template v5 carries its policy and denies its
session an edit of it (B20).

Run from the repository root:  python -m unittest discover -s contracts/tests

Of two unrelated kinds on purpose: the accepted hub fixtures under contracts/examples/hub/, DFT→MD and a
photonic device heated by the light it absorbs.
"""
import json
import os
import shutil
import sys
import tempfile
import unittest

REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(REPO, "contracts", "tools"))
sys.path.insert(0, os.path.join(REPO, "contracts"))
import bridge  # noqa: E402
import hub_records  # noqa: E402
import hub_rules  # noqa: E402
import validate  # noqa: E402

HUBS = os.path.join(REPO, "contracts", "examples", "hub")
KINDS = [("dft-md", "h2-bond-hub", "qe-h2-bond", "handover-h2-bond.json", "hoomd-h2-bond", "thr-h2-bond-hub-bond"),
         ("photonic-heating", "waveguide-heating-hub", "meep-waveguide-absorption", "handover-absorbed-power.json",
          "fenics-waveguide-heat", "thr-absorbed-power")]


def load(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def dump(path, data):
    with open(path, "w", encoding="utf-8") as f:
        f.write(json.dumps(data, indent=2, ensure_ascii=False) + "\n")


class HubRule(unittest.TestCase):
    """The rule as contracts/tools/hub_rules.py computes it, which check 25 reads; the bridge's carry on the
    hub's trigger is to read the same functions once its line lands (tasks/035)."""

    def setUp(self):
        self.tmp = tempfile.mkdtemp(prefix="hub-policy-test-")

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def kind(self, kind, hub, producer, card, receiver, thread):
        dest = os.path.join(self.tmp, kind)
        shutil.rmtree(dest, ignore_errors=True)
        shutil.copytree(os.path.join(HUBS, kind), dest)
        return dest, os.path.join(dest, receiver, "inbox", thread, "r1_" + card), os.path.join(dest, receiver)

    def test_the_accepted_hand_overs_pass_the_rule_and_check_25(self):
        c = validate.Contracts()
        for k in KINDS:
            with self.subTest(kind=k[0]):
                dest, payload, receiver = self.kind(*k)
                self.assertEqual(hub_rules.carry_rule_failures(load(payload), receiver, hub_rules.registry_of(receiver)), [])
                sub = validate.Report(quiet=True)
                validate.run_static(dest, c, sub, {1, 2, 25}, include_rejected=True)
                self.assertEqual(sub.fails, [])

    def test_each_condition_that_fails_is_named(self):
        for change, word in (("undeclared", "declared"), ("held", "not_held"), ("e6", "not_e6"), ("unit", "registry_unit")):
            for k in KINDS:
                with self.subTest(change=change, kind=k[0]):
                    _, payload, receiver = self.kind(*k)
                    card = load(payload)
                    if change == "undeclared":
                        hp = os.path.join(receiver, "envelope", "handovers.json")
                        h = load(hp)
                        h["takes"] = []
                        dump(hp, h)
                    elif change == "held":
                        card["status"] = "held"
                    elif change == "e6":
                        card["numbers"][0]["grade"] = "E6"
                    else:
                        card["numbers"][0]["unit"] = "no-such-unit"
                    lines = hub_rules.carry_rule_failures(card, receiver, hub_rules.registry_of(receiver))
                    self.assertTrue(any(l.startswith(word + ":") for l in lines), lines)

    def test_a_list_goes_ahead_without_words_only_where_the_policy_says_tell_and_go(self):
        hub = os.path.join(self.tmp, "hub")
        shutil.copytree(os.path.join(HUBS, "dft-md", "h2-bond-hub"), hub)
        agreed = {"by": "hub", "policy": "hub_policy.json", "told_at": "2026-12-01T12:00:00Z"}
        self.assertTrue(hub_rules.agreement_stands(hub, agreed))
        for _, path in hub_records.policy_revisions(hub):
            p = load(path)
            p["list"] = "ask_once"
            dump(path, p)
        self.assertFalse(hub_rules.agreement_stands(hub, agreed))
        self.assertTrue(hub_rules.agreement_stands(hub, {"words": "fixture words", "at": "2026-12-01T12:00:00Z"}))


class HubCarry(unittest.TestCase):
    """contracts/tools/bridge.py carry --trigger hub --policy: carried where the rule holds, refused, for the
    person's word, where it does not."""
    RAN = {"by": "hub", "session": "test-hub-session"}

    def setUp(self):
        self.tmp = tempfile.mkdtemp(prefix="hub-carry-test-")

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def kind(self, kind, hub, producer, card, receiver, thread):
        dest = os.path.join(self.tmp, kind)
        shutil.rmtree(dest, ignore_errors=True)
        shutil.copytree(os.path.join(HUBS, kind), dest)
        shutil.rmtree(os.path.join(dest, receiver, "inbox", thread))
        # the release that names the envelope of this carry (hub-11) goes with the envelope it names
        os.remove(os.path.join(dest, hub, "releases", "rel-%s-002.json" % hub))
        return dest, os.path.join(dest, producer, "outbox", card), os.path.join(dest, receiver), \
            hub_rules.latest_policy(os.path.join(dest, hub))

    def test_carried_under_the_rule_and_judged_by_check_25(self):
        c = validate.Contracts()
        for k in KINDS:
            with self.subTest(kind=k[0]):
                dest, card, receiver, policy = self.kind(*k)
                env_path, _ = bridge.carry(card, receiver, "hub", dict(self.RAN), trigger="hub", policy=policy)
                env = load(env_path)
                self.assertEqual(sorted(env["rule"]["conditions"]), sorted(hub_rules.RULE_CONDITIONS))
                sub = validate.Report(quiet=True)
                validate.run_static(dest, c, sub, {1, 2, 25}, include_rejected=True)
                self.assertEqual(sub.fails, [])

    def test_only_the_latest_policy_revision_carries(self):
        dest, card, receiver, latest = self.kind(*KINDS[0])
        first = os.path.join(os.path.dirname(latest), "hub_policy.json")
        self.assertNotEqual(os.path.realpath(first), os.path.realpath(latest))
        with self.assertRaises(bridge.Refused) as cm:
            bridge.carry(card, receiver, "hub", dict(self.RAN), trigger="hub", policy=first)
        self.assertIn("latest", str(cm.exception))

    def test_a_list_the_hub_went_ahead_with_reads_the_latest_policy(self):
        hub = os.path.join(self.tmp, "hub-latest")
        shutil.copytree(os.path.join(HUBS, "dft-md", "h2-bond-hub"), hub)
        agreed = {"by": "hub", "policy": "v2_hub_policy.json", "told_at": "2026-12-01T12:00:00Z"}
        self.assertTrue(hub_rules.agreement_stands(hub, agreed))
        latest = hub_rules.latest_policy(hub)
        p = load(latest)
        p["list"] = "ask_once"
        dump(latest, p)
        self.assertFalse(hub_rules.agreement_stands(hub, agreed))

    def test_without_the_policy_it_crosses_only_on_the_persons_word(self):
        _, card, receiver, _ = self.kind(*KINDS[0])
        with self.assertRaises(bridge.Refused):
            bridge.carry(card, receiver, "hub", dict(self.RAN), trigger="hub")

    def test_a_failing_condition_refuses_and_names_it(self):
        for k in KINDS:
            with self.subTest(kind=k[0]):
                _, card, receiver, policy = self.kind(*k)
                h = load(card)
                h["numbers"][0]["grade"] = "E6"
                dump(card, h)
                with self.assertRaises(bridge.Refused) as cm:
                    bridge.carry(card, receiver, "hub", dict(self.RAN), trigger="hub", policy=policy)
                self.assertIn("not_e6:", str(cm.exception))
                self.assertFalse(os.path.isdir(os.path.join(receiver, "inbox", k[5])) and
                                 os.listdir(os.path.join(receiver, "inbox", k[5])))


class HubBundleV5(unittest.TestCase):
    def test_a_v5_hub_with_its_policy_and_the_deny_passes_the_policy_part_of_b20(self):
        tmp = tempfile.mkdtemp(prefix="hub-v5-test-")
        try:
            src = os.path.join(REPO, "contracts", "examples", "rejected",
                               "checkB20_hub_v5_settings_let_its_policy_be_edited", "bundle")
            bundle = os.path.join(tmp, "bundle")
            shutil.copytree(src, bundle)
            sp = os.path.join(bundle, ".claude", "settings.json")
            s = load(sp)
            s["permissions"]["deny"][:0] = ["Edit(hub_policy.json)", "Write(hub_policy.json)", "Edit(units.json)", "Write(units.json)"]
            dump(sp, s)
            shutil.copyfile(os.path.join(REPO, "contracts", "tools", "hub_rules.py"), os.path.join(bundle, "src", "hub_rules.py"))
            shutil.copyfile(os.path.join(REPO, "contracts", "units.json"), os.path.join(bundle, "units.json"))
            c = validate.Contracts()
            sub = validate.Report(quiet=True)
            validate.checkB20(bundle, "bundle", sub, c)
            self.assertEqual([m for _, _, m in sub.fails if "hub_policy" in m or "hub_rules" in m or "units.json" in m], [])
            os.remove(os.path.join(bundle, "hub_policy.json"))
            sub = validate.Report(quiet=True)
            validate.checkB20(bundle, "bundle", sub, c)
            self.assertTrue(any("hub_policy.json" in m for _, _, m in sub.fails))
        finally:
            shutil.rmtree(tmp, ignore_errors=True)


if __name__ == "__main__":
    unittest.main()
