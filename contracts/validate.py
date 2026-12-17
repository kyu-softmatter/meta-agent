#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""contracts/validate.py -- the deterministic validator (plan.md 8).

Usage
  python contracts/validate.py [TREE] [--checks 1,2,...] [--strict] [--quiet]
  python contracts/validate.py --staged                 # pre-commit: judges the tree the commit would make (the
                                                        # index, exported and judged by its own contracts) and
                                                        # adds checks 6, 7, 20 and 21 on the index's paths;
                                                        # in a merge, on the paths that equal no parent's
  python contracts/validate.py --commit-range A..B      # checks 6 and 7 over commits
  python contracts/validate.py --expect-fail            # every fixture under contracts/examples/rejected/ must be refused
  python contracts/validate.py --bundle PATH            # the B checks on one built bundle

M0 implements checks 1, 2, 3, 6, 7, 11, 15, 16 and 17; M1 adds B1-B9 on bundles (plan.md 8), run on
every bundle a build card points at; tasks/003 adds 18 on wiki pages (every folder named wiki/),
and tasks/004 its graph.html.
Check numbers are fixed and never reused.
Every number printed here is read off this run. The verdict line names the judged tree.
UNDECIDED and PENDING are not passes: --strict counts PENDING as failure.

Requires jsonschema (Anaconda ships it). Without it the script re-executes itself through
`uv run --offline --no-project --with jsonschema` when uv is present, and otherwise refuses to judge.
Imported by another program, it never re-executes itself: it raises ImportError (office-5).
"""
import argparse
import datetime
import json
import os
import re
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
GATE_ENV = "META_AGENT_GATE_GIT_REPO"      # set by --staged for its own re-run from the exported index
GIT_REPO = os.environ.get(GATE_ENV) or REPO  # where git is asked; differs from REPO only in that re-run
EXPORTED = bool(os.environ.get(GATE_ENV))
SCHEMAS = os.path.join(HERE, "schemas")
REJECTED = os.path.join(HERE, "examples", "rejected")
IMPLEMENTED = [1, 2, 3, 4, 5, 6, 7, 8, 11, 12, 15, 16, 17, 18, 19, 20, 21, 22, 24, 25, 26, 27, 28]
SKIP_DIRS = {".git", ".agent", ".venv", ".pixi", "node_modules", "__pycache__"}

def judge_the_commits_tree(argv):
    """--staged: export the index git has built for the commit and run the validator from that copy.

    The person's decision of 2026-11-09 (docs/ideas/20261109.md): at commit time the gate judges the tree the
    commit would make. The cards, the schemas, the seat table and this file itself are then the commit's own,
    so what another seat has lying unfinished in the working copy neither stops nor bends the judgement; git
    is still asked in the real repository. Every check runs; CI judges each pushed tree in full.
    """
    import shutil
    import tempfile
    tmp = tempfile.mkdtemp(prefix="meta-agent-gate-")
    try:
        p = subprocess.run(["git", "checkout-index", "--all", "--prefix=" + tmp.replace(os.sep, "/") + "/"],
                           cwd=REPO, capture_output=True, text=True, encoding="utf-8", errors="replace")
        script = os.path.join(tmp, "contracts", "validate.py")
        if p.returncode != 0 or not os.path.exists(script):
            sys.stderr.write("validate.py: the index could not be exported or holds no contracts/validate.py; "
                             "refusing to judge. %s\n" % p.stderr.strip())
            return 2
        with open(script, "r", encoding="utf-8") as f:
            knows = GATE_ENV in f.read()
        if not knows:   # the commit's validator predates this rule: judge as it did, from here
            return None
        env = dict(os.environ, PYTHONUTF8="1", PYTHONDONTWRITEBYTECODE="1")
        env[GATE_ENV] = REPO
        return subprocess.call([sys.executable, script] + list(argv), env=env)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


# Before anything else of this copy is loaded: at commit time the judging is handed to the commit's own copy,
# so that a tool or a schema another seat is in the middle of editing here cannot break or bend it.
if __name__ == "__main__" and "--staged" in sys.argv[1:] and not EXPORTED \
        and "--expect-fail" not in sys.argv[1:] and "--bundle" not in sys.argv[1:]:
    _rc = judge_the_commits_tree(sys.argv[1:])
    if _rc is not None:
        sys.exit(_rc)

sys.path.insert(0, os.path.join(HERE, "tools"))
import seats as seat_rules  # noqa: E402  (contracts/tools/seats.py: names, role rows, the self-registration rule)
import tasks as task_rules  # noqa: E402  (contracts/tools/tasks.py: the task index and claims)
import notes as note_rules  # noqa: E402  (contracts/tools/notes.py: notes between seats)
import cases as case_rules  # noqa: E402  (contracts/tools/cases.py: condition tags, store indexes, references)
import skills as skill_rules  # noqa: E402  (contracts/tools/skills.py: what a skill is; its source read, its cases run)
import session_skills as session_skill_rules  # noqa: E402  (contracts/tools/session_skills.py: a procedure a session loads)
import sheets as sheet_rules  # noqa: E402  (contracts/tools/sheets.py: a sheet's bounds recomputed, its safety rows)
import tool_contracts as tool_contract_rules  # noqa: E402  (contracts/tools/tool_contracts.py: a contract's required names)
import units as unit_rules  # noqa: E402  (contracts/tools/units.py: a factor between two registered units)
import hub_rules  # noqa: E402  (contracts/tools/hub_rules.py: what a hub decides by itself under the person's policy)
import hub_records  # noqa: E402  (contracts/tools/hub_records.py: a hub's later records, as check 25 reads them)

try:
    import jsonschema
    from jsonschema import Draft202012Validator
except ImportError:  # pragma: no cover - environment dependent
    if __name__ != "__main__":
        # imported by another program (the intake, the Designer): relaunching would run the gate with that
        # program's arguments (office-5), so the importer is told and decides
        raise ImportError("contracts/validate.py needs jsonschema, which this Python cannot import; run the importing "
                          "program with a Python that has it (uv run --with jsonschema ...)")
    if os.environ.get("META_AGENT_VALIDATE_REEXEC") != "1":
        import shutil
        uv = shutil.which("uv")
        if uv:
            env = dict(os.environ, META_AGENT_VALIDATE_REEXEC="1", PYTHONUTF8="1")
            cmd = [uv, "run", "--offline", "--no-project", "--python", "3.12", "--with", "jsonschema",
                   "python", os.path.abspath(__file__)] + sys.argv[1:]
            sys.exit(subprocess.call(cmd, env=env))
    sys.stderr.write("validate.py: jsonschema is not importable and uv is not available; refusing to judge\n")
    sys.exit(2)


# ----------------------------------------------------------------------------
# small helpers
# ----------------------------------------------------------------------------
def load_json(path):
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def rel(path, tree):
    try:
        return os.path.relpath(path, tree).replace(os.sep, "/")
    except ValueError:
        return path.replace(os.sep, "/")


class Report:
    def __init__(self, quiet=False):
        self.fails = []     # (check, path, message)
        self.pendings = []  # (check, path, message)
        self.quiet = quiet
        self.ran = set()

    def fail(self, check, path, message):
        self.fails.append((check, path, message))
        if not self.quiet:
            print("FAIL    check %-3s %s: %s" % (check, path, message))

    def pending(self, check, path, message):
        self.pendings.append((check, path, message))
        if not self.quiet:
            print("PENDING check %-3s %s: %s" % (check, path, message))

    def failed_checks(self):
        return sorted({c for c, _, _ in self.fails}, key=check_key)


class Contracts:
    """Everything the checks read from contracts/."""

    def __init__(self):
        self.schemas = {}
        for name in sorted(os.listdir(SCHEMAS)):
            if name.endswith(".schema.json"):
                s = load_json(os.path.join(SCHEMAS, name))
                self.schemas[name[:-len(".schema.json")]] = s
        self.store = {s["$id"]: s for s in self.schemas.values()}
        self.units = load_json(os.path.join(HERE, "units.json"))["units"]
        self.grades = load_json(os.path.join(HERE, "grades.json"))
        self.kinds = load_json(os.path.join(HERE, "claim_kinds.json"))
        self.records = load_json(os.path.join(HERE, "records.json"))
        self.seats = load_json(os.path.join(HERE, "seats.json"))
        self.skill_kinds = load_json(os.path.join(HERE, "skill_kinds.json"))
        classes = load_json(os.path.join(HERE, "case_classes.json")).get("classes", {})
        self.case_classes = set(classes) if isinstance(classes, dict) else {x.get("id") for x in classes if isinstance(x, dict)}
        self.registry = {}
        for kind in ("engines", "instruments", "methods"):
            listed = load_json(os.path.join(HERE, "registry", kind + ".json")).get(kind, [])
            self.registry[kind] = {x.get("id") for x in listed if isinstance(x, dict)}
        self._validators = {}
        self.grade_table = {}
        for rule in self.grades["rules"]:
            for vk in rule["value_kinds"]:
                self.grade_table[(rule["source_kind"], vk)] = rule["grade"]

    def validator(self, name):
        if name not in self._validators:
            schema = self.schemas[name]
            try:
                from referencing import Registry, Resource  # jsonschema >= 4.18
                from referencing.jsonschema import DRAFT202012
                registry = Registry().with_resources(
                    [(uri, Resource.from_contents(s, default_specification=DRAFT202012))
                     for uri, s in self.store.items()])
                v = Draft202012Validator(schema, registry=registry)
            except ImportError:
                resolver = jsonschema.RefResolver(base_uri=schema["$id"], referrer=schema, store=self.store)
                v = Draft202012Validator(schema, resolver=resolver)
            self._validators[name] = v
        return self._validators[name]

    def derive_grade(self, source, value_kind):
        if not isinstance(source, str) or ":" not in source:
            return None, "source is not <kind>:<locator>"
        kind = source.split(":", 1)[0]
        known = {r["source_kind"] for r in self.grades["rules"]}
        if kind not in known:
            return None, "unregistered source kind %r" % kind
        g = self.grade_table.get((kind, value_kind))
        if g is None:
            return None, "no grade rule for (%s, %s)" % (kind, value_kind)
        return g, None


# ----------------------------------------------------------------------------
# tree scan
# ----------------------------------------------------------------------------
def scan(tree, report, include_rejected=False):
    """Return [(path, card_dict)] for every JSON with a card/artifact key, and the md files per folder."""
    cards = []
    md_by_dir = {}
    for root, dirs, files in os.walk(tree):
        dirs[:] = sorted(d for d in dirs if d not in SKIP_DIRS)
        if not include_rejected and os.path.abspath(root).startswith(os.path.abspath(REJECTED)):
            dirs[:] = []
            continue
        if os.path.abspath(root) == os.path.abspath(SCHEMAS):
            continue
        for name in sorted(files):
            path = os.path.join(root, name)
            if name.endswith(".json"):
                try:
                    data = load_json(path)
                except (ValueError, UnicodeDecodeError) as e:
                    r = rel(path, tree)
                    if r.startswith("contracts/examples/") or r.startswith("meta_agent/") or tree != REPO:
                        report.fail(1, r, "malformed JSON: %s" % e)
                    continue
                if isinstance(data, dict) and (isinstance(data.get("card"), str) or isinstance(data.get("artifact"), str)):
                    cards.append((path, data))
            elif name.endswith(".md"):
                md_by_dir.setdefault(root, []).append(path)
    return cards, md_by_dir


def card_name(data):
    return data.get("card") if isinstance(data.get("card"), str) else data.get("artifact")


# ----------------------------------------------------------------------------
# check 1: schema by the card field
# ----------------------------------------------------------------------------
def check1(cards, c, report, tree):
    for path, data in cards:
        r = rel(path, tree)
        name = card_name(data)
        if name not in c.schemas:
            report.fail(1, r, "unknown card %r: no contracts/schemas/%s.schema.json" % (name, name))
            continue
        errors = sorted(c.validator(name).iter_errors(data), key=lambda e: list(e.absolute_path))
        for e in errors[:5]:
            loc = "$" + "".join("[%r]" % p if isinstance(p, int) else "." + str(p) for p in e.absolute_path)
            report.fail(1, r, "%s: %s" % (loc, e.message[:200]))
        if len(errors) > 5:
            report.fail(1, r, "... %d more schema errors" % (len(errors) - 5))


# ----------------------------------------------------------------------------
# check 2: numbers
# ----------------------------------------------------------------------------
def number_entries(data):
    """Yield (locus, entry) for numbers[] and parameter_sheet rows with a value."""
    for i, n in enumerate(data.get("numbers") or []):
        yield "numbers[%d]" % i, n
    if data.get("card") == "parameter_sheet":
        for i, row in enumerate(data.get("rows") or []):
            if isinstance(row, dict) and row.get("value") is not None:
                yield "rows[%d]" % i, row


def check2(cards, c, report, tree):
    forbidden_g = set(c.grades.get("forbidden_grades", []))
    forbidden_vk = set(c.grades.get("forbidden_value_kinds", []))
    for path, data in cards:
        r = rel(path, tree)
        for locus, n in number_entries(data):
            if not isinstance(n, dict):
                report.fail(2, r, "%s: not an object" % locus)
                continue
            missing = [k for k in ("name", "value", "unit", "source", "grade", "value_kind") if k not in n]
            if missing:
                report.fail(2, r, "%s: missing %s" % (locus, ", ".join(missing)))
                continue
            label = "%s (%s)" % (locus, n.get("name"))
            if not isinstance(n["value"], (int, float)) or isinstance(n["value"], bool):
                report.fail(2, r, "%s: value is not a number" % label)
            if n["unit"] not in c.units:
                report.fail(2, r, "%s: unit %r is not in contracts/units.json" % (label, n["unit"]))
            if n["value_kind"] in forbidden_vk:
                report.fail(2, r, "%s: value_kind %r enters no card" % (label, n["value_kind"]))
                continue
            if n["grade"] in forbidden_g:
                report.fail(2, r, "%s: grade %s enters no card" % (label, n["grade"]))
                continue
            derived, why = c.derive_grade(n["source"], n["value_kind"])
            if derived is not None and data.get("card") == "parameter_sheet" and isinstance(n.get("basis"), dict) \
                    and str(n["source"]).startswith(("computed:", "correlation:")):
                # a computed number is never better than its worst input (plan.md 14-12, grades.json with_basis)
                derived = sheet_rules.computed_grade(data, n["basis"]) or derived
            if derived is None:
                report.fail(2, r, "%s: %s" % (label, why))
            elif derived != n["grade"]:
                report.fail(2, r, "%s: grade %s stated, %s derived from (%s, %s)" % (
                    label, n["grade"], derived, str(n["source"]).split(":", 1)[0], n["value_kind"]))
            if isinstance(n["source"], str) and n["source"].startswith("calibration:") and not n.get("expires"):
                report.fail(2, r, "%s: a calibration number needs expires" % label)
        check2_series(data, c, report, r, forbidden_g, forbidden_vk)


def check2_series(data, c, report, r, forbidden_g, forbidden_vk):
    """A series is judged as a number is (tasks/034, rheo-4): every part's unit is in contracts/units.json, every
    point holds one number per part, and its grade is the one derived from (source, value_kind)."""
    for i, s in enumerate(data.get("series") or []):
        if not isinstance(s, dict):
            report.fail(2, r, "series[%d]: not an object" % i)
            continue
        missing = [k for k in ("name", "parts", "points", "source", "grade", "value_kind") if k not in s]
        if missing:
            report.fail(2, r, "series[%d]: missing %s" % (i, ", ".join(missing)))
            continue
        label = "series[%d] (%s)" % (i, s.get("name"))
        parts = s["parts"] if isinstance(s["parts"], list) else []
        if not parts:
            report.fail(2, r, "%s: no parts" % label)
        for j, p in enumerate(parts):
            unit = p.get("unit") if isinstance(p, dict) else None
            if unit not in c.units:
                report.fail(2, r, "%s: part %d's unit %r is not in contracts/units.json" % (label, j, unit))
        points = s["points"] if isinstance(s["points"], list) else []
        if not points:
            report.fail(2, r, "%s: no points" % label)
        for k, pt in enumerate(points):
            if not isinstance(pt, list) or len(pt) != len(parts) \
                    or any(not isinstance(v, (int, float)) or isinstance(v, bool) for v in pt):
                report.fail(2, r, "%s: point %d is not %d numbers, one per part" % (label, k, len(parts)))
                break
        if s["value_kind"] in forbidden_vk:
            report.fail(2, r, "%s: value_kind %r enters no card" % (label, s["value_kind"]))
            continue
        if s["grade"] in forbidden_g:
            report.fail(2, r, "%s: grade %s enters no card" % (label, s["grade"]))
            continue
        derived, why = c.derive_grade(s["source"], s["value_kind"])
        if derived is None:
            report.fail(2, r, "%s: %s" % (label, why))
        elif derived != s["grade"]:
            report.fail(2, r, "%s: grade %s stated, %s derived from (%s, %s)" % (
                label, s["grade"], derived, str(s["source"]).split(":", 1)[0], s["value_kind"]))


# ----------------------------------------------------------------------------
# check 3: every number in an md file exists in a card of the same folder
# ----------------------------------------------------------------------------
NUM_RE = re.compile(r"(?<![\w./:+@-])[-+]?\d+(?:\.\d+)?(?:[eE][-+]?\d+)?(?![\w/:%-]|\.\d)")   # 7.2.2, a version, and name@digits, a template's name (dftmd-15), are identifiers
STRIP_RES = [
    re.compile(r"https?://\S+"),
    re.compile(r"^\s{0,3}#+\s+[\d.]+\s", re.M),                 # numbered headings
    re.compile(r"^\s*\d+\.\s", re.M),                           # ordered list markers
    re.compile(r"\b(?:check|checks|step|steps|group|question|rule|rules|section|rev|revision|version|versions|item|k|N)\s*=?\s*\d+(?:\.\d+)*", re.I),
    re.compile(r"[§#]\s*\d+(?:\.\d+)*"),
    re.compile(r"\bv\d+(?:\.\d+)*"),
    re.compile(r"\bversions?\b[\s:=|*`]*\d+(?:\.\d+)*`?", re.I),   # a version after the word and markup: | version | 2025.2 | (gmx-17)
]


def json_numbers(obj, out):
    if isinstance(obj, bool):
        return
    if isinstance(obj, (int, float)):
        out.add(float(obj))
    elif isinstance(obj, dict):
        for v in obj.values():
            json_numbers(v, out)
    elif isinstance(obj, list):
        for v in obj:
            json_numbers(v, out)


def locus_numbers(obj, out, inside=False):
    """The numerals in a card's `locus` and `loci`: a section, a page or a cell of a source. A page that shows
    where a claim was read shows them, and a place is not a quantity."""
    if isinstance(obj, str):
        if inside:
            for m in NUM_RE.finditer(obj):
                try:
                    out.add(float(m.group(0)))
                except ValueError:
                    pass
    elif isinstance(obj, dict):
        for k, v in obj.items():
            locus_numbers(v, out, inside or k in ("locus", "loci"))
    elif isinstance(obj, list):
        for v in obj:
            locus_numbers(v, out, inside)


def check3(cards, md_by_dir, report, tree):
    by_dir = {}
    for path, data in cards:
        by_dir.setdefault(os.path.dirname(path), []).append(data)
    for d, mds in sorted(md_by_dir.items()):
        if d not in by_dir:
            continue
        available = set()
        for data in by_dir[d]:
            json_numbers(data, available)
            locus_numbers(data, available)
        for md in mds:
            text = open(md, "r", encoding="utf-8").read()
            for s in STRIP_RES:
                text = s.sub(" ", text)
            for m in NUM_RE.finditer(text):
                tok = m.group(0)
                try:
                    val = float(tok)
                except ValueError:
                    continue
                if val not in available:
                    report.fail(3, rel(md, tree), "number %s is in no card of this folder" % tok)


# ----------------------------------------------------------------------------
# check 4: a safety-relevant row has no value but a person's
# check 19: a sheet's bounds and computed rows are what their skills give; nothing applicable is left out
# ----------------------------------------------------------------------------
def check4(cards, c, report, tree):
    for path, data in cards:
        if data.get("card") == "parameter_sheet":
            for msg in sheet_rules.check4(data):
                report.fail(4, rel(path, tree), msg)


def check19(cards, c, report, tree):
    for path, data in cards:
        if data.get("card") == "parameter_sheet":
            for msg in sheet_rules.check19(data, path, tree):
                report.fail(19, rel(path, tree), msg)


# ----------------------------------------------------------------------------
# check 5: references resolve in the store's index; a gap names where it looked
# ----------------------------------------------------------------------------
MATERIAL_ID_RE = re.compile(r"\bmat-\d{8}-\d{3}\b")


def material_ids(obj):
    """Every material id (mat-YYYYMMDD-NNN) a card names, at any depth (tasks/016, run 20261117-3)."""
    if isinstance(obj, dict):
        for v in obj.values():
            yield from material_ids(v)
    elif isinstance(obj, list):
        for v in obj:
            yield from material_ids(v)
    elif isinstance(obj, str):
        yield from MATERIAL_ID_RE.findall(obj)


def superseded(path, c):
    """A card file is superseded when the next revision of its name stands beside it (v<N+1>_<name>)."""
    base = os.path.basename(path)
    m = re.match(c.records["revision_prefix_regex"], base)
    n, stem = (int(m.group(1)), m.group(2)) if m else (1, base)
    return os.path.exists(os.path.join(os.path.dirname(path), "v%d_%s" % (n + 1, stem)))


def check5(cards, c, report, tree):
    judged = {}

    def index_problem(store):
        if store not in judged:
            judged[store] = case_rules.index_problem(store)
        return judged[store]

    for path, data in cards:
        r = rel(path, tree)
        for key, spec in sorted(case_rules.STORES.items()):
            refs = data.get(key)
            if not (isinstance(refs, list) and refs):
                continue
            store = case_rules.store_for(path, tree, spec["dir"])
            if store is None:
                report.fail(5, r, "%s cites %d item(s) and no %s/ store is at or above the card" % (key, len(refs), spec["dir"]))
                continue
            problem = index_problem(store)
            if problem:
                report.fail(5, r, "%s cannot be resolved: %s: %s" % (key, rel(store, tree), problem))
                continue
            for ref in refs:
                problem = case_rules.ref_problem(ref if isinstance(ref, dict) else {}, store, spec)
                if problem:
                    report.fail(5, r, "%s: %s" % (key, problem))
        for key in case_rules.GAPS:
            for i, gap in enumerate(data.get(key) or []):
                searched = gap.get("searched") if isinstance(gap, dict) else None
                if not (isinstance(searched, list) and any(isinstance(x, str) and x.strip() for x in searched)):
                    report.fail(5, r, "%s[%d] names nowhere it searched" % (key, i))
    # a material id is a reference too: in the newest revision of a card it names a material card of the tree
    materials = {data.get("id") for _, data in cards if card_name(data) == "material"}
    for path, data in cards:
        if card_name(data) == "material" or superseded(path, c):
            continue
        for mid in sorted(set(material_ids(data))):
            if mid not in materials:
                report.fail(5, rel(path, tree), "names the material %s, which no material card of the tree carries" % mid)
    # an index that exists is what its cards give, cited or not
    for path, data in cards:
        for spec in case_rules.STORES.values():
            if card_name(data) != spec["card"]:
                continue
            store = case_rules.store_for(path, tree, spec["dir"])
            if store and store not in judged and os.path.isfile(os.path.join(store, "index.json")):
                problem = index_problem(store)
                if problem:
                    report.fail(5, rel(os.path.join(store, "index.json"), tree), problem)


# ----------------------------------------------------------------------------
# check 8: cases
# ----------------------------------------------------------------------------
CAPPED_GRADES = ("E3", "E4", "E5")


def check8(cards, c, report, tree):
    # The newest revision of each case in its store: an earlier one is a record and is judged as it was written.
    newest = {}
    for path, data in cards:
        if card_name(data) == "case":
            key = (os.path.dirname(path), data.get("id"))
            rev = data.get("revision") if isinstance(data.get("revision"), int) else 1
            newest[key] = max(newest.get(key, rev), rev)
    for path, data in cards:
        if card_name(data) != "case":
            continue
        r = rel(path, tree)
        this_sig = data.get("signature") if isinstance(data.get("signature"), dict) else {}
        this_rev = data.get("revision") if isinstance(data.get("revision"), int) else 1
        if this_rev == newest[(os.path.dirname(path), data.get("id"))]:
            # recall meets an engine, an instrument and a method by equality, so a case names each by its registry id
            for field, kind in (("engine", "engines"), ("instrument", "instruments")):
                v = this_sig.get(field)
                if isinstance(v, str) and v and v not in c.registry[kind]:
                    report.fail(8, r, "signature.%s %r is not an id of contracts/registry/%s.json" % (field, v, kind))
            for v in this_sig.get("methods") or []:
                if v not in c.registry["methods"]:
                    report.fail(8, r, "signature.methods names %r, which is not an id of contracts/registry/methods.json" % (v,))
        for key in ("falsification", "cue", "lesson"):
            if not (isinstance(data.get(key), str) and data[key].strip()):
                report.fail(8, r, "%s is empty" % key)
        if not isinstance(data.get("count"), dict):
            report.fail(8, r, "no count")
        cls = data.get("cause_class")
        if cls not in c.case_classes:
            report.fail(8, r, "cause_class %r is not in contracts/case_classes.json" % (cls,))
        sig = data.get("signature") if isinstance(data.get("signature"), dict) else {}
        if "cause_class" in sig and sig["cause_class"] != cls:
            report.fail(8, r, "signature.cause_class %r is not the card's %r" % (sig["cause_class"], cls))
        if data.get("cause_status") == "confirmed":
            kinds = {e.get("kind") for e in data.get("evidence") or [] if isinstance(e, dict)}
            if not kinds & {"run", "commit"}:
                report.fail(8, r, "cause_status confirmed without run or commit evidence")
        for tag in sig.get("condition_tags") or []:
            parsed = case_rules.parse_tag(tag)
            if parsed is None:
                report.fail(8, r, "condition tag %r is not name, name:value or name:lo..hi" % (tag,))
            elif parsed[1] == "reversed":
                report.fail(8, r, "condition tag %r: the range runs from its lower to its upper end" % (tag,))
        if isinstance(data.get("source_repo_commit"), str) and data["source_repo_commit"].strip() \
                and data.get("grade") not in CAPPED_GRADES:
            report.fail(8, r, "a case from a prior repository (source_repo_commit) is graded E3 or worse; this one says %s" % data.get("grade"))


# ----------------------------------------------------------------------------
# check 6: commit paths inside the committer seat's boundary
# ----------------------------------------------------------------------------
def path_in(entry, path):
    if entry == "*":
        return "/" not in path
    if entry.endswith("/"):
        return path.startswith(entry)
    return path == entry


def seat_for(c, email):
    for s in c.seats["seats"]:
        if s.get("committer_email") == email:
            return s
    return None


def check6_changes(c, report, email, changes, label, report_only=False, old_new=None, day=None):
    # A session adding its own entry to seats.json (the person's standing rule of 2026-11-09): judged by the
    # rule, against the table as it was before the commit, and only as a commit of its own.
    touched = [st for st, path in changes if path == seat_rules.SEATS_REL and st[:1] == "M"]
    if old_new is not None and touched:
        old, new = old_new(seat_rules.SEATS_REL)
        candidate, problems = seat_rules.self_registration(old, new, email, day)
        if candidate:
            if len(changes) > 1:
                problems = problems + ["a self-registration is its own commit, before any other work; this one "
                                       "also touches %s" % ", ".join(p for _, p in changes if p != seat_rules.SEATS_REL)]
            for msg in problems:
                if report_only:
                    report.pending(6, label, "self-registration: %s (at or before enforced_from, reported only)" % msg)
                else:
                    report.fail(6, label, "self-registration: " + msg)
            return
    seat = seat_for(c, email)
    if seat is None:
        mode = c.seats.get("unknown_committer", "report")
        msg = "committer %s is not a registered seat" % email
        if mode == "refuse" and not report_only:
            report.fail(6, label, msg)
        else:
            report.pending(6, label, msg)
        return
    for status, path in changes:
        inside = any(path_in(p, path) for p in seat.get("paths", [])) and \
            not any(path_in(x, path) for x in seat.get("excludes", []))
        if not inside:
            msg = "%s %s is outside seat %s" % (status, path, seat["seat"])
            if report_only:
                report.pending(6, label, msg + " (at or before enforced_from, reported only)")
            else:
                report.fail(6, label, msg)


def check6_table(seats, report, label):
    """Every seat is what its name says and owns exactly its role's row."""
    for msg in seat_rules.table_problems(seats):
        report.fail(6, label, msg)


