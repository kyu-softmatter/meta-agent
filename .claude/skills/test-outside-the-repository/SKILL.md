---
name: test-outside-the-repository
description: Test the Meta-Agent or a built bundle in a folder outside this repository that may be removed at any time, collect what the test sessions did, and bring what they showed back as records. Use when the person asks for a test of the agent or of a bundle, when a build or a template version is to be watched with a fresh session, when a collection is to be read for faults, and before a test folder is removed.
---

# Test outside the repository

A test is a *run*: a folder made from the committed head, in which sessions are opened, and which may be removed at any time. What the sessions did is kept in the log folder, which stays. Every command runs from the repository root.

## Make a run

1. **Know where.** `python contracts/tools/testfolder.py where` prints the test folder and the log folder of this computer. If one has not been said, ask the person; never choose a folder.
2. **Commit what is to be tested.** A run is the committed head and nothing else; the tool says how many uncommitted paths it left out.
3. **Make it.** `python contracts/tools/testfolder.py make` writes a clone of the repository, whose origin is a copy inside the run that never moves, and a copy of the newest build of every agent. `--bundle <build folder>` names builds instead, `--no-clone` and `--no-bundles` leave a part out. It prints the folder to open a session in for each. The clone is blind by default: it holds no test plans or briefs (meta_agent/eval), none of the person's recorded answers (docs/ideas), no card of a task that runs a test, with its row in the index and its claims, and none of the notes between seats, which quote the person and carry this repository's pending asks; the lab's profile, the failures and the cases stay, and `make` prints what it left out. `--not-blind` makes a clone that holds everything, and is used only on the person's word. A run's name is never used again, and it is unique across the category folders too: when each kind of test keeps its runs under `--root <test folder>/<category>` and `--logs <log folder>/<category>`, a new name passes by every name standing in the configured test folder and log folder and in the category folders directly under them, so a record that names a run names one.

A bundle that a session built in the clone of an earlier run, and that is in no commit here, is tested standing alone from that clone: `python contracts/tools/testfolder.py make --no-clone --source <that run's repo folder> --bundle <its build folder>`. With `--source`, a relative `--bundle` is read from the source repository, not from this one, and it must still lie inside that repository. Make it before the earlier run is removed.

## Run the sessions

- **From the command line, with nobody present.** `python contracts/tools/testfolder.py session <run> <item> --brief <file> --model <model> --effort <effort>` runs one session in an item and waits for it; start it in the background when several run at once. It is given what the folder gives and nothing of the session that started it: not the account's own plugins, skills or connector servers, only the item's own settings and servers, and the skills built into the command-line claude, which no option removes. Its temporary folder and its programs' cache (the XDG cache) are inside the run, so what it leaves there goes when the run is wiped. It runs in the permission mode the person chose for tests. What it was asked and what the command printed are kept in the log folder. What a session says of its own model or effort is not evidence of it, since a session cannot read its own level: the collection reads both from the command the session was started with.
- **If the command says it could not log in,** the person signs the command-line `claude` in once at a terminal. A session never types a credential.
- **Through the application** only when the person wants to watch a session there, and only on a turn the person started. Such a session is also given the application's instructions for a session another one opened, and they point it at a notes folder in which the earlier sessions opened from the same session wrote their reports: a test opened that way can read how earlier runs went. Read from its calls whether it did, and say in your report which way each was run and what it read there.
- **Fresh, always.** A fork carries this repository's conversation into the folder, and the test is of what the folder alone gives.
- **The brief** is what a user of the agent would say, and nothing of how. The briefs in use are files in the folder of briefs under meta_agent/eval, one per kind of item, so that a later run is asked in the same words; a new one is added there. In a bundle: its start task and a question of the kind it was built for. In the clone: the role, and the person's request as the person gave it. Name no rule, skill or file of this repository to a bundle's session; a bundle stands alone.
- **The level** of each session comes from the `choose-session-level` skill, and the person's word holds over it. The collection says what each ran on.
- Leave the run alone while a session works in it.

## Collect, then read

`python contracts/tools/testfolder.py collect <run>` writes a new collection in the log folder and prints one line per session and per item. In it:

- `collection.json` — for each session what it was asked, the model, the skills it loaded, the library skills its commands named for a bundle's skill runner and how often (a command that loops is counted as one), how often it asked the person, how it looked for sources (web searches, web fetches, shell fetches), the files it wrote and which of them lie outside the folder it was opened in; for each bundle the files added, changed and removed, the skill runs its runner recorded there by skill, over all its sessions, and the folders of an environment or a cache an install made there, each with how many files it holds, which are listed and not copied; for the clone the commits, what is uncommitted, the material cards it added by their state and how many a seat found itself, and the gate's verdict line; and what the collection cannot show.
- `sessions/<item>/<session>.said.md` — what the session itself wrote to its reader, in order; its report is the last part. Start here: a session says what it could not find and what was unclear.
- `sessions/<item>/<session>.calls.jsonl` — every tool call in order, with the command, the file or the skill, and for a call that ended in an error the error's text. Read this before you rerun anything: it is the text of what the session ran.
- `sessions/<item>/<session>.jsonl` — the transcript as the application wrote it.
- `items/<item>/` — the changed files themselves, and for the clone the difference from the head it was made at.

A session removed from the application before the collection has left no transcript. Collect before a session is removed there.

## From a collection to the repository

Each fault goes where a failure goes, written by the seat that owns the path:

- a line in `meta_agent/failures.jsonl`, and a `case` when a cause is found (the `validate-and-record` skill);
- a fault in a bundle's text or scripts: a later template version, never an edit of a build;
- a check, a schema, a session skill or a `CLAUDE.md` that should change: a note to the design role, `python contracts/tools/notes.py ask --seat <your seat> --to design --task <id> "…"`, committed alone;
- what was watched and what was not: the task card;
- the test as a whole, once its failure lines are in: one ledger entry, a `test_ledger_entry` card at the path `python contracts/tools/ledger.py path --machine <tag> --run <run>` prints. It is a summary of what the collection shows: what was tested at which head and with which brief, each session's model, effort and permission mode as the collection reads them, each stage in order and whether it went alone, after the person's word or not at all, where the test stopped and why, the failure lines it led to, and the gate's verdict line. Commit it alone with `seat_commit.py`; a later reading is a new revision, never an edit. `python contracts/tools/ledger.py list` and `stops` read the entries of every computer.

Write a finding in your own words, and name the run, the collection and the session it was read from. Those are files on this computer and are not a record. Never commit a transcript, a calls file or a collection. A number in a test session's text is a model's and enters no card. A test decides no threshold.

## Remove

Remove a run when both roles have read its collection, not before. `python contracts/tools/testfolder.py wipe <run> --sessions` collects once more, removes the run's folder, and removes from the application's own folder the transcripts it has just collected of the sessions run in it; `--all` does it for every run that stands. A session the application lists is removed there, by the person's approval, before the run is. `python contracts/tools/testfolder.py status` lists every run, standing or removed, with its collections. The tool removes no folder but a run it made. A push from the clone ends in the run's own origin and goes with the run.
