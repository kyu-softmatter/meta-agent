#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""contracts/tools/hub_rules.py -- what a hub decides by itself under the person's policy (meta_agent/tasks/035).

The person, 2026-12-01 (docs/ideas/20261201.md): the hub is the only carrier between built agents
("허브만 전달자 (Recommended)"); it carries a hand-over between two of its members by itself where a fixed rule the
person set holds ("당신이 정한 고정 규칙 (Recommended)"), and holds it and asks the person where it does not
("보류하고 당신에게 묻기 (Recommended)"); it goes ahead with its own list after telling the person, where its
policy says tell_and_go ("Yes, as recommended").

The rule, for every value of a hand-over: the receiving build's envelope/handovers.json takes its name on the
hand-over's thread from its producer (declared); its unit is in the registry with an si_factor (registry_unit);
the hand-over is not held (not_held); its grade is not E6 (not_e6). Check 25 reads these functions; the bridge's
carry on the hub's trigger is to read the same ones. Standard library only.
"""
import json
import os
import re

RULE_CONDITIONS = ("declared", "registry_unit", "not_held", "not_e6")
POLICY_RE = re.compile(r"^(?:v([0-9]+)_)?hub_policy\.json$")
# what a held entry waits on that stays the person's whatever the policy (root CLAUDE.md, MP4; tasks/035)
PERSONS_OWN = re.compile(r"safety|tolerance|threshold|permission", re.I)


def _load(path):
    try:
        with open(path, encoding="utf-8") as f:
            return json.load(f)
    except (OSError, ValueError, UnicodeDecodeError):
        return None


def policy_revisions(hub):
    """[(revision, path)] of a hub's hub_policy.json and its later revisions v<N>_hub_policy.json, in order."""
    out = []
    for name in os.listdir(hub) if os.path.isdir(hub) else []:
        m = POLICY_RE.match(name)
        if m:
            out.append((int(m.group(1)) if m.group(1) else 1, os.path.join(hub, name)))
    return sorted(out)


def latest_policy(hub):
    """The path of a hub's latest policy revision, or None."""
    revs = policy_revisions(hub)
    return revs[-1][1] if revs else None


def persons_own(entry):
    """The word of a held entry (what, reason, needs) that keeps it the person's to release, or None."""
    said = " ".join(str((entry or {}).get(k) or "") for k in ("what", "reason", "needs")) if isinstance(entry, dict) else ""
    m = PERSONS_OWN.search(said)
    return m.group(0) if m else None


def strings_of(x):
    """Every string in a card, at any depth."""
    if isinstance(x, str):
        yield x
    elif isinstance(x, dict):
        for v in x.values():
            for t in strings_of(v):
                yield t
    elif isinstance(x, list):
        for v in x:
            for t in strings_of(v):
                yield t


def agreement_stands(hub, agreed):
    """The person's words agreeing to a question's list, or the hub's going ahead where its policy's list is
    tell_and_go and it told the person."""
    if not isinstance(agreed, dict):
        return False
    if agreed.get("by") == "hub":
        latest = latest_policy(hub)
        policy = _load(latest) if latest else None
        return bool(POLICY_RE.match(str(agreed.get("policy") or ""))) and isinstance(policy, dict) \
            and policy.get("card") == "hub_policy" and policy.get("list") == "tell_and_go" and bool(agreed.get("told_at"))
    return bool(str(agreed.get("words") or "").strip())


def registry_of(receiver):
    """The unit registry a receiving bundle converts through: its envelope/units.json, else contracts/units.json."""
    for path in (os.path.join(receiver, "envelope", "units.json"),
                 os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "units.json")):
        data = _load(path)
        if isinstance(data, dict) and isinstance(data.get("units"), dict):
            return data["units"]
    return None


def carry_rule_failures(card, receiver, units):
    """What of the rule does not hold for this hand-over carried into `receiver`, one line per failure, each
    beginning with its condition; empty when it all holds."""
    out = []
    takes = (_load(os.path.join(receiver, "envelope", "handovers.json")) or {}).get("takes") or []
    frm = (card.get("from") or {}).get("agent") if isinstance(card.get("from"), dict) else None
    if card.get("status") == "held":
        out.append("not_held: the hand-over is held")
    for n in card.get("numbers") or []:
        if not isinstance(n, dict):
            continue
        name = n.get("name")
        if not any(isinstance(t, dict) and t.get("name") == name and t.get("thread") == card.get("thread")
                   and t.get("from_agent") in (None, frm) for t in takes):
            out.append("declared: the receiving build declares no row taking %r on thread %s" % (name, card.get("thread")))
        u = units.get(n.get("unit")) if isinstance(units, dict) else None
        if not isinstance(u, dict) or u.get("si_factor") is None:
            out.append("registry_unit: %r of %r has no si_factor in the registry" % (n.get("unit"), name))
        if n.get("grade") == "E6":
            out.append("not_e6: %r is graded E6, a model's number" % name)
    return out
