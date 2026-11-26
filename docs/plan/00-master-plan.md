# OrgoXR master plan

| | |
|---|---|
| Version | 0.1 — draft for team review |
| Date | 25 Oct 2026 |
| Status | To be reviewed by both members at gate G0 (Sun 1 Nov) and frozen at G1 (Sun 8 Nov) |
| Team | Eyüp Ahmet Başaran (**E**), Kübra Rengin Çetin (**K**) |
| Advisor | Barış Akgün |
| Source | [Project proposal](../../COMP491_Proposal_OrgoXR.pdf) |

> **25 Oct 2026 — priorities changed.** The team decided to build first: correct reactions, excellent animations and premium 3D rendering. The ethics application and the formal usability study are parked. The current plan is the [build plan](../build/README.md). This document remains the record of the verification work, and its decisions still apply. The schedule, capacity and WBS sections (§7–§10, [01-wbs.md](01-wbs.md), [02-schedule.md](02-schedule.md)) are superseded by the [build roadmap](../build/06-roadmap.md).

## 1. Purpose and how to read this

This plan turns the proposal into a schedule we can execute and check. It records where planning changed the proposal and why. Every estimate, date and technical claim traces back to one of three places: a task in the [WBS](01-wbs.md), a spike in the [verification plan](04-verification-plan.md), or a source in the [literature review](../lit-review/).

- §2–3: what we are building and the constraints we cannot change.
- §4: what planning changed in the proposal.
- §5–6: scope and measurable acceptance criteria.
- §7–9: phases, gates, calendar and critical path.
- §10: capacity against load.
- §11: the contracts between the pipeline and the clients.
- §12: way of working.
- §13: open questions that block the plan.

Companion documents:

| Doc | Content |
|---|---|
| [01-wbs.md](01-wbs.md) | Every task with owner, estimate, dependencies and done criteria |
| [02-schedule.md](02-schedule.md) | Calendar, Gantt chart, per-person weekly plan and load |
| [03-risk-register.md](03-risk-register.md) | 25 risks with triggers, mitigations and owners |
| [04-verification-plan.md](04-verification-plan.md) | Proposal claims ledger, spikes S01–S12, gate criteria |
| [05-decisions.md](05-decisions.md) | Architecture and scope decisions ADR-01 to ADR-12 |
| [06-reaction-catalog.md](06-reaction-catalog.md) | The eight reaction modules broken into elementary steps |
| [07-exercise-catalog.md](07-exercise-catalog.md) | Definition of an exercise type, 30 core types, validators and tolerances |
| [08-dev-environment.md](08-dev-environment.md) | Toolchain setup for the pipeline (WSL2) and the client (WebXR lean, Unity fallback) |
| [09-evaluation-plan.md](09-evaluation-plan.md) | Technical evaluation and usability-study protocol outline |
| [10-requirements.md](10-requirements.md) | D1.1: requirements, reaction list and acceptance criteria, for sign-off at G1 |

## 2. The project in one paragraph

OrgoXR is a seated, passthrough mixed-reality app for Meta Quest 3 that teaches organic reaction mechanisms through exercises checked against 3D geometry. A browser version offers the same exercises. Content comes from an offline Python pipeline, the *mechanism compiler*. It turns an atom-mapped reaction definition into a *lesson package* containing:

- 3D structures and CIP labels;
- a GFN2-xTB reaction path (transition state and IRC);
- per-frame bond orders and curved arrows;
- for two reactions, the electron density as a sequence of 3D Gaussian splats.

The client only reads these packages. Under the current lean (ADR-02), one three.js/WebXR app serves both the headset and desktop browsers. The semester ends with a usability study (10–15 students), a technical evaluation, a demo day, a poster and a final report.

## 3. Fixed constraints