# ----------------------------------------------------------------------------
# check 7: append-only records, revisions v<N>_
# ----------------------------------------------------------------------------
def rev_match(c, basename):
    m = re.match(c.records["revision_prefix_regex"], basename)
    return (int(m.group(1)), m.group(2)) if m else (None, None)


def check7_static(cards, c, report, tree):
    for path, data in cards:
        r = rel(path, tree)
        base = os.path.basename(path)
        n, rest = rev_match(c, base)
        revision = data.get("revision")
        if n is None:
            if isinstance(revision, int) and revision > 1:
                report.fail(7, r, "revision %d in a file without the v%d_ prefix" % (revision, revision))
            continue
        if revision != n:
            report.fail(7, r, "file says v%d_ and the card says revision %r" % (n, revision))
        if n < 2:
            report.fail(7, r, "v1_ is not a revision name; the first file carries no prefix")
            continue
        prev = ("v%d_%s" % (n - 1, rest)) if n > 2 else rest
        if not os.path.exists(os.path.join(os.path.dirname(path), prev)):
            report.fail(7, r, "predecessor %s is missing from the same folder" % prev)


def is_record_path(c, path):
    rec = c.records
    base = os.path.basename(path)
    if base in rec.get("mutable_names_within_roots", []):
        return False
    if any(path.startswith(d) for d in rec.get("mutable_dirs_within_roots", [])):
        return False
    return any(path.startswith(root) for root in rec["append_only_roots"])


def is_jsonl_log(c, path):
    if path in c.records.get("append_only_jsonl", []):
        return True
    return path.endswith("failures.jsonl") and path.startswith("meta_agent/requests/")


def log_merge_problem(base, parents, new):
    """A log a merge leaves: the merge base's content is its prefix, and the lines each parent appended after
    the base stand in it in that parent's order and as that parent wrote them (others may stand between
    them). None when it holds."""
    base = base or ""
    if not new.startswith(base):
        return "the merge base's content is not a prefix of the merged content"
    tail = new[len(base):].splitlines()
    for i, text in enumerate(parents):
        if text is None:
            continue
        if not text.startswith(base):
            return "parent %d's content does not grow from the merge base's" % (i + 1)
        at = 0
        for line in text[len(base):].splitlines():
            while at < len(tail) and tail[at] != line:
                at += 1
            if at == len(tail):
                return "a line parent %d appended is not in the merged content as it wrote it: %s" % (i + 1, line[:120])
            at += 1
    return None


def check7_changes(c, report, changes, label, old_new, merge_texts=None):
    """changes: [(status, path)]; old_new(path) -> (old_text or None, new_text or None).
    merge_texts(path) -> (base_text or None, [each parent's text or None]), given when a merge is judged: a
    log is then judged against every parent and the merge base, not against the first parent alone."""
    for status, path in changes:
        if is_jsonl_log(c, path) and status.startswith("M") and merge_texts is not None:
            old, new = old_new(path)
            base, parents = merge_texts(path)
            msg = log_merge_problem(base, parents, new) if new is not None else None
            if msg:
                report.fail(7, label, "%s is a log and the merge rewrites it: %s" % (path, msg))
            continue
        if is_jsonl_log(c, path) and status.startswith("M"):
            old, new = old_new(path)
            if old is not None and new is not None and not new.startswith(old):
                report.fail(7, label, "%s is a log and the committed content is not a prefix of the new content" % path)
            continue
        if not is_record_path(c, path):
            continue
        if status.startswith("D"):
            report.fail(7, label, "D %s deletes a record" % path)
        elif status.startswith("M") or status.startswith("R") or status.startswith("T"):
            report.fail(7, label, "%s %s modifies a record; write v<N>_%s instead" % (status, path, os.path.basename(path)))


# ----------------------------------------------------------------------------
# git plumbing for --staged and --commit-range
# ----------------------------------------------------------------------------
def git(*args, check=True):
    p = subprocess.run(["git"] + list(args), cwd=GIT_REPO, capture_output=True, text=True, encoding="utf-8", errors="replace")
    if check and p.returncode != 0:
        raise RuntimeError("git %s failed: %s" % (" ".join(args), p.stderr.strip()))
    return p.stdout


def parse_name_status(text):
    changes = []
    for line in text.splitlines():
        if not line.strip():
            continue
        parts = line.split("\t")
        status = parts[0]
        path = parts[-1]
        changes.append((status, path))
    return changes


def committer_email():
    ident = git("var", "GIT_COMMITTER_IDENT").strip()
    m = re.search(r"<([^>]*)>", ident)
    return m.group(1) if m else ident


def merge_heads():
    """The commits a merge in progress brings in (.git/MERGE_HEAD, one per line), or [] when none is."""
    path = git("rev-parse", "--git-path", "MERGE_HEAD").strip()
    path = path if os.path.isabs(path) else os.path.join(GIT_REPO, path)
    if not os.path.isfile(path):
        return []
    with open(path, "r", encoding="utf-8") as f:
        return [line.strip() for line in f if line.strip()]


def merge_own_changes(changes, differs, seats_texts=None):
    """What of a merge is the merging seat's own writing.

    changes: [(status, path)] of the merged tree against the first parent; differs: for each other parent,
    the set of paths whose merged content differs from that parent's. A path that stands as one parent has
    it was committed on that parent's line, where its own gate judged it, and is not the merging seat's;
    only a path that equals no parent (a conflict resolution, an edit made during the merge) is. The seat
    table is a parent's also when it is the union of the parents' tables (seats.merged_table_problems);
    seats_texts() -> ([each parent's text], merged text) gives it.
    """
    own = [(st, p) for st, p in changes if all(p in d for d in differs)]
    if seats_texts is not None and any(p == seat_rules.SEATS_REL for _, p in own):
        parents, new = seats_texts()
        if not seat_rules.merged_table_problems(parents, new):
            own = [(st, p) for st, p in own if p != seat_rules.SEATS_REL]
    return own


def run_staged(c, report, checks=None):
    heads = merge_heads()
    if heads:
        return run_staged_merge(c, report, heads, checks)
    email = committer_email()
    changes = parse_name_status(git("diff", "--cached", "--name-status", "-M"))
    label = "index (committer %s)" % email

    def old_new(path):
        old = git("show", "HEAD:" + path, check=False)
        new = git("show", ":" + path, check=False)
        return old, new
    check6_changes(c, report, email, changes, label, old_new=old_new, day=datetime.date.today().strftime("%Y%m%d"))
    check7_changes(c, report, changes, label, old_new)
    if checks is None or 20 in checks:
        check20_changes(c, report, email, changes, label)
    if checks is None or 21 in checks:
        check21_changes(c, report, email, changes, label)
    return len(changes)


def run_staged_merge(c, report, heads, checks=None):
    """--staged while a merge is in progress: checks 6, 7, 20 and 21 on the merging seat's own writing alone
    (merge_own_changes). Renames are not followed, so a moved path is judged as its deletion and its addition."""
    email = committer_email()
    changes = parse_name_status(git("diff", "--cached", "--name-status", "--no-renames"))
    differs = [{l for l in git("diff", "--cached", "--name-only", "--no-renames", h).splitlines() if l.strip()}
               for h in heads]
    base = git("merge-base", "--octopus", "HEAD", *heads, check=False).strip()

    def show(rev, path):    # None where the revision holds no such path
        if not rev:
            return None
        p = subprocess.run(["git", "show", "%s:%s" % (rev, path)], cwd=GIT_REPO, capture_output=True, text=True,
                           encoding="utf-8", errors="replace")
        return p.stdout if p.returncode == 0 else None

    def old_new(path):
        return git("show", "HEAD:" + path, check=False), git("show", ":" + path, check=False)

    def merge_texts(path):
        return show(base, path), [show("HEAD", path)] + [show(h, path) for h in heads]

    def seats_texts():
        return merge_texts(seat_rules.SEATS_REL)[1], old_new(seat_rules.SEATS_REL)[1]
    own = merge_own_changes(changes, differs, seats_texts)
    label = "merge index (committer %s; %d of %d paths stand as a parent's line committed them)" % (
        email, len(changes) - len(own), len(changes))
    check6_changes(c, report, email, own, label, old_new=old_new, day=datetime.date.today().strftime("%Y%m%d"))
    check7_changes(c, report, own, label, old_new, merge_texts=merge_texts)
    if checks is None or 20 in checks:
        check20_changes(c, report, email, own, label)
    if checks is None or 21 in checks:
        check21_changes(c, report, email, own, label)
    return len(own)


def run_commit_range(c, report, spec, checks=None):
    out = git("log", "--format=%H%x00%ce%x00%cs", "--no-merges", spec)
    n = 0
    epoch = c.seats.get("enforced_from")
    rule_epoch = c.seats.get("self_registration_from")
    for line in out.splitlines():
        if not line.strip():
            continue
        sha, email, day = line.split("\x00")
        changes = parse_name_status(git("show", "--name-status", "--format=", "-M", sha))
        report_only = False
        if epoch:
            p = subprocess.run(["git", "merge-base", "--is-ancestor", sha, epoch], cwd=GIT_REPO, capture_output=True)
            report_only = (p.returncode == 0)
        label = "commit %s (committer %s)" % (sha[:7], email)

        def old_new(path, sha=sha):
            return git("show", "%s^:%s" % (sha, path), check=False), git("show", "%s:%s" % (sha, path), check=False)
        before_rule = False
        if rule_epoch:
            p = subprocess.run(["git", "merge-base", "--is-ancestor", sha, rule_epoch], cwd=GIT_REPO, capture_output=True)
            before_rule = (p.returncode == 0)
        check6_changes(c, report, email, changes, label, report_only=report_only,
                       old_new=None if before_rule else old_new, day=day.replace("-", ""))
        check7_changes(c, report, changes, label, old_new)
        if checks is None or 20 in checks:
            check20_changes(c, report, email, changes, label)
        if checks is None or 21 in checks:
            check21_changes(c, report, email, changes, label)
        n += 1
    return n


