"""The hub template and the builder of a hub bundle (meta_agent/tasks/033; the person, 2026-11-20, 'A hub bundle
(Recommended)', 'Assign freely, carry on my word (Recommended)', 'Ask once per question (Recommended)').

    python -m meta_agent.src.build.hubs --name <hub> --member <agent>/<NNNN> --member <agent>/<NNNN> [...]
                                        --purpose "<what the hub is for, in words>" --lab-profile <id> --seat <seat>
                                        [--build-id NNNN] [--now ISO] [--root meta_agent]
                                        [--ceiling-mode <mode> --ceiling-words "<the person's words naming it>"]
    python -m meta_agent.src.build.hubs needed [--root meta_agent]

The template's source trees live in hub_template_v<N>/ beside this file, one folder per version, as the agent
template's do; `materialize` copies a version to templates/hub@<hash>/, and a build names that folder, which bundle
check B20 reads the bridge's bytes from.

v1  the first hub (tasks/033): CLAUDE.md, README.md, TEMPLATE.json, run-hub and choose-session-level, src/hub.py and a
    copy of contracts/tools/bridge.py as src/bridge.py, question/, assignments/, inbox/, sessions/, failures.jsonl, and
    .claude/settings.json; no tool, gate, envelope or library skill.
v2  (tasks/034) hub-1, hub-2 and hub-3: carry waits for a hand-over a member takes, members lists each member's rows and
    who chose their values, words and round let the person's later words reach a member in the next round of an
    assignment of the agreed list, quoted; src/bridge.py as contracts/tools/bridge.py now is.
v3  (tasks/034) hub-5, hub-6 and hub-7: status reports what is held from the latest result of each assignment alone,
    round takes what it asks from the session's words with no digit, and a round may be the first carry of its list
    item, only the latest round of an item being carried; src/bridge.py unchanged.
v4  (tasks/034) hub-8 and hub-9: release records the person's release of a held entry for some items, quoting their
    words, and status counts a result that quotes values and holds only what the person released as answering those
    items; open refuses every mode that asks nothing and any it does not know; src/bridge.py unchanged.
v5  (tasks/035; the person, 2026-12-01, docs/ideas/20261201.md) the hub decides by itself under hub_policy.json, which
    the build writes from the person's words, quoting them (POLICY_WORDS: words said in English found verbatim in their
    record, and words said in another language in an English rendering marked as one, their section found there, before
    the policy is written): the carry rule's four conditions with hold_and_ask, list tell_and_go, release answered_by_card, and
    ceiling_mode null unless the person's words given to the build name one; the settings deny its edit. The build copies
    contracts/tools/hub_rules.py into src/hub_rules.py beside src/bridge.py, which imports it, and contracts/units.json
    into units.json, the registry hub_rules.py reads beside its folder for a member that carries none of its own; a build of the latest
    refuses a template whose copy is not those bytes, as it does for the bridge. handover carries a hand-over between
    two members on the hub's trigger where the rule holds and holds and asks otherwise; tell and go go ahead with a list
    after telling the person; release --answered-by releases what another card answers, naming and quoting it; open
    refuses a mode above the ceiling and asks the person's words while none is written.
v6  (tasks/035, 'The meta role's four asks, answered') a release, by the person or the hub, is a hub_release card in
    releases/; a stop is the question's next revision with stopped; a ceiling the person names after the build is the
    policy's next revision, v<N>_hub_policy.json, written by `hub.py ceiling` on their words, and the hub and its bridge
    decide under the latest revision; the settings deny every policy revision's edit and releases/'.
v7  (hub-11; tasks/035, 'hub-11, answered') a release by the hub may name the envelope of a hand-over's carry as the
    card that answers an entry waiting on that carry; src/bridge.py and src/hub_rules.py unchanged from v6.
v8  (the person, 2026-12-01: no Korean in the repository's files) src/bridge.py and src/hub_rules.py are contracts/tools'
    as they stand since their docstrings quote the person's words in English, and TEMPLATE.json's note renders them so;
    the script is v7's.

`needed` reads the latest build of each agent in builds/ and groups the agents whose envelope/handovers.json give to or
take from one another: two or more agents of one group work on one question, and since 2026-12-01 a hub is the only
carrier between them ("The hub is the only carrier (Recommended)", rendered in English), so a group with no hub over exactly its latest builds needs one,
built with this builder; `needed` says which, and exits 4 while one does.

A build makes builds/<hub>/<NNNN>/ beside the engine builds of one request: the bundle, its build card, the difference
from the template. members.json names each member by its agent, its build, its folder ../<agent>-<NNNN> (the name a run
gives the bundle, which is where the person places it beside the hub) and the sha256 of its build card. The builder
refuses a member whose bundle is not the digest its build card states, one whose template cannot answer an assignment
(the agent template before v40, which has no results_file), fewer than two members, and two members of one agent.
Its gate is the hub's own: in a temporary folder laid out as the members' folders say, `python src/hub.py members` must
find each member there, holding the build members.json names and able to answer an assignment. The hub computes
nothing, so its scientific gate is not_run. A build of the latest version refuses a template whose src/bridge.py is not
the bytes of contracts/tools/bridge.py; build(template=<version>) builds that version as it was made, with its own copy.
"""
import argparse
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile

