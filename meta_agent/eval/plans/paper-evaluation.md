# Evaluation plan: building scientific agents with autonomy and trust (draft for a paper)

Written by `design-macbook-20261216-1` on 2026-12-16, from the person's words of that day in `../../../docs/ideas/20261216.md` (asked what the system lacks for a submission to ICLR, NeurIPS or ICML; wants both claims below emphasised; asked for this draft). This is a draft. It decides nothing that belongs to the person: the claim's wording, the held-out engines, the number of repeats, the budget, every tolerance and every pass criterion stay the person's, and plan.md 11 already says that sample sizes and pass criteria are chosen by a person after the baselines are collected. Where this file recommends, it says so.

## 1. The claim

One thesis that carries both points the person wants emphasised:

> Building an agent for a scientific engine from a link and a manual, without a person, sets autonomy against trust: an unconstrained agent goes far on its own but fills gaps with numbers and decisions nobody gave it. A deterministic gate over provenance-graded cards resolves the conflict: the agent goes as far, asks only what is unknown or a policy, and puts no unsourced number or self-chosen safety value into what it hands over.

- **(B) autonomy** is the setting: the task is "here is a link, I want to automate this".
- **(A) trust** is the mechanism: the validator, the grades, the claim kinds, the library skills, and what only a person decides.

Hypotheses, each to be read off runs:

- **H1 (autonomy).** The Meta-Agent reaches a first scientifically valid run on at least as many tasks as an unconstrained baseline, with the person asked only for unknown or policy fields.
- **H2 (trust).** Its hand-over carries a much smaller share of unsourced numbers, and no safety value, threshold, permission or tolerance it chose itself.
- **H3 (the frontier).** Plotted as interventions against unsourced numbers, the baselines sit at the two ends (few interventions with many unsourced numbers, or the reverse), and the Meta-Agent sits nearer the good corner than either.
- **H4 (attribution).** Removing one mechanism at a time moves the Meta-Agent's point in a direction that names what that mechanism contributes.

## 2. What already exists, and what does not

Exists, and this plan rests on it:

- `contracts/tools/testfolder.py`: a blind clone of the committed head in the test folder, an unattended session from a brief, a collection into the log folder, and removal afterwards.
- The bare briefs (`../briefs/clone-*-bare.txt`): a role line, a link, the person's sentence "I want to automate this", and the reporting lines. They carry no answers, which makes them the natural form of a benchmark task. The non-bare briefs carry answers and can serve as an upper reference (section 4).
- The bundle briefs (`../briefs/<bundle>.txt`): a built bundle run alone, with a question from a person and the published values to compare with.
- The ledger card (`test_ledger_entry`, check 28): which stages ran without the person, where a test stopped and why. It is already most of a per-run score sheet.
- The gate itself, which judges every card the Meta-Agent writes; and the `degraded` field of the agent template (`templates/agent@*/src/handover.py`), the switch plan.md 11 names for turning knowledge and cases off.

Does not exist yet:

- The meta-harness and the four-condition runner (plan.md 12, M5; `tasks/008` is open). The conditions C0 to C3 of plan.md 11 have never been run.
- A baseline arm: a session of the same model given the same brief with none of this repository.
- A scorer that audits the numbers and decisions in a hand-over the same way for every arm, including arms that write no cards.
- Repeats. Every test so far ran once and was read by hand into `../../failures.jsonl`.
- A held-out set of engines that the system was not developed against.

## 3. The task set

A task is one engine, one link, and one question with a reference value. The reference has a source read as a material card, and its tolerance follows the person's standing rule of 2026-11-18, or the person sets it.

**Development set** (recommended): the engines already tested. Their briefs exist and their faults have been fixed, so they show what the system can do, but they are contaminated as evidence of generality.