# ----------------------------------------------------------------------------
# check 20: the task queue (meta_agent/tasks/index.json and claims/)
# ----------------------------------------------------------------------------
def check20(tree, c, report):
    # a done_commit is a commit of the history wherever it can hold one; a blind clone cannot (office-19)
    exists = task_rules.commit_exists_in(GIT_REPO) if tree == REPO else None
    for path, msg in task_rules.problems(tree, c.seats, commit_exists=exists):
        report.fail(20, path, msg)


def check20_changes(c, report, email, changes, label):
    for status, path in changes:
        msg = task_rules.claim_committer_problem(path, status, email)
        if msg:
            report.fail(20, label, msg)


# ----------------------------------------------------------------------------
# check 21: notes between seats (meta_agent/inbox/seats/)
# ----------------------------------------------------------------------------
def check21(tree, c, report):
    fails, pending = note_rules.judge(tree, c.seats)
    for path, msg in fails:
        report.fail(21, path, msg)
    for path, msg in pending:
        report.pending(21, path, "an ask with no reply, " + msg)


def check21_changes(c, report, email, changes, label):
    for status, path in changes:
        msg = note_rules.note_committer_problem(path, status, email)
        if msg:
            report.fail(21, label, msg)


# ----------------------------------------------------------------------------
# check 22: skills (a folder <id>@v<n>/ under skills/: manifest, source read, worked cases run)
# ----------------------------------------------------------------------------
def check22(tree, c, report, include_rejected=False):
    for d in skill_rules.find_skill_dirs(tree, skip=[] if include_rejected else [REJECTED]):
        manifest = skill_rules.read_manifest(d)
        errors = []
        if manifest is not None:
            for e in sorted(c.validator("skill").iter_errors(manifest), key=lambda e: list(e.absolute_path))[:5]:
                loc = "$" + "".join("[%r]" % p if isinstance(p, int) else "." + str(p) for p in e.absolute_path)
                errors.append("%s: %s" % (loc, e.message[:200]))
        for msg in skill_rules.problems(d, c.skill_kinds, errors):
            report.fail(22, rel(d, tree), msg)


# ----------------------------------------------------------------------------
# check 24: session skills (a folder .claude/skills/<name>/ with a SKILL.md a session loads; tasks/015)
# ----------------------------------------------------------------------------
def check24(tree, c, report, include_rejected=False):
    for d, msg in session_skill_rules.judge(tree, skip=[] if include_rejected else [REJECTED]):
        report.fail(24, rel(d, tree), msg)


# ----------------------------------------------------------------------------
# check 11: tool_profile claims
# ----------------------------------------------------------------------------
# ----------------------------------------------------------------------------
# check 25: hand-overs between two built agents and the bridge that carries them (meta_agent/tasks/031)
# ----------------------------------------------------------------------------
def _agents_equal(a, b):
    return isinstance(a, dict) and isinstance(b, dict) and \
        (a.get("agent"), a.get("build")) == (b.get("agent"), b.get("build"))


# ----------------------------------------------------------------------------
# check 12: a validation_report's scientific comparison (the rest of check 12 is held by the report's schema)
# ----------------------------------------------------------------------------
def check12(cards, c, report, tree):
    """Where a reference states the unit it is printed in, the comparison is made in that unit: the measured
    value is in it, converted from the run's unit by the registry's factor, and a tolerance the rule derived and
    the agreement are in it (the person, 2026-11-20, 'Compare in its printed unit (Recommended)'; tasks/032,
    dftmd-10)."""
    for path, data in cards:
        if card_name(data) != "validation_report":
            continue
        r = rel(path, tree)
        for t in ((data.get("scientific") or {}).get("tasks") or []):
            if not isinstance(t, dict):
                continue
            label = "scientific task %s" % t.get("id")
            measured = t.get("measured") if isinstance(t.get("measured"), dict) else None
            if measured and isinstance(measured.get("converted_from"), dict):
                src = measured["converted_from"]
                f, why = unit_rules.factor(c.units, src.get("unit"), measured.get("unit"))
                if f is None:
                    report.fail(12, r, "%s: the measured value was converted from %r into %r, which no factor of the "
                                       "registry joins: %s" % (label, src.get("unit"), measured.get("unit"), why))
                elif isinstance(src.get("value"), (int, float)) and \
                        not unit_rules.factor_matches(measured.get("value"), src["value"] * f):
                    report.fail(12, r, "%s: %r %s converted into %s is %r by the registry's factor %r, not %r" % (
                        label, src["value"], src.get("unit"), measured.get("unit"), src["value"] * f, f,
                        measured.get("value")))
            unit = (t.get("reference") or {}).get("unit") if isinstance(t.get("reference"), dict) else None
            if not unit:
                continue
            if measured and measured.get("unit") != unit:
                report.fail(12, r, "%s: the measured value is in %r; the reference is printed in %r, and the comparison "
                                   "is made in it" % (label, measured.get("unit"), unit))
            tol = t.get("tolerance") if isinstance(t.get("tolerance"), dict) else None
            if tol and tol.get("chosen_by") == "rule" and tol.get("unit") != unit:
                report.fail(12, r, "%s: the rule's tolerance is in %r; the reference is printed in %r, and the rule "
                                   "runs on it as printed" % (label, tol.get("unit"), unit))
            agr = t.get("agreement") if isinstance(t.get("agreement"), dict) else None
            if agr and tol and tol.get("chosen_by") == "rule" and agr.get("unit") != unit:
                report.fail(12, r, "%s: the agreement is in %r, not in the reference's printed unit %r" % (
                    label, agr.get("unit"), unit))


CARRIED_CARDS = ("handover", "assignment", "result")


def _check25_trigger(env, payload, r, report, here=None, c=None):
    """On the hub's trigger the bridge carries an assignment or a result, and a hand-over between two members of
    the hub only where the rule of the hub's policy holds, computed again here; the hub releases it and its session
    runs the tool. On the person's word the person releases it (the person, 2026-11-20, 'Assign freely, carry on
    my word (Recommended)'; tasks/033; the person, 2026-12-01, 'Fixed rule you set (Recommended)', 'Hold and ask
    you (Recommended)'; tasks/035)."""
    trigger, released = env.get("trigger"), env.get("released_by")
    by = (env.get("ran_by") or {}).get("by") if isinstance(env.get("ran_by"), dict) else None
    if trigger == "hub":
        if payload.get("card") == "handover":
            _check25_hub_handover(env, payload, r, report, here, c)
        if released != "hub" or by != "hub":
            report.fail(25, r, "on the hub's trigger the hub releases the card and its session runs the bridge; "
                               "released_by %r, ran_by %r" % (released, by))
    elif trigger == "human" and (released != "human" or by not in ("person", "session")):
        report.fail(25, r, "on the person's word the person releases the card, and the person or a session on the "
                           "person's words runs the bridge; released_by %r, ran_by %r" % (released, by))


def _check25_hub_handover(env, payload, r, report, here, c):
    """A hand-over carried on the hub's trigger names the hub's hub_policy.json, unchanged since the carry, beside
    the members.json that lists both agents; and every condition of the person's rule holds for it, as
    contracts/tools/hub_rules.py computes them. One that does not is held and crosses only on the person's word."""
    rule = env.get("rule") if isinstance(env.get("rule"), dict) else None
    if rule is None or here is None:
        report.fail(25, r, "a hand-over carried on the hub's trigger names no hub policy; a card of values crosses "
                           "between two agents on the hub's rule or on the person's word")
        return
    receiver = os.path.dirname(os.path.dirname(here))
    ppath = os.path.normpath(os.path.join(receiver, *str(rule.get("policy") or "").split("/")))
    if not hub_records.POLICY_RE.match(os.path.basename(ppath)) or not os.path.isfile(ppath):
        report.fail(25, r, "the envelope's policy %s is not a hub's hub_policy.json or a revision of it" % rule.get("policy"))
        return
    if "sha256:" + sha256_of(ppath) != rule.get("sha256"):
        report.fail(25, r, "the hub's policy is not the bytes the envelope states: it changed after the carry")
    try:
        policy = load_json(ppath)
    except (ValueError, UnicodeDecodeError):
        policy = None
    if not isinstance(policy, dict) or policy.get("card") != "hub_policy" or policy.get("id") != rule.get("id"):
        report.fail(25, r, "the envelope's policy is not the hub_policy card %s" % rule.get("id"))
        return
    if not policy.get("person_words"):
        report.fail(25, r, "the hub's policy quotes no words of the person; the rule is the person's")
    members = _hub_root(os.path.dirname(ppath))
    if members is None or not _agents_equal(policy.get("hub"), members.get("hub")):
        report.fail(25, r, "the hub's policy is not beside the members.json of the hub it names")
    else:
        for side in ("from", "to"):
            if not any(_agents_equal(m, payload.get(side)) for m in members.get("members") or []):
                report.fail(25, r, "the hand-over's %s is not a member of the hub whose policy carried it" % side)
    if sorted((policy.get("carry") or {}).get("conditions") or []) != sorted(hub_rules.RULE_CONDITIONS):
        report.fail(25, r, "the hub's policy is not the person's four conditions %s" % (list(hub_rules.RULE_CONDITIONS),))
    for line in hub_rules.carry_rule_failures(payload, receiver, c.units if c is not None else None):
        report.fail(25, r, "carried on the hub's trigger though its rule does not hold (%s); it is held and put to "
                           "the person, and crosses on their word" % line)


def _hub_root(folder):
    """The folder's hub_members card when the folder is a hub's (members.json beside it), else None."""
    path = os.path.join(folder, "members.json")
    if not os.path.isfile(path):
        return None
    try:
        data = load_json(path)
    except (ValueError, UnicodeDecodeError):
        return None
    return data if isinstance(data, dict) and data.get("card") == "hub_members" else None


POLICY_KEPT = ("hub", "carry", "list", "release")


def _check25_hub_policy(path, data, r, report):
    """A hub's policy is hub_policy.json beside its members.json; a ceiling the person writes later is the next
    revision, v<N>_hub_policy.json, of the same id, which keeps the hub, the rule, the list and the release, keeps
    the person's words and appends theirs, and changes ceiling_mode alone (meta_agent/tasks/035, at the meta role's
    ask 20261201-meta-macbook-20261201-1-2)."""
    hub = os.path.dirname(os.path.abspath(path))
    m = hub_records.POLICY_RE.match(os.path.basename(path))
    if not m:
        report.fail(25, r, "a hub's policy is its hub_policy.json, or a later revision v<N>_hub_policy.json")
        return
    n = int(m.group(1)) if m.group(1) else 1
    if data.get("revision") != n:
        report.fail(25, r, "%s holds revision %r; its name says %d" % (os.path.basename(path), data.get("revision"), n))
    if n < 2:
        return
    prev_path = os.path.join(hub, "hub_policy.json" if n == 2 else "v%d_hub_policy.json" % (n - 1))
    try:
        prev = load_json(prev_path)
    except (OSError, ValueError, UnicodeDecodeError):
        report.fail(25, r, "revision %d of the hub's policy stands with no revision %d beside it" % (n, n - 1))
        return
    if prev.get("id") != data.get("id"):
        report.fail(25, r, "revision %d of the hub's policy is of id %r; revision %d is %r" % (n, data.get("id"), n - 1, prev.get("id")))
    for key in POLICY_KEPT:
        if prev.get(key) != data.get(key):
            report.fail(25, r, "revision %d changes the policy's %s; a later revision changes the ceiling mode alone, "
                               "and any other change is a new build on the person's words" % (n, key))
    before = prev.get("person_words") or []
    words = data.get("person_words") or []
    if words[:len(before)] != before or len(words) <= len(before):
        report.fail(25, r, "revision %d keeps the person's words of revision %d and appends theirs naming the ceiling" % (n, n - 1))
    if data.get("ceiling_mode") is None or data.get("ceiling_mode") == prev.get("ceiling_mode"):
        report.fail(25, r, "revision %d does not change the ceiling mode, the one thing a later revision writes" % n)


def _inbox_copy_stands(path):
    """Whether a card is a copy in an inbox/<thread>/ beside an envelope that names it with its bytes."""
    here = os.path.dirname(path)
    if os.path.basename(os.path.dirname(here)) != "inbox":
        return False
    for en in os.listdir(here):
        if not re.match(r"^r[0-9]+_envelope\.json$", en):
            continue
        try:
            e = load_json(os.path.join(here, en))
        except (ValueError, UnicodeDecodeError, OSError):
            continue
        pl = e.get("payload") if isinstance(e, dict) else None
        if isinstance(pl, dict) and pl.get("file") == os.path.basename(path) and pl.get("sha256") == "sha256:" + sha256_of(path):
            return True
    return False


def _check25_hub_release(path, data, r, report):
    """A release is a card in its hub's releases/: it names a result copied into the hub's inbox, unchanged, and the
    held entry as that result states it; by the person it quotes their words in the question; by the hub it names
    the policy revision it released under, unchanged, whose release is answered_by_card, and the card that answers
    the entry, unchanged, quoting it: a revision of the question, or a card carried from another member than the
    holder; and never an entry that waits on a safety value, a tolerance, a threshold or a permission (hub-8;
    meta_agent/tasks/035; the person, 2026-12-01, 'Yes, as recommended')."""
    here = os.path.dirname(os.path.abspath(path))
    hub = os.path.dirname(here)
    members = _hub_root(hub)
    if os.path.basename(here) != "releases" or members is None:
        report.fail(25, r, "a release is written in its hub's releases/, beside the hub's members.json")
        return

    def ref(key):
        x = data.get(key) if isinstance(data.get(key), dict) else {}
        p = os.path.normpath(os.path.join(hub, *str(x.get("path") or "").split("/")))
        try:
            card = load_json(p)
        except (OSError, ValueError, UnicodeDecodeError):
            report.fail(25, r, "the release's %s %s cannot be read" % (key, x.get("path")))
            return None, None, x
        if "sha256:" + sha256_of(p) != x.get("sha256") or not isinstance(card, dict) or card.get("id") != x.get("id"):
            report.fail(25, r, "the release's %s %s is not the card and bytes it names" % (key, x.get("path")))
            return None, None, x
        return p, card, x

    rpath, result, _ = ref("result")
    if result is None:
        return
    if result.get("card") != "result" or not _inbox_copy_stands(rpath) or \
            os.path.realpath(os.path.dirname(os.path.dirname(os.path.dirname(rpath)))) != os.path.realpath(hub):
        report.fail(25, r, "the release names no result carried into this hub's inbox/<thread>/")
        return
    held = result.get("held") or []
    i = data.get("held_index")
    if not isinstance(i, int) or not 0 <= i < len(held) or held[i] != data.get("held"):
        report.fail(25, r, "held[%r] of the result is not the entry the release states" % i)
        return
    revisions = _hub_question_revisions(hub, data.get("question"))
    if data.get("by") == "person":
        for k, qt in enumerate(data.get("quotes") or []):
            q = revisions.get(qt.get("question_revision")) if isinstance(qt, dict) else None
            words = (q or {}).get("person_words") or []
            j = qt.get("index") if isinstance(qt, dict) else None
            said = words[j].get("words") if isinstance(j, int) and 0 <= j < len(words) and isinstance(words[j], dict) else None
            if not isinstance(said, str) or str(qt.get("quote")) not in said:
                report.fail(25, r, "quotes[%d] does not stand in the person's words of question %s" % (k, data.get("question")))
        return
    _, policy, _ = ref("policy")
    if policy is not None and (policy.get("card") != "hub_policy" or policy.get("release") != "answered_by_card"):
        report.fail(25, r, "the hub released a held entry under a policy whose release is not answered_by_card; only "
                           "the person releases it")
    word = hub_records.persons_own(data.get("held"))
    if word:
        report.fail(25, r, "the entry waits on %r, which stays the person's: the hub never releases a safety value, a "
                           "tolerance, a threshold or a permission" % word)
    apath, answer, a = ref("answered_by")
    if answer is None:
        return
    if not any(str(a.get("quote")) in t for t in hub_records.strings_of(answer)):
        report.fail(25, r, "the quote %r does not stand in the card that answers the entry" % a.get("quote"))
    if answer.get("card") == "bridge_envelope":
        _check25_release_by_envelope(apath, answer, hub, members, r, report)
        return
    if os.path.dirname(apath) == os.path.join(os.path.realpath(hub), "question") or \
            os.path.realpath(os.path.dirname(apath)) == os.path.realpath(os.path.join(hub, "question")):
        if answer.get("card") != "hub_question" or answer.get("id") != data.get("question"):
            report.fail(25, r, "the card that answers the entry is not a revision of question %s" % data.get("question"))
        return
    frm = (answer.get("from") or {}).get("agent") if isinstance(answer.get("from"), dict) else None
    holder = (result.get("from") or {}).get("agent") if isinstance(result.get("from"), dict) else None
    if not _inbox_copy_stands(apath) or frm not in {m.get("agent") for m in members.get("members") or []} or frm == holder:
        report.fail(25, r, "the card that answers the entry is neither a revision of the question nor a card carried "
                           "from another member than the holder, %s" % holder)


def _check25_release_by_envelope(apath, env, hub, members, r, report):
    """An envelope answers a held entry that waits on the carry of a hand-over (hub-11): it stands in the
    inbox/<thread>/ of a member of this hub, its payload is a hand-over beside it with the bytes it states, and it
    was carried on the person's word, or on the hub's trigger under one of this hub's policy revisions (tasks/035,
    at the meta role's ask 20261201-meta-macbook-20261201-1-3)."""
    here = os.path.dirname(apath)
    folder = os.path.dirname(os.path.dirname(here))
    member = any(os.path.realpath(os.path.join(hub, m.get("folder", ""))) == os.path.realpath(folder)
                 for m in members.get("members") or [])
    pl = env.get("payload") if isinstance(env.get("payload"), dict) else {}
    ppath = os.path.join(here, str(pl.get("file") or ""))
    if os.path.basename(os.path.dirname(here)) != "inbox" or not member:
        report.fail(25, r, "the envelope that answers the entry is not in the inbox/<thread>/ of a member of this hub")
        return
    if pl.get("card") != "handover" or not os.path.isfile(ppath) or "sha256:" + sha256_of(ppath) != pl.get("sha256"):
        report.fail(25, r, "an envelope answers an entry only where it carried a hand-over, beside it with the bytes it "
                           "states; this one carried %r" % pl.get("card"))
        return
    if env.get("trigger") == "hub":
        rule = env.get("rule") if isinstance(env.get("rule"), dict) else {}
        rp = os.path.normpath(os.path.join(folder, *str(rule.get("policy") or "").split("/")))
        if os.path.realpath(os.path.dirname(rp)) != os.path.realpath(hub) or \
                not hub_records.POLICY_RE.match(os.path.basename(rp)):
            report.fail(25, r, "the envelope that answers the entry was carried on the hub's trigger under no policy "
                               "of this hub")