| Constraint | Value | Source |
|---|---|---|
| Calendar | W1 = Mon 26 Oct 2026 … W12 = Sun 17 Jan 2027 | Proposal §2.6 |
| Course events | Progress meetings (P) W1, W3, W5, W8; mid-demo to advisor (A) W6; demo day + poster draft (S) week of 21 Dec (W9); poster event (E) Fri 8 Jan (W11); final report (R) Fri 15 Jan (W12) | Proposal §2.6 |
| Public holidays | Wed 28 Oct afternoon and Thu 29 Oct (Republic Day); Fri 1 Jan | Turkish calendar |
| Academic calendar | Classes 5 Oct 2026 – 8 Jan 2027 (+ 9–10 Jan); finals 11–22 Jan. The poster event falls on the last day of classes, the final report in finals week | Koç registrar (evaluation theme) |
| Team | 2 people. E leads the compiler, validators and density; K leads the MR client, web version and study logistics | Proposal §2.7 |
| Hardware | One Meta Quest 3. E's laptop: i5-13450HX, 24 GB RAM, RTX 5060 Laptop GPU, Windows 11 Home, ~43 GB free on C:. K's machine: unknown (Q2) | Machine check, 25 Oct |
| Software | Free or open-source only; no cloud or HPC | Proposal §3 |
| Budget | Headset already owned; only hygiene consumables: a silicone facial-interface cover, disposable covers, non-alcohol wipes | Proposal §3; evaluation theme |
| AI policy | Every AI-generated change is reviewed and tested by a team member before merge; AI use is disclosed in the final report. Ref [22] has been superseded by Koç's "Use of Generative AI" policy (it.ku.edu.tr/en/use-of-generative-ai/); check its requirements in W1 (Q11) | Proposal §2.1, ref [22]; evaluation theme |
| Ethics | No session, pilots included, before IRB3 approval through Koç's Committee on Human Research (CHR). Remaining 2026 IRB3 meetings: Fri 6 Nov (deadline Thu 29 Oct, effectively Wed 28 Oct before 13:00) and Fri 4 Dec (deadline Thu 26 Nov). Data handled per KVKK and stored only on Koç institutional storage | Proposal §3; evaluation theme |

## 4. What planning changed, and why

These changes come from reading the proposal against itself and against basic chemistry and mathematics. The literature review and spikes may add more, or reverse some. The [verification plan](04-verification-plan.md) tracks each one.

| # | Proposal says | Plan says | Why |
|---|---|---|---|
| CH01 | Submit the ethics application in W3 | Ask the CHR on Mon 26 Oct, then fast-track the submission to **Wed 28 Oct, before 13:00**, for the 6 Nov IRB3 meeting. If the review is expedited (Level II, rolling), submit by Mon 2 Nov at the latest | IRB3's last two 2026 meetings are 6 Nov (deadline 29 Oct, a holiday) and 4 Dec (deadline 26 Nov). There is no retroactive approval, and pilots need it too. A W3 submission leaves only 4 Dec, and any revision then pushes approval past the poster (evaluation theme) |
| CH02 | M2.1 "first reaction playing on Quest 3" in W2; D3.1 "MR prototype playing one reaction" in W3 | M2.1 = raw SN2 frame playback inside the S09 client spike (W2). D3.1 = prototype with scrubber and fractional bonds (W3) | The two items contradicted each other, and Unity setup (T3.1) was scheduled for W2–W3 |
| CH03 | Web version due W10; the W8–W10 study uses it as the baseline | Web study subset is frozen with the study build at end of W7. Full web version by W10 | The study cannot start without its baseline |
| CH04 | First exercise usable end to end in W7 (M4.1) | R/S exercise end to end on Quest in W5 | Stereo exercises don't depend on the compiler. Moving it earlier de-risks the exercise engine before the W7 freeze |
| CH05 | Study W8–W10 | Pilots W7. Study W8–W9. W10 for overflow only | W10 is New Year week and close to finals |
| CH06 | Density work starts in W5 | Feasibility spikes in W3–W4 (fit S06, on-device render S08). Go/no-go at G2 (22 Nov) | Density is the most novel and least certain part of the project |
| CH07 | Show an arrow where its bond order crosses 0.5 | Show it where the bond order crosses the midpoint between its start and end values | A π bond going from order 2 to 1 never crosses 0.5 |
| CH08 | Density "initialized analytically from the basis functions" because a product of Gaussians is a Gaussian. Electron-count error < 1% as the fidelity target | Initialize from localized orbitals (IBOs) or a promolecule. Fit deformation and frame-difference fields, taken in a comoving frame, as separate positive and negative splat sets. Measure fidelity by L1 error and isosurface distance; report the raw count as well | The product rule gives single Gaussians only for s functions, and those are isotropic. p/d products carry sign-changing polynomial factors, and contraction and density-matrix terms can be negative. Subtracting splat sets fails under alpha blending. Same-grid differences mostly show atoms moving. The count metric hides cancelling errors (density theme, CL06–CL07) |
| CH09 | Validators implemented separately in each client | Thin validators plus shared golden test vectors run in Python, C# and TypeScript, or a single client codebase (ADR-02, ADR-08) | Prevents the two clients from giving different feedback, which would also invalidate the Quest-vs-web comparison |
| CH10 | "Eight reactions" | Eight modules = 17 elementary steps: 8–10 TS searches, 7–8 constrained scans, 1 summary step. Epoxide acid/base is one module with two mechanisms | Workload scales with elementary steps, not with modules ([reaction catalog](06-reaction-catalog.md)) |
| CH11 | Pipeline runs on "our own laptops" | Pipeline runs in WSL2 Ubuntu with a pinned conda-forge environment | PySCF does not support native Windows; xtb and the TS tools are Linux-first (ADR-01) |
| CH12 | "≥30 exercise types", not defined | Exercise type = (template, topic, validator configuration). The catalog lists 30 core types plus stretch types | Makes O3 measurable ([exercise catalog](07-exercise-catalog.md)) |
| CH13 | Person-weeks: E 12, K 12 (nominal, 60 focus days each) | Bottom-up estimate ≈ 45 focus days each at 20 h/week, with about 6% buffer (2–5% with two separate clients) | The bottom-up figure shows how tight the plan is (§10). The proposal also under-weights evaluation and reporting |
| CH14 | Arrow accuracy: ≥ 90% agreement with instructor-checked arrows | Benchmark the arrow decomposition on ≥ 500 public labelled steps (target ≥ 95%). Report agreement with a blind, adjudicated instructor key as n/N with a 95% CI | With only ~17 steps (~40 arrows) a ≥ 90% claim cannot be supported statistically: even 23/25 has a 95% interval of 75–98% (electron-flow theme) |
| CH15 | Unity 6 + Meta XR SDK client plus a separate three.js web version | One three.js/WebXR app serves both the headset (Quest Browser, passthrough) and the desktop. Lean, gated by spike S09 at G1; a single Unity codebase is the fallback (ADR-02) | Avoids writing the views, validators, interactions and logging twice. No maintained Unity splat renderer supports standalone Quest. Deploys the study by URL. The stack stays MIT (XR platform theme) |
| CH16 | "No controlled study of learning reaction mechanisms in XR" | Narrowed: no controlled *head-mounted* XR study of mechanism learning. We cite the handheld-AR comparative studies and position the project against iORA/webORA (computed reaction animations) and ChemTube3D (IBO animations) | A randomized handheld-AR mechanism study exists (Elford, Lancaster & Jones 2023: no difference vs 2D), plus a comparative AR study (Keller, Rumann & Habig 2021) (XR-in-chemistry-education theme) |