from .. import cards

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))          # meta_agent/
REPO = os.path.dirname(ROOT)
SOURCES = {"v1": os.path.join(HERE, "hub_template_v1"), "v2": os.path.join(HERE, "hub_template_v2"),
           "v3": os.path.join(HERE, "hub_template_v3"), "v4": os.path.join(HERE, "hub_template_v4"),
           "v5": os.path.join(HERE, "hub_template_v5"), "v6": os.path.join(HERE, "hub_template_v6"),
           "v7": os.path.join(HERE, "hub_template_v7"), "v8": os.path.join(HERE, "hub_template_v8")}
LATEST = "v8"
BRIDGE = os.path.join(REPO, "contracts", "tools", "bridge.py")
RULES = os.path.join(REPO, "contracts", "tools", "hub_rules.py")
UNITS = os.path.join(REPO, "contracts", "units.json")
IDEAS = os.path.join(REPO, "docs", "ideas", "20261201.md")
# the person's standing words a v5 hub's policy is written from, each with the section of its record it stands in; the
# words the person said in Korean are given in an English rendering marked as one (the person, 2026-12-01: no Korean in
# the repository's files), and only the words said in English are found verbatim in the record
RENDERED = " (rendered in English)"
POLICY_WORDS = [
    ("I want to merge the bridge into the hub agent; I also want the hub to decide by itself, rather than me deciding "
     "directly" + RENDERED, "The bridge folded into the hub, and a hub that decides"),
    ("The hub is the only carrier (Recommended)" + RENDERED, "The bridge folded into the hub, and a hub that decides"),
    ("A fixed rule you set (Recommended)" + RENDERED, "The bridge folded into the hub, and a hub that decides"),
    ("Hold it and ask you (Recommended)" + RENDERED, "The bridge folded into the hub, and a hub that decides"),
    ("Yes, as recommended", "Task 035's four open items, as the seat recommended"),
]
POLICY_SAID_AT = "2026-12-01"
CEILING_MODES = ("plan", "default", "acceptEdits", "auto")
BUILD_ID = re.compile(r"^[0-9]{4}$")
NAME_RE = re.compile(r"^[a-z][a-z0-9-]{1,60}$")
NUM_RE = re.compile(r"(?<![\w./:+-])[-+]?\d+(?:\.\d+)?(?:[eE][-+]?\d+)?(?![\w/:%-])")   # as check 24 and B20 read one


def repo_rel(path):
    """A path as the repository names it: relative to the repository root, or, where no relative path exists (on
    Windows a path on another drive than the repository, such as the temporary folder on C: beside a repository on D:;
    office-15), the absolute path, in either case with forward slashes."""
    try:
        rel = os.path.relpath(path, REPO)
    except ValueError:
        rel = os.path.abspath(path)
    return rel.replace(os.sep, "/")


def template_name(root=None):
    return "hub@" + cards.sha256_tree(root or SOURCES[LATEST]).split(":", 1)[1][:12]


def materialize(templates_root, root=None):
    root = root or SOURCES[LATEST]
    name = template_name(root)
    dest = os.path.join(templates_root, name)
    if not os.path.isdir(dest):
        shutil.copytree(root, dest, ignore=shutil.ignore_patterns("__pycache__", "*.pyc"))
    return name, dest