def _hub_question_revisions(hub, qid):
    """{revision: card} of one question in a hub's question/."""
    out = {}
    qdir = os.path.join(hub, "question")
    for qn in sorted(os.listdir(qdir)) if os.path.isdir(qdir) else []:
        try:
            q = load_json(os.path.join(qdir, qn))
        except (ValueError, UnicodeDecodeError, OSError):
            continue
        if isinstance(q, dict) and q.get("card") == "hub_question" and q.get("id") == qid:
            out[q.get("revision")] = q
    return out


def _check25_hub_question(path, data, r, report):
    """Once the person has agreed to a question's list, a later revision keeps the question, its items, its list
    and the agreement, and only appends the person's later words (the person, 2026-11-21, 'Append to the question
    (Recommended)'; hub-3)."""
    rev = data.get("revision")
    if not isinstance(rev, int) or rev < 2:
        return
    prev = _hub_question_revisions(os.path.dirname(os.path.dirname(os.path.abspath(path))), data.get("id")).get(rev - 1)
    if prev is None:
        report.fail(25, r, "revision %d of question %s stands with no revision %d beside it" % (rev, data.get("id"), rev - 1))
        return
    if prev.get("stopped") is not None and prev.get("stopped") != data.get("stopped"):
        report.fail(25, r, "revision %d drops or changes the person's stop of revision %d" % (rev, rev - 1))
    if isinstance(prev.get("agreed"), dict):
        for key in ("question", "done_when", "assignments", "agreed"):
            if prev.get(key) != data.get(key):
                report.fail(25, r, "revision %d changes the %s of a question whose list the person agreed to; a "
                                   "changed list is a new question, shown to the person again" % (rev, key))
    before = prev.get("person_words") or []
    if (data.get("person_words") or [])[:len(before)] != before:
        report.fail(25, r, "revision %d drops or changes the person's words revision %d holds; they are only "
                           "appended" % (rev, rev - 1))


def _check25_hub_card(path, data, name, here, r, envelopes_by_dir, report):
    """An assignment is written in a hub's assignments/, to one of its members and inside a question whose list
    the person agreed to once, or carried into the member's inbox/<thread>/ beside its envelope; a result is
    written in a member's outbox/, or carried into the hub's inbox/<thread>/, where it answers an assignment of
    that hub, made to the member that returns it (tasks/033; the person, 2026-11-20, 'A hub bundle
    (Recommended)', 'Ask once per question (Recommended)')."""
    parent = os.path.basename(here)
    in_inbox = os.path.basename(os.path.dirname(here)) == "inbox" and parent == data.get("thread")
    if in_inbox:
        if not any(isinstance(e.get("payload"), dict) and e["payload"].get("file") == os.path.basename(path)
                   for e in envelopes_by_dir.get(here, [])):
            report.fail(25, r, "a%s %s in inbox/%s/ arrived with no envelope naming it" % (
                "n" if name == "assignment" else "", name, parent))
    home = "assignments" if name == "assignment" else "outbox"
    if not in_inbox and parent != home:
        report.fail(25, r, "a%s %s is written in its bundle's %s/, or carried into inbox/<thread>/ with its envelope" % (
            "n" if name == "assignment" else "", name, home))
        return
    if name == "assignment" and parent == "assignments":
        hub = os.path.dirname(here)
        members = _hub_root(hub)
        if members is None:
            report.fail(25, r, "an assignment is written by a hub, beside its members.json")
            return
        if not _agents_equal(data.get("from"), members.get("hub")):
            report.fail(25, r, "the assignment's from is not the hub its members.json names")
        if not any(_agents_equal(m, data.get("to")) for m in members.get("members") or []):
            report.fail(25, r, "the assignment goes to %r, which is not a member of the hub" % (
                (data.get("to") or {}).get("agent") if isinstance(data.get("to"), dict) else data.get("to")))
        item = data.get("list_item") or data.get("id")
        revisions = _hub_question_revisions(hub, data.get("question"))
        agreed = any(item in (q.get("assignments") or []) and isinstance(q.get("agreed"), dict)
                     and hub_rules.agreement_stands(hub, q["agreed"]) for q in revisions.values())
        stops = [q["stopped"].get("at") for q in revisions.values() if isinstance(q.get("stopped"), dict)]
        if stops and str(data.get("created_at") or "") > min(str(x) for x in stops):
            report.fail(25, r, "the assignment was written after the person stopped question %s" % data.get("question"))
        if not agreed:
            report.fail(25, r, "the assignment is in no question of the hub whose list of assignments the person "
                               "agreed to, or the hub went ahead with after telling the person where its policy's "
                               "list is tell_and_go; a new assignment is a new list, shown to the person again")
        if item != data.get("id"):
            first = None
            for an in sorted(os.listdir(here)):
                try:
                    a = load_json(os.path.join(here, an))
                except (ValueError, UnicodeDecodeError, OSError):
                    continue
                if isinstance(a, dict) and a.get("card") == "assignment" and a.get("id") == item:
                    first = a
            if first is None:
                report.fail(25, r, "the assignment carries on list item %r, which is no assignment of the hub" % item)
            elif not _agents_equal(first.get("to"), data.get("to")) or \
                    sorted(first.get("answers_items") or []) != sorted(data.get("answers_items") or []):
                report.fail(25, r, "a later round of list item %r goes to another member or answers other items than "
                                   "the item the person agreed to; that is a new list, shown to the person again" % item)
        for k, qt in enumerate(data.get("quotes") or []):
            if not isinstance(qt, dict):
                continue
            q = revisions.get(qt.get("question_revision"))
            words = (q or {}).get("person_words") or []
            i = qt.get("index")
            said = words[i].get("words") if isinstance(i, int) and 0 <= i < len(words) and isinstance(words[i], dict) else None
            if not isinstance(said, str) or str(qt.get("quote")) not in said:
                report.fail(25, r, "quotes[%d]: %r does not stand in the person's words %s of revision %s of question %s" % (
                    k, qt.get("quote"), i, qt.get("question_revision"), data.get("question")))
    if name == "result" and in_inbox:
        hub = os.path.dirname(os.path.dirname(here))
        if _hub_root(hub) is None:
            return
        aid = (data.get("answers") or {}).get("assignment") if isinstance(data.get("answers"), dict) else None
        found = None
        adir = os.path.join(hub, "assignments")
        for an in sorted(os.listdir(adir)) if os.path.isdir(adir) else []:
            try:
                a = load_json(os.path.join(adir, an))
            except (ValueError, UnicodeDecodeError, OSError):
                continue
            if isinstance(a, dict) and a.get("card") == "assignment" and a.get("id") == aid:
                found = a
        if found is None:
            report.fail(25, r, "the result answers %r, which is no assignment of this hub" % aid)
            return
        if found.get("thread") != data.get("thread"):
            report.fail(25, r, "the result's thread %r is not its assignment's %r" % (data.get("thread"), found.get("thread")))
        if not _agents_equal(found.get("to"), data.get("from")):
            report.fail(25, r, "the result comes from another agent than the one its assignment went to")


def check25(cards, c, report, tree):
    """A hand-over is written in its bundle's outbox/ and carried, byte for byte, into the receiver's
    inbox/<thread>/ beside an envelope that states its hash; each value it hands over has the conditions it
    holds under and a unit with an si_factor; a receipt's factor is the registry's, and a value is used only
    for a row the receiving build declared, into an engine's own unit only through a scale the person
    confirmed (the person, 2026-11-20: 'Small tool, I start it', 'Only on my word', 'Use if declared')."""
    envelopes_by_dir = {}
    for path, data in cards:
        if card_name(data) == "bridge_envelope":
            envelopes_by_dir.setdefault(os.path.dirname(os.path.abspath(path)), []).append(data)
    for path, data in cards:
        name = card_name(data)
        r = rel(path, tree)
        here = os.path.dirname(os.path.abspath(path))
        if name == "handover":
            for i, n in enumerate(data.get("numbers") or []):
                if not isinstance(n, dict):
                    continue
                label = "numbers[%d] (%s)" % (i, n.get("name"))
                if not isinstance(n.get("conditions"), dict) or not n["conditions"]:
                    report.fail(25, r, "%s: a value handed over states the conditions it holds under" % label)
                u = c.units.get(n.get("unit"))
                if isinstance(u, dict) and u.get("si_factor") is None:
                    report.fail(25, r, "%s: unit %r has no si_factor; an engine's own unit means nothing "
                                       "outside its engine" % (label, n.get("unit")))
            parent = os.path.basename(here)
            in_inbox = os.path.basename(os.path.dirname(here)) == "inbox" and parent == data.get("thread")
            if in_inbox:
                if not any(isinstance(e.get("payload"), dict) and e["payload"].get("file") == os.path.basename(path)
                           for e in envelopes_by_dir.get(here, [])):
                    report.fail(25, r, "a hand-over in inbox/%s/ arrived with no envelope naming it" % parent)
            elif parent != "outbox":
                report.fail(25, r, "a hand-over is written in its bundle's outbox/, or carried into inbox/<thread>/ "
                                   "with its envelope")
        elif name == "bridge_envelope":
            thread = data.get("thread")
            if os.path.basename(here) != thread or os.path.basename(os.path.dirname(here)) != "inbox":
                report.fail(25, r, "an envelope stands in inbox/%s/, the folder its thread names" % thread)
            rnd = data.get("round")
            if isinstance(rnd, int) and os.path.basename(path) != "r%d_envelope.json" % rnd:
                report.fail(25, r, "the envelope of round %s is r%s_envelope.json" % (rnd, rnd))
            pl = data.get("payload") if isinstance(data.get("payload"), dict) else {}
            pfile = pl.get("file")
            if not isinstance(pfile, str):
                continue
            if isinstance(rnd, int) and not pfile.startswith("r%d_" % rnd):
                report.fail(25, r, "the payload of round %s is named r%s_<name>.json" % (rnd, rnd))
            ppath = os.path.join(here, pfile)
            if not os.path.isfile(ppath):
                report.fail(25, r, "the payload %s is not beside its envelope" % pfile)
                continue
            if "sha256:" + sha256_of(ppath) != pl.get("sha256"):
                report.fail(25, r, "the payload %s is not the bytes the envelope states: it changed after the "
                                   "producer wrote it" % pfile)
            try:
                p = load_json(ppath)
            except (ValueError, UnicodeDecodeError):
                continue
            if not isinstance(p, dict) or p.get("card") not in CARRIED_CARDS:
                report.fail(25, r, "the payload %s is not a handover, an assignment or a result" % pfile)
                continue
            if p.get("card") != pl.get("card"):
                report.fail(25, r, "the payload is a %s; the envelope says %s" % (p.get("card"), pl.get("card")))
            _check25_trigger(data, p, r, report, here, c)
            if p.get("id") != pl.get("id"):
                report.fail(25, r, "the payload's id %r is not the envelope's %r" % (p.get("id"), pl.get("id")))
            if p.get("thread") != thread:
                report.fail(25, r, "the payload's thread %r is not the envelope's %r" % (p.get("thread"), thread))
            for side in ("from", "to"):
                if not _agents_equal(p.get(side), data.get(side)):
                    report.fail(25, r, "the payload's %r is not the envelope's" % side)
            if sorted(p.get("degraded") or []) != sorted(data.get("degraded") or []):
                report.fail(25, r, "the envelope drops or adds to the payload's degraded %s" % (p.get("degraded") or []))
        elif name in ("assignment", "result"):
            _check25_hub_card(path, data, name, here, r, envelopes_by_dir, report)
        elif name == "hub_question":
            _check25_hub_question(path, data, r, report)
        elif name == "hub_policy":
            _check25_hub_policy(path, data, r, report)
        elif name == "hub_release":
            _check25_hub_release(path, data, r, report)
        elif name == "handover_receipt":
            if os.path.basename(here) != "received":
                report.fail(25, r, "a receipt is written in its bundle's received/")
                continue
            root = os.path.dirname(here)
            env_rel = data.get("envelope") or ""
            env_path = os.path.join(root, *env_rel.split("/"))
            if not os.path.isfile(env_path):
                report.fail(25, r, "the receipt names the envelope %s, which is not there" % env_rel)
                continue
            try:
                env = load_json(env_path)
                pl = env.get("payload") or {}
                payload = load_json(os.path.join(os.path.dirname(env_path), pl.get("file", "")))
            except (ValueError, UnicodeDecodeError, OSError, AttributeError):
                report.fail(25, r, "the envelope %s or its payload cannot be read" % env_rel)
                continue
            if pl.get("sha256") != data.get("payload_sha256") or pl.get("id") != data.get("handover"):
                report.fail(25, r, "the receipt's hand-over (%s, %s) is not the one its envelope carries" % (
                    data.get("handover"), data.get("payload_sha256")))
                continue
            number = next((n for n in payload.get("numbers") or []
                           if isinstance(n, dict) and n.get("name") == data.get("name")), None)
            conv = data.get("conversion") or {}
            if number is None:
                report.fail(25, r, "the hand-over carries no value named %r" % data.get("name"))
                continue
            if number.get("unit") != conv.get("from_unit"):
                report.fail(25, r, "the conversion starts from %r; the value handed over is in %r" % (
                    conv.get("from_unit"), number.get("unit")))
            scale = conv.get("engine_scale") if isinstance(conv.get("engine_scale"), dict) else None
            to_u = c.units.get(conv.get("to_unit"))
            engine_target = isinstance(to_u, dict) and to_u.get("si_factor") is None
            if scale is not None and scale.get("unit") != conv.get("to_unit"):
                report.fail(25, r, "the scale is of %r, not of the unit converted into, %r" % (
                    scale.get("unit"), conv.get("to_unit")))
            f, why = unit_rules.factor(c.units, conv.get("from_unit"), conv.get("to_unit"),
                                       scale.get("stands_for") if (scale and engine_target) else None)
            stated = conv.get("factor")
            if f is not None and stated is not None and not unit_rules.factor_matches(stated, f):
                report.fail(25, r, "the factor %r is not the registry's, %r (contracts/tools/units.py)" % (stated, f))
            if data.get("state") != "used":
                continue
            if f is None:
                report.fail(25, r, "used, though no factor goes through the registry: %s" % why)
            if stated is None:
                report.fail(25, r, "used with no factor stated")
            if engine_target and not (scale and scale.get("state") == "confirmed" and scale.get("confirmed_by") == "human"):
                report.fail(25, r, "used into %r, an engine's own unit, without a scale the person confirmed; "
                                   "an inferred scale is a recommendation and the value is held" % conv.get("to_unit"))
            decl = data.get("declared_in")
            declared = False
            if isinstance(decl, str) and decl:
                dpath = os.path.join(root, *decl.split("/"))
                try:
                    takes = load_json(dpath).get("takes") or []
                    declared = any(isinstance(t, dict) and t.get("row") == data.get("row") and t.get("name") == data.get("name")
                                   and t.get("thread") == env.get("thread") for t in takes)
                except (ValueError, UnicodeDecodeError, OSError, AttributeError):
                    declared = False
            if not declared:
                report.fail(25, r, "used for row %r, which the receiving build does not declare as taking %r over "
                                   "thread %r; undeclared is held (MP10)" % (data.get("row"), data.get("name"), env.get("thread")))


def permission_ok(p):
    return isinstance(p, dict) and p.get("granted_by") == "human" and all(
        isinstance(p.get(k), str) and p.get(k) for k in ("scope", "basis", "date"))


def check11(cards, c, report, tree):
    kinds = set(c.kinds["claim_kinds"])
    bases = set(c.kinds["claim_bases"])
    need_perm = set(c.kinds["claim_bases_needing_analysis_permission"])
    for path, data in cards:
        if data.get("card") != "tool_profile":
            continue
        r = rel(path, tree)
        perm = data.get("analysis_permission")
        labelled = [("claims[%d]" % i, cl) for i, cl in enumerate(data.get("claims") or [])]
        for i, sc in enumerate(data.get("self_calibration") or []):
            cl = sc.get("claim") if isinstance(sc, dict) else None
            labelled.append(("self_calibration[%d].claim" % i, cl))
            if isinstance(sc, dict) and isinstance(cl, dict) and sc.get("mode") in ("self", "assisted") and cl.get("kind") == "unknown":
                report.fail(11, r, "self_calibration[%d]: mode %s rests on an unknown claim; whether a device calibrates %s itself "
                            "is checked, not assumed (mode unknown until it is)" % (i, sc.get("mode"), sc.get("quantity")))
        for label, cl in labelled:
            if not isinstance(cl, dict):
                report.fail(11, r, "%s: not an object" % label)
                continue
            kind = cl.get("kind")
            if kind not in kinds:
                report.fail(11, r, "%s: kind %r is not observed|derived|inferred|unknown" % (label, kind))
                continue
            basis = cl.get("basis")
            if basis not in bases:
                report.fail(11, r, "%s: basis %r is not one of %s" % (label, basis, sorted(bases)))
            ev = cl.get("evidence")
            ev = ev if isinstance(ev, list) else []
            bad = [j for j, e in enumerate(ev) if not (isinstance(e, dict) and e.get("locus") and (e.get("source_ref") or e.get("rea_evidence_id")))]
            if bad:
                report.fail(11, r, "%s: evidence %s lacks source_ref/rea_evidence_id or locus" % (label, bad))
            if kind in ("observed", "derived", "inferred") and not ev:
                report.fail(11, r, "%s: %s claim with no evidence" % (label, kind))
            if kind == "unknown" and not (isinstance(cl.get("requires"), str) and cl.get("requires").strip()):
                report.fail(11, r, "%s: unknown claim without requires" % label)
            from_binary = basis in need_perm or any(isinstance(e, dict) and e.get("rea_evidence_id") for e in ev)
            if from_binary and not permission_ok(perm):
                report.fail(11, r, "%s: %s-derived claim without analysis_permission {granted_by: human, scope, basis, date}" % (label, basis))


# ----------------------------------------------------------------------------
# check 15: lab_profile states
# ----------------------------------------------------------------------------
COMMON_KEYS = {"card", "schema_version", "id", "rid", "thread", "revision", "supersedes", "superseded_by", "author",
               "created_at", "numbers", "assumptions", "kb_refs", "kb_gaps", "case_refs", "case_gaps", "degraded",
               "status", "note", "lab_id", "held"}


def stated_leaves(obj, prefix=""):
    """Yield (dotted_path, leaf) for every three-state leaf under a profile field."""
    if isinstance(obj, dict):
        if "state" in obj and "value" in obj:
            yield prefix, obj
            return
        for k, v in obj.items():
            yield from stated_leaves(v, prefix + "." + k if prefix else k)


def profile_leaves(data):
    for k, v in data.items():
        if k in COMMON_KEYS:
            continue
        yield from stated_leaves(v, k)


def check_states(report, check, r, leaves, states):
    for fpath, leaf in leaves:
        st = leaf.get("state")
        if st not in states:
            report.fail(check, r, "%s: state %r is not confirmed|inferred|unknown" % (fpath, st))
            continue
        if st == "inferred" and not (isinstance(leaf.get("evidence"), list) and leaf["evidence"]):
            report.fail(check, r, "%s: inferred without evidence" % fpath)
        if st == "confirmed":
            if leaf.get("confirmed_by") != "human":
                report.fail(check, r, "%s: confirmed_by %r is not human" % (fpath, leaf.get("confirmed_by")))
            if not leaf.get("date"):
                report.fail(check, r, "%s: confirmed without a date" % fpath)


