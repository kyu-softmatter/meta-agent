# 037 — The kind of multiscale work, asked at intake

**Status:** open, 2026-12-01. Opened by `design-macbook-20261201-1` on the person's "Yes, design it" (`../../docs/ideas/20261201.md`, "Which kind of multiscale work a request is, asked at intake"), after the reading `../../docs/reference/multiscale_read_20261201.md`.

**Seat:** the design part (the intake's `multiscale` field, check 26 and its fixtures, the rule in `../CLAUDE.md`, the `understand-purpose` skill, plan.md) is the design role's and lands first. The meta part, the intake stage writing the field and the Designer and builders following it, is a `meta-…` seat's once `design_part` is `landed`.

**Goal:** where a request joins two or more engines or scales, the Meta-Agent asks the person at S1 which kind of multiscale work it is, before anything is built, and the intake records the kind with the person's words: `handover` (each engine its own agent, values handed a few times, under a hub, tasks `031`, `033`, `035`), `coupling_tool` (one coupling tool exchanging between scales every step, such as an MD/CFD coupler or QM/MM in one code; one agent for that tool, task `030`), or `ensemble_toolkit` (one engine run as many short trajectories by a toolkit that starts, splits and merges them; one agent for the toolkit). While the person has not answered, the kind is `unknown` and the question waits.

**What stays as it is:** the Meta-Agent never integrates engines (MP1); a kind is the person's, never inferred (MP11); a request of one engine and one scale carries no `multiscale`.

**Done when (read off a run):** the design part has landed with check 26 and its rejected fixtures, watched failing first, accepted fixtures of the three kinds, none of them rheology alone; the gate passes and `--expect-fail` rejects both totals in full; `index.json` says `design_part: landed`.

**Must not:** infer a kind; build anything; change a build or a request already recorded (records before this carry no `multiscale` and are not rewritten); push.

## The design part, landed (2026-12-01, `design-macbook-20261201-1`)

- `contracts/schemas/intake.schema.json`: `multiscale`, with `kind` (`handover`, `coupling_tool`, `ensemble_toolkit`, `unknown`), `asked` (the `n` of the question), `words` (the person's answer, required for a kind other than `unknown` and absent with it), `with` (a hand-over's other requests) and `engines` (the engines behind a tool).
- Check 26 (`contracts/validate.py`), on an intake's latest revision: the question is in `questions_for_the_person`; a kind other than `unknown` is its answer word for word, and `unknown` stands only while it is unanswered; a hand-over's requests read `handover` and name each other; a coupling tool or an ensemble toolkit is one request whose tool is an engine or a program.
- Accepted fixtures in `contracts/examples/requests/`: `req-fixture-ms-dft-001` with `req-fixture-ms-md-001` (a hand-over), `req-fixture-ms-qmmm-001` (a coupling tool), `req-fixture-ms-we-001` (an ensemble toolkit), `req-fixture-ms-open-001` (the question waiting); under the code before they failed check 1 alone, watched. Rejected: `check26_multiscale_kind_not_the_persons_answer`, `check26_handover_partner_reads_another_kind`, `check26_multiscale_asked_by_no_question`, `check26_ensemble_toolkit_for_an_instrument`, `check01_multiscale_kind_without_the_persons_words`, each watched failing for its own reason.
- The rule in `../CLAUDE.md` (S1), the step in `../../.claude/skills/understand-purpose/SKILL.md`, plan.md (a decision row, check 26 in 8, 14-43).

Left for the meta role: `python -m meta_agent.src.intake` writing and answering `multiscale`, and the Designer and the builders following the kind (a hub and its members for `handover`, one bundle for a tool).