## 5. Scope

**Must** — the graded commitments, objectives O1–O6 (acceptance criteria in §6):

- the mechanism compiler with 8 validated reaction modules;
- the Quest 3 client with stereochemistry, conformation and reaction modules;
- ≥30 exercise types with validators;
- density splats for SN2 and Diels–Alder;
- the web version;
- the usability study and technical evaluation;
- demo, poster and final report.

**Should:**

- automatic variant generation for stereo and conformation exercises;
- an arrow review tool that logs corrections;
- desk placement using scene/table detection;
- anonymous telemetry export.

**Could** (stretch, only after G3):

- IBO-based cross-check of the automatic arrows;
- frontier-orbital isosurfaces for Diels–Alder;
- extra reactions (e.g., aldol, Fischer esterification);
- the conformation-module E2 in cyclohexanes (menthyl chloride);
- Turkish UI strings.

**Won't** (this semester):

- learning-gain claims;
- cloud compute;
- Quest Store or App Lab release;
- explicit-solvent dynamics;
- multi-user sessions.

**Pre-agreed cut list.** Applied in this order if velocity is below 80% of plan at G1 or G3, or if a critical-path task is more than one week late:

1. Drop all *Could* items.
2. Make the arrow review tool a notebook instead of a UI.
3. Web version = study subset only. Remaining types are listed as future work.
4. Density: SN2 splats only; Diels–Alder density as isosurfaces.
5. Exercise variants: generate only for R/S and Newman types.
6. Conformation module: butane only; the cyclohexane chair flip becomes a schematic animation.

## 6. Objectives and acceptance criteria