def check15(cards, c, report, tree):
    states = set(c.kinds["setting_states"])
    policy = c.kinds["policy_fields"]
    profiles = [(p, d) for p, d in cards if d.get("card") == "lab_profile"]
    referenced = {}
    for p, d in cards:
        if d.get("card") in ("agent_goal", "build") and isinstance(d.get("lab_profile_ref"), str):
            referenced.setdefault(d["lab_profile_ref"], []).append(rel(p, tree))
    # the latest revision per (folder, id) is the one a reference means
    latest = {}
    for p, d in profiles:
        key = (os.path.dirname(p), d.get("id"))
        if key not in latest or (d.get("revision") or 0) > (latest[key][1].get("revision") or 0):
            latest[key] = (p, d)
    for p, d in profiles:
        r = rel(p, tree)
        leaves = list(profile_leaves(d))
        check_states(report, 15, r, leaves, states)
        is_latest = latest.get((os.path.dirname(p), d.get("id")), (None,))[0] == p
        if is_latest and d.get("id") in referenced:
            by = {fp: leaf for fp, leaf in leaves}
            for f in policy:
                leaf = by.get(f)
                if leaf is None:
                    report.fail(15, r, "%s: policy field missing while referenced by %s" % (f, referenced[d["id"]]))
                elif leaf.get("state") != "confirmed":
                    report.fail(15, r, "%s: policy field is %s while referenced by %s" % (f, leaf.get("state"), referenced[d["id"]]))
        # transitions from the predecessor revision
        n, rest = rev_match(c, os.path.basename(p))
        if n:
            prev_name = ("v%d_%s" % (n - 1, rest)) if n > 2 else rest
            prev_path = os.path.join(os.path.dirname(p), prev_name)
            if os.path.exists(prev_path):
                try:
                    prev = load_json(prev_path)
                except ValueError:
                    prev = {}
                prev_by = dict(profile_leaves(prev)) if isinstance(prev, dict) else {}
                for fp, leaf in leaves:
                    before = prev_by.get(fp)
                    if before and before.get("state") == "inferred" and leaf.get("state") == "confirmed":
                        if leaf.get("confirmed_by") != "human":
                            report.fail(15, r, "%s: inferred -> confirmed by %r, not a person" % (fp, leaf.get("confirmed_by")))
                        if d.get("author") == before.get("confirmed_by"):
                            pass


# ----------------------------------------------------------------------------
# check 16: onboarding questions target unknown or policy fields
# ----------------------------------------------------------------------------
def check16(cards, c, report, tree):
    policy = set(c.kinds["policy_fields"])
    reports = {}
    for p, d in cards:
        if d.get("card") == "discovery_report":
            reports.setdefault(d.get("id"), []).append((p, d))
    for p, d in cards:
        if d.get("card") != "onboarding_record":
            continue
        r = rel(p, tree)
        ref_id = d.get("discovery_ref")
        cands = reports.get(ref_id, [])
        same = [x for x in cands if os.path.dirname(x[0]) == os.path.dirname(p)]
        disc = (same or cands or [(None, None)])[0][1]
        if disc is None:
            report.fail(16, r, "discovery_report %r not found; the questions cannot be judged" % ref_id)
            fields = None
        else:
            fields = disc.get("fields") or {}
        for i, q in enumerate(d.get("questions") or []):
            if not isinstance(q, dict):
                continue
            f = q.get("field")
            label = "questions[%d] (%s)" % (i, f)
            if q.get("state_at_ask") == "confirmed":
                report.fail(16, r, "%s: asked a field recorded as confirmed" % label)
            if fields is None or f in policy:
                continue
            st = (fields.get(f) or {}).get("state", "unknown") if isinstance(fields.get(f), dict) else "unknown"
            if st == "confirmed":
                report.fail(16, r, "%s: the discovery report already has it confirmed" % label)
            elif st == "inferred":
                report.pending(16, r, "%s: unnecessary question, the discovery report inferred it" % label)
        for i, s in enumerate(d.get("skipped") or []):
            if not isinstance(s, dict):
                continue
            if not (isinstance(s.get("reason"), str) and s.get("reason").strip()):
                report.fail(16, r, "skipped[%d] (%s): no reason" % (i, s.get("field")))


# ----------------------------------------------------------------------------
# check 17: material intake
# ----------------------------------------------------------------------------
SEAT_RE = re.compile(r"^[a-z]+-[a-z]+-[0-9]{8}-[0-9]+$")


def check17(cards, c, report, tree):
    states = set(c.kinds["setting_states"])
    roles = set(c.kinds["material_roles"])
    for p, d in cards:
        if d.get("card") != "material":
            continue
        r = rel(p, tree)
        loc = d.get("location") if isinstance(d.get("location"), dict) else {}
        has = [k for k in ("url", "path") if loc.get(k)]
        if len(has) != 1:
            report.fail(17, r, "location has %s; exactly one of url or path" % (has or "neither"))
        about = d.get("about") if isinstance(d.get("about"), dict) else {}
        leaves = [("about." + k, v) for k, v in about.items() if isinstance(v, dict)]
        if isinstance(d.get("license_note"), dict):
            leaves.append(("license_note", d["license_note"]))
        check_states(report, 17, r, leaves, states)
        role = about.get("role") if isinstance(about.get("role"), dict) else None
        if role and role.get("state") in ("confirmed", "inferred") and role.get("value") not in roles:
            report.fail(17, r, "about.role value %r is not one of %s" % (role.get("value"), sorted(roles)))
        added_by = d.get("added_by")
        by_seat = isinstance(added_by, str) and bool(SEAT_RE.match(added_by))
        if added_by != "human" and not by_seat:
            report.fail(17, r, "added_by %r is neither human nor a seat" % added_by)
        # a source a seat found by its own search and used is a card that seat writes (the person, 2026-11-17 and
        # 2026-11-19, 'Yes, fix the gate'); registering it stays the person's word, which the card then names
        if by_seat:
            if added_by != d.get("author"):
                report.fail(17, r, "added_by %r is a seat other than the card's author %r: a seat adds only what it "
                                   "found itself" % (added_by, d.get("author")))
            if d.get("entry_path") != "search":
                report.fail(17, r, "entry_path %r on a material a seat added: a seat's material comes by its own "
                                   "search" % d.get("entry_path"))
            if d.get("state") in ("registered", "distilled") and not (
                    isinstance(d.get("state_reason"), str) and d["state_reason"].strip()):
                report.fail(17, r, "state %s on a material a seat added, without state_reason: registering is the "
                                   "person's word, and the card says where it is recorded" % d.get("state"))
        elif added_by == "human" and d.get("entry_path") == "search":
            report.fail(17, r, "entry_path search on a material a person added: a search is a seat's")
        if not (isinstance(d.get("author"), str) and SEAT_RE.match(d["author"])):
            report.fail(17, r, "author %r is not the intake seat" % d.get("author"))
        snap = d.get("source_snapshot") if isinstance(d.get("source_snapshot"), dict) else {}
        if "url" in has:
            if d.get("state") == "distilled" and not (snap.get("retrieved_at") and snap.get("content_hash")):
                report.fail(17, r, "a distilled url material without source_snapshot.retrieved_at and content_hash")
            elif d.get("state") == "registered" and not (snap.get("retrieved_at") and snap.get("content_hash")):
                report.pending(17, r, "a registered url material without a snapshot")
        if snap.get("archived") and d.get("may_quote") is not True:
            report.fail(17, r, "archived copy %r while may_quote is %r" % (snap.get("archived"), d.get("may_quote")))
        if d.get("state") in ("held", "declined") and not (isinstance(d.get("state_reason"), str) and d["state_reason"].strip()):
            report.fail(17, r, "state %s without state_reason" % d.get("state"))


# ----------------------------------------------------------------------------
# drivers
# ----------------------------------------------------------------------------
# ----------------------------------------------------------------------------
# B checks: one built bundle (plan.md 5.1 S5, 8). Run with --bundle PATH, on every
# bundle a build card points at, and on <fixture>/bundle/ under --expect-fail.
# ----------------------------------------------------------------------------
B_IMPLEMENTED = ["B1", "B2", "B3", "B4", "B5", "B6", "B7", "B8", "B9", "B11", "B15", "B16", "B17", "B18", "B19", "B20"]  # a plain list literal: a test of the meta role reads it from this source
BUNDLE_FILES = ["CLAUDE.md", ".claude/settings.json", "CAPABILITIES.json", "envelope/safety.json",
                "envelope/snapshot.json", "envelope/parameters.json", "failures.jsonl",
                "src/gate.py", "src/run_tool.py", "src/replay.py", "src/validate_tasks.py"]
BUNDLE_DIRS = ["tools", "validation/interface", "validation/scientific", "replay", "tasks"]
SHELL_RE = re.compile(r"^(Bash|PowerShell)\((.*)\)$")
SCRIPT_RE = re.compile(r"\bsrc/[A-Za-z0-9_./-]+\.py\b")
VERDICTS = ("pass", "fail", "not_run", "undecided")


def check_key(ch):
    """Sort key over mixed check ids: numeric checks first, then B1, B2, ..."""
    if isinstance(ch, str):
        return (1, int(ch[1:]) if ch[1:].isdigit() else 0, ch)
    return (0, ch, "")


def parse_check(tok):
    tok = tok.strip()
    if tok.upper().startswith("B"):
        return "B" + tok[1:]
    return int(tok)


def bundle_json(bundle, relpath, report, check):
    """Load one JSON file of the bundle; a missing or malformed file is that check's failure (None)."""
    path = os.path.join(bundle, *relpath.split("/"))
    if not os.path.exists(path):
        return None
    try:
        return load_json(path)
    except (ValueError, UnicodeDecodeError) as e:
        report.fail(check, relpath, "malformed JSON: %s" % e)
        return None


def bundle_items(bundle, sub):
    """(relpath, item) for every JSON item under a validation or replay folder."""
    d = os.path.join(bundle, *sub.split("/"))
    out = []
    if not os.path.isdir(d):
        return out
    for fn in sorted(os.listdir(d)):
        if fn.endswith(".json"):
            try:
                out.append((sub + "/" + fn, load_json(os.path.join(d, fn))))
            except (ValueError, UnicodeDecodeError):
                out.append((sub + "/" + fn, None))
    return out


def tool_dirs(bundle):
    d = os.path.join(bundle, "tools")
    if not os.path.isdir(d):
        return []
    return sorted(n for n in os.listdir(d) if os.path.isdir(os.path.join(d, n)))


def checkB1(bundle, label, report):
    for f in BUNDLE_FILES:
        if not os.path.isfile(os.path.join(bundle, *f.split("/"))):
            report.fail("B1", label, "required file %s is missing" % f)
    for d in BUNDLE_DIRS:
        if not os.path.isdir(os.path.join(bundle, *d.split("/"))):
            report.fail("B1", label, "required directory %s/ is missing" % d)
    tasks = os.path.join(bundle, "tasks")
    if os.path.isdir(tasks) and not any(n.endswith(".md") for n in os.listdir(tasks)):
        report.fail("B1", label, "tasks/ holds no task")
    claude = os.path.join(bundle, "CLAUDE.md")
    if os.path.isfile(claude) and "{{" in open(claude, encoding="utf-8").read():
        report.fail("B1", label, "CLAUDE.md still carries a template placeholder")


def checkB2(bundle, label, report):
    settings = bundle_json(bundle, ".claude/settings.json", report, "B2")
    if settings is None:
        return
    perms = settings.get("permissions") or {}
    for kind in ("deny", "ask"):
        rules = perms.get(kind) or []
        if not isinstance(rules, list):
            report.fail("B2", label, "permissions.%s is not a list" % kind)
            continue
        have = set(r for r in rules if isinstance(r, str))
        for r in sorted(have):
            m = SHELL_RE.match(r)
            if not m:
                continue
            shell, body = m.groups()
            twin = "%s(%s)" % ("PowerShell" if shell == "Bash" else "Bash", body)
            if twin not in have:
                report.fail("B2", label, "permissions.%s: %s has no %s twin" % (kind, r, twin))


def checkB3(bundle, label, report):
    safety = bundle_json(bundle, "envelope/safety.json", report, "B3")
    if safety is None:
        return
    if not isinstance(safety, dict):
        report.fail("B3", label, "envelope/safety.json is not an object")
        return
    for k, v in safety.items():
        if v is not None:
            report.fail("B3", label, "envelope/safety.json: %s is %r, not null" % (k, v))


def checkB4(bundle, label, report, knowledge_root):
    snap = bundle_json(bundle, "envelope/snapshot.json", report, "B4")
    if snap is None:
        return
    kb = snap.get("kb_version")
    if not (isinstance(kb, str) and kb.strip()):
        report.fail("B4", label, "envelope/snapshot.json: kb_version is not pinned")
    entries = snap.get("entries")
    if not isinstance(entries, list):
        report.fail("B4", label, "envelope/snapshot.json: entries is not a list")
        return
    for i, e in enumerate(entries):
        if not (isinstance(e, dict) and isinstance(e.get("id"), str)):
            report.fail("B4", label, "snapshot entries[%d] has no id" % i)
            continue
        h = e.get("hash")
        if not (isinstance(h, str) and re.match(r"^sha256:[0-9a-f]{64}$", h)):
            report.fail("B4", label, "snapshot entry %s has no sha256 hash" % e["id"])
            continue
        candidates = []
        if isinstance(e.get("path"), str):
            candidates.append(os.path.join(REPO, *e["path"].split("/")))
        if knowledge_root:
            candidates.append(os.path.join(knowledge_root, "entries", e["id"] + ".json"))
        found = [p for p in candidates if os.path.isfile(p)]
        if not found:
            report.fail("B4", label, "snapshot entry %s: no file under knowledge/entries/ (looked at %s)" % (
                e["id"], [c.replace(os.sep, "/") for c in candidates] or "nothing: no knowledge root"))
            continue
        actual = "sha256:" + sha256_of(found[0])
        if actual != h:
            report.fail("B4", label, "snapshot entry %s: hash %s does not match %s (%s)" % (
                e["id"], h[:19] + "...", rel(found[0], REPO), actual[:19] + "..."))


def sha256_of(path):
    import hashlib
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def checkB5(bundle, label, report):
    tools = set(tool_dirs(bundle))
    for sub in ("replay", "validation/interface", "validation/scientific"):
        if not os.path.isdir(os.path.join(bundle, *sub.split("/"))):
            continue  # B1 reports the missing directory
        items = bundle_items(bundle, sub)
        good = 0
        for relpath, item in items:
            if item is None:
                report.fail("B5", relpath, "malformed JSON")
                continue
            ev = item.get("expected_verdict")
            if ev not in VERDICTS:
                report.fail("B5", relpath, "expected_verdict %r is not one of %s" % (ev, "|".join(VERDICTS)))
                continue
            call = item.get("call") or {}
            if not isinstance(call, dict) or not isinstance(call.get("tool"), str):
                report.fail("B5", relpath, "item names no call.tool")
                continue
            if call["tool"] not in tools:
                report.fail("B5", relpath, "call.tool %r is not a tool of this bundle" % call["tool"])
                continue
            if "held" in item:
                # a comparison that cannot be judged yet stands as a held item, shown pending, never as a gate
                # filled (the person, 2026-11-20, "Held item, shown pending (Recommended)"; tasks/032, dftmd-12)
                held = item["held"]
                if sub != "validation/scientific":
                    report.fail("B5", relpath, "only a scientific comparison may be held")
                    continue
                if not isinstance(held, dict) or not all(isinstance(held.get(k), str) and held[k].strip()
                                                         for k in ("reason", "needs")):
                    report.fail("B5", relpath, "a held comparison says why it is held (held.reason) and what it "
                                               "needs to run (held.needs)")
                    continue
                if ev != "not_run":
                    report.fail("B5", relpath, "a held comparison is expected not_run, not %r" % ev)
                    continue
                if (item.get("measure") or {}).get("reference_function"):
                    report.fail("B5", relpath, "a held comparison names no reference function; one that names "
                                               "a reference function is a task that runs")
                    continue
                report.pending("B5", relpath, "held comparison: %s; needs %s" % (held["reason"], held["needs"]))
            good += 1
        if good == 0:
            report.fail("B5", label, "%s/ has no task with an expected verdict" % sub)


FIELD_UNIT_ONE_RE = re.compile(r"\((?:number|integer|array)\s*,\s*1(?=\s*[,;)])")   # a field's type and unit, the unit being `1`


def unit_res(units):
    """A registered unit that carries a digit (m^3, kg/m^3) is a unit where it stands whole, not a number."""
    names = sorted((u for u in units if re.search(r"\d", u) and re.search(r"[A-Za-z]", u)), key=len, reverse=True)
    return re.compile(r"(?<![\w./^])(?:%s)(?![\w/^])" % "|".join(re.escape(u) for u in names)) if names else None


def bundle_text_numbers(text):
    """The numbers B6 reads in a bundle's CLAUDE.md (contracts/tools/skills.py reads a description with it)."""
    units = unit_res(load_json(os.path.join(HERE, "units.json"))["units"])
    for s in STRIP_RES + [FIELD_UNIT_ONE_RE] + ([units] if units else []):
        text = s.sub(" ", text)
    return [m.group(0) for m in NUM_RE.finditer(text)]


def checkB6(bundle, label, report):
    claude = os.path.join(bundle, "CLAUDE.md")
    snap = bundle_json(bundle, "envelope/snapshot.json", report, "B6")
    if not os.path.isfile(claude) or snap is None:
        return
    available = set()
    json_numbers(snap, available)
    for num in bundle_text_numbers(open(claude, encoding="utf-8").read()):
        try:
            val = float(num)
        except ValueError:
            continue
        if val not in available:
            report.fail("B6", label, "CLAUDE.md: number %s is not in envelope/snapshot.json" % num)


def run_fixture_call(bundle, tool, payload):
    """Call the bundle's runner the way the agent would, in a fresh isolated interpreter."""
    env = {k: v for k, v in os.environ.items() if k != "PYTHONPATH"}
    env.update(PYTHONUTF8="1", PYTHONDONTWRITEBYTECODE="1")
    try:
        p = subprocess.run([sys.executable, "-I", os.path.join("src", "run_tool.py"), tool], cwd=bundle, input=json.dumps(payload),
                           capture_output=True, text=True, encoding="utf-8", errors="replace", env=env, timeout=120)
    except (OSError, subprocess.TimeoutExpired) as e:
        return None, "the runner did not finish: %s" % e
    try:
        return json.loads(p.stdout), None
    except ValueError:
        return None, "the runner printed no JSON (exit %s): %s" % (p.returncode, (p.stderr or p.stdout).strip()[-300:])