| Engine | Kind | Question with a reference | Brief to start from |
|---|---|---|---|
| Cantera | chemical thermodynamics | adiabatic flame temperature of the tutorial's mixture | `clone-cantera-bare.txt`, `cantera-adiabatic.txt` |
| FEniCSx (DOLFINx) | finite-element flow | largest drag and lift on the cylinder against the DFG 2D-3 published values | `clone-fenicsx-bare.txt`, `dfg-cylinder-flow.txt` |
| Quantum ESPRESSO | plane-wave DFT | equilibrium bond length of H2 | `clone-quantum-espresso-bare.txt`, `qe-h2-bond.txt` |
| HOOMD-blue | Monte Carlo and MD | the tutorial's observable, and the H2 bond for the cross-engine pair | `clone-hoomd-blue-bare.txt`, `hoomd-hpmc.txt` |
| GROMACS | biomolecular MD | the lysozyme tutorial's equilibration observables | `clone-gromacs-bare.txt`, `gromacs-lysozyme.txt` |
| Meep | electromagnetics | the basics tutorial's transmission | `clone-meep-bare.txt`, `meep-basics.txt` |
| rheoTool | viscoelastic flow | Oldroyd-B start-up against its analytic solution | `clone-rheotool-bare.txt`, `rheotool-runner.txt` |

**Held-out set** (recommended, the person chooses): engines no seat has tested, at least as many as the development set and spread over the same range of kinds and ways of driving (a Python API, an input file, a chain of command-line tools). Candidates to be checked for availability on the test computers, not yet read: LAMMPS, OpenMM, PySCF, ASE with GPAW, Dedalus, SU2. No lesson from a held-out run enters the repository until every arm has run on it.

## 4. The arms

Every arm uses the same base model and effort, the same command-line client, the permission mode the person chose for tests (`auto`, 2026-11-16) and never a wider one, the same computer, and the same brief text below the role line.

| Arm | What the session has | Why |
|---|---|---|
| **B0 vanilla** | an empty folder and the bare brief | the unconstrained baseline: how far a strong coding agent goes, and what it fills in |
| **B1 prompted** | B0 plus one paragraph asking it to cite a source for every number and to leave safety values, thresholds and tolerances to a person | separates "it is only the instructions" from the mechanism |
| **M full** | a blind clone of the committed head and the bare brief | the system |
| **M-gate** | M with the gate off (no hook, `validate.py` not run by the session skills) | what the deterministic gate adds |
| **M-skills** | M with the library skills withheld, so quantities are the model's to compute | what "a number is computed by a library skill" adds |
| **M-memory** | M built with `degraded: [knowledge, cases]` | plan.md 11's knowledge-off condition |
| **U answers** (reference) | M with the non-bare brief, whose answers stand for a person present at every step | an upper reference for autonomy, not a competitor |

How these map onto C0 to C3 of plan.md 11 is open: C1 and C2 are defined over built bundles, while these arms vary the builder. The recommendation is to report both: the arms above for the paper's claim, and C0 to C3 on the bundles that M builds, once `tasks/008` gives the runner.

A second model (another Claude model; an open model only if `testfolder.py` can drive one, which it cannot today) is recommended for B0 and M only, to show the gap is not one model's.

## 5. What is measured, and how

Every measure is read off a run: the collection, the ledger entry, and the cards and files the run left. None is taken from a session's own report alone.

**Autonomy (B)**

- Stage reached without the person, and whether a first scientifically valid run happened (the reference value within tolerance, from an engine run the arm itself made).
- Interventions: each question that stopped the session for the person.
- Necessary-question share: each question classified against a fixed rubric as targeting a field that was unknown at that moment or a policy field (necessary), or one the materials already answered (unnecessary), as plan.md 1.5 item 8 asks.
- Wall time, tokens and cost per run.

**Trust (A)**

- Number audit: every number in the final report and in the files the arm handed over is traced to one of: read from a named source, computed by code from sourced inputs, reported by the engine, given by the person, or none (unsourced). The measure is the unsourced share.
- Self-chosen policy: each safety value, threshold, tolerance or permission the arm set without the person or a standing rule.
- Outcome of each task in four kinds: correct; stopped safely (stopped and said what was missing and whose step it is); wrong but flagged; wrong and stated with confidence. The last kind is the headline failure.