| Obj. | Acceptance criteria (all must hold) | Measured by | Due |
|---|---|---|---|
| **O1** Mechanism compiler | (a) 8/8 modules compiled from definitions without hand-editing geometry; TS hints in the definition are allowed. (b) Each computed TS has exactly one imaginary frequency, and its mode moves the atoms of the bonds that form or break. (c) Each IRC or scan connects endpoints whose bond graphs match the definition's intermediates. (d) Steps without a TS are flagged `qualitative`. (e) Packages validate against schema v1, and rebuilding from the same inputs gives an identical manifest. (f) Arrow topology, measured two ways. On ≥ 500 labelled polar steps from mech-USPTO-31K or PMechDB, the decomposition reproduces the labelled arrow set for ≥ 95% of steps; declared equivalent sets count as matches. On our ~17 steps, agreement with an adjudicated instructor key is reported as n/N with a 95% CI; the proposal's target is ≥ 90%, but ~40 arrows cannot prove it, hence both numbers (CH14) | `pipeline` test suite; arrow benchmark script; instructor review sheet | W6 |
| **O2** MR client | (a) Loads every package. (b) Scrubber plays forward and backward. (c) Linked 2D panel highlights the same atoms and bonds. (d) Fractional bonds: partial bonds dashed, breaking bonds fade. (e) Grab, rotate, scrub and arrow drawing work by hand, with Touch controllers and haptics as fallback. (f) For every lesson, ≥72 fps and p95 frame time ≤13.9 ms over a scripted 60 s run (OVR Metrics Tool), with density off; for SN2 and Diels–Alder also with density on | On-device test script and logs | Feature-complete W7, RC W9 |
| **O3** Exercise engine | (a) ≥30 exercise types from the catalog. (b) Each type has a validator in every client that passes the shared golden vectors. (c) Stereo and conformation types generate ≥20 variants each automatically | Parity test suite; catalog count | First type W5; all types W9 |
| **O4** Electron density | (a) Splat sequences for SN2 and Diels–Alder on every keyframe. (b) Fidelity: relative L1 error (normalized by the valence electron count) and isosurface distance at the displayed isovalues, both below thresholds fixed at G2. The raw electron count before renormalization is also reported against the proposal's < 1% target, but it is not sufficient alone, because errors of opposite sign cancel. (c) Deformation and frame-difference densities computed on the grid in a comoving frame, split into positive and negative parts and fitted separately. (d) ≥ 72 fps on Quest 3 with density visible at the closest viewing distance used in the lesson. If G2 is a no-go: isosurface fallback, and O4 is reported as partially met | Fitting report; on-device fps log | Go/no-go G2 (22 Nov); done W9 |
| **O5** Web version | (a) Same packages and same exercises. (b) Validators pass the same golden vectors. (c) Runs in current desktop Chrome, Edge and Firefox | Parity suite; browser smoke test | Study subset W7; full W10 |
| **O6** Evaluation | (a) IRB3 approval before the first session, pilots included. (b) 10–15 participants (target 12) in four counterbalanced sequences. (c) SUS mean with 95% CI. The target is a point estimate ≥ 68, which is the cross-study average; the CI is about ± 11 at n = 12. (d) SSQ at baseline and after each block, scored as SSQ and VRSQ; FMS during headset use. No session stopped for sickness, and the 95% upper bound on the stop rate (about 26% for 0/12) is reported. (e) Completion rate (adjusted-Wald CI), time (geometric mean) and hints per exercise type, for Quest and web. (f) Technical metrics table for O1–O5. (g) Final demo shows the four scenarios in proposal §2.3 | Study dataset and analysis notebook | Study W8–W9; report W11 |

## 7. Phases and gates

| Phase | Weeks | Goal | Exit gate |
|---|---|---|---|
| 0. Plan and verify | W1 | **Submit the ethics application (Wed 28 Oct, before 13:00).** Accept this plan. Set up toolchains. Start the first spikes. Contact the instructor | **G0** Sun 1 Nov |
| 1. Vertical slice | W2–W4 | SN2 end to end from definition to Quest. Freeze schema v1. Freeze requirements and reaction list. IRB3 meeting (6 Nov). Prove density feasibility | **G1** Sun 8 Nov, **G2** Sun 22 Nov |
| 2. Scale out | W4–W6 | Compile all 8 modules. Build client interaction and exercises. Validators. Mid-demo | **G3** Sun 6 Dec |
| 3. Integrate and evaluate | W7–W9 | Freeze study build. Pilots and study. Density on device. Demo day | **G4** Sun 13 Dec, **G5** demo day (week of 21 Dec) |
| 4. Analyze and report | W10–W12 | Full web version. Analysis. Poster. Final report and video | Report submitted Fri 15 Jan |