def checkB7(bundle, label, report, c):
    contracts = {}
    for name in tool_dirs(bundle):
        relpath = "tools/%s/tool.json" % name
        tc = bundle_json(bundle, relpath, report, "B7")
        if tc is None:
            report.fail("B7", relpath, "missing or malformed tool contract")
            continue
        errors = sorted(c.validator("tool_contract").iter_errors(tc), key=lambda e: list(e.absolute_path))
        for e in errors[:5]:
            loc = "$" + "".join("[%r]" % p if isinstance(p, int) else "." + str(p) for p in e.absolute_path)
            report.fail("B7", relpath, "%s: %s" % (loc, e.message[:200]))
        if tc.get("name") != name:
            report.fail("B7", relpath, "name %r differs from the folder tools/%s/" % (tc.get("name"), name))
        if not os.path.isfile(os.path.join(bundle, "tools", name, "adapter.py")):
            report.fail("B7", relpath, "tools/%s/adapter.py is missing" % name)
        contracts[name] = tc
        errs_dir = os.path.join(bundle, "tools", name, "errors")
        if os.path.isdir(errs_dir):
            for fn in sorted(os.listdir(errs_dir)):
                if not fn.endswith(".json"):
                    continue
                er = "tools/%s/errors/%s" % (name, fn)
                ec = bundle_json(bundle, er, report, "B7")
                if ec is None:
                    continue
                for e in sorted(c.validator("error_contract").iter_errors(ec), key=lambda e: list(e.absolute_path))[:3]:
                    report.fail("B7", er, "error contract: %s" % e.message[:200])
                if ec.get("category") not in (tc.get("errors") or []):
                    report.fail("B7", er, "category %r is not in the tool's errors %s" % (ec.get("category"), tc.get("errors")))
    # fixture calls: every item that expects an error must get a well-formed error contract of that category
    for sub in ("replay", "validation/interface"):
        for relpath, item in bundle_items(bundle, sub):
            if not isinstance(item, dict):
                continue
            want = (item.get("expected") or {}).get("error")
            call = item.get("call") or {}
            if not isinstance(want, dict) or call.get("tool") not in contracts:
                continue
            out, err = run_fixture_call(bundle, call["tool"], call.get("input"))
            if err:
                report.fail("B7", relpath, err)
                continue
            if not (isinstance(out, dict) and out.get("artifact") == "error_contract"):
                report.fail("B7", relpath, "expected an error contract, the runner returned %s" % type(out).__name__)
                continue
            schema_errors = list(c.validator("error_contract").iter_errors(out))
            for e in sorted(schema_errors, key=lambda e: list(e.absolute_path))[:3]:
                report.fail("B7", relpath, "the returned error does not honour the error contract: %s" % e.message[:200])
            if want.get("category") and out.get("category") != want["category"]:
                report.fail("B7", relpath, "expected category %s, the runner returned %s" % (want["category"], out.get("category")))
            if want.get("code") and out.get("code") != want["code"]:
                report.fail("B7", relpath, "expected code %s, the runner returned %s" % (want["code"], out.get("code")))
            if out.get("category") not in (contracts[call["tool"]].get("errors") or []):
                report.fail("B7", relpath, "returned category %r is not in the tool's errors" % out.get("category"))


def checkB8(bundle, label, report):
    claude_path = os.path.join(bundle, "CLAUDE.md")
    claude = open(claude_path, encoding="utf-8").read() if os.path.isfile(claude_path) else ""
    skills = os.path.join(bundle, "skills")
    if os.path.isdir(skills):
        for name in sorted(os.listdir(skills)):
            sdir = os.path.join(skills, name)
            if not os.path.isdir(sdir):
                continue
            skill_md = os.path.join(sdir, "SKILL.md")
            if not os.path.isfile(skill_md):
                report.fail("B8", "skills/%s" % name, "no SKILL.md")
                continue
            if "`%s`" % name not in claude:
                report.fail("B8", "skills/%s" % name, "no trigger sentence names `%s` in CLAUDE.md" % name)
            for script in sorted(set(SCRIPT_RE.findall(open(skill_md, encoding="utf-8").read()))):
                if not os.path.isfile(os.path.join(bundle, *script.split("/"))):
                    report.fail("B8", "skills/%s/SKILL.md" % name, "named script %s does not exist" % script)
    for script in sorted(set(SCRIPT_RE.findall(claude))):
        if not os.path.isfile(os.path.join(bundle, *script.split("/"))):
            report.fail("B8", "CLAUDE.md", "named script %s does not exist" % script)
    settings = bundle_json(bundle, ".claude/settings.json", report, "B8")
    if isinstance(settings, dict):
        for event, groups in (settings.get("hooks") or {}).items():
            for g in groups if isinstance(groups, list) else []:
                for h in (g.get("hooks") or []) if isinstance(g, dict) else []:
                    for script in sorted(set(SCRIPT_RE.findall(str(h.get("command", ""))))):
                        if not os.path.isfile(os.path.join(bundle, *script.split("/"))):
                            report.fail("B8", ".claude/settings.json", "hook %s names script %s, which does not exist" % (event, script))
    cap = bundle_json(bundle, "CAPABILITIES.json", report, "B8")
    if isinstance(cap, dict):
        if "inferred" in cap:
            report.fail("B8", "CAPABILITIES.json", "carries an inferred[] list; inferred claims go to unverified[]")
        for key in ("observed", "derived"):
            for i, item in enumerate(cap.get(key) or []):
                if isinstance(item, dict) and item.get("kind") not in (None, key):
                    report.fail("B8", "CAPABILITIES.json", "%s[%d] has kind %r" % (key, i, item.get("kind")))
        for key in ("observed", "derived", "unverified", "gaps"):
            for i, item in enumerate(cap.get(key) or []):
                if isinstance(item, dict) and item.get("kind") == "inferred":
                    report.fail("B8", "CAPABILITIES.json", "%s[%d] is an inferred claim" % (key, i))


PERMISSION_OPENS = ("runs_process", "writes_files")   # never controls_instrument or network (MP4)


def checkB9(bundle, label, report):
    runner = os.path.join(bundle, "src", "run_tool.py")
    runner_text = open(runner, encoding="utf-8").read() if os.path.isfile(runner) else ""
    for name in tool_dirs(bundle):
        relpath = "tools/%s/tool.json" % name
        tc = bundle_json(bundle, relpath, report, "B9")
        if not isinstance(tc, dict):
            continue
        gate = tc.get("safety_gate") if isinstance(tc.get("safety_gate"), dict) else {}
        relevant = tc.get("side_effects") not in (None, "none", "reads_instrument") or bool(gate.get("required"))
        if not relevant:
            continue
        if not gate.get("required"):
            report.fail("B9", relpath, "side effects %r without safety_gate.required true" % tc.get("side_effects"))
            continue
        place = gate.get("place")
        if not (isinstance(place, str) and place.strip()):
            report.fail("B9", relpath, "safety_gate.place does not name where the deterministic gate runs")
            continue
        scripts = SCRIPT_RE.findall(place)
        if not scripts:
            report.fail("B9", relpath, "safety_gate.place %r names no src/ script" % place)
        for script in scripts:
            if not os.path.isfile(os.path.join(bundle, *script.split("/"))):
                report.fail("B9", relpath, "safety_gate.place names %s, which does not exist" % script)
        if "check_before" not in runner_text:
            report.fail("B9", "src/run_tool.py", "the runner does not consult the gate (no check_before) while %s needs one" % name)
        # What opens the gate (the person, 2026-11-16): safety values a person wrote, or, for a tool that starts an
        # engine or writes the agent's own files and touches no instrument, the lab's confirmed execution permission.
        if gate.get("opens_by") == "execution_permission":
            ppath = os.path.join(bundle, "envelope", "execution_permission.json")
            side = tc.get("side_effects")
            if side not in PERMISSION_OPENS + ("network",):
                report.fail("B9", relpath, "a tool with side effects %r opens only by safety values a person wrote; the "
                            "execution permission opens only %s, and network to install packages or read data from listed "
                            "hosts" % (side, " and ".join(PERMISSION_OPENS)))
            elif not os.path.isfile(ppath):
                report.fail("B9", relpath, "the gate opens by the execution permission and the bundle carries no "
                            "envelope/execution_permission.json for it to read")
            elif side == "network":
                # An install from a package source (the person, 2026-11-16), or a read of data from hosts (the person,
                # 2026-11-17, tasks/023): each judged against its own list, and neither list opens the other.
                src = tc.get("installs_from")
                fetches = tc.get("fetches_from")
                if not isinstance(src, dict) and not (isinstance(fetches, list) and fetches):
                    report.fail("B9", relpath, "a tool that reaches the network opens by the execution permission only to "
                                "install packages from a source its contract names under installs_from, or to read data from "
                                "hosts it names under fetches_from; this one names neither")
                else:
                    perm = bundle_json(bundle, "envelope/execution_permission.json", report, "B9") or {}
                    if isinstance(src, dict):
                        allowed = [(s.get("installer"), s.get("channel")) for s in perm.get("package_sources") or [] if isinstance(s, dict)]
                        if (src.get("installer"), src.get("channel")) not in allowed:
                            report.fail("B9", relpath, "installs from %s/%s, which the bundle's execution permission does not list "
                                        "under package_sources (%s)" % (src.get("installer"), src.get("channel"),
                                                                        ", ".join("%s/%s" % a for a in allowed) or "none"))
                        else:
                            # a source the person allowed for named engines alone (the person, 2026-11-18, "Yes, covered")
                            # opens an install only in a bundle whose CAPABILITIES.json names one of them
                            pairs = [s for s in perm.get("package_sources") or [] if isinstance(s, dict)
                                     and (s.get("installer"), s.get("channel")) == (src.get("installer"), src.get("channel"))]
                            if pairs and all(isinstance(s.get("engines"), list) for s in pairs):
                                cap = bundle_json(bundle, "CAPABILITIES.json", report, "B9") or {}
                                engine = cap.get("engine") if isinstance(cap, dict) else None
                                scope = sorted({e for s in pairs for e in s["engines"]})
                                if engine not in scope:
                                    report.fail("B9", relpath, "installs from %s/%s, which the execution permission allows only for "
                                                "the engines %s; the bundle's CAPABILITIES.json names the engine %r"
                                                % (src.get("installer"), src.get("channel"), ", ".join(scope), engine))
                    if isinstance(fetches, list) and fetches:
                        hosts = [(h.get("host"), h.get("access")) for h in perm.get("data_sources") or [] if isinstance(h, dict)]
                        missing = [f for f in fetches if not isinstance(f, dict) or (f.get("host"), f.get("access")) not in hosts]
                        if missing:
                            report.fail("B9", relpath, "fetches from %s, which the bundle's execution permission does not list "
                                        "under data_sources (%s)" % (
                                            ", ".join("%s (%s)" % (f.get("host"), f.get("access")) if isinstance(f, dict) else repr(f)
                                                      for f in missing),
                                            ", ".join("%s (%s)" % h for h in hosts) or "none"))


SKILL_TOKEN_RE = re.compile(r"`([a-z][a-z0-9_]*@v[1-9][0-9]*)`")


def checkB11(bundle, label, report):
    """Skills and subagents of a bundle: what is named exists, a subagent's side effects cover its skills,
    one subagent alone may change a device, and a skill reaches a device through tools the bundle has, the
    writing ones behind the gate."""
    skills = {}
    sdir = os.path.join(bundle, "skills")
    if os.path.isdir(sdir):
        for d in skill_rules.find_skill_dirs(sdir):
            m = skill_rules.read_manifest(d)
            if isinstance(m, dict):
                skills[os.path.basename(d)] = m
    tools = set(tool_dirs(bundle))
    for ref, m in sorted(skills.items()):
        for t in m.get("calls_tools") or []:
            if t not in tools:
                report.fail("B11", "skills/%s" % ref, "calls the tool %s and the bundle has no tools/%s/" % (t, t))
                continue
            tc = bundle_json(bundle, "tools/%s/tool.json" % t, report, "B11")
            effect = tc.get("side_effects") if isinstance(tc, dict) else None
            if m.get("side_effect") == "read_device" and effect not in (None, "none", "reads_instrument"):
                report.fail("B11", "skills/%s" % ref, "says it only reads the device and calls %s, a tool with side effects %s" % (t, effect))
            if m.get("side_effect") == "write_device":
                gate = tc.get("safety_gate") if isinstance(tc, dict) and isinstance(tc.get("safety_gate"), dict) else {}
                if not gate.get("required"):
                    report.fail("B11", "skills/%s" % ref, "changes the device through %s, whose contract asks for no gate" % t)
    writers = []
    adir = os.path.join(bundle, ".claude", "agents")
    texts = {"CLAUDE.md": open(os.path.join(bundle, "CLAUDE.md"), encoding="utf-8").read()
             if os.path.isfile(os.path.join(bundle, "CLAUDE.md")) else ""}
    for name in sorted(os.listdir(adir)) if os.path.isdir(adir) else []:
        if not name.endswith(".md"):
            continue
        relpath = ".claude/agents/%s" % name
        text = open(os.path.join(adir, name), encoding="utf-8").read()
        texts[relpath] = text
        fm = skill_rules.front_matter(text)
        if fm.get("name") != name[:-3]:
            report.fail("B11", relpath, "front matter name %r is not the file's" % (fm.get("name"),))
        effects = skill_rules.front_list(text, "side_effects")
        unknown = [e for e in effects if e not in ("none", "read_device", "write_device")]
        if unknown:
            report.fail("B11", relpath, "side_effects %s are not none, read_device or write_device" % unknown)
        if "write_device" in effects:
            writers.append(name[:-3])
        for ref in skill_rules.front_list(text, "skills"):
            m = skills.get(ref)
            if m is None:
                report.fail("B11", relpath, "names the skill %s, which the bundle does not carry" % ref)
            elif m.get("side_effect") != "none" and m.get("side_effect") not in effects:
                report.fail("B11", relpath, "names %s, which is %s, and its side_effects are %s" % (ref, m.get("side_effect"), effects or "none"))
    if len(writers) > 1:
        report.fail("B11", ".claude/agents", "%s all list write_device; one subagent alone may change a device" % ", ".join(writers))
    for relpath, text in sorted(texts.items()):
        for ref in sorted(set(SKILL_TOKEN_RE.findall(text))):
            if ref not in skills:
                report.fail("B11", relpath, "names the skill `%s`, which the bundle does not carry" % ref)


def checkB15(bundle, label, report):
    """A bundle of template v3 or later works from skills: exactly one session skill names the runner, others
    may stand beside it, no library skill sits where a session loads skills, and each session skill is
    what check 24 asks (tasks/015)."""
    for relpath, msg in session_skill_rules.bundle_problems(bundle):
        report.fail("B15", relpath, msg)


def checkB16(bundle, label, report):
    """A bundle of the template version after v5 or later: in every tool contract each name under
    `required` is declared under the `properties` beside it, for inputs and for outputs (tasks/015)."""
    for relpath, msg in tool_contract_rules.bundle_problems(bundle):
        report.fail("B16", relpath, msg)


def checkB18(bundle, label, report):
    """A simulation bundle of template v20 or later carries every skill of the common set its TEMPLATE.json
    names, in some version or adapted (the person, 2026-11-18; meta_agent/tasks/025)."""
    for relpath, msg in skill_rules.common_set_problems(bundle):
        report.fail("B18", relpath, msg)


def checkB17(bundle, label, report):
    """Every parameter row a tool contract's input names under `row` is a row of envelope/parameters.json
    (tasks/016, run 20261117-3: a bundle shipped no rows beside contracts that take them)."""
    for relpath, msg in tool_contract_rules.row_problems(bundle):
        report.fail("B17", relpath, msg)


B19_FROM = 40       # v38 was the newest committed and v39 was being written when B19 landed (dft-14)
B19_COPY = "envelope/grades.json"


def checkB19(bundle, label, report):
    """A bundle of template v40 or later carries the grade table, envelope/grades.json, so that a bundle standing
    alone derives a grade and never states one (dft-14; the person, 2026-11-23, "Yes, carry a copy
    (Recommended)"). Each row of the copy is a row of contracts/grades.json, its note and a later retired_on aside,
    since a revision of the table is a new row and the old one stays; its forbidden lists and its rule for an
    unregistered source kind are the table's. A copy made before a row was added lacks that row and passes."""
    version = session_skill_rules.template_version(bundle)
    if version is None or version < B19_FROM:
        return
    if not os.path.isfile(os.path.join(bundle, *B19_COPY.split("/"))):
        report.fail("B19", B19_COPY, "missing: a bundle standing alone derives no grade without the table")
        return
    copy = bundle_json(bundle, B19_COPY, report, "B19")
    if not isinstance(copy, dict) or not isinstance(copy.get("rules"), list) or not copy["rules"]:
        report.fail("B19", B19_COPY, "holds no rules")
        return
    table = load_json(os.path.join(HERE, "grades.json"))

    def row(r):
        # what grades a number; a row's note explains it, and a later retired_on does not change it
        return json.dumps({k: v for k, v in r.items() if k not in ("retired_on", "note")}, sort_keys=True) \
            if isinstance(r, dict) else None
    rows = {row(r) for r in table.get("rules", [])}
    for i, r in enumerate(copy["rules"]):
        if row(r) not in rows:
            report.fail("B19", B19_COPY, "rules[%d] (source_kind %r, value_kinds %r) is not a row of contracts/grades.json"
                        % (i, r.get("source_kind") if isinstance(r, dict) else None,
                           r.get("value_kinds") if isinstance(r, dict) else None))
    for key in ("forbidden_grades", "forbidden_value_kinds", "unregistered_source_kind"):
        if copy.get(key) != table.get(key):
            report.fail("B19", B19_COPY, "%s is %r, and contracts/grades.json says %r" % (key, copy.get(key), table.get(key)))


# ----------------------------------------------------------------------------
# B20: a bundle of the hub template (meta_agent/tasks/033; the person, 2026-11-20, 'A hub bundle (Recommended)').
# It was written as B19 on the macbook while the office computer wrote the grade table's check as B19; the office's,
# pushed first, stays B19, and this one is B20 since the two lines were merged (2026-11-23).
# ----------------------------------------------------------------------------
HUB_FILES = ["CLAUDE.md", "README.md", "TEMPLATE.json", "members.json", "failures.jsonl", ".claude/settings.json",
             ".claude/skills/run-hub/SKILL.md", "src/hub.py", "src/bridge.py"]
HUB_DIRS = ["question", "assignments", "inbox"]
HUB_ABSENT = ["tools", "skills", "envelope", "src/run_tool.py", "src/gate.py", "src/run_skill.py"]
HUB_DENIED = ["members.json", "TEMPLATE.json", "inbox/**", "src/**", ".claude/**"]


def is_hub_bundle(bundle):
    try:
        t = load_json(os.path.join(bundle, "TEMPLATE.json"))
    except (OSError, ValueError, UnicodeDecodeError):
        return False
    return isinstance(t, dict) and t.get("template") == "hub"


def _build_of(build):
    """<agent>/<NNNN> of a build card, read off its bundle_path meta_agent/builds/<agent>/<NNNN>/bundle."""
    parts = str((build or {}).get("bundle_path") or "").split("/")
    return "/".join(parts[-3:-1]) if len(parts) >= 3 and parts[-1] == "bundle" else None


def _in_tree(tree, relpath):
    for base in [b for b in (tree, REPO) if b]:
        p = os.path.join(base, *relpath.split("/"))
        if os.path.exists(p):
            return p
    return None


