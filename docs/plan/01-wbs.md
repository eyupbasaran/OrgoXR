# Work breakdown structure

Part of the [master plan](00-master-plan.md). Estimates are in **focus days (FD)**: about 5 hours of focused work, with AI-assisted implementation, *including* the human review and testing that the AI policy requires.

- E = Eyüp Ahmet Başaran, K = Kübra Rengin Çetin.
- ★ = on a critical path (master plan §9).
- Week allocations per person are in the [schedule](02-schedule.md#3-weekly-plan-per-person).
- Proposal task IDs (T1.1 … T6.4) are kept. Sub-tasks and new tasks extend them.

**Baseline = the current leans:**

- ADR-02 option B: one three.js/WebXR client app for the Quest and the desktop.
- ADR-03: ASE + tblite + Sella for TS and IRC, with pysisyphus as fallback.

If G1 picks the Unity fallback (option C), apply the delta in §7.

Totals:

- **E: 45.0 FD** = 42.25 planned + 2.75 buffer.
- **K: 45.0 FD** = 42.0 planned + 0.5 conditional Unity check + 2.5 buffer.

The ethics fast track (submission Wed 28 Oct before 13:00; [evaluation plan §2](09-evaluation-plan.md#2-ethics-review-fast-track)) moves T1.2.x into the first three days of W1 for both people. It adds CITI training (T1.2.0) and pushes the first spikes to Fri 30 Oct and W2.

## WP1 — Management, requirements, design, ethics (E 7.5, K 9.75)

| ID | Task | Owner (FD) | Weeks | Depends on | Output / done when |
|---|---|---|---|---|---|
| T1.1.1 | Reaction catalog: finalize substrates, steps, conditions, textbook conventions | E 0.5 | W1 | — | [06-reaction-catalog.md](06-reaction-catalog.md) v1 reviewed by K |
| T1.1.2 | Exercise catalog: review the 30 core types drafted during planning | K 0.25 | W1 | T1.1.1 | [07-exercise-catalog.md](07-exercise-catalog.md) v1 |
| T1.1.3 ★ | Instructor meeting(s): confirm reaction list and arrow conventions, book the W6 review slot, ask for help with recruitment (spike S12) | E 0.25, K 0.25 | W1–W2 | T1.1.1, T1.1.2 | Signed-off reaction list; review slot in calendar |
| T1.1.4 | Requirements document: functional and non-functional requirements; acceptance criteria from master plan §6; UI requirements from the exercise-catalog design principles (energy-plot labels, predict-then-check). Mostly assembled from the plan documents | E 0.5 | W2 | T1.1.3 | **D1.1** |
| T1.2.0 ★ | CITI human-subjects training; the CHR confirms the modules | E 0.5, K 0.5 | W1 (Mon–Tue) | — | Certificates attached to the application |
| T1.2.1 ★ | Ethics route (spike S11):<br>– e-mail the CHR on Mon 26 Oct: Level II or III, effective deadline, hard-copy timing, IRB2 or IRB3, CITI modules;<br>– ask the advisor for a signature by Wed noon and for their CV;<br>– contact the Research Data / Data Privacy Coordinators | K 0.25 | W1 (Mon) | — | Route and deadline confirmed |
| T1.2.2 ★ | Study protocol: design, tasks, instruments, session script; pre/post quiz items and interview guide (E) | K 0.75, E 0.5 | W1 (Mon–Tue) | T1.2.1, ADR-09 | `study/protocol.md` from [09-evaluation-plan.md](09-evaluation-plan.md) |
| T1.2.3 ★ | In TR and EN:<br>– an information notice and separate explicit-consent declarations (KVKK Board decision 2026/347);<br>– consent form;<br>– eligibility screening (yes/no);<br>– data management plan (institutional storage, key handling, destruction ≤ 6-month intervals);<br>– recruitment text.<br>Plus the IRB3 form (EN v3.0) | K 1.0 | W1 (Mon–Tue) | T1.2.2 | Package complete |
| T1.2.4 ★ | Signatures from the team and the advisor; e-mail to chr@ku.edu.tr and hard copy to the secretariat | K 0.25 | **Wed 28 Oct before 13:00** | T1.2.3 | **D1.3** (moved from W3 to W1) |
| T1.2.5 | Answer committee revisions; resubmission deadline Thu 26 Nov for the 4 Dec meeting | K 0.5 | W5–W6 (earlier if the 6 Nov meeting asks for revisions) | T1.2.4 | Approval letter |
| T1.3.1 ★ | Lesson package schema v0 → v1 | E 0.75, K 0.25 | W1–W2 | ADR-06 | `schema/lesson.schema.json` v1 frozen at G1 |
| T1.3.2 | Use-case and data-flow diagrams | K 0.5 | W2 | T1.1.4 | PlantUML / draw.io in `docs/design/` |
| T1.3.3 | UML class, sequence and state diagrams | E 0.5, K 0.5 | W3 | T1.3.1 | PlantUML in `docs/design/` |
| T1.3.4 | UI mockups: MR scene, panels, hand menus, desktop layout | K 1.0 | W3–W4 | T1.1.2 | Figma file linked from `docs/design/` |
| T1.3.5 | Test plan: unit, parity, on-device performance, study dry run | K 0.25 | W4 | T1.3.3 | `docs/design/test-plan.md`; completes **D1.4** |
| T1.4.1 | Repository, CI skeleton, branch protection, board, issue templates | E 0.5 | W1–W2 | Plan accepted | **D1.2** (repo part) |
| T1.4.2 | Project web page (GitHub Pages) and workspace | K 0.25 | W2 | T1.4.1 | **D1.2** (web part) |
| T1.4.3 | Coordination: Monday planning, Thursday sync, Sunday status, progress meetings, advisor meetings | E 2.75, K 2.75 | W1–W12 | — | Weekly status notes in `docs/status/` |
| T1.4.4 | Mid-demo preparation | E 0.5, K 0.5 | W6 | — | Mid-demo (A) held |
| T1.5 | Decision records and gate reviews | E 0.25 | W2 (G1), then at each gate | — | [05-decisions.md](05-decisions.md) up to date |

## WP2 — Mechanism compiler (E 12.0, K 2.25)

| ID | Task | Owner (FD) | Weeks | Depends on | Output / done when |
|---|---|---|---|---|---|
| T2.0 ★ | Pipeline environment: WSL2, conda-forge environment (RDKit, xtb, tblite, ASE, Sella, pysisyphus, PySCF, PyTorch CUDA), pinned versions, smoke test (spike S01) | E 0.5 | W1 | WSL2 installed (user action) | S01 passes |
| T2.1.1 | Reaction definition format (YAML) and its schema | E 0.25 | W2 | ADR-06 | `schema/reaction.schema.json` |
| T2.1.2 | Structures: RDKit 3D (ETKDG + MMFF; UFF for boron) keeping atom maps, incl. mapped explicit H; CIP labels with the new labeler; 2D depiction coordinates; consistent atom order across steps | E 0.5 | W2 | T2.1.1 | Unit tests pass on three modules |
| T2.1.3 | Package writer (manifest + binary buffers) with schema validation | E 0.5 | W2 | T1.3.1 | Written packages validate |
| T2.2.1 ★ | Spike S02: SN2 TS, frequency check, IRC, resampling to ~150 frames, with both engines (ASE + tblite + Sella; pysisyphus); assemble the first package | E 1.5 | W1–W2 | T2.0 | **D2.1** SN2 package (together with T2.1.x, T2.3.1); engine chosen |
| T2.2.2 ★ | TS guess builder from the definition: forming/breaking-bond hints, template constraints; CI-NEB or growing string as backup | E 1.0 | W3 | ADR-03 | TS guesses for five modules |
| T2.2.3 ★ | TS optimization + frequency check + IRC wrapper: retries, connectivity check of IRC ends against the definition, energy profile, frame resampling, joining steps | E 1.0 | W3 | T2.2.1 | Automated runs for SN2, E2, Diels–Alder |
| T2.2.4 ★ | Hard steps: probe S03 (SN1 ionization, bromonium formation with one or two Br₂, one proton transfer), then a constrained-scan fallback with a `qualitative` flag | E 1.25 | W3–W4 | T2.2.3 | Scan path for SN1 in a package; catalog updated |
| T2.3.1 | Wiberg bond orders per frame (tblite API or xtb `wbo` file, full matrix) | E 0.25 | W2 | T2.2.1 | Bond orders inside the SN2 package |
| T2.3.2 | Arrow derivation from bond-electron matrices (spike S04 → production): enumerate all minimal arrow sets, mark equivalent sets, chemistry prior for hydroboration, ambiguity flags. SN2 arrows for D2.1 can be written by hand in the definition | E 1.0 | W2, W3, W4 | T2.1.2 | Correct arrows for SN2, E2, Diels–Alder, carbonyl addition, Br₂ step 1, or flagged for review |
| T2.3.3 | Arrow timing: normalized-progress rule over the TS window (spike S05) | E 0.25 | W4 | T2.3.1, T2.3.2 | Windows look right on SN2 and one π step |
| T2.3.4 | Arrow review tool (web page or notebook): view the path, override arrows and timing, log every correction | K 1.5 | W4–W5 | T2.3.2, schema v1 | Corrections file per module |
| T2.4.1 | Batch runner: caching by input hash, logs, fixed seeds | E 0.5 | W5 | T2.2.3 | One command rebuilds every package |
| T2.4.2 ★ | Compile the 8 modules and the conformation scans; iterate on failures | E 2.75 | W4–W6 | T2.2.x, T2.3.x | 8/8 packages — **M2.2** |
| T2.4.3 ★ | Instructor review of paths and arrows: blind, independent instructor arrows; adjudicated key; agreement as n/N with 95% CI | E 0.5 | W6 | T2.4.2, T2.3.4 | O1(f) instructor number |
| T2.4.4 | Pipeline documentation | E 0.25 | W6 | T2.4.2 | **D2.2** |
| T2.4.5 | Arrow-decomposition benchmark on ≥ 500 labelled polar steps from mech-USPTO-31K or PMechDB (licences checked first). K owns it, which also spreads knowledge of the arrow code (R15) | K 0.75 | W8, W10 | T2.3.2 | O1(f) benchmark number |

## WP3 — Client: one three.js/WebXR app for Quest and desktop (E 1.25, K 13.75)

| ID | Task | Owner (FD) | Weeks | Depends on | Output / done when |
|---|---|---|---|---|---|
| T3.1.1 ★ | Toolchain: Node.js, Vite, TypeScript, three.js; Meta developer account, organization and developer mode on the Quest; adb; serving over `adb reverse` or HTTPS | K 0.5 | W1 | — | Hello-world page opens in Quest Browser in immersive-ar |
| T3.1.2 ★ | Spike S09, the primary client spike, in Quest Browser with passthrough:<br>– 30-atom molecule and 50k animated splats;<br>– hand grab;<br>– pinch-drag between 1.5 cm targets (with enlarged colliders);<br>– desk placement;<br>– controller fallback with haptics;<br>– OVR Metrics.<br>Then M2.1: raw SN2 playback | K 1.75 | W2 (prep from Fri 30 Oct) | T3.1.1; SN2 frames from T2.2.1 | ADR-02 go criteria met (or not); **M2.1** |
| S07 | Unity fallback check (conditional): Unity 6.3 LTS + Meta XR SDK v207 passthrough hello-world. Run Fri 6 – Sun 8 Nov only if S09 looks at risk by Thu 5 Nov; otherwise the time becomes buffer | K 0.5 (reserve) | W2 | — | Fallback known to work |
| T3.1.3 ★ | Package loader (manifest + binary buffers) | K 0.5 | W2 | T1.3.1 | Loads the SN2 package |
| T3.2.1 ★ | Atom and bond renderer: instancing; fractional bonds (dashed, fading) | K 1.0 | W3 | T3.1.3 | Smooth SN2 playback |
| T3.2.2 | Timeline and energy-profile scrubber, draggable by hand, with TS and intermediate labels | K 0.75 | W3 | T3.2.1 | **D3.1** |
| T3.2.3 | Curved arrows as Bezier tubes with timing windows | K 0.75 | W4 | T2.3.3 | Arrows appear and disappear on time |
| T3.2.4 | Linked 2D panel: precomputed depiction, synchronized highlights | K 1.0 | W5 | T2.1.2 | **M3.1** |
| T3.2.5 | Isosurface mesh renderer (needed only as the density fallback) | K 0.25 | W8 | G2 outcome | Isosurfaces render |
| T3.3.1 ★ | Grab, rotate and scale by hand (Meta Immersive Web SDK or our own); Touch controller fallback with haptics | K 1.0 | W4 | T3.2.1 | Works for every test user |
| T3.3.2 ★ | Pinch-drag arrow drawing: snapping to lone pairs, bonds and atoms; enlarged colliders; scalable molecule; commit on release | K 1.25 | W6 | T3.3.1, T2.3.2 | Arrow exercises usable |
| T3.3.3 ★ | Exercise UI flow: intro, attempt, check, hint, retry, completion | K 1.5 | W5–W6 | T4.1.3 (VAL-CIP and VAL-ORIENT first) | R/S exercise end to end in W5 (**M4.1**, moved) |
| T3.3.4 | Desk placement (hit test or planes; manual placement as fallback) | K 0.5 | W5 | T3.1.2 | Molecule appears above the desk |
| T3.3.5 ★ | Desktop mode, the proposal's web version (O5): mouse and keyboard grab, rotate, scrub and arrow drawing; desktop layout | K 1.25 | W6–W7 | T3.3.3 | Desktop study subset frozen at **G4** |
| T3.4.1 | Profile every lesson on the device (OVR Metrics script) | K 0.25, E 0.5 | W7–W8 | D3.2 | Performance table |
| T3.4.2 | Anonymous telemetry: JSON Lines, local, exportable | K 0.25 | W7 | — | Log schema v1 |
| T3.4.3 ★ | Study build, Quest and desktop: session flow, participant IDs, offline serving | K 0.25, E 0.25 | W7 | T3.3.3, T3.3.5 | Study build frozen — **G4**, **D3.2** |
| T3.4.4 | Bug fixing and polish | K 1.0, E 0.5 | W8–W9 | Pilots | **D3.3** release candidate |

## WP4 — Exercise engine and web deployment (E 4.5, K 2.0)

| ID | Task | Owner (FD) | Weeks | Depends on | Output / done when |
|---|---|---|---|---|---|
| T4.1.1 | Validator specification and shared golden vectors (spike S10) | E 0.5 | W4 | T1.1.2 | `validators/vectors/*.json` |
| T4.1.2 | Python reference validators; the compiler also uses them to check answer keys | E 0.75 | W5 | T4.1.1 | All vectors pass |
| T4.1.3 | TypeScript validators with vitest against the vectors; VAL-CIP and VAL-ORIENT first, for the W5 R/S exercise | E 1.0 | W5–W6 | T4.1.1 | **D4.1** (moved from W7 to W6) |
| T4.2.1 | Variant generator (RDKit): stereocenters, enantiomer and diastereomer pairs, conformers, target poses | E 1.0 | W5–W6 | T4.1.2 | ≥ 20 variants per stereo and conformation type |
| T4.2.2 | Author the stereo and conformation exercise sets | E 0.75 | W7 | T4.2.1 | Exercise definitions in `content/` |
| T4.3.1 ★ | Arrow-drawing exercises for the compiled modules | K 1.0, E 0.25 | W6–W7 | T2.4.2, T3.3.2 | Exercises in the study build |
| T4.3.2 | Approach-vector, product and energy-profile exercises | K 0.5, E 0.25 | W7 | T2.4.2 | Exercises in the study build |
| T4.4.2 | Public deployment (GitHub Pages and an installable PWA) and desktop polish | K 0.5 | W10 | T3.3.5 | **D4.3** |

## WP5 — Electron density splats (E 4.5, K 3.25)

| ID | Task | Owner (FD) | Weeks | Depends on | Output / done when |
|---|---|---|---|---|---|
| T5.0 | Spike S06: density-fit feasibility on three SN2 frames:<br>– IBO vs promolecule initialization;<br>– signed deformation sets;<br>– comoving frame difference;<br>– L1, isosurface-distance and raw-count metrics.<br>Starts from `docs/lit-review/assets/gmm_toy.py` | E 1.5 | W3–W4 | T2.0, SN2 frames | **G2** input |
| T5.5 | Spike S08: fill rate of a view-filling density cloud on Quest 3 (1k / 5k / 20k splats; one-color order-independent vs two-color sorted; full vs half resolution) | K 1.5 | W3–W4 | T3.1.2 | **G2** input |
| T5.1 | Density on IRC keyframes for SN2 and Diels–Alder: valence, promolecule, deformation, comoving differences; sampling grids | E 1.0 | W5–W6 | T2.4.2 (Diels–Alder), ADR-05 | Density data per keyframe |
| T5.2 | Production fitter: signed sets, warm starts, Hirshfeld-weighted splat transport, metrics | E 1.5 | W7 | T5.0, T5.1 | **D5.1** |
| T5.3 | Density rendering in the client: physical-opacity splat shader; total, deformation and difference views; the arrows-vs-density exercise | K 1.75 | W8–W9 | T5.2, S08 | **M5.1** (W8) |
| T5.4 | Validation: fidelity metrics, fps | E 0.5 | W8–W9 | T5.3 | **D5.2** |

## WP6 — Evaluation, poster and final demonstration (E 12.5, K 11.0)

| ID | Task | Owner (FD) | Weeks | Depends on | Output / done when |
|---|---|---|---|---|---|
| T6.0 ★ | Recruitment: materials in W5, announcement through the instructor and course channels after approval, booking sheet | K 0.5 | W5–W6 | Ethics approval | ≥ 12 participants booked by **G4** |
| T6.1 ★ | Pilot sessions (2–3 users) and protocol fixes | K 0.5, E 0.25 | W7 | Approval, study build | Final protocol |
| T6.2 ★ | Study sessions: 10–15 × ~60 min, two experimenters | K 3.0, E 3.0 | W8–W9 | T6.1 | Study dataset |
| T6.3 | Analysis: SUS, SSQ, task metrics, interviews, technical metrics | E 3.0, K 1.0 | W8–W11 | T6.2 | **D6.2** evaluation report |
| T6.4 | Poster draft and demo day; final poster; demo video; final report; code release | E 6.25, K 6.0 | W9–W12 | All | **D6.1**, **D6.2**, **D6.3**, **D1.5** |

## Buffer

| Person | Where | FD |
|---|---|---|
| E | W7 0.5, W8 0.5, W9 0.5, W10 1.0, W12 0.25 | 2.75 |
| K | W7 0.75, W10 1.25, W11 0.25, W12 0.25 (+ 0.5 in W2 if S07 is not needed) | 2.5 (+0.5) |

Buffer is protected: it is not pre-assigned to stretch work. Only *Could* items may use it, and only after G3 (master plan §5).

## 7. Delta if G1 picks the Unity fallback (ADR-02 option C)

| Item | Change | FD |
|---|---|---|
| T3.1.1 | Unity 6.3 LTS + Android modules + Meta XR SDK v207 (OpenXR) installed in W3 as catch-up | K +0.5 |
| T3.1.x–T3.3.x | Same tasks, written in C# | — |
| T3.3.5 | A Unity Web build with mouse input instead of a desktop mode | K +0.25 |
| T5.3 | Custom splat shader on Quest and on the web build (no maintained Unity Quest splat renderer; no compute shaders on the web build) | K +1.0 |
| T4.1.3 | C# validators instead of TypeScript | same |
| **Net** | K's buffer drops from 2.5 to about 0.75 FD, so cut-list item 3 (web = study subset) applies at once | K +1.75 |

A switch after W2 costs about a week of K's time. That is why S09 has to be conclusive by Thu 5 Nov, and why S07 runs Fri 6 – Sun 8 Nov if S09 looks at risk.
