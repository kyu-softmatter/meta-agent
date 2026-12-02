#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""contracts/tools/hub_records.py -- what check 25 reads of a hub's later records (meta_agent/tasks/035, at the meta
role's ask 20261201-meta-macbook-20261201-1-2): a policy's later revisions (from hub_rules.py, which a hub carries), the words of a held entry that keep it
the person's, and the strings of a card a release quotes. Read by contracts/validate.py; a hub carries
contracts/tools/hub_rules.py and the bridge, not this file. Standard library only.
"""
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from hub_rules import POLICY_RE, latest_policy, policy_revisions  # noqa: E402,F401  (one source, which a hub carries)

# what a held entry waits on that stays the person's whatever the hub's policy (root CLAUDE.md, MP4; the same words
# a hub's src/hub.py of template v5 refuses a release on)
PERSONS_OWN = re.compile(r"safety|tolerance|threshold|permission", re.I)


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
