# 035 — The bridge folded into the hub, and a hub that decides under the person's rule

**Status:** open, 2026-12-01. Opened by `design-macbook-20261201-1` on the person's words of 2026-12-01 (`../../docs/ideas/20261201.md`, "The bridge folded into the hub, and a hub that decides"): "브릿지를 허브에이전트에 합치고 싶어, 내가 직접 결정하는것이 아니라 허브가 알아서 결정하게끔도 하고싶어" (I want to merge the bridge into the hub agent; I also want the hub to decide by itself, rather than me deciding directly), and the four answers recorded there.

**Seat:** the design part (plan.md 14-40 and 14-41 as revised, check 25 and B20 with their fixtures, the rule card, and the root `CLAUDE.md` line once the person has answered what is open below) is the design role's and lands first. The meta part, hub template v5 and its builder, is a `meta-…` seat's once `design_part` is `landed` in `index.json`.

**Goal:** wherever two or more built agents work on one question, a hub is built with them, and the hub is the only thing that moves a card between them. The hub carries a hand-over between members by itself where a fixed rule the person set holds, records which rule in the envelope, and holds and asks where the rule does not hold. The person no longer runs a separate bridge step.

**What the person settled (2026-12-01):**
- the hub is the only carrier; `bridge.py` is the carrying code inside the hub, and a person-run carry between two built agents is no longer a step of a new build ("허브만 전달자 (Recommended)");
- a hand-over crosses on the hub's decision under a fixed rule the person set, never on the hub model's judgement ("당신이 정한 고정 규칙 (Recommended)"). The rule as the button stated it: the receiving build declares the row in `envelope/handovers.json`, every unit converts through `contracts/units.json` (into an engine's own unit only through a scale the person confirmed), and the value is neither held nor E6;
- a hand-over the rule does not pass is held, and the hub asks the person, quoting the card; it crosses on their word as now ("보류하고 당신에게 묻기 (Recommended)");
- the hub is also to agree to its own list of assignments, to choose its members' model, effort and permission mode, and to release what is held (all four chosen).

**Open, the person's; until answered, the current rule holds (MP10):**
1. How far the hub may release what is held. The seat's recommendation: only what another card answers, namely a held entry naming another member's input or a value the person already gave, where that card exists, the hub quoting it (the case of `hub-8`); what waits on a safety value, a tolerance or a permission stays the person's (MP4, root `CLAUDE.md`). Until answered, the hub releases nothing, as hub template v4 does.
2. The highest permission mode the hub may choose for a member. The seat's recommendation: a ceiling the person writes once per hub, and the hub chooses at or below it, model and effort by `choose-session-level`. Until answered, the person names the mode, as v4 does; `dontAsk` and unknown modes stay refused (`hub-9`).
3. Whether the person sees the list of assignments the hub goes ahead with. The seat's recommendation: the hub writes the list as a card, tells the person, and goes ahead without waiting; the person can stop it. Until answered, the hub shows the list and waits, as v4 does.
4. Where this applies. The seat's recommendation: hub bundles alone; a single built agent, the Meta-Agent and this repository's sessions keep their rules. Until answered, nothing outside a hub bundle changes.

**What stays as it is:** the Meta-Agent never integrates engines and never runs a built agent (MP1); each member still stands alone (MP2); the hub computes, converts and judges no value, since it applies a rule the person wrote and the rule's parts are judged by code (the registry, the declaration, the grade); a message between sessions points at a card and carries nothing else; no safety value, tolerance or other threshold is delegated (MP4, root `CLAUDE.md`).

**Design to land (the design role's):**
- a card `carry_rule` (schema and accepted and rejected fixtures): the person's words verbatim, the date, the conditions as named checks the code runs, and the action where one fails (`hold_and_ask`); the hub bundle carries a copy in its own folder that its settings deny it to edit;
- check 25 revised: an envelope on the hub's trigger may carry a hand-over between two members of one hub when it names a `carry_rule` the person wrote and every condition of that rule holds for the card, as the code recomputes it; a hand-over that fails a condition and crossed without the person's quoted words is refused; an envelope on the person's word stays as it is;
- B20 revised: a hub bundle of v5 or later carries its `carry_rule`, and its settings deny its edit;
- plan.md 14-40 and 14-41 revised, with a row in "Decisions so far"; records before this task are not rewritten;
- fixtures of two unrelated kinds, one not rheology: DFT→MD (`qe-h2-bond` to `hoomd-h2-bond`) and the photonic fixture of task `033`, each with a hand-over the rule passes and one it holds.

**Done when (read off a run):** the design part has landed, each new or revised check with its rejected fixture in the same commit, watched failing first; `python contracts/validate.py` passes and `--expect-fail` rejects both totals in full; every open item above is answered by the person in `../../docs/ideas/` or stays as stated; `index.json` says `design_part: landed`. The meta part is done when a hub of template v5 carries a hand-over under the rule and holds another, in a test standing alone (`../../.claude/skills/test-outside-the-repository/SKILL.md`), and the gate's checks 1, 2 and 25 pass on the run's bundles.

**Must not:** let the hub carry on its model's judgement; let it release what waits on a safety value, a tolerance or a permission; infer a ceiling mode, a rule or a threshold; rewrite a record; build anything for the rheology testbed alone; push.

## The open items, answered (2026-12-01)

The person chose "Yes, as recommended" (`../../docs/ideas/20261201.md`, "Task 035's four open items, as the seat recommended"). The four recommendations above now stand as the person's: (1) the hub releases a held entry only where another card answers it and quotes that card, and what waits on a safety value, a tolerance or a permission stays the person's; (2) a ceiling mode the person writes once per hub, at or below which the hub chooses; (3) the list is a card the person is told of, and the hub goes ahead; (4) hub bundles alone.