def member_entry(root, build):
    """{agent, build, folder, build_card_sha256, bundle} for one member build, or ValueError naming why it cannot be one."""
    parts = build.split("/")
    if len(parts) != 2 or not NAME_RE.match(parts[0]) or not BUILD_ID.match(parts[1]):
        raise ValueError("a member is named <agent>/<NNNN>, not %r" % build)
    card_path = os.path.join(root, "builds", parts[0], parts[1], "build.json")
    if not os.path.isfile(card_path):
        raise ValueError("%s has no build card at %s" % (build, repo_rel(card_path)))
    card = cards.load_json(card_path)
    bundle = os.path.join(REPO, *card["bundle_path"].split("/"))
    if not os.path.isdir(bundle):
        bundle = os.path.join(os.path.dirname(card_path), "bundle")
    if cards.sha256_tree(bundle) != card.get("bundle_sha256"):
        raise ValueError("%s: its bundle is not the digest its build card states; a member is a build as it was made" % build)
    t = cards.load_json(os.path.join(bundle, "TEMPLATE.json"))
    if t.get("template") != "agent" or not t.get("results_file"):
        raise ValueError("%s is of template %s %s, which cannot answer an assignment; it needs the agent template v40 or "
                         "later" % (build, t.get("template"), t.get("version")))
    return {"agent": parts[0], "build": build, "folder": "../%s-%s" % (parts[0], parts[1]),
            "build_card_sha256": "sha256:" + cards.sha256_file(card_path), "bundle": bundle, "card": card}


def members_section(entries):
    lines = ["This hub's members, as the build found them:", ""]
    for e in entries:
        lines.append("- `%s`, build `%s`, in the folder `%s` beside this one." % (e["agent"], e["build"], e["folder"]))
    return "\n".join(lines)


def policy_card(name, hub_build, seat, created, ceiling=None, ideas=IDEAS):
    """hub_policy.json of a v5 hub, from the person's words, each found in its record first (verbatim where they were
    said in English, their section where they are a rendering); ceiling is
    (mode, the person's words naming it, the date they said it) or None, the policy's ceiling_mode being null then."""
    text = cards.read_text(ideas) if os.path.isfile(ideas) else ""
    words = []
    for said, section in POLICY_WORDS:
        if ("## " + section) not in text or (not said.endswith(RENDERED) and said not in text):
            raise ValueError("the person's words %r are not in %s under %r; a hub's policy quotes only words the record "
                             "holds" % (said, repo_rel(ideas), section))
        words.append({"words": said, "said_at": POLICY_SAID_AT, "recorded_in": "%s, %s" % (repo_rel(ideas), section)})
    if ceiling is not None:
        mode, said, at = ceiling
        if mode not in CEILING_MODES:
            raise ValueError("a ceiling mode is one of %s, never one that asks nothing; not %r" % (list(CEILING_MODES), mode))
        if not isinstance(said, str) or not said.strip() or not re.match(r"^[0-9]{4}-[0-9]{2}-[0-9]{2}$", str(at)):
            raise ValueError("a ceiling mode is the person's: give their words naming it, verbatim, and the date")
        ceiling = {"mode": mode, "words": said, "said_at": at}
    card = cards.skeleton("hub_policy", "hp-%s-001" % name, "builder", created)
    for k in ("kb_refs", "kb_gaps", "case_refs", "case_gaps", "rid", "assumptions"):
        card.pop(k, None)
    card.update({"note": "what this hub decides by itself, written by its build (%s) from the person's words of %s "
                         "(meta_agent/tasks/035); the hub's settings deny its session an edit of it" % (seat, POLICY_SAID_AT),
                 "hub": {"agent": name, "build": hub_build}, "person_words": words,
                 "carry": {"conditions": ["declared", "registry_unit", "not_held", "not_e6"], "otherwise": "hold_and_ask"},
                 "list": "tell_and_go", "release": "answered_by_card", "ceiling_mode": ceiling})
    return card