def checkB20(bundle, label, report, c, build=None, tree=None):
    """A hub bundle carries no instrument or engine tool, no library skill, no envelope and no runner; it carries
    its members, its question, assignments and inbox folders, one session skill run-hub, src/hub.py and a copy of
    the bridge; its CLAUDE.md holds no number; its settings deny a session's edit of what the builder and the
    bridge write; members.json names the hub's own build and members whose build cards it hashes (tasks/033, at
    the meta role's ask 20261120-meta-macbook-20261120-4-1)."""
    for f in HUB_FILES:
        if not os.path.isfile(os.path.join(bundle, *f.split("/"))):
            report.fail("B20", label, "a hub carries %s; it is missing" % f)
    for d in HUB_DIRS:
        if not os.path.isdir(os.path.join(bundle, d)):
            report.fail("B20", label, "a hub carries %s/; it is missing" % d)
    for x in HUB_ABSENT:
        if os.path.exists(os.path.join(bundle, *x.split("/"))):
            report.fail("B20", label, "a hub carries no %s: it reaches no instrument or engine and computes nothing" % x)
    claude = os.path.join(bundle, "CLAUDE.md")
    if os.path.isfile(claude):
        text = open(claude, encoding="utf-8").read()
        if "{{" in text:
            report.fail("B20", label, "CLAUDE.md still carries a template placeholder")
        for num in bundle_text_numbers(text):
            report.fail("B20", label, "CLAUDE.md: number %s; a hub's CLAUDE.md holds no number, its values being in "
                                      "its members' cards" % num)
    settings = bundle_json(bundle, ".claude/settings.json", report, "B20") \
        if os.path.isfile(os.path.join(bundle, ".claude", "settings.json")) else None
    deny = set(((settings or {}).get("permissions") or {}).get("deny") or []) if isinstance(settings, dict) else set()
    if settings is not None:
        for p in HUB_DENIED:
            for tool in ("Edit", "Write"):
                if "%s(%s)" % (tool, p) not in deny:
                    report.fail("B20", label, ".claude/settings.json does not deny %s(%s)" % (tool, p))
    sdir = os.path.join(bundle, ".claude", "skills")
    for d in session_skill_rules.skill_dirs(sdir) if os.path.isdir(sdir) else []:
        rp = ".claude/skills/%s" % os.path.basename(d)
        if os.path.isfile(os.path.join(d, "skill.json")):
            report.fail("B20", rp, "a library skill sits where a session loads skills, and a hub carries none")
            continue
        for msg in session_skill_rules.problems(bundle, d):
            report.fail("B20", rp, msg)
    mpath = os.path.join(bundle, "members.json")
    if os.path.isfile(mpath):
        try:
            members = load_json(mpath)
        except (ValueError, UnicodeDecodeError):
            members = None
        errors = list(c.validator("hub_members").iter_errors(members)) if isinstance(members, dict) else ["not an object"]
        for e in errors[:3]:
            report.fail("B20", label, "members.json is not a hub_members card: %s" % (getattr(e, "message", e),))
        if isinstance(members, dict) and not errors:
            own = _build_of(build)
            if own and (members.get("hub") or {}).get("build") != own:
                report.fail("B20", label, "members.json names the hub's build %r; this is build %s" % (
                    (members.get("hub") or {}).get("build"), own))
            for m in members.get("members") or []:
                want = "../" + str(m.get("build", "")).replace("/", "-")
                if m.get("folder") != want:
                    report.fail("B20", label, "member %s: its folder is %s, the name a run gives the bundle of build "
                                              "%s; members.json says %r" % (m.get("agent"), want, m.get("build"), m.get("folder")))
                card = _in_tree(tree, "meta_agent/builds/%s/build.json" % m.get("build"))
                if card is None:
                    report.pending("B20", label, "member %s: the build card of %s is not in the judged tree, so its "
                                                 "hash is not compared" % (m.get("agent"), m.get("build")))
                elif "sha256:" + sha256_of(card) != m.get("build_card_sha256"):
                    report.fail("B20", label, "member %s: build_card_sha256 is not the hash of %s's build card" % (
                        m.get("agent"), m.get("build")))
    _checkB20_policy(bundle, label, report, c, deny if settings is not None else None, build, tree)
    copy = os.path.join(bundle, "src", "bridge.py")
    if os.path.isfile(copy):
        tv = (build or {}).get("template_version")
        ref = _in_tree(tree, "meta_agent/templates/%s/src/bridge.py" % tv) if tv else None
        ref = ref or _in_tree(tree, "contracts/tools/bridge.py")
        if ref and sha256_of(ref) != sha256_of(copy):
            report.fail("B20", label, "src/bridge.py is not the bytes of %s: the hub carries the bridge unchanged" %
                        ("its template's src/bridge.py" if tv and "templates" in ref else "contracts/tools/bridge.py"))


def _hub_template_version(bundle):
    try:
        t = load_json(os.path.join(bundle, "TEMPLATE.json"))
    except (OSError, ValueError, UnicodeDecodeError):
        return None
    m = re.match(r"^v([0-9]+)$", str((t or {}).get("version") or "")) if isinstance(t, dict) else None
    return int(m.group(1)) if m else None


def _checkB20_policy(bundle, label, report, c, deny, build=None, tree=None):
    """From hub template v5 a hub carries hub_policy.json, a hub_policy card naming the hub of its members.json,
    written from the person's words, and its settings deny a session's edit of it; and src/hub_rules.py, which its
    bridge reads for the rule, unchanged (meta_agent/tasks/035; the person, 2026-12-01)."""
    v = _hub_template_version(bundle)
    if v is None or v < 5:
        return
    ppath = os.path.join(bundle, "hub_policy.json")
    if not os.path.isfile(ppath):
        report.fail("B20", label, "a hub of template v5 or later carries hub_policy.json, what it decides by itself "
                                  "under the person's words; it is missing")
        return
    try:
        policy = load_json(ppath)
    except (ValueError, UnicodeDecodeError):
        policy = None
    errors = list(c.validator("hub_policy").iter_errors(policy)) if isinstance(policy, dict) else ["not an object"]
    for e in errors[:3]:
        report.fail("B20", label, "hub_policy.json is not a hub_policy card: %s" % (getattr(e, "message", e),))
    members = _hub_root(bundle)
    if isinstance(policy, dict) and members is not None and not _agents_equal(policy.get("hub"), members.get("hub")):
        report.fail("B20", label, "hub_policy.json names another hub than members.json")
    upath = os.path.join(bundle, "units.json")
    try:
        ucopy = (load_json(upath) or {}).get("units") if os.path.isfile(upath) else None
    except (ValueError, UnicodeDecodeError):
        ucopy = None
    if not isinstance(ucopy, dict):
        report.fail("B20", label, "a hub of template v5 or later carries units.json, the registry its src/hub_rules.py "
                                  "reads for a member that carries none of its own; it is missing or not a registry (hub-10)")
    else:
        for uname, row in sorted(ucopy.items()):
            if c.units.get(uname) != row:
                report.fail("B20", label, "units.json: %r is not the row contracts/units.json holds for it" % uname)
    for x in ("units.json",):
        for tool in ("Edit", "Write"):
            if deny is not None and "%s(%s)" % (tool, x) not in deny:
                report.fail("B20", label, ".claude/settings.json does not deny %s(%s): the hub's session does not write "
                                          "the registry its rule reads" % (tool, x))
    for n, rp in hub_records.policy_revisions(bundle):
        if n < 2:
            continue
        try:
            rev = load_json(rp)
        except (ValueError, UnicodeDecodeError):
            rev = None
        for e in (list(c.validator("hub_policy").iter_errors(rev)) if isinstance(rev, dict) else ["not an object"])[:3]:
            report.fail("B20", label, "%s is not a hub_policy card: %s" % (os.path.basename(rp), getattr(e, "message", e)))
        for tool in ("Edit", "Write"):
            if deny is not None and "%s(%s)" % (tool, os.path.basename(rp)) not in deny and "%s(v*_hub_policy.json)" % tool not in deny:
                report.fail("B20", label, ".claude/settings.json does not deny %s of %s" % (tool, os.path.basename(rp)))
    rules = os.path.join(bundle, "src", "hub_rules.py")
    if not os.path.isfile(rules):
        report.fail("B20", label, "a hub of template v5 or later carries src/hub_rules.py, which its src/bridge.py "
                                  "reads for the person's rule; it is missing")
    else:
        tv = (build or {}).get("template_version") if isinstance(build, dict) else None
        ref = (_in_tree(tree, "meta_agent/templates/%s/src/hub_rules.py" % tv) if tv else None) \
            or _in_tree(tree, "contracts/tools/hub_rules.py")
        if ref and sha256_of(ref) != sha256_of(rules):
            report.fail("B20", label, "src/hub_rules.py is not the bytes of %s: the hub carries the rule unchanged" % (
                "its template's src/hub_rules.py" if tv and "templates" in ref else "contracts/tools/hub_rules.py"))
    if deny is not None:
        for tool in ("Edit", "Write"):
            if "%s(hub_policy.json)" % tool not in deny:
                report.fail("B20", label, ".claude/settings.json does not deny %s(hub_policy.json): the policy is the "
                                          "person's, and the hub's session does not write it" % tool)


def run_bundle_checks(bundle, c, report, checks, knowledge_root, label=None, build=None, tree=None):
    bundle = os.path.abspath(bundle)
    label = label or rel(bundle, REPO)
    if not os.path.isdir(bundle):
        report.fail("B1", label, "bundle directory does not exist")
        report.ran.update(ch for ch in checks if isinstance(ch, str))
        return
    if is_hub_bundle(bundle):
        # a hub is judged by B20 and B2 in place of B1-B19 (tasks/033)
        if "B2" in checks:
            checkB2(bundle, label, report)
        if "B20" in checks:
            checkB20(bundle, label, report, c, build, tree)
        report.ran.update(ch for ch in checks if isinstance(ch, str))
        return
    if "B1" in checks:
        checkB1(bundle, label, report)
    if "B2" in checks:
        checkB2(bundle, label, report)
    if "B3" in checks:
        checkB3(bundle, label, report)
    if "B4" in checks:
        checkB4(bundle, label, report, knowledge_root)
    if "B5" in checks:
        checkB5(bundle, label, report)
    if "B6" in checks:
        checkB6(bundle, label, report)
    if "B7" in checks:
        checkB7(bundle, label, report, c)
    if "B8" in checks:
        checkB8(bundle, label, report)
    if "B9" in checks:
        checkB9(bundle, label, report)
    if "B11" in checks:
        checkB11(bundle, label, report)
    if "B15" in checks:
        checkB15(bundle, label, report)
    if "B16" in checks:
        checkB16(bundle, label, report)
    if "B17" in checks:
        checkB17(bundle, label, report)
    if "B18" in checks:
        checkB18(bundle, label, report)
    if "B19" in checks:
        checkB19(bundle, label, report)
    report.ran.update(ch for ch in checks if isinstance(ch, str))


def knowledge_root_for(tree):
    for base in (tree, REPO):
        k = os.path.join(base, "meta_agent", "knowledge")
        if os.path.isdir(k):
            return k
    return None


def bundles_of(cards, tree):
    """The bundles the tree's build cards point at: (label, path) per build card outside
    contracts/examples/, resolved against the judged tree first and the repository second."""
    out = []
    for path, data in cards:
        if data.get("card") != "build" or not isinstance(data.get("bundle_path"), str):
            continue
        if rel(path, tree).startswith("contracts/examples/"):
            continue  # a shape example of the card, not a build; the B fixtures live under rejected/
        bp = data["bundle_path"]
        candidates = [os.path.join(tree, *bp.split("/")), os.path.join(REPO, *bp.split("/"))]
        found = next((p for p in candidates if os.path.isdir(p)), candidates[0])
        out.append((rel(path, tree) + " -> " + bp, found, data))
    return out


# ----------------------------------------------------------------------------
# check 18: a wiki page renders one record and adds nothing to it (tasks/003)
# ----------------------------------------------------------------------------
WIKI_LINK_RE = re.compile(r"\[\[([^\]|#]+)(?:[|#][^\]]*)?\]\]")
WIKI_RECORD_RE = re.compile(r"^- record: `([^`]+)`[ \t]*$", re.M)
WIKI_H1_RE = re.compile(r"^#[ \t]+(.+?)[ \t]*$", re.M)
CODE_SPAN_RE = re.compile(r"`[^`\n]*`")


def json_strings(obj, out):
    if isinstance(obj, str):
        out.add(obj)
    elif isinstance(obj, dict):
        for v in obj.values():
            json_strings(v, out)
    elif isinstance(obj, list):
        for v in obj:
            json_strings(v, out)


def wiki_record(page_path, tree):
    """(text, record path relative to the tree, record, error) for one page; a directory record is an artifact."""
    text = open(page_path, encoding="utf-8").read()
    m = WIKI_RECORD_RE.search(text)
    if not m:
        return text, None, None, "names no record line (- record: `<path>`)"
    relp = m.group(1).strip()
    full = os.path.abspath(os.path.join(tree, relp))
    if not full.startswith(os.path.abspath(tree)):
        return text, relp, None, "record %s lies outside the judged tree" % relp
    if os.path.isdir(full):
        return text, relp, {"_artifact": relp}, None
    if not os.path.isfile(full):
        return text, relp, None, "record %s does not exist" % relp
    try:
        data = load_json(full)
    except (ValueError, UnicodeDecodeError):
        return text, relp, None, "record %s is not JSON" % relp
    if not (isinstance(data, dict) and isinstance(data.get("card"), str) and data.get("id")):
        return text, relp, None, "record %s is not a card" % relp
    return text, relp, data, None


def wiki_node(data):
    return "%s@r%d" % (data["id"], data.get("revision", 1))


def wiki_related(a_rel, a, b_rel, b):
    """True when one record names the other (its id, path or file name), or both are revisions of one id."""
    def names(rel_path, d):
        out = {rel_path, os.path.basename(rel_path.rstrip("/"))}
        if "_artifact" not in d:
            out.add(d["id"])
        return out

    def values(d):
        out = set()
        if "_artifact" not in d:
            json_strings(d, out)
        return out
    if "_artifact" not in a and "_artifact" not in b and a["id"] == b["id"]:
        return True
    return bool(names(b_rel, b) & values(a)) or bool(names(a_rel, a) & values(b))


WIKI_GRAPH_RE = re.compile(r'<script id="wiki-graph" type="application/json">(.*?)</script>', re.S)
EXTERNAL_RE = re.compile(r"""\b(?:src|href)\s*=\s*["']?\s*(?:[a-z][a-z0-9+.-]*:)?//""", re.I)


def check18_graph(path, pages, info, report, tree):
    """graph.html (tasks/004): nothing from another host; nodes are pages with their records' card and status;
    every edge is a link one of its two pages holds."""
    label = rel(path, tree)
    text = open(path, encoding="utf-8").read()
    if EXTERNAL_RE.search(text):
        report.fail(18, label, "loads a resource from another host")
    m = WIKI_GRAPH_RE.search(text)
    if not m:
        report.fail(18, label, "carries no wiki-graph data block")
        return
    try:
        data = json.loads(m.group(1))
        nodes, edges = list(data["nodes"]), list(data["edges"])
    except (ValueError, KeyError, TypeError):
        report.fail(18, label, "the wiki-graph data block is not {nodes, edges}")
        return
    for n in nodes:
        nid = n.get("id") if isinstance(n, dict) else None
        if nid not in pages or nid == "index":
            report.fail(18, label, "node %s has no page in this wiki" % nid)
            continue
        rec = info[nid][2]
        if rec is None:
            continue
        if "_artifact" in rec:
            if n.get("status") != "artifact":
                report.fail(18, label, "node %s is an artifact and says status %s" % (nid, n.get("status")))
        elif (n.get("card"), n.get("status")) != (rec.get("card"), rec.get("status")):
            report.fail(18, label, "node %s says %s/%s; its record says %s/%s" % (
                nid, n.get("card"), n.get("status"), rec.get("card"), rec.get("status")))
    for e in edges:
        if not (isinstance(e, list) and len(e) == 3):
            report.fail(18, label, "edge %s is not [source, relation, target]" % (e,))
            continue
        src, relation, tgt = e
        if src not in pages or tgt not in pages:
            report.fail(18, label, "edge %s %s %s names a node with no page" % (src, relation, tgt))
            continue
        if "[[%s]]" % tgt not in info[src][0] and "[[%s]]" % src not in info[tgt][0]:
            report.fail(18, label, "edge %s %s %s is on neither page" % (src, relation, tgt))


def check18(md_by_dir, report, tree):
    for d in sorted(md_by_dir):
        if os.path.basename(d) != "wiki":
            continue
        pages = {os.path.splitext(os.path.basename(p))[0]: p for p in md_by_dir[d]}
        report.wiki_pages = getattr(report, "wiki_pages", 0) + len(pages)
        info = {}
        for stem, p in sorted(pages.items()):
            label = rel(p, tree)
            if stem == "index":
                info[stem] = (open(p, encoding="utf-8").read(), None, None)
                continue
            text, relp, data, err = wiki_record(p, tree)
            if err:
                report.fail(18, label, err)
                info[stem] = (text, None, None)
                continue
            if "_artifact" not in data:
                want = wiki_node(data)
                h1 = WIKI_H1_RE.search(text)
                if not h1 or h1.group(1) != want:
                    report.fail(18, label, "the title is not %s, the record's id and revision" % want)
                if stem != want:
                    report.fail(18, label, "the file is not named %s.md" % want)
            info[stem] = (text, relp, data)
        for stem, (text, relp, data) in sorted(info.items()):
            label = rel(pages[stem], tree)
            for m in WIKI_LINK_RE.finditer(text):
                target = m.group(1).strip()
                if target not in pages:
                    report.fail(18, label, "[[%s]] names no page of this wiki" % target)
                    continue
                t_text, t_rel, t_data = info[target]
                if data is None or t_data is None:
                    continue
                if not wiki_related(relp, data, t_rel, t_data):
                    report.fail(18, label, "[[%s]] is a relation neither record holds" % target)
            body = WIKI_H1_RE.sub(" ", text, count=1)
            body = WIKI_RECORD_RE.sub(" ", body)
            body = CODE_SPAN_RE.sub(" ", body)
            body = WIKI_LINK_RE.sub(" ", body)
            for s in STRIP_RES:
                body = s.sub(" ", body)
            available = set()
            if data is not None and "_artifact" not in data:
                json_numbers(data, available)
            for n in NUM_RE.finditer(body):
                try:
                    val = float(n.group(0))
                except ValueError:
                    continue
                if val not in available:
                    report.fail(18, label, "number %s is in no field of the record this page renders" % n.group(0))
        graph = os.path.join(d, "graph.html")
        if os.path.isfile(graph):
            check18_graph(graph, pages, info, report, tree)


# ----------------------------------------------------------------------------
# check 26: which kind of multiscale work a request is, the person's answer at intake (meta_agent/tasks/037)
# ----------------------------------------------------------------------------
INTAKE_RE = re.compile(r"^(?:v([0-9]+)_)?intake\.json$")


def _latest_intake(folder):
    """The latest revision of the intake in a request's folder, as (path, card), or (None, None)."""
    best = None
    for name in os.listdir(folder) if os.path.isdir(folder) else []:
        m = INTAKE_RE.match(name)
        if m:
            n = int(m.group(1)) if m.group(1) else 1
            if best is None or n > best[0]:
                best = (n, os.path.join(folder, name))
    if best is None:
        return None, None
    try:
        return best[1], load_json(best[1])
    except (ValueError, UnicodeDecodeError, OSError):
        return best[1], None


