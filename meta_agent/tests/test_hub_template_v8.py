"""The hub template v8 (the person, 2026-12-01, docs/ideas/20261201.md, 'No Korean left in the repository's files';
the design role's ask 20261201-design-macbook-20261201-1-6), on v7.

- v8 carries contracts/tools/bridge.py and contracts/tools/hub_rules.py as they stand since their docstrings quote the
  person's words in English (d64fb58), and its TEMPLATE.json renders those words in English; its script is v7's, with
  only the first lines of its docstring naming v8.
- A build of the latest version, which v8 is, refuses copies that are not contracts/tools' bytes; this one passes, and
  the policy it writes quotes the person's Korean words in an English rendering marked as one.
- No Hangul is left in the template's tree or in what a build of it writes.

Every build here names v8, so that a later version does not change what this test judges.

Run from the repository root:
    PYTHONUTF8=1 python -m unittest discover -s meta_agent/tests -t .
"""
import os
import re
import shutil
import tempfile
import unittest

from meta_agent.src import cards
from meta_agent.src.build import hubs as hubs_mod
from meta_agent.tests.test_hub_template_v1 import BUILDS, DFT, MD, PURPOSE, REPO, copy_build
from meta_agent.tests.test_hub_template_v5 import stands_in

V7, V8 = "v7", "v8"
HANGUL = re.compile("[\u1100-\u11ff\u3130-\u318f\uac00-\ud7a3]")      # escapes, so that the file holds no Korean


def body(path):
    """A script's text after its module docstring."""
    text = cards.read_text(path)
    start = text.index('"""')
    return text[text.index('"""', start + 3) + 3:]


def hangul_in(tree):
    found = []
    for rel in cards.tree_files(tree):
        try:
            if HANGUL.search(cards.read_text(os.path.join(tree, *rel.split("/")))):
                found.append(rel)
        except UnicodeDecodeError:
            pass
    return found


class TheTemplate(unittest.TestCase):
    def test_v8_is_v7_with_contracts_tools_copies_and_its_note_in_english(self):
        v7, v8 = hubs_mod.SOURCES[V7], hubs_mod.SOURCES[V8]
        self.assertEqual(cards.tree_files(v7), cards.tree_files(v8))
        changed = sorted(r for r in cards.tree_files(v7)
                         if cards.sha256_file(os.path.join(v7, *r.split("/"))) != cards.sha256_file(os.path.join(v8, *r.split("/"))))
        self.assertEqual(changed, ["TEMPLATE.json", "src/bridge.py", "src/hub.py", "src/hub_rules.py"])
        self.assertEqual(body(os.path.join(v8, "src", "hub.py")), body(os.path.join(v7, "src", "hub.py")))
        for mine, theirs in (("src/bridge.py", hubs_mod.BRIDGE), ("src/hub_rules.py", hubs_mod.RULES)):
            self.assertEqual(cards.sha256_file(os.path.join(v8, *mine.split("/"))), cards.sha256_file(theirs), mine)
        self.assertEqual(cards.load_json(os.path.join(v8, "TEMPLATE.json"))["version"], V8)
        self.assertEqual(hangul_in(v8), [])
        self.assertTrue(hangul_in(v7))            # v7 keeps its bytes: builds name it, and templates/ holds its copy
        self.assertEqual(hubs_mod.LATEST, V8)


class TheBuilder(unittest.TestCase):
    def test_v8_builds_with_no_hangul_and_its_policy_quotes_a_rendering(self):
        tmp = tempfile.mkdtemp(prefix="ma-hub8-")
        self.addCleanup(shutil.rmtree, tmp, True)
        root = os.path.join(tmp, "meta_agent")
        for b in (DFT, MD):
            copy_build(BUILDS, os.path.join(root, "builds"), b)
        out = hubs_mod.build("h2-bond-hub", [DFT, MD], PURPOSE, "lab", "seat", root=root, template=V8)
        self.assertEqual(out["gate"], "pass", out["gate_printed"])
        bundle = os.path.join(root, "builds", "h2-bond-hub", "0001", "bundle")
        self.assertEqual(cards.load_json(os.path.join(bundle, "TEMPLATE.json"))["version"], V8)
        for mine in ("src/bridge.py", "src/hub_rules.py"):
            self.assertEqual(cards.sha256_file(os.path.join(bundle, *mine.split("/"))),
                             cards.sha256_file(os.path.join(hubs_mod.SOURCES[V8], *mine.split("/"))))
        self.assertEqual(hangul_in(bundle), [])
        pol = cards.load_json(os.path.join(bundle, "hub_policy.json"))
        ideas = cards.read_text(os.path.join(REPO, "docs", "ideas", "20261201.md"))
        self.assertTrue(pol["person_words"] and all(stands_in(w, ideas) for w in pol["person_words"]))
        rendered = [w["words"] for w in pol["person_words"] if w["words"].endswith(hubs_mod.RENDERED)]
        self.assertEqual(len(rendered), 4)
        self.assertIn("Yes, as recommended", [w["words"] for w in pol["person_words"]])

    def test_a_policy_word_whose_section_the_record_lacks_is_refused(self):
        tmp = tempfile.mkdtemp(prefix="ma-hub8-words-")
        self.addCleanup(shutil.rmtree, tmp, True)
        ideas = os.path.join(tmp, "20261201.md")
        with open(ideas, "w", encoding="utf-8") as f:
            f.write("## Task 035's four open items, as the seat recommended\n\nYes, as recommended\n")
        with self.assertRaises(ValueError) as e:
            hubs_mod.policy_card("h2-bond-hub", "h2-bond-hub/0001", "seat", "2026-12-01", ideas=ideas)
        self.assertIn("are not in", str(e.exception))


if __name__ == "__main__":
    unittest.main()