def needed(root=ROOT):
    """[{agents, builds, hub, needs_a_hub}] for each group of two or more agents whose latest builds give to or take from
    one another (their envelope/handovers.json): they work on one question, and a hub is the only carrier between
    them. hub is the latest hub build whose members are exactly the group's latest builds, or None."""
    builds = os.path.join(root, "builds")
    latest, hubs = {}, []
    for agent in sorted(os.listdir(builds)) if os.path.isdir(builds) else []:
        ids = sorted(n for n in os.listdir(os.path.join(builds, agent)) if BUILD_ID.match(n))
        if not ids:
            continue
        b = os.path.join(builds, agent, ids[-1], "bundle")
        t = cards.load_json(os.path.join(b, "TEMPLATE.json")) if os.path.isfile(os.path.join(b, "TEMPLATE.json")) else {}
        if t.get("template") == "hub":
            for i in ids:
                mp = os.path.join(builds, agent, i, "bundle", "members.json")
                if os.path.isfile(mp):
                    hubs.append(("%s/%s" % (agent, i), sorted(m["build"] for m in cards.load_json(mp).get("members") or [])))
        elif t.get("template") == "agent":
            latest[agent] = ("%s/%s" % (agent, ids[-1]), b)
    parent = {a: a for a in latest}

    def find(a):
        while parent[a] != a:
            a = parent[a]
        return a
    for agent, (_, b) in latest.items():
        hp = os.path.join(b, "envelope", "handovers.json")
        h = cards.load_json(hp) if os.path.isfile(hp) else {}
        others = [(g.get("to") or {}).get("agent") for g in h.get("gives") or []] + \
                 [t.get("from_agent") for t in h.get("takes") or []]
        for o in others:
            if o in parent and o != agent:
                parent[find(o)] = find(agent)
    groups = {}
    for a in latest:
        groups.setdefault(find(a), []).append(a)
    out = []
    for agents in sorted(sorted(g) for g in groups.values() if len(g) >= 2):
        want = sorted(latest[a][0] for a in agents)
        over = [h for h, ms in hubs if ms == want]
        out.append({"agents": agents, "builds": want, "hub": over[-1] if over else None, "needs_a_hub": not over})
    return out


