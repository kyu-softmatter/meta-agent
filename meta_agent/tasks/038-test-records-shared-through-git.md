# 038 — Test records shared through git, until the end of March 2027

**Status:** open, 2026-12-03. Opened by `design-macbook-20261203-1` on the person's words of 2026-12-03 (`../../docs/ideas/20261203.md`, "Test records made and shared through git, until the end of March 2027"): "Not that you keep the test logs, but that you make them and share them through git." and "Summary ledger only (Recommended)" (both rendered in English).

**Seat:** the design part (the card, check 28 and its fixtures, the tool, the rule in `../../CLAUDE.md`, the step in the `test-outside-the-repository` skill, plan.md) is the design role's and lands first, on the macbook ("Let's do it only on the Mac", rendered in English). The meta part is every seat's that reads a test from then on: one entry per test.

**Goal:** until the end of March 2027, how far the work is automated and what goes wrong in tests can be read across every computer through git: each test, once read, is one committed `test_ledger_entry` in `../eval/ledger/`.

**Done when (read off a run):** the design part has landed with check 28 and its rejected fixtures, watched failing first, and accepted fixtures of two unrelated kinds (a Meta-Agent clone given a DFT and MD request, a molecular dynamics bundle standing alone; neither rheology); the gate passes, `--expect-fail` rejects both totals in full and both test suites pass; `index.json` says `design_part: landed`. The meta part is done for a test when its entry is committed and passes check 28.

**Must not:** commit a transcript, a calls file or a collection (2026-11-16 unchanged); let an entry carry a number of a test session's text as a value; decide anything after March 2027; push.

## The design part, landed (2026-12-03, `design-macbook-20261203-1`)

- `contracts/schemas/test_ledger_entry.schema.json`: the computer, the run and the collection, what was tested (`meta_agent`, `bundle` or `hub`, its subject, the head, the brief), each session's model, effort and permission mode as the collection reads them, the stages in order with `alone`, `with_person` or `not_reached`, where it stopped and why (`finished` names no stage; `fault` names a failure line), the failure lines, the gate's verdict line.
- Check 28 (`contracts/validate.py`): the machine is a tag the person gave; the file is `<machine>-<run, '/' as '-'>.json`; the stage it stopped at is one of its stages; each failure line it names stands in `meta_agent/failures.jsonl`; the brief it names is committed.
- Accepted fixtures in `contracts/examples/ledger/`. Rejected: `check28_ledger_names_a_failure_line_that_is_not_there`, `check28_ledger_on_a_computer_with_no_tag`, `check28_ledger_stopped_at_a_stage_it_does_not_list` (each accepted before the check was written, watched, then refused for its own reason), `check01_ledger_without_where_it_stopped`.
- `meta_agent/eval/ledger/` is an append-only root (`contracts/records.json`); `contracts/tools/ledger.py path | list | stops`, with its tests in `contracts/tests/test_ledger.py`.
- The rule in `../../CLAUDE.md` (the tests' line), the step in `../../.claude/skills/test-outside-the-repository/SKILL.md`, plan.md (a decision row, the card in 6, check 28 in 8, 14-44).
