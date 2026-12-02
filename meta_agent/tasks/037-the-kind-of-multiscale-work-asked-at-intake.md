# 037 — The kind of multiscale work, asked at intake

**Status:** open, 2026-12-01. Opened by `design-macbook-20261201-1` on the person's "Yes, design it" (`../../docs/ideas/20261201.md`, "Which kind of multiscale work a request is, asked at intake"), after the reading `../../docs/reference/multiscale_read_20261201.md`.

**Seat:** the design part (the intake's `multiscale` field, check 26 and its fixtures, the rule in `../CLAUDE.md`, the `understand-purpose` skill, plan.md) is the design role's and lands first. The meta part, the intake stage writing the field and the Designer and builders following it, is a `meta-…` seat's once `design_part` is `landed`.

**Goal:** where a request joins two or more engines or scales, the Meta-Agent asks the person at S1 which kind of multiscale work it is, before anything is built, and the intake records the kind with the person's words: `handover` (each engine its own agent, values handed a few times, under a hub, tasks `031`, `033`, `035`), `coupling_tool` (one coupling tool exchanging between scales every step, such as an MD/CFD coupler or QM/MM in one code; one agent for that tool, task `030`), or `ensemble_toolkit` (one engine run as many short trajectories by a toolkit that starts, splits and merges them; one agent for the toolkit). While the person has not answered, the kind is `unknown` and the question waits.

**What stays as it is:** the Meta-Agent never integrates engines (MP1); a kind is the person's, never inferred (MP11); a request of one engine and one scale carries no `multiscale`.

**Done when (read off a run):** the design part has landed with check 26 and its rejected fixtures, watched failing first, accepted fixtures of the three kinds, none of them rheology alone; the gate passes and `--expect-fail` rejects both totals in full; `index.json` says `design_part: landed`.

**Must not:** infer a kind; build anything; change a build or a request already recorded (records before this carry no `multiscale` and are not rewritten); push.