def gate(bundle, entries):
    """The hub's own gate: lay the hub and copies of its members out as members.json says, and have src/hub.py read them.
    Returns (verdict, what it printed)."""
    tmp = tempfile.mkdtemp(prefix="hub-gate-")
    try:
        hub_dir = os.path.join(tmp, "hub")
        shutil.copytree(bundle, hub_dir)
        for e in entries:
            shutil.copytree(e["bundle"], os.path.normpath(os.path.join(hub_dir, e["folder"])))
        p = subprocess.run([sys.executable, os.path.join("src", "hub.py"), "members"], cwd=hub_dir,
                           stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        out = p.stdout.decode("utf-8", "replace")
        try:
            report = json.loads(out)
        except ValueError:
            return "fail", out + p.stderr.decode("utf-8", "replace")
        ok = p.returncode == 0 and len(report["members"]) == len(entries) and all(
            m.get("there") and m.get("holds_this_build") and m.get("answers_assignments") for m in report["members"])
        return ("pass" if ok else "fail"), out
    finally:
        shutil.rmtree(tmp, True)


def build(name, members, purpose, lab_profile, seat, build_id=None, now=None, root=ROOT, rid=None, template=None,
          ceiling=None):
    """Make builds/<name>/<NNNN>/ and return what was written. Raises ValueError before anything is written.

    template: a version of SOURCES. Left out, the build is of the latest version, and that version's src/bridge.py must
    be the bytes of contracts/tools/bridge.py, so that a new hub carries the bridge as it now is. Named, the version is
    built as it was made, with the bridge its tree carries, which bundle check B20 reads from templates/hub@<hash>/; a
    test of one version names it, and does not depend on the bridge as it now is (the design role's ask
    20261121-design-macbook-20261120-3-3)."""
    if template is not None and template not in SOURCES:
        raise ValueError("no hub template %r; the versions are %s" % (template, sorted(SOURCES)))
    if not NAME_RE.match(name or ""):
        raise ValueError("a hub's name is lower-case words joined by hyphens, not %r" % name)
    if not isinstance(purpose, str) or not purpose.strip():
        raise ValueError("say in words what the hub is for")
    if NUM_RE.search(purpose):
        raise ValueError("the hub's purpose carries a number: a hub's CLAUDE.md holds no number (B20)")
    if len(members or []) < 2:
        raise ValueError("a hub coordinates two members at least")
    entries = [member_entry(root, b) for b in members]
    agents = [e["agent"] for e in entries]
    if len(set(agents)) != len(agents):
        raise ValueError("two members are builds of one agent: %s" % agents)
    if name in agents:
        raise ValueError("the hub's name %s is a member's" % name)
    builds = os.path.join(root, "builds", name)
    have = sorted(n for n in (os.listdir(builds) if os.path.isdir(builds) else []) if BUILD_ID.match(n))
    build_id = build_id or "%04d" % (int(have[-1]) + 1 if have else 1)
    if not BUILD_ID.match(build_id):
        raise ValueError("a build id is four digits, not %r" % build_id)
    out_dir = os.path.join(builds, build_id)
    if os.path.exists(out_dir):
        raise FileExistsError("build exists: %s (a rebuild is a new build id)" % repo_rel(out_dir))
    template_root = SOURCES[template or LATEST]
    current = cards.sha256_file(os.path.join(template_root, "src", "bridge.py")) == cards.sha256_file(BRIDGE)
    if template is None and not current:
        raise ValueError("the template's src/bridge.py is not the bytes of contracts/tools/bridge.py: a new template "
                         "version carries the bridge as it now is")
    t_meta = cards.load_json(os.path.join(template_root, "TEMPLATE.json"))
    with_policy = bool(t_meta.get("policy_file"))
    if with_policy and template is None and \
            cards.sha256_file(os.path.join(template_root, "src", "hub_rules.py")) != cards.sha256_file(RULES):
        raise ValueError("the template's src/hub_rules.py is not the bytes of contracts/tools/hub_rules.py: a new "
                         "template version carries the rules as they now are")
    if ceiling is not None and not with_policy:
        raise ValueError("hub template %s carries no policy, so no ceiling mode" % (template or LATEST))
    created = cards.now_iso(now)
    policy = policy_card(name, "%s/%s" % (name, build_id), seat, created, ceiling) if with_policy else None
    tname, tpath = materialize(os.path.join(root, "templates"), template_root)
    bundle = os.path.join(out_dir, "bundle")
    shutil.copytree(tpath, bundle, ignore=shutil.ignore_patterns("__pycache__", "*.pyc"))
    hub_build = "%s/%s" % (name, build_id)
    fill = {"hub_name": name, "template": tname, "rid": rid or "none: a hub is built over the builds it coordinates",
            "purpose": purpose.strip(), "members_section": members_section(entries)}
    text = cards.read_text(os.path.join(bundle, "CLAUDE.md"))
    for k, v in fill.items():
        text = text.replace("{{%s}}" % k, v)
    if "{{" in text:
        raise ValueError("CLAUDE.md keeps a placeholder after the fill")
    cards.write_text(os.path.join(bundle, "CLAUDE.md"), text)
    mcard = cards.skeleton("hub_members", "members-%s" % name, seat, created)
    for k in ("kb_refs", "kb_gaps", "case_refs", "case_gaps", "rid"):
        mcard.pop(k, None)
    mcard.update({"hub": {"agent": name, "build": hub_build},
                  "members": [{k: e[k] for k in ("agent", "build", "folder", "build_card_sha256")} for e in entries]})
    cards.write_json(os.path.join(bundle, "members.json"), mcard)
    if policy:
        cards.write_json(os.path.join(bundle, "hub_policy.json"), policy)
        # src/hub_rules.py reads a receiver's envelope/units.json, else the registry beside its own folder, which in the
        # repository is contracts/units.json and in a hub is units.json at its root: the registry as it is at the build
        shutil.copyfile(UNITS, os.path.join(bundle, "units.json"))
    verdict, printed = gate(bundle, entries)
    diff = ["# diff from template", "# template: %s" % tname, ""]
    t_files, b_files = set(cards.tree_files(tpath)), set(cards.tree_files(bundle))
    diff += ["added     %s" % r for r in sorted(b_files - t_files)]
    diff += ["removed   %s" % r for r in sorted(t_files - b_files)]
    diff += ["modified  %s" % r for r in sorted(t_files & b_files)
             if cards.sha256_file(os.path.join(tpath, r)) != cards.sha256_file(os.path.join(bundle, r))]
    cards.write_text(os.path.join(out_dir, "diff_from_template.txt"), "\n".join(diff) + "\n")
    parent = None
    if have:
        parent = cards.load_json(os.path.join(builds, have[-1], "build.json"))["id"]
    bcard = cards.skeleton("build", "build-%s-%s" % (name, build_id), seat, created)
    if rid:
        bcard["rid"] = rid
    bcard.update({"spec_ref": mcard["id"], "lab_profile_ref": lab_profile, "template_version": tname,
                  "diff_from_template": "diff_from_template.txt",
                  "bundle_path": repo_rel(bundle),
                  "bundle_sha256": cards.sha256_tree(bundle), "held": [],
                  "gate_verdict": {"interface": verdict, "scientific": "not_run", "validation_report_ref": None},
                  "lineage": {"parent_build": parent, "candidate_of": 1, "k": 1}, "landed_at": None,
                  "note": "a hub over %s (template %s); its specification is members.json, the card %s, and its gate is "
                          "src/hub.py members in a folder laid out as members.json says, which found every member there, "
                          "holding its build and able to answer an assignment: %s; the hub computes nothing, so its "
                          "scientific gate is not_run; the bridge copied as src/bridge.py is %s, the bytes of "
                          "%s; hand-over (landed_at) is the person's" % (
                              ", ".join(e["build"] for e in entries), tname, mcard["id"], verdict,
                              "sha256:" + cards.sha256_file(os.path.join(bundle, "src", "bridge.py")),
                              "contracts/tools/bridge.py" if current else
                              "the template's src/bridge.py, which contracts/tools/bridge.py no longer is")
                  + ("; hub_policy.json, the card %s, is written from the person's words of %s, its list %s, its release "
                     "%s and its ceiling mode %s; units.json is contracts/units.json as it was at the build, %s, the "
                     "registry src/hub_rules.py converts through for a member that carries none of its own" % (
                         policy["id"], POLICY_SAID_AT, policy["list"], policy["release"],
                         (policy["ceiling_mode"] or {}).get("mode") or "not written",
                         "sha256:" + cards.sha256_file(UNITS))
                     if policy else "")})
    cards.write_json(os.path.join(out_dir, "build.json"), bcard)
    return {"build": hub_build, "dir": repo_rel(out_dir), "template": tname, "gate": verdict,
            "policy": policy["id"] if policy else None,
            "gate_printed": printed, "members": [{k: e[k] for k in ("agent", "build", "folder", "build_card_sha256")}
                                                 for e in entries]}


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    if argv and argv[0] == "needed":
        np_ = argparse.ArgumentParser(prog="hubs needed")
        np_.add_argument("--root", default=ROOT)
        groups = needed(np_.parse_args(argv[1:]).root)
        print(json.dumps({"groups": groups}, indent=2, ensure_ascii=False))
        return 4 if any(g["needs_a_hub"] for g in groups) else 0
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--name", required=True)
    ap.add_argument("--member", action="append", required=True, metavar="AGENT/NNNN")
    ap.add_argument("--purpose", required=True)
    ap.add_argument("--lab-profile", required=True)
    ap.add_argument("--seat", required=True)
    ap.add_argument("--rid")
    ap.add_argument("--build-id")
    ap.add_argument("--now")
    ap.add_argument("--root", default=ROOT)
    ap.add_argument("--ceiling-mode", help="the widest mode the person named for this hub's member sessions")
    ap.add_argument("--ceiling-words", help="the person's words naming it, verbatim")
    ap.add_argument("--ceiling-said-at", help="the date they said it, YYYY-MM-DD")
    a = ap.parse_args(argv)
    ceiling = (a.ceiling_mode, a.ceiling_words, a.ceiling_said_at) if a.ceiling_mode else None
    try:
        out = build(a.name, a.member, a.purpose, a.lab_profile, a.seat, a.build_id, a.now, a.root, a.rid,
                    ceiling=ceiling)
    except (ValueError, FileExistsError) as e:
        print("refused  %s" % e)
        return 3
    print(json.dumps({k: v for k, v in out.items() if k != "gate_printed"}, indent=2, ensure_ascii=False))
    return 0 if out["gate"] == "pass" else 4


if __name__ == "__main__":
    sys.exit(main())