def check26(cards, c, report, tree):
    """Where a request joins two or more engines or scales, its intake says which kind of multiscale work it is
    in the person's words, never inferred: the kind's question is an entry of questions_for_the_person, and a
    kind other than unknown quotes that entry's answer verbatim; a hand-over's requests name each other and read
    the same kind; a coupling tool or an ensemble toolkit is one request for one tool, naming the engines behind
    it (the person, 2026-12-01, 'Yes, design it'; tasks/037)."""
    for path, data in cards:
        if card_name(data) != "intake" or not isinstance(data.get("multiscale"), dict):
            continue
        folder = os.path.dirname(os.path.abspath(path))
        latest, _ = _latest_intake(folder)
        if latest is None or os.path.realpath(latest) != os.path.realpath(path):
            continue
        r = rel(path, tree)
        ms = data["multiscale"]
        kind = ms.get("kind")
        q = next((x for x in data.get("questions_for_the_person") or []
                  if isinstance(x, dict) and x.get("n") == ms.get("asked")), None)
        if q is None:
            report.fail(26, r, "the kind of multiscale work is asked by question %r, which the intake does not hold; "
                               "the kind is the person's, asked at intake" % ms.get("asked"))
            continue
        answer = q.get("answer") if isinstance(q.get("answer"), dict) else None
        if kind == "unknown":
            if answer is not None:
                report.fail(26, r, "question %s is answered, and the kind still reads unknown" % ms.get("asked"))
        else:
            said = (ms.get("words") or {}).get("verbatim")
            if answer is None or answer.get("verbatim") != said:
                report.fail(26, r, "the kind %r is not the person's answer to question %s, word for word; a kind is "
                                   "never inferred" % (kind, ms.get("asked")))
        if kind == "handover":
            for rid in ms.get("with") or []:
                ppath, partner = _latest_intake(os.path.join(os.path.dirname(folder), rid))
                pms = (partner or {}).get("multiscale") if isinstance(partner, dict) else None
                if not isinstance(pms, dict):
                    report.fail(26, r, "the hand-over names request %s, whose intake reads no kind of multiscale work" % rid)
                elif pms.get("kind") != "handover" or data.get("rid") not in (pms.get("with") or []):
                    report.fail(26, r, "request %s reads %r and does not name %s back; the members of one hand-over "
                                       "read the same kind and name each other" % (rid, pms.get("kind"), data.get("rid")))
        elif kind in ("coupling_tool", "ensemble_toolkit"):
            if len(data.get("tools") or []) > 1:
                report.fail(26, r, "a %s is one request for one tool; this intake carries %d tools" % (
                    kind, len(data.get("tools") or [])))
            if (data.get("tool") or {}).get("kind") not in ("engine", "analysis_software"):
                report.fail(26, r, "the request of a %s is for the tool that runs the scales together, an engine or "
                                   "a program; its tool is of kind %r" % (kind.replace("_", " "), (data.get("tool") or {}).get("kind")))


# ----------------------------------------------------------------------------
# check 28: a test's summary shared through git (the person, 2026-12-03, docs/ideas/20261203.md; tasks/038)
# ----------------------------------------------------------------------------
LEDGER_NAME_RE = re.compile(r"^(?:v[0-9]+_)?(.+)\.json$")


def _fault_ids(tree):
    ids = set()
    path = os.path.join(tree, "meta_agent", "failures.jsonl")
    if not os.path.isfile(path):
        return ids
    with open(path, encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            try:
                d = json.loads(line)
            except ValueError:
                continue
            fault = (d.get("detail") or {}).get("fault") if isinstance(d, dict) else None
            if isinstance(fault, str):
                ids.add(fault)
    return ids


def check28(cards, c, report, tree):
    """A test, once read, is summed up in a ledger entry that git carries between computers: the computer is one
    the person gave a tag, the file is named for the computer and the run, the stage it stopped at is one of its
    stages, each failure line it names stands in meta_agent/failures.jsonl, and the brief it names is committed
    (the person, 2026-12-03, 'Summary ledger only (Recommended)'; tasks/038)."""
    faults = None
    machines = c.seats.get("machines") or {}
    for path, data in cards:
        if card_name(data) != "test_ledger_entry":
            continue
        r = rel(path, tree)
        machine, run = data.get("machine"), data.get("run")
        if machine not in machines:
            report.fail(28, r, "the test ran on a computer tagged %r, which is no tag the person gave (contracts/seats.json "
                               "machines)" % machine)
        m = LEDGER_NAME_RE.match(os.path.basename(path))
        if isinstance(machine, str) and isinstance(run, str) and (m is None or m.group(1) != machine + "-" + run.replace("/", "-")):
            report.fail(28, r, "a ledger entry is named <machine>-<run, '/' as '-'>.json, here %s-%s.json" % (
                machine, run.replace("/", "-")))
        stages = [s.get("stage") for s in data.get("stages") or [] if isinstance(s, dict)]
        at = (data.get("stopped") or {}).get("at")
        if at is not None and at not in stages:
            report.fail(28, r, "the test stopped at %r, a stage its list does not hold" % at)
        problems = [p for p in data.get("problems") or [] if isinstance(p, dict)]
        if problems and faults is None:
            faults = _fault_ids(tree)
        for p in problems:
            if p.get("failure") not in faults:
                report.fail(28, r, "it names failure line %r, which meta_agent/failures.jsonl does not hold; what a test "
                                   "shows enters as a failure line first" % p.get("failure"))
        brief = (data.get("tested") or {}).get("brief")
        if isinstance(brief, str) and not os.path.isfile(os.path.join(tree, brief)):
            report.fail(28, r, "the brief %s is not in the tree; a test's brief is committed" % brief)


# ----------------------------------------------------------------------------
# check 27: no Korean character in a file (the person, 2026-12-01, docs/ideas/20261201.md)
# ----------------------------------------------------------------------------
KOREAN_RE = re.compile("[\u1100-\u11ff\u3130-\u318f\uac00-\ud7a3]")
KOREAN_LEGACY = os.path.join(HERE, "korean_legacy.json")
SKIP_DIRS = {".git", "__pycache__", "node_modules", ".venv"}


def _tree_files(tree):
    """The files of a judged tree, relative to it: git's tracked files where the tree is a working copy,
    else every file under it."""
    p = subprocess.run(["git", "-C", tree, "ls-files", "-z", "--", "."], capture_output=True)
    if p.returncode == 0 and p.stdout:
        return [x for x in p.stdout.decode("utf-8", "replace").split("\0") if x]
    out = []
    for root, dirs, names in os.walk(tree):
        dirs[:] = [d for d in dirs if d not in SKIP_DIRS]
        for n in names:
            out.append(os.path.relpath(os.path.join(root, n), tree).replace(os.sep, "/"))
    return out


def _json_strings(x):
    if isinstance(x, str):
        yield x
    elif isinstance(x, dict):
        for k, v in x.items():
            yield k
            for t in _json_strings(v):
                yield t
    elif isinstance(x, list):
        for v in x:
            for t in _json_strings(v):
                yield t


def _korean_in(name, text):
    """(line, what) of the first Korean character in a file's text, read as it is and, for JSON or a JSON log,
    through its escapes as well; or None."""
    m = KOREAN_RE.search(text)
    if m:
        return text.count("\n", 0, m.start()) + 1, "a Korean character"
    if name.endswith(".json") or name.endswith(".jsonl"):
        for i, line in enumerate(text.splitlines() if name.endswith(".jsonl") else [text], 1):
            try:
                data = json.loads(line)
            except ValueError:
                continue
            if any(KOREAN_RE.search(t) for t in _json_strings(data)):
                return (i if name.endswith(".jsonl") else 1), "a Korean character written as an escape"
    return None


def check27(tree, report, include_rejected=False):
    """No file holds a Korean character, so that none remains when the system is published (the person,
    2026-12-01, 'No Korean left in the repository's files'). A file of contracts/korean_legacy.json, a record or
    a template written before the check, keeps one only inside the bytes the list gives it."""
    try:
        legacy = (load_json(KOREAN_LEGACY) or {}).get("files") or {}
    except (OSError, ValueError, UnicodeDecodeError):
        legacy = {}
    for name in _tree_files(tree):
        if not include_rejected and name.startswith("contracts/examples/rejected/"):
            continue
        path = os.path.join(tree, *name.split("/"))
        try:
            with open(path, "rb") as f:
                raw = f.read()
            text = raw.decode("utf-8")
        except (OSError, UnicodeDecodeError):
            continue
        if name in legacy:
            keep = legacy[name]
            if not isinstance(keep, int):
                continue
            rest = raw[keep:].decode("utf-8", "ignore")
            found = _korean_in(name, rest)
            if found:
                line, what = found
                report.fail(27, name, "%s past the %d bytes it held when check 27 landed (its line %d of what "
                                      "follows them): a record keeps the Korean it was written with, and nothing "
                                      "new adds any" % (what, keep, line))
            continue
        found = _korean_in(name, text)
        if found:
            line, what = found
            report.fail(27, name, "line %d holds %s; every file is in English, the person's words in an English "
                                  "rendering (root CLAUDE.md)" % (line, what))


def run_static(tree, c, report, checks, include_rejected=False):
    cards, md_by_dir = scan(tree, report, include_rejected=include_rejected)
    if 1 in checks:
        check1(cards, c, report, tree)
    if 2 in checks:
        check2(cards, c, report, tree)
    if 3 in checks:
        check3(cards, md_by_dir, report, tree)
    if 4 in checks:
        check4(cards, c, report, tree)
    if 5 in checks:
        check5(cards, c, report, tree)
    if 19 in checks:
        check19(cards, c, report, tree)
    if 8 in checks:
        check8(cards, c, report, tree)
    if 7 in checks:
        check7_static(cards, c, report, tree)
    if 11 in checks:
        check11(cards, c, report, tree)
    if 15 in checks:
        check15(cards, c, report, tree)
    if 16 in checks:
        check16(cards, c, report, tree)
    if 17 in checks:
        check17(cards, c, report, tree)
    if 18 in checks:
        check18(md_by_dir, report, tree)
    if 20 in checks:
        check20(tree, c, report)
    if 21 in checks:
        check21(tree, c, report)
    if 22 in checks:
        check22(tree, c, report, include_rejected)
    if 24 in checks:
        check24(tree, c, report, include_rejected)
    if 12 in checks:
        check12(cards, c, report, tree)
    if 25 in checks:
        check25(cards, c, report, tree)
    if 26 in checks:
        check26(cards, c, report, tree)
    if 27 in checks:
        check27(tree, report, include_rejected)
    if 28 in checks:
        check28(cards, c, report, tree)
    report.ran.update(ch for ch in checks if isinstance(ch, int))
    card_dirs = {os.path.dirname(p) for p, _ in cards}
    return len(cards), sum(len(v) for d, v in md_by_dir.items() if d in card_dirs), cards


def run_scenario(path, c, report, checks):
    sc = load_json(path)
    label = rel(path, REPO)
    changes = [(ch["status"], ch["path"]) for ch in sc.get("changes", [])]
    merge_texts = None
    if isinstance(sc.get("merge"), dict):
        # a merge commit: "changes" are against the first parent ("old" its texts, "new" the merged ones);
        # merge.heads[i].changes against each other parent and .texts its texts; merge.base the base's texts
        heads = sc["merge"].get("heads", [])
        differs = [{ch["path"] for ch in h.get("changes", [])} for h in heads]

        def merge_texts(p):
            return sc["merge"].get("base", {}).get(p), \
                [sc.get("old", {}).get(p)] + [h.get("texts", {}).get(p) for h in heads]

        def seats_texts():
            return merge_texts(seat_rules.SEATS_REL)[1], sc.get("new", {}).get(seat_rules.SEATS_REL)
        changes = merge_own_changes(changes, differs, seats_texts)
        label += " (merge: %d of %d paths the merging seat's own)" % (len(changes), len(sc.get("changes", [])))
    if sc.get("check") == 6 and 6 in checks and isinstance(sc.get("seats"), dict):
        check6_table(sc["seats"], report, label)
    if sc.get("check") == 6 and 6 in checks and (changes or "seats" not in sc):
        texts = None
        if "old" in sc or "new" in sc:
            def texts(p):
                return sc.get("old", {}).get(p), sc.get("new", {}).get(p)
        check6_changes(c, report, sc.get("committer_email"), changes, label, report_only=sc.get("report_only", False),
                       old_new=texts, day=sc.get("day"))
    if sc.get("check") == 20 and 20 in checks:
        check20_changes(c, report, sc.get("committer_email"), changes, label)
    if sc.get("check") == 21 and 21 in checks:
        check21_changes(c, report, sc.get("committer_email"), changes, label)
    if sc.get("check") == 7 and 7 in checks:
        old = sc.get("old", {})
        new = sc.get("new", {})
        check7_changes(c, report, changes, label, lambda p: (old.get(p), new.get(p)), merge_texts=merge_texts)


def head_sha():
    try:
        return git("rev-parse", "--short", "HEAD").strip()
    except Exception:
        return "none"


def expect_fail(c, checks, strict, quiet):
    fixtures = sorted(d for d in os.listdir(REJECTED) if os.path.isdir(os.path.join(REJECTED, d)))
    total = len(fixtures)
    rejected = 0
    exp_total = 0
    exp_rejected = 0
    for name in fixtures:
        d = os.path.join(REJECTED, name)
        expect_path = os.path.join(d, "EXPECT")
        if not os.path.exists(expect_path):
            print("ACCEPTED %-55s no EXPECT file" % name)
            continue
        expected = sorted({parse_check(m) for m in re.findall(r"check\s+(B?\d+)", open(expect_path, encoding="utf-8").read())}, key=check_key)
        sub = Report(quiet=True)
        run_static(d, c, sub, checks, include_rejected=True)
        fixture_bundle = os.path.join(d, "bundle")
        if os.path.isdir(fixture_bundle):
            kroot = os.path.join(d, "knowledge")
            run_bundle_checks(fixture_bundle, c, sub, checks, kroot if os.path.isdir(kroot) else None, label=name + "/bundle")
        scenario = os.path.join(d, "scenario.json")
        if os.path.exists(scenario):
            run_scenario(scenario, c, sub, checks)
        got = sub.failed_checks()
        hit = [e for e in expected if e in got]
        exp_total += len(expected)
        exp_rejected += len(hit)
        ok = len(hit) == len(expected) and expected
        if ok:
            rejected += 1
        line = "%s %-55s expected %s got FAIL %s" % ("rejected" if ok else "ACCEPTED", name, expected, got)
        if not quiet or not ok:
            print(line)
            if not ok and not quiet:
                for ch, p, m in sub.fails:
                    print("    FAIL check %s %s: %s" % (ch, p, m))
    verdict = "PASS" if (rejected == total and exp_rejected == exp_total and total > 0) else "FAIL"
    print("expect-fail: %d of %d fixtures rejected; %d of %d expected checks rejected; checks run %s" % (
        rejected, total, exp_rejected, exp_total, sorted(checks, key=check_key)))
    print("VERDICT %s mode=expect-fail tree=%s head=%s fixtures=%d rejected=%d expected_checks=%d rejected_checks=%d" % (
        verdict, REJECTED.replace(os.sep, "/"), head_sha(), total, rejected, exp_total, exp_rejected))
    return 0 if verdict == "PASS" else 1


def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("tree", nargs="?", default=REPO, help="the tree to judge (default: the repository)")
    ap.add_argument("--checks", default=None, help="comma-separated subset of the implemented checks")
    ap.add_argument("--staged", action="store_true", help="also judge the index: checks 6 and 7")
    ap.add_argument("--commit-range", default=None, help="also judge commits A..B: checks 6 and 7")
    ap.add_argument("--expect-fail", action="store_true", help="every fixture in contracts/examples/rejected/ must be refused")
    ap.add_argument("--bundle", default=None, help="judge one built bundle with the B checks only")
    ap.add_argument("--strict", action="store_true", help="PENDING counts as failure")
    ap.add_argument("--quiet", action="store_true")
    args = ap.parse_args(argv)

    checks = set(IMPLEMENTED) | set(B_IMPLEMENTED)
    if args.checks:
        checks = {parse_check(x) for x in args.checks.split(",") if x.strip()}
        unknown = checks - set(IMPLEMENTED) - set(B_IMPLEMENTED)
        if unknown:
            ap.error("checks %s are not implemented (implemented: %s and %s)" % (sorted(unknown, key=check_key), IMPLEMENTED, B_IMPLEMENTED))
    c = Contracts()

    if args.expect_fail:
        return expect_fail(c, checks, args.strict, args.quiet)

    tree = os.path.abspath(args.tree)
    report = Report(quiet=args.quiet)
    if args.bundle:
        b_checks = {ch for ch in checks if isinstance(ch, str)}
        bundle = os.path.abspath(args.bundle)
        run_bundle_checks(bundle, c, report, b_checks, knowledge_root_for(tree))
        failed, pending = len(report.fails), len(report.pendings)
        verdict = "PASS" if failed == 0 else "FAIL"
        print("1 bundle judged; %d failed, %d pending; checks run %s" % (failed, pending, sorted(b_checks, key=check_key)))
        print("VERDICT %s mode=bundle tree=%s head=%s bundles=1 failed=%d pending=%d failed_checks=%s" % (
            verdict, bundle.replace(os.sep, "/"), head_sha(), failed, pending, report.failed_checks()))
        return 0 if verdict == "PASS" else 1
    n_cards, n_md, cards = run_static(tree, c, report, checks)
    if 6 in checks and tree == REPO:
        check6_table(c.seats, report, "contracts/seats.json")
    bundles = bundles_of(cards, tree)
    for label, path, build in bundles:
        run_bundle_checks(path, c, report, checks, knowledge_root_for(tree), label=label, build=build, tree=tree)
    n_changes = n_commits = None
    if args.staged and (6 in checks or 7 in checks or 20 in checks or 21 in checks):
        n_changes = run_staged(c, report, checks)
    if args.commit_range and (6 in checks or 7 in checks or 20 in checks or 21 in checks):
        n_commits = run_commit_range(c, report, args.commit_range, checks)

    failed = len(report.fails)
    pending = len(report.pendings)
    verdict = "PASS" if failed == 0 and (pending == 0 or not args.strict) else "FAIL"
    extra = ""
    if n_changes is not None:
        extra += " staged_changes=%d" % n_changes
    if n_commits is not None:
        extra += " commits=%d" % n_commits
    print("%d cards, %d md files, %d wiki page(s), %d bundle(s) judged; %d failed, %d pending; checks run %s" % (
        n_cards, n_md, getattr(report, "wiki_pages", 0), len(bundles), failed, pending, sorted(checks, key=check_key)))
    shown = GIT_REPO.replace(os.sep, "/") + "@index" if EXPORTED and tree == REPO else tree.replace(os.sep, "/")
    print("VERDICT %s tree=%s head=%s cards=%d md=%d bundles=%d failed=%d pending=%d failed_checks=%s%s" % (
        verdict, shown, head_sha(), n_cards, n_md, len(bundles), failed, pending, report.failed_checks(), extra))
    return 0 if verdict == "PASS" else 1


if __name__ == "__main__":
    sys.exit(main())