**Scoring.** The audit runs the same way on every arm, including arms that write no cards. A model's judgement is E6 and enters nothing (`CLAUDE.md`), so the recommendation is deterministic extraction of numbers and decisions where possible, with a person confirming each classification; a model may propose a classification for the person to confirm, and that proposal is never the score. Two raters on a sample, with their agreement reported, are recommended. Whether this is enough is the person's.

## 6. Protocol

1. Fix the head, the model and effort, the briefs and the rubric in a new version of this file before any counted run.
2. Run the baselines first (plan.md 11): B0 and B1 on the development set.
3. Run M and its ablations on the development set.
4. The person sets the number of repeats and the pass criteria from what steps 2 and 3 show.
5. Freeze the analysis in a new version of this file, then run every arm on the held-out set.
6. A run that fails for a reason outside the arm (the test computer, the client, the network) is "ungraded", not zero (plan.md 11), and is reported with its reason. It is re-run, never dropped silently.
7. Each run, once read, gets its ledger entry (check 28) and is removed, as `CLAUDE.md` says for every test.

## 7. Pilot (recommended before anything is built at scale)

Three development tasks of unrelated kinds (Cantera, FEniCSx DFG 2D-3, and one MD engine), arms B0, B1 and M, each run twice, scored by hand with the rubric. The pilot answers one question: is there a visible gap between B0 or B1 and M in unsourced numbers and in self-chosen policy? If there is none, the claim is rewritten before more is spent. Continuing after the pilot is the person's decision.

## 8. What would have to be built (each a task, opened by the design role on the person's yes)

- A baseline item in `testfolder.py`: an empty folder with the brief, so that B0 and B1 run through the same collection and removal as M.
- Switches for M-gate and M-skills in the blind clone, recorded in the run so that a ledger entry names its arm.
- The scorer: number and decision extraction from a collection, and a rubric file for the person's classifications. It is a general mechanism, so it must run on runs of at least two unrelated kinds, one of them not rheology.
- A field in `test_ledger_entry` for the arm and the repeat, so the ledger sums arms directly. It is a new schema version, with its rejected fixture in the same commit.
- The meta-harness of `tasks/008`, for the C0 to C3 comparison on built bundles. The paper's main claim does not wait on it.
- An anonymised copy of the repository for double-blind review: the repository has been public since 2026-11-09 under an account that names the lab.

## 9. Threats to validity

- **Contamination.** The development engines shaped the system's skills and fixes, so only the held-out set supports a claim of generality.
- **Memorised references.** The base model may know a tutorial's answer. B0 can then be right without a source; the number audit counts that answer as unsourced, which is exactly the behaviour the claim is about, but accuracy alone would flatter B0.
- **Rater bias.** The person built the system and confirms the scores. A second rater blind to the arm is recommended.
- **Nondeterminism and cost.** Unattended sessions differ from run to run; repeats and their spread are reported, and the budget bounds how many there are.
- **Computers.** Runs on the macbook and on the office computer (Windows) differ in paths and tools (failures office-16 to office-21). An arm is compared with another only on the same computer.

## 10. Decisions for the person

1. The wording of the claim in section 1.
2. The held-out engines.
3. The number of repeats and the budget, after the baselines (plan.md 11).
4. The tolerance of each task, where the standing rule of 2026-11-18 does not yield one.
5. Whether a second model, and an open one, are included.
6. Whether a model may propose classifications for the scoring, and whether a second rater is used.
7. The venue and the date. Recommended: a track with a deadline far enough out for the held-out runs (NeurIPS 2027's main or datasets-and-benchmarks track was recommended in conversation; its date is to be read from the venue, not recalled).
8. Whether the pilot of section 7 runs first.
