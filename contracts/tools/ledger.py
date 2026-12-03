#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""contracts/tools/ledger.py -- the tests' summaries that git carries between computers (plan.md 14-44, tasks/038).

  python contracts/tools/ledger.py path --machine TAG --run RUN   where the entry of one test is written
  python contracts/tools/ledger.py list [--machine TAG]           one line per test, oldest first
  python contracts/tools/ledger.py stops                          how many tests stopped for each reason, and at which stage

A test, once read, is summed up in one file, meta_agent/eval/ledger/<machine>-<run, '/' as '-'>.json, a
`test_ledger_entry` card written by the seat that read the test (the person, 2026-12-03, "Summary ledger
only (Recommended)", docs/ideas/20261203.md). The transcripts and the collection stay in the computer's log
folder and are never committed. The folder is an append-only root: a correction is v<N>_<name>, and this
tool reads the latest revision of each. Check 28 judges each entry. Standard library only.
"""
import argparse
import json
import os
import re
import sys

REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
LEDGER_REL = "meta_agent/eval/ledger"
REV_RE = re.compile(r"^(?:v([0-9]+)_)?(.+\.json)$")


def entry_name(machine, run):
    return "%s-%s.json" % (machine, run.replace("/", "-"))


def read(tree):
    """The latest revision of every entry, as a list of cards, oldest first."""
    folder = os.path.join(tree, *LEDGER_REL.split("/"))
    latest = {}
    if os.path.isdir(folder):
        for name in sorted(os.listdir(folder)):
            m = REV_RE.match(name)
            if not m:
                continue
            n = int(m.group(1)) if m.group(1) else 1
            base = m.group(2)
            if base not in latest or n > latest[base][0]:
                latest[base] = (n, os.path.join(folder, name))
    out = []
    for _, path in latest.values():
        try:
            with open(path, encoding="utf-8") as f:
                data = json.load(f)
        except (ValueError, OSError):
            continue
        if isinstance(data, dict) and data.get("card") == "test_ledger_entry":
            out.append(data)
    out.sort(key=lambda d: (str(d.get("created_at")), str(d.get("machine")), str(d.get("run"))))
    return out


def last_alone(entry):
    """The last stage, in order, that went without the person's word before the first that did not."""
    last = None
    for s in entry.get("stages") or []:
        if s.get("reached") != "alone":
            break
        last = s.get("stage")
    return last


def line(entry):
    tested = entry.get("tested") or {}
    stopped = entry.get("stopped") or {}
    faults = ",".join(p.get("failure", "?") for p in entry.get("problems") or []) or "-"
    return "%s  %-8s %-28s %-10s %-34s alone to %-12s stopped %s%s  failures %s" % (
        entry.get("created_at"), entry.get("machine"), entry.get("run"), tested.get("kind"), tested.get("subject"),
        last_alone(entry) or "-", stopped.get("because"), (" at " + stopped["at"]) if stopped.get("at") else "", faults)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--tree", default=REPO)
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("path")
    p.add_argument("--machine", required=True)
    p.add_argument("--run", required=True)
    p = sub.add_parser("list")
    p.add_argument("--machine", default=None)
    sub.add_parser("stops")
    args = ap.parse_args(argv)

    if args.cmd == "path":
        print("%s/%s" % (LEDGER_REL, entry_name(args.machine, args.run)))
        return 0
    entries = read(args.tree)
    if args.cmd == "list":
        shown = [e for e in entries if args.machine in (None, e.get("machine"))]
        for e in shown:
            print(line(e))
        print("%d test(s) in %s" % (len(shown), LEDGER_REL))
        return 0
    counts = {}
    for e in entries:
        s = e.get("stopped") or {}
        key = (s.get("because"), s.get("at") or "-")
        counts[key] = counts.get(key, 0) + 1
    for (because, at), n in sorted(counts.items(), key=lambda kv: (-kv[1], str(kv[0]))):
        print("%4d  %-15s at %s" % (n, because, at))
    print("%d test(s) in %s" % (len(entries), LEDGER_REL))
    return 0


if __name__ == "__main__":
    sys.exit(main())