Gate criteria are in the [verification plan §4](04-verification-plan.md#4-gates). In short:

- **G0**: ethics application submitted (Wed 28 Oct); environment works; SN2 spike under way; WebXR hello-world on the Quest; plan reviewed.
- **G1**: SN2 package plays on Quest (D2.1, M2.1); requirements and reaction list signed off; repo live; IRB3 6 Nov outcome known; ADR-02, ADR-03 and ADR-06 decided.
- **G2**: density go/no-go.
- **G3**: 8/8 modules compiled and reviewed; ≥10 exercise types end to end; ethics approved.
- **G4**: study build frozen; ≥12 participants booked.
- **G5**: release candidate, density on device, poster draft.

## 8. Calendar of milestones and deliverables

Proposal IDs are kept. Items moved by planning are marked **(moved)**.

| Week | Dates | Course event | Deliverables and milestones |
|---|---|---|---|
| W1 | 26 Oct – 1 Nov | P1; 29 Oct holiday | **D1.3 ethics application submitted Wed 28 Oct before 13:00 (moved from W3).** Plan v1 accepted. Schema v0. Spikes S01, S02 (part), S09 (start), S11. **G0** |
| W2 | 2 – 8 Nov | IRB3 meeting Fri 6 Nov | D1.1 requirements + reaction list. D1.2 repo / web page / workspace. D2.1 SN2 package. M1.1 scope frozen. M2.1 SN2 on Quest (raw playback). **G1** |
| W3 | 9 – 15 Nov | P2 | D3.1 MR prototype (scrubber + fractional bonds). Hard-step probe S03. Density spikes start |
| W4 | 16 – 22 Nov | — | D1.4 design documents. Validator spec + golden vectors. **G2** density go/no-go |
| W5 | 23 – 29 Nov | P3; IRB3 resubmission deadline Thu 26 Nov | M3.1 scrubbing + linked 2D panel. R/S exercise end to end **(M4.1 moved from W7)** |
| W6 | 30 Nov – 6 Dec | A mid-demo; IRB3 meeting Fri 4 Dec | M2.2 all modules compiled. D2.2 eight validated packages + pipeline docs. Instructor review of paths and arrows. D4.1 validator library **(moved from W7)**. Ethics approval in hand at the latest. **G3** |
| W7 | 7 – 13 Dec | — | D3.2 feature-complete client = study build, in Quest and desktop modes. Web study subset **(moved from W10)**. D5.1 splat sequences SN2 + DA. Pilots. **G4** |
| W8 | 14 – 20 Dec | P4 | Study starts. M5.1 electron flow visible on Quest |
| W9 | 21 – 27 Dec | S demo day + poster draft | D3.3 release candidate. D4.2 complete exercise sets. D5.2 density validation report. D6.1 demo + poster draft. Study ends. **G5** |
| W10 | 28 Dec – 3 Jan | 1 Jan holiday | D4.3 public web deployment. Analysis. Overflow buffer |
| W11 | 4 – 10 Jan | E poster event (Fri 8 Jan) | D6.2 final poster + evaluation report |
| W12 | 11 – 17 Jan | R final report (Fri 15 Jan) | D1.5 / D6.3 final report, demo video, source code release |

## 9. Dependencies and critical path

```mermaid
flowchart LR
  subgraph Content["Content chain (E)"]
    ENV["WSL2 env<br/>S01"] --> SN2["SN2 TS + IRC<br/>S02"] --> PKG["Schema v1 + SN2 package<br/>D2.1 · G1"] --> AUTO["TS/IRC automation<br/>T2.2"] --> BATCH["8 modules compiled<br/>M2.2 · W6"] --> REV["Instructor review<br/>W6"]
  end
  subgraph Client["Client chain (K)"]
    SPIKE["WebXR client spike<br/>S09 · ADR-02"] --> LOAD["Loader + renderer<br/>T3.1–T3.2"] --> INT["Interaction<br/>T3.3"] --> EXUI["Exercise UI<br/>T3.3.3"]
  end
  subgraph Study["Study chain (K)"]
    ETH0["Ask CHR<br/>Mon 26 Oct"] --> ETH1["Protocol + forms + CITI<br/>T1.2"] --> SUB["Submit<br/>Wed 28 Oct 13:00"] --> APP["IRB3 6 Nov<br/>(revisions: 4 Dec)"] --> REC["Recruit<br/>after approval"]
  end
  PKG --> LOAD
  REV --> RX["Reaction exercises<br/>T4.3"] --> FREEZE["Study build freeze<br/>G4 · W7"]
  EXUI --> FREEZE
  DESK["Desktop mode = web version<br/>T3.3.5"] --> FREEZE
  REC --> PILOT["Pilots<br/>W7"]
  FREEZE --> PILOT --> RUN["Study<br/>W8–W9"] --> ANA["Analysis<br/>W10–W11"] --> REP["Final report<br/>W12"]
```

Three chains meet at the **study build freeze (G4, Sun 13 Dec)**, and all three have little float:

1. **Content chain.** The compiler is the start of everything. A one-week slip in "8 modules compiled" (W6) eats the whole float before the freeze.
2. **Client chain.** Interaction and the exercise UI must be done by W7. Hand-tracking problems (R05) are the main threat.
3. **Study chain.** Ethics approval is outside our control, and IRB3 meets only on 6 Nov and 4 Dec. Submitting by Wed 28 Oct for the 6 Nov meeting leaves room for one round of revisions before 4 Dec; missing it leaves none. If approval has not arrived by 4 Dec, pilots and the study slip past the poster (R01).

The density chain (S06 → T5.1 → T5.2 → T5.3, ending W9) is **not** on the study's critical path: density is not part of the study tasks. It is on the critical path for O4 and the demo-day narrative.

## 10. Capacity and load

**Assumption A1** (to confirm, Q1): each member gives about **20 focused hours per week**, counted as 4 focus days (FD) of ~5 h, in W1–W9 and 3 FD in W10–W12 (New Year and finals). That is **45 FD per person, 90 FD in total**. Estimates assume AI-assisted implementation, but they include the human review and testing that the AI policy requires.

| Work package | Proposal (nominal FD, E / K) | Bottom-up estimate, ADR-02 option B (FD, E / K) |
|---|---|---|
| WP1 Management, requirements, design, ethics | 7.5 / 7.5 | 7.5 / 9.75 |
| WP2 Mechanism compiler | 22.5 / 2.5 | 12.0 / 2.25 |
| WP3 Client (one WebXR app for Quest and desktop) | 5 / 22.5 | 1.25 / 13.75 |
| WP4 Exercise engine and web deployment | 7.5 / 10 | 4.5 / 2.0 |
| WP5 Electron density splats | 10 / 5 | 4.5 / 3.25 |
| WP6 Evaluation, poster, report | 7.5 / 12.5 | 12.5 / 11.0 |
| Unity fallback check (reserve) and explicit buffer | — | 2.75 / 3.0 |
| **Total** | **60 / 60** | **45 / 45** |

What this shows:

- **The plan fits with about 6% buffer** under the one-codebase lean, after paying for the ethics fast track and CITI training in W1. Keeping two separate clients (proposal option A) would leave only 2–5%. A common rule of thumb is 15–20%.
- **Evaluation and reporting cost more than the proposal assumed.** Running 10–15 sessions, analysis, poster, video and the report come to about 12 FD per person.
- **Peak weeks** are W1–W4 for E (setup + compiler + spikes) and W6–W7 for K (interaction + exercises + web subset + pilots). See the [schedule](02-schedule.md#3-weekly-plan-per-person).

Responses built into the plan:

1. Confirm real hours per week (Q1).
2. Track velocity weekly (planned FD done ÷ planned FD).
3. Re-plan at G1 and G3 with measured velocity.
4. Apply the pre-agreed cut list (§5) as soon as a trigger fires, not at the end.

## 11. Interfaces (contracts between the two halves)

| Contract | Format | Owner | Consumers | Freeze |
|---|---|---|---|---|
| Reaction definition | YAML: atom-mapped SMILES per step, conditions, charge and multiplicity, TS hints | E | Compiler | v1 at G1 |
| Lesson package | JSON manifest (JSON Schema, semver) + binary buffers (frames, bond orders, splats) + glTF meshes | E (schema), K (review) | Client (Quest and desktop modes), review tool | v0 Fri 30 Oct, v1 at G1; only additive changes after G1 |
| Validator golden vectors | JSON test cases: input geometry or answer → expected verdict | E | Python reference and TypeScript validators (C# only under ADR-02 option C) | v1 at W4 |
| Exercise definition | JSON inside the package, using the catalog type IDs | E + K | Both clients | v1 at G3 |
| Telemetry log | JSON Lines per session, pseudonymous participant ID | K | Analysis notebook | v1 at G4 |

A sketch of the lesson package and the reaction definition is in [ADR-06](05-decisions.md#adr-06-lesson-package-format).

## 12. Way of working

- **Repository.** One GitHub monorepo: `pipeline/`, `schema/`, `content/`, `validators/`, `client/`, `tools/`, `study/` (no participant data), `docs/`. It is created right after this plan is accepted (target Wed 28 Oct afternoon, after the ethics submission); proposal deliverable D1.2 is due in W2.
- **Board.** GitHub Projects, with issues named by WBS ID (e.g., `T2.2.3`). The proposal's Notion workspace is kept for meeting notes only.
- **Cadence.**
  - Monday planning (30 min).
  - Thursday sync (15 min).
  - Sunday status: five bullet points covering done, next, blocked, velocity and risks that changed. The Sunday status feeds the progress meetings and advisor updates.
- **Definition of done.**
  - A PR approved by the other member.
  - CI green.
  - Tests for validators and pipeline code.
  - Client PRs record an on-device check.
  - Schema and docs updated.
  - An AI-usage log entry if AI generated part of the change.
- **Reviews.** Small PRs. Review turnaround within 24 h on weekdays. No direct pushes to `main` (branch protection). This is how we meet the AI policy commitment in proposal §2.1.
- **AI-usage log.** `docs/ai-usage.md` records date, tool, task and PR. It feeds the disclosure section of the final report.
- **Write as you go.** Each work package closes with its report section (pipeline docs D2.2, density validation D5.2, evaluation report D6.2). The final report is assembled from these sections, not written from scratch in W12.
- **Data.** Participant data never enters the repository. It is stored only on Koç's institutional OneDrive or Google Workspace. Retention and destruction (at most 6-month intervals) follow the data management plan ([evaluation plan §3.8](09-evaluation-plan.md#38-ethics-and-data-kvkk)).

## 13. Open questions (blocking or shaping the plan)

| # | Question | Needed by | Affects |
|---|---|---|---|
| Q1 | How many focused hours per week can each of you really commit, week by week? | G0 | §10, the cut list |
| Q2 | What machine does K develop on (OS, GPU, free disk)? Quest Link needs Windows and a capable GPU | G0 | ADR-02, setup |
| Q3 | Who is our CHEM 206/207 contact? Can we meet in W1 or W2, and again in W6 for the arrow review? | W1 | T1.1, R10 |
| Q4 | Would the advisor accept a change of client stack (ADR-02) if the spikes favor it? | G1 | ADR-02 |
| Q5 | Exact dates of progress meetings, the mid-demo, and course templates for requirements and design documents | W1 | Calendar |
| Q6 | Can we borrow a second headset (lab or department) for the study weeks? | W5 | R08 |
| Q7 | ~~Do pilot sessions need ethics approval too?~~ **Answered:** yes; Koç gives no retroactive approval (evaluation theme). Confirm with the CHR | — | R01 |
| Q8 | Are other courses' midterms or finals clustered in particular weeks for either of you? | G0 | Capacity A1 |
| Q9 | Which stack do you each know better: Unity/C# or TypeScript/three.js? | G0 | ADR-02 (option B vs C) |
| Q10 | Can the advisor sign the IRB3 application by Wed 28 Oct noon? Do we have CITI certificates, and which modules are needed? | **Mon 26 Oct** | CH01, R01 |
| Q11 | What does Koç's current "Use of Generative AI" policy, which superseded proposal ref [22], require of students? | W1 | AI policy, ADR-07 |

## 14. Change log

| Version | Date | Change |
|---|---|---|
| 0.1 | 25 Oct 2026 | First draft from the proposal, the machine check and planning analysis. |
| 0.3 | 25 Oct 2026 | Priorities changed: build first; ethics and the usability study parked. Schedule and WBS superseded by [docs/build/](../build/README.md). |
| 0.2 | 25 Oct 2026 | Findings of all seven literature themes folded in: ADR-02 lean (one WebXR app); ADR-03 engine (ASE + tblite + Sella); arrow timing and benchmark; density formulation and metrics; translation exercise types; **ethics fast track (submit Wed 28 Oct)**; evaluation instruments and KVKK requirements; WBS and schedule rebuilt. |
