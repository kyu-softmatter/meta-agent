# 036 — Light runs on the local computer, heavy runs on a cluster (Sherlock first)

**Status:** open, 2026-12-01. Opened by `design-macbook-20261201-1` on the person's words of 2026-12-01 (`../../docs/ideas/20261201.md`, "Light runs here, heavy runs on Sherlock"): "https://www.sherlock.stanford.edu — 각 시뮬레이션 엔진 에이전트 또는 허브 에이전트가 간단한 시뮬레이션(확인/검증)은 로컬에서 하고, 무거운 시뮬레이션은 sherlock에서 하도록도 했으면 좋겠음." (each simulation engine agent, or the hub agent, should run a simple simulation, a check or a validation, locally, and a heavy simulation on Sherlock).

**Seat:** the design part (where a run is placed, how a built agent reaches a cluster, the cards and checks for it, plan.md) is the design role's and lands first. The meta part (the run tool's remote form in the agent template, the hub's placement step, the material cards for Sherlock's pages) is a `meta-…` seat's once `design_part` is `landed`.

**Goal:** a built engine agent, or a hub over several, runs a light simulation (a check, a validation) on the local computer and a heavy one on a cluster, Sherlock first; which is which follows a rule the person sets, and every run, local or remote, keeps the same run record, so that a value read off it enters a card the same way.

**What is known, read from Sherlock's own pages on 2026-12-01** (to be taken in as material cards through `research-materials`, `queued`): a login is by SSH to `login.sherlock.stanford.edu` with the SUNet ID's password and Duo two-step authentication; OpenSSH's connection multiplexing lets later connections reuse one that is open; jobs are batch jobs; Claude Code is a module there (`ml claude-code`); the pages recommend against coding agents on the login nodes.

**Open, the person's (MP11: execution permission, policy and publication scope are never inferred):**
1. What makes a run light or heavy. This is a threshold, so it is the person's. The seat's recommendation: by kind, not by a number: the interface and replay tasks and the trial of an adapter run locally; a scientific task's run goes to the cluster where the person has said so for that engine. A rule by size (cores, wall time, memory) would need the limits from the person.
2. How an agent reaches Sherlock. No session enters a password or a second factor, and no credential is stored in a bundle. The seat's recommendation: the person opens one multiplexed SSH connection themselves; the agent uses it only while it is open, and holds the run (`held`, `permission_required`) when it is not.
3. Where the agent's session runs. The seat's recommendation: on the local computer, which writes the job script, copies the inputs, submits, waits and copies back the outputs over that connection; a session on Sherlock itself is a later option.
4. Which account, partition and limits a job uses (wall time, cores, GPUs). The person's, written once per lab as part of the execution permission, never inferred.
5. What data may leave the local computer for the cluster. The person's (publication scope).
6. How each engine is provided there (a module or a container image built from the engine's own recipe). This is read from each engine's material and Sherlock's pages, and recorded as `inferred` with evidence until the person confirms it.

**What stays as it is:** the Meta-Agent itself never reaches Sherlock (Tier 0: no credential, no stored login, and no engine run for its result); only a built agent submits, under the execution permission the person confirmed, read by its gate as a level and never as a sentence. A tool that touches an instrument still waits for safety values. A value from a remote run is read off that run's record like any other.

**Design to land (the design role's), once the open items are answered:**
- the lab profile's execution permission gains a remote level naming the cluster, the account and partition, the limits, and how a connection is held; `envelope/execution_permission.json` carries it as the gate reads it;
- a `placement` rule card in the bundle (local or remote, by kind) written from the person's words, which the gate applies before a run; a run with no placement stays local and a heavy run with no permission is held;
- the run record gains where it ran (host, job id, the copies made each way, with their hashes), so that check 1 and the scientific checks judge a remote run as they judge a local one;
- a general mechanism for any batch cluster reached by SSH, Sherlock being the first; fixtures of two unrelated kinds, one not rheology (e.g. a DFT run and an MD run);
- plan.md, with a row in "Decisions so far".

**Done when (read off a run):** the design part has landed with each new check and its rejected fixture, watched failing first; the gate passes and `--expect-fail` rejects both totals in full; every open item above is answered by the person in `../../docs/ideas/`; `index.json` says `design_part: landed`. The meta part is done when a built agent places one task locally and one on the cluster under the rule, in a test standing alone, both run records judged by the gate.

**Must not:** enter, store or ask a session to type a password or a second factor; infer a threshold, an account, a partition, a limit or a data scope; let the Meta-Agent reach the cluster; build anything for one engine alone; push.

## Outside servers in general (the person, 2026-12-01)

"이처럼 밖에 있는 서버랑 연결할 방법도 염두하라는 거였어." (What I meant is: keep in mind a way to connect to servers outside, like this one; `../../docs/ideas/20261201.md`, "Outside servers in general, Sherlock as one of them".) The goal is therefore a general mechanism for reaching any compute server outside the local computer (a batch cluster, a workstation, another lab's machine), Sherlock being one example; nothing in it is written for Sherlock alone (plan.md 10, "a testbed tests; it does not shape"). The six open items above are settings of each server: they are put to the person when a server is set up for a lab, written into that lab's execution permission, and not asked now. The design part waits for this repository to need a remote run: task `035` lands first.
