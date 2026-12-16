# D1.1 Requirements and reaction list

| | |
|---|---|
| Deliverable | D1.1, WBS task T1.1.4 ([issue #4](https://github.com/eyupbasaran/OrgoXR/issues/4)) |
| Version | 1.0 — draft for sign-off, 4 Nov 2026 |
| Gate | G1, Sun 8 Nov 2026: the requirements and the reaction list are signed off, possibly with listed changes |
| Sign-off | The advisor (requirements, acceptance criteria and the changes in §3.2) and the CHEM 206/207 instructor (reaction list and conventions), at the instructor meeting (T1.1.3, [issue #3](https://github.com/eyupbasaran/OrgoXR/issues/3)) |
| Team | Eyüp Ahmet Başaran (**E**), Kübra Rengin Çetin (**K**) |
| Advisor | Barış Akgün |

This document puts in one place what OrgoXR must do, how well, and how we will know. Once signed off, it is frozen at G1. Most of it is assembled from the planning documents, which keep the detail:

- scope and acceptance criteria: [master plan §5–6](00-master-plan.md#5-scope);
- reactions: the [reaction catalog](06-reaction-catalog.md);
- exercises and validators: the [exercise catalog](07-exercise-catalog.md);
- priorities, quality bar and semester scope: [build plan §2–4](../build/README.md#2-priorities-set-25-oct-2026);
- interaction and panels: [interaction and UI](../build/05-interaction-and-ui.md);
- checks: [quality](../build/07-quality.md), the [visual design](../build/03-visual-design.md) and the [correctness gates](../build/02-reaction-pipeline.md#3-correctness-gates).

On 25 Oct 2026 the build plan changed some commitments of the proposal. §3.2 lists each change, so that the sign-off covers it.

## 1. How to read this

- **IDs.** `FR-` marks functional requirements (§5), `NFR-` non-functional ones (§6) and `UI-` user-interface ones (§7). IDs do not change after sign-off. A dropped requirement keeps its ID and is marked *withdrawn*.
- **Priority** (MoSCoW, as in [master plan §5](00-master-plan.md#5-scope) and [build plan §4](../build/README.md#4-scope-for-the-semester)):
  - **Must**: part of the graded objectives O1–O6 or of the build plan's Must scope. Changed only through the cut list (§3.1) or a signed-off change.
  - **Should**: planned, and the first to go when time runs short.
  - **Could**: a stretch, only after G3.
  - **Won't**: not this semester.
- **Traces to**: the objective and its criterion, e.g. O2(d) (§8), and the source document.
- **Status** on Wed 4 Nov 2026 (W2):
  - **Built**: implemented and tested for SN2, and in review (the pull requests below).
  - **Partly**: some of it built, the rest planned.
  - **Wn**: planned for week n of the [roadmap](../build/06-roadmap.md).
  - **Not scheduled**: required, but not yet on the roadmap.
  - **Parked**: set aside on 25 Oct 2026 (§3.2, C1).

The work so far is in eight pull requests that build on each other. None is merged yet; they wait for the team's review in this order:

| Work | Pull request |
|---|---|
| Pipeline skeleton, schemas v0, the SN2 definition | [#39](https://github.com/eyupbasaran/OrgoXR/pull/39) |
| S01 environment; S02 SN2 transition state and IRC | [#40](https://github.com/eyupbasaran/OrgoXR/pull/40) |
| B1.1 the SN2 path as 150 frames | [#41](https://github.com/eyupbasaran/OrgoXR/pull/41) |
| Package v1: schema v1 draft, package writer, the SN2 package | [#42](https://github.com/eyupbasaran/OrgoXR/pull/42) |
| B2.1 smoothing, time map and default view | [#43](https://github.com/eyupbasaran/OrgoXR/pull/43) |
| B2.3 arrow shapes and the 2D depiction | [#44](https://github.com/eyupbasaran/OrgoXR/pull/44) |
| Client slice: SN2 in Quest 3 passthrough and on the desktop | [#45](https://github.com/eyupbasaran/OrgoXR/pull/45) |
| Stage 7: approach and departure segments | [#46](https://github.com/eyupbasaran/OrgoXR/pull/46) |

## 2. Users and context of use

| | |
|---|---|
| Learners | Undergraduates in the organic chemistry courses CHEM 206/207 at Koç, new to reaction mechanisms and curved arrows |
| Reviewers | The CHEM 206/207 instructor or a TA, who checks the computed paths and arrows: SN2 in W2, every module in W6 |
| Authors | The team, who write reaction definitions and build lessons with the pipeline |
| Headset | Meta Quest 3 in Quest Browser, passthrough mixed reality. Seated at a desk, with the content within reach; hands, with Touch controllers as the fallback |
| Desktop | A current desktop browser with mouse and keyboard. It is also the main development and review environment |
| Session | Up to about 20 minutes at a time |
| Build machine | The team's laptop. The pipeline runs offline in WSL2; no cloud or HPC |

## 3. Scope

### 3.1 Summary

- **Must:**
  - the pipeline with the 8 reaction modules (17 elementary steps), plus the conformation and stereochemistry modules;
  - the client on the Quest 3 and the desktop, with three representations, animated bonds, arrows, charges and transition states, an energy panel and a 2D panel;
  - electron density for SN2 and Diels–Alder;
  - about 12 core exercise types with validators;
  - the technical evaluation, the demos, the poster and the final report.
- **Should:**
  - approach and departure segments for every bimolecular step;
  - a focus mode, animated representation changes, a recording mode and onboarding;
  - an IBO cross-check of the arrows;
  - exercise variants, attempt logging and an arrow review tool.
- **Could** (after G3):
  - frontier-orbital isosurfaces for Diels–Alder;
  - extra reactions, e.g. aldol or Fischer esterification, and E2 in cyclohexanes (menthyl chloride);
  - Turkish UI strings;
  - the stretch exercise types of the [exercise catalog §4](07-exercise-catalog.md#4-stretch-types).
- **Won't** (this semester):
  - learning-gain claims;
  - the formal usability study (C1);
  - cloud compute;
  - a Quest Store or App Lab release;
  - explicit-solvent dynamics;
  - multi-user sessions.
- **Cut list** ([roadmap §4](../build/06-roadmap.md#4-cut-list)). If a gate slips by more than three days, these go in order:
  1. the IBO cross-check visuals;
  2. the chair flip becomes a schematic animation;
  3. representation changes become instant;
  4. density for SN2 only, with Diels–Alder as isosurfaces;
  5. exercises limited to 6 core types;
  6. approach and departure segments only for SN2, E2 and Diels–Alder.

  The renderer quality bar, the eight reactions and smooth animation are never cut.

### 3.2 Changes from the proposal, for sign-off

| # | Proposal | This document | Why | Ref |
|---|---|---|---|---|
| C1 | A usability study with 10–15 students, after ethics approval (O6 a–e) | Parked on 25 Oct 2026. The semester's evaluation is the technical evaluation (O6 f) and the demo (O6 g); no usability or learning claims | The team put correct, smooth and polished reactions first. The protocol stays in the evaluation plan. Resuming it needs IRB3 approval before any session, pilots included; the last 2026 meeting is Fri 4 Dec (deadline Thu 26 Nov) | [Build plan §2](../build/README.md#2-priorities-set-25-oct-2026); [evaluation plan §2](09-evaluation-plan.md#2-ethics-review-fast-track) |
| C2 | ≥ 30 exercise types (O3 a); ≥ 20 generated variants per stereo and conformation type (O3 c) | About 12 core types by demo day (W9); the rest of the 30-type catalog in W10 if time allows. Variants are a Should | Exercises are built on top of a finished core | [Build plan §4](../build/README.md#4-scope-for-the-semester) |
| C3 | A Unity 6 + Meta XR SDK client, plus a separate three.js web version | One three.js/WebXR app for the headset and the desktop, decided at G1 after spike S09; a single Unity project is the fallback | One codebase for the views, validators and interaction gives the same exercises on both | CH15; [ADR-02](05-decisions.md#adr-02-client-architecture) |
| C4 | Arrows agree with instructor-checked arrows ≥ 90% of the time | ≥ 95% on ≥ 500 public labelled steps, plus agreement with an adjudicated instructor key on our ~17 steps, reported as n/N with a 95% CI | About 40 arrows cannot support a ≥ 90% claim statistically | CH14 |
| C5 | Density initialized analytically from the basis functions; electron-count error < 1% | Initialized from localized orbitals or a promolecule; the deformation and frame-difference fields are fitted in a comoving frame as separate ± splat sets. Measured by L1 error and isosurface distance; the raw count is also reported | Products of p and d functions are not single Gaussians, and the count hides cancelling errors | CH08 |
| C6 | Eight reactions | Eight modules = 17 elementary steps | The work scales with steps | CH10 |
| C7 | An arrow appears where its bond order crosses 0.5 | Where the bond order crosses the midpoint of its start and end values | A π bond going from order 2 to 1 never crosses 0.5 | CH07 |
| C8 | ≥ 72 fps, p95 frame time ≤ 13.9 ms | A locked frame rate, 72 or 90 Hz as chosen in S09, with no dropped frames | Stricter, from the build plan's quality bar. Meta recommends 72 Hz in passthrough on Quest 3 | [Build plan §3](../build/README.md#3-quality-bar); ADR-17 |

## 4. Reaction list

The reaction list is the [reaction catalog](06-reaction-catalog.md), draft v0.1. Substrates are textbook defaults kept small (≤ ~26 atoms), so each build takes minutes. The instructor may replace any of them with the example used in lectures (§9).

Each elementary step is one of three kinds:

- **irc**: a transition state and its intrinsic reaction coordinate;
- **scan**: a constrained scan along a bond distance, where implicit solvent gives no clean TS. Its profile is labelled qualitative;
- **summary**: structures and arrows only, with no computed path, labelled as such.

| Module | Default example (solvent) | Steps: irc / scan / summary | Density | Status (4 Nov) |
|---|---|---|---|---|
| R1 SN2 | (S)-2-bromobutane + HO⁻ (water) | 1: 1 / – / – | **Yes** | **Built.** TS and IRC ([S02](../build/spikes/s02-sn2.md)); 210 frames with approach and departure ([stage 7](../build/spikes/stage7-segments.md)); package v1; plays in the client. Chemistry review pending (§9, question 10) |
| R2 SN1 | tert-butyl bromide in water | 3: – / 3 / – | – | **Built.** `orgoxr build` from the definition: three relaxed scans with two explicit waters, from ionization to the flat cation (+18.9 kcal/mol) through capture to the proton on the second water, 450 frames; plays in the client, holding on the cation. Energies qualitative. Chemistry review pending |
| R3 E2 | 2-bromobutane + EtO⁻ (ethanol) | 1: 1 / – / – | – | **Built.** `orgoxr build` from the definition: one concerted TS (−412.3 cm⁻¹), E-but-2-ene, 180 frames with the departure of ethanol and bromide; plays in the client. No approach: at GFN2-xTB the separated reactants lie above the TS. The Z-forming TS is built too (`r3b-e2-z`, 0.89 kcal/mol above the E TS). Chemistry review pending |
| R4 Br₂ addition | cyclopentene + Br₂ (CH₂Cl₂) | 2: – / – / 2 | – | **Built as a schematic lesson (16 Dec)**, both steps summary steps: no computed path and no energies, and the lesson says so. Br₂ end-on over the double bond and the trans dibromide are GFN2-xTB minima; the bromonium ion is not one (it opens), so its two C–Br bonds are held at 2.13 Å, from a B3LYP/def2-SVP probe. Bromide swings round to the far face and opens it anti. With the exercises EX-R4-ARROWS, EX-R4-PRODUCT and EX-R4-APPROACH. Whether a schematic lesson is acceptable is still the instructor's call (question 14); computing it was tried in W6 and failed (catalog §2, R4) |
| R5 Hydroboration | 1-methylcyclopentene + BH₃ (THF) | 2: 1 / – / 1 | – | **Step 1 built.** `orgoxr build` from the definition: one four-centre TS (−661.7 cm⁻¹), B to C2 and H to C1 from one face, (1R,2R) read from 3D, 150 frames from the π complex; plays in the client. The oxidation (summary step) waits on a design decision: the package keeps one atom list for every step, and the oxidation adds reagents |
| R6 Diels–Alder | cyclopentadiene + maleic anhydride | 1 (+1 exo, optional): 1 (+1) / – / – | **Yes** | **Built.** `orgoxr build` from the definition: one synchronous endo TS (−238.5 cm⁻¹), the adduct's four stereocentres read from 3D, 150 frames from the stacked complex; plays in the client. No approach: at GFN2-xTB the separated reactants lie above the TS. The exo TS is built too (`r6b-diels-alder-exo`, 3.06 kcal/mol above the endo TS). Chemistry review pending |
| R7a Epoxide, base | 2,2-dimethyloxirane + CH₃O⁻ (methanol) | 2: 1 / 1 / – | – | **Built.** `orgoxr build` from the definition: methoxide from 6.5 Å, one SN2 TS at the CH₂ (−620.2 cm⁻¹), then the methanol's proton to the alkoxide as a qualitative scan, 330 frames; plays in the client. At GFN2-xTB the alkoxide is no minimum next to methanol, so step 1 ends where its IRC last has the alkoxide's bonds. Chemistry review pending |
| R7b Epoxide, acid | 2,2-dimethyloxirane + CH₃OH / H⁺ (methanol) | 3: 1 / 2 / – | – | **Built.** `orgoxr build` from the definition: the protonation as a qualitative scan; the opening at the tertiary carbon through one loose TS (−287.9 cm⁻¹; C2–O1 1.97 Å, O···C2 2.44 Å); the deprotonation as a scan; 450 frames; plays in the client. The irc step starts on the scan's end, through a geodesic bridge labelled interpolated. Chemistry review pending |
| R8 Carbonyl addition | CN⁻ + acetaldehyde (water) | 2: 1 / 1 / – | – | **Built, as two scans.** At GFN2-xTB the addition has no TS and is about 60 kcal/mol too exothermic, and water cannot protonate the alkoxide: both steps are qualitative relaxed scans (catalog §2, R8; question 13). Plays in the client as a two-step lesson |
| R9 Sigmatropic (added) | allyl vinyl ether (Claisen); meso-3,4-dimethylhexa-1,5-diene (Cope); gas phase | 1 each: 1 / – / – | – | **Built (W7)**, beyond the catalog: chair TSs; the Cope's E,Z product read from 3D. Barriers far below experiment (catalog §2) |
| R10 Electrocyclic (added) | cis- and trans-3,4-dimethylcyclobutene; (2E,4Z,6E)-octa-2,4,6-triene (gas phase); a protonated divinyl ketone (Nazarov, dichloromethane) | 1 each: 1 / – / – | – | **Built (W7)**, beyond the catalog: the 4π openings conrotatory (E,Z and E,E dienes), the 6π closure disrotatory (cis product), the Nazarov closure conrotatory (trans), all read from 3D (catalog §2). Also a [1,5]-hydrogen shift as an R9 lesson |
| R11 1,3-Dipolar (added) | diazomethane + ethylene; methyl azide + acetylene and + propyne (gas phase) | 1: 1 / – / – | – | **Built (W7)**, beyond the catalog, with the Huisgen azide–alkyne cycloaddition (the 1,5 TS 0.78 kcal/mol below the 1,4, a mixture); also the parent Diels–Alder (butadiene + ethylene) and an SN2 with a neutral nucleophile (Menshutkin) as R6 and R1 lessons. The peracid epoxidation and a radical abstraction were tried and not built (catalog §2) |
| **Total** | | **17: 8–10 / 7–8 / 1** planned; 6 / 8 / 2 built, and 1 summary step (the oxidation) not | | |

**Non-reaction modules:**

| Module | Content | Status |
|---|---|---|
| C1 Butane rotation | A relaxed C1–C2–C3–C4 dihedral scan, 0–360° in 10° steps | **Built (W6)**, as three irc steps: anti → gauche → gauche → anti, each eclipsed conformation a computed TS (catalog §3) |
| C2 Cyclohexane chair flip | Methylcyclohexane, axial ↔ equatorial, through the half-chair and twist-boat; schematic if too costly (cut list) | **Built (W6)**, as two irc steps through the twist-boat, each over a computed half-chair (catalog §3). Not schematic |
| S Stereochemistry | Static molecules from the scaffold library (butan-2-ol, 2-bromobutane, alanine, lactic acid, glyceraldehyde, 2,3-dibromobutane, tartaric acid, 1,2-dimethylcyclohexane, but-2-ene) and generated variants | **Built (W6)**: nine lessons, one per scaffold, each stereoisomer minimized and checked by gate 3, an enantiomer pair as mirror images (catalog §3). The variants are not built (W7) |

**Conventions** ([ADR-10](05-decisions.md#adr-10-reaction-scope-and-conventions)):

- Arrow and stereochemistry conventions follow the CHEM 206/207 textbook (§9, question 1).
- A step that is not computed, such as hydroboration's oxidation, appears as a summary step.
- Proton transfers to or from the solvent are scans with one explicit water or methanol if spike S03 shows that this works. Otherwise they become summary steps, which changes the scan count by up to 5.

## 5. Functional requirements

### 5.1 Pipeline and lesson package (FR-P, owner E)

| ID | Requirement | Priority | Traces to | Status (4 Nov) |
|---|---|---|---|---|
| FR-P01 | Read a reaction definition (YAML: atom-mapped SMILES, the steps, conditions, charge and multiplicity, TS hints). Reject an inconsistent one: unknown atoms, formed or broken bonds that differ from the hints, arrows from or to bonds that do not exist | Must | O1(a); [ADR-06](05-decisions.md#adr-06-lesson-package-format) | Built |
| FR-P02 | Build 3D structures of every intermediate with the defined stereochemistry. CIP labels assigned from the 3D coordinates must match the definition (gate 3) | Must | O1(c) | Built for SN2, E2 and Diels–Alder (gate 3 reads R/S and E/Z from 3D; the Diels–Alder pose is chosen by its product's labels) |
| FR-P03 | For each irc step, find the TS from the definition's hints, without hand-editing geometry. Verify it: exactly one imaginary frequency, below −100 cm⁻¹, with its mode along the reacting bonds. Follow the IRC to both sides. Level: GFN2-xTB with ALPB implicit solvent | Must | O1(a, b, c); gate 2; ADR-03 | Built for SN2, E2 and Diels–Alder: `orgoxr build` runs it from the definition (one imaginary frequency each, −454.5, −412.3 and −238.5 cm⁻¹; Diels–Alder's two forming bonds shorten together along its mode); also hydroboration and both epoxide openings (−661.7, −620.2 and −287.9 cm⁻¹). A saddle with a second imaginary mode, such as a methyl caught eclipsed, is moved along it and searched again. When the scan snaps across the ridge after its peak and the saddle is not along the reacting bonds, the search starts again from a geodesic bridge across the snap (R7b) |
| FR-P04 | Compute scan steps as relaxed constrained scans and flag them `qualitative`. Give summary steps structures and arrows only, labelled as such | Must | O1(d); ADR-10 | Partly: scan steps built (R8: an addition along its own line, out from the product; a proton transfer from the step before. R2: a dissociation along the breaking bond's line; a capture and a proton transfer from the step before. R7a: a proton transfer from where the IRC of the step before ends. R7b: a proton transfer that starts the lesson, scanned from the placed complex; another from an irc step's end), labelled qualitative. Summary steps built (16 Dec) for a step whose intermediates hold every atom: R4's two. Their structures are relaxed at GFN2-xTB, one that is no minimum with the definition's `held` distances kept; the motion between them is interpolated, bond orders and charges are Lewis ones, and there are no energies, which the package, the panel and the storyboard say. R5's oxidation needs atoms that join a lesson at a step, which the package (one atom list per lesson) cannot express yet |
| FR-P05 | Turn each path into animation frames: alignment; resampling to 150 frames by visual arc length, with the TS frame exact; gated smoothing; a time map that slows where bonds change; a default view. The client only interpolates | Must | O2; ADR-15; [04-animation §2–3](../build/04-animation.md#2-from-irc-to-frames) | Built for SN2 (B1.1, B2.1), E2 and Diels–Alder, through `orgoxr build` |
| FR-P06 | Start bimolecular steps with the reactants apart and end them with the products apart: relaxed scans out to separation, with no homing or orbiting, keeping the path's pace across the joins | Should | Build plan §4 | Built for SN2 (stage 7, to 6.5 Å), E2 (the departure of ethanol and bromide together) and the epoxide opening under base (the methoxide comes in from 6.5 Å). A molecule joined by two bonds, as a dienophile is, has its own line. E2 and Diels–Alder have no approach: at GFN2-xTB their separated reactants lie above the TS (catalog §4, question 11) |
| FR-P07 | Give every frame Wiberg bond orders and partial charges, and every bond a role: forming, breaking, changing or spectator | Must | O2(d) | Built for SN2, E2 and Diels–Alder |
| FR-P08 | Give each step its curved arrows: source and sink (a lone pair or a bond), a timing window around the TS, and a 3D shape that stays clear of the atoms in the default view. Derive them automatically from bond-electron matrices, with declared equivalent arrow sets | Must | O1(f); gate 5; ADR-04; C7 | Built (14 Dec). `analysis.arrows.derive` finds every arrow set the bond-electron bookkeeping of two intermediates allows; a definition without arrows gets the one set when there is one, and a cyclic step must write one of its two. All 94 hand-written sets of the 104 lessons are among the derived ones (58 the only set, 36 one of two directions). Anchors, windows and shapes are computed as before (package v1, B2.3) |
| FR-P09 | Give each step a 2D depiction: one layout shared by both intermediates, wedges at stereocentres, and a base drawing of the bonds that do not change | Must | O2(c); ADR-14 | Built for SN2 (B2.3) |
| FR-P10 | Run correctness gates 1–5 on every built lesson; a failing gate fails the build. Gate 6, the chemistry review, is a recorded human sign-off | Must | O1(b, c); [gates](../build/02-reaction-pipeline.md#3-correctness-gates) | Partly. `orgoxr build` runs gates 1–5 and keeps a failing lesson out of the lessons folder; SN2, E2 and Diels–Alder pass them. Gate 5 applies the hand-written arrows to the first intermediate, one electron pair each, and checks that each grows while its step passes the TS. Gate 6 pending |
| FR-P11 | Write the lesson package (a JSON manifest and binary arrays) so that it validates against `schema/lesson.schema.json` v1. Rebuilding from the same inputs gives a byte-identical package | Must | O1(e); ADR-06 | Built (package v1; schema `1.0.0-draft.2`). Frozen as v1 at G1, after K's review |
| FR-P12 | Build a lesson with one command, `orgoxr build <definition>`. Render a storyboard contact sheet per step, `orgoxr storyboard <lesson>`, for the chemistry review | Must | O1(a); [quality §2](../build/07-quality.md#2-storyboards-every-lesson-build) | Partly: `orgoxr build` built (SN2, E2 and Diels–Alder in 20–35 s each, byte-identical to the committed packages). Storyboard (14 Dec): a page of the client, any lesson's address with `?storyboard`, rather than a command: each step's approach, 25 %, TS, 75 % and departure drawn by the app's own renderer, with its energy profile, the frames marked and the arrows' windows shaded, and a PNG per step to save. Published from CI (14 Dec): the desktop screenshots job saves every authored lesson's sheets (`npm run screenshots -- --storyboards`) in its artifact |
| FR-P13 | Benchmark the arrow derivation on ≥ 500 labelled polar steps from mech-USPTO-31K or PMechDB, and compare our steps' arrows with an adjudicated instructor key | Must | O1(f); C4 | W10, with the instructor key from the arrow review sheet (FR-X07) |
| FR-P14 | Join the steps of a multi-step lesson: merge matching intermediates, or insert a short bridge labelled interpolated; align each step to the one before | Must | 04-animation §2 | Partly: a step that follows another starts on its last frame, so the two join exactly (R8, R2, R7a); a build checks it. An IRC that runs on into the next step's product ends where it last has its own product's bonds (R7a). An irc step after another (R7b) starts on that step's last frame and is joined to its IRC by a geodesic bridge, labelled interpolated |

### 5.2 Lesson playback and rendering (FR-L, owner K)

| ID | Requirement | Priority | Traces to | Status (4 Nov) |
|---|---|---|---|---|
| FR-L01 | Load every lesson package of schema v1, and refuse one with an unsupported major version | Must | O2(a) | Built |
| FR-L02 | Play and pause; scrub forward and backward at any speed; step one frame; play at 0.25×, 0.5×, 1× and 2×. Motion follows the package's time map | Must | O2(b) | Built |
| FR-L03 | Draw molecules ball-and-stick, stick and space-filling, in one palette, with outlines and depth cues: lighting and baked ambient occlusion | Must | Build plan §4; ADR-13 | Partly (14 Dec): ball-and-stick, sticks and space-filling, with outlines (`render/display.ts`, the View options or S). A depth cue in place of baked AO (14 Dec): each atom drawn darker the more atoms are close round it, worked out in the client each frame, so the buried middle recedes. The pipeline's baked, directional AO (visual design §4): not built |
| FR-L04 | Draw changing bonds as dashed partial bonds whose dashes follow the bond order, so that a breaking bond fades out and a forming bond fades in, while staying opaque. No bond pops in or out | Must | O2(d); [04-animation §4](../build/04-animation.md#bonds) | Built |
| FR-L05 | Draw each curved arrow on during its window. No arrow is hidden in the default view; at most five show at a time | Must | O2; [04-animation §5](../build/04-animation.md#5-curved-arrows) | Built |
| FR-L06 | Mark the transition state with gold brackets and ‡ around the molecule and at the peak of the energy curve, with no glow | Must | 04-animation §4 | Built |
| FR-L07 | Show charges as δ−/δ+ halos with a glyph, and lone-pair lobes on the lone pairs that take part (at most 8) | Must | Build plan §4; [visual design §6](../build/03-visual-design.md#6-partial-bonds-arrows-lone-pairs-charges) | Built (14 Dec): the step's per-frame GFN2-xTB charges as glyphs that follow the atoms, δ+ or δ− from 0.25 e (fading in) and a whole + or − from 0.7 e, red and blue as the density draws them (`render/annotations.ts`). Lone-pair lobes (14 Dec): on the lone pairs the step's arrows start from, at most 8, translucent and brighter at the rim, pointing where the pair goes and fading as its arrow draws on, shown with the arrows (`render/lonepairs.ts`). Behind each charge glyph, a soft halo of its colour, as wide and bright as the charge is large; halos and lobes add light and keep the alpha behind, so they never cover the room in passthrough (`render/light.ts`). The colours follow the density map (negative blue), not the visual design's table (δ− red) |
| FR-L08 | Play multi-step lessons: previous and next step, holds at intermediates, captions, seamless joins | Must | Roadmap W5 | Built (14 Dec): the client plays the steps in turn, holds 1.5 s on each intermediate with its name in the caption, and steps frames across the joins; previous and next step in the playback bar ([ and ] too), beside the step menu. The geometry joins exactly; the bond styles switch at the join (a bond can change in one step and not the next) |
| FR-L09 | Toggle hydrogens, labels, charges, arrows, density and focus | Must | [Interaction §3](../build/05-interaction-and-ui.md#3-actions) | Built (14 Dec): a View button on the energy panel shows the options in the plot's place, for the headset and the desktop; on the desktop H, A, L, C, F, S (and D for the density) do the same, on every lesson |
| FR-L10 | Focus mode: dim the spectator atoms and hide spectator hydrogens | Should | Build plan §4 | Built (14 Dec): focus dims the atoms that take no part (by the package's focus values) and draws them smaller; the Hydrogens option hides the hydrogens that take no part |
| FR-L11 | Animate the change between representations | Should | Build plan §4 | Built (14 Dec): the atoms and bonds ease to the new style's radii over 0.45 s |
| FR-L12 | A recording mode for the demo videos | Should | Build plan §4 | Built (14 Dec), on the desktop: R (or ?record) hides the page's controls and the cursor, and the camera sways slowly, ±14° over 16 s; R or Esc ends it |

### 5.3 Interaction (FR-I, owner K)

| ID | Requirement | Priority | Traces to | Status (4 Nov) |
|---|---|---|---|---|
| FR-I01 | Grab, move and rotate the molecule by hand (pinch or palm), with Touch controllers (grip) as the fallback; orbit with the mouse on the desktop | Must | O2(e) | Built with pinch and grip; no palm grab yet. The Quest check is under way |
| FR-I02 | Scale the molecule with two hands, both grips or the mouse wheel | Must | Build plan §4 | Built |
| FR-I03 | Scrub by pinching the handle on the energy curve and sliding, and jump by pinching the curve; the trigger does the same with controllers. On the desktop: a slider and the arrow keys | Must | O2(b, e) | Built, without a separate handle: pinch or pull the trigger on the curve to jump, hold to scrub |
| FR-I04 | Place the stage on the real desk by hit test or plane detection; recenter everything with one button | Must | Interaction §2–3 | Partly (14 Dec): the stage is placed in front of the viewer, and Recenter works. Desk placement by hit test (`xr/desk.ts`): each controller's ray is hit-tested, a ring shows where it meets a level surface, and a press there that nothing else takes sets the stage down on it, facing the viewer. Not tried on the Quest yet; plane detection not used |
| FR-I05 | Feedback: a hover highlight on whatever would be grabbed; held atoms brighten; with controllers, a haptic pulse on grab and snap and when the handle passes the TS or an intermediate | Must | O2(e); [interaction §4](../build/05-interaction-and-ui.md#4-feedback) | Partly (14 Dec): a haptic pulse on grab, on a panel press and on an exercise answered right, and while scrubbing the profile by hand, as the handle passes a TS or moves on to another step over an intermediate, with Touch controllers. Hover and hold (14 Dec): the molecule brightens a little while a free hand's ray points at it (not at a panel), and more while it is held; on the desktop, while an exercise's drag holds it. The 2D panel and the atom halo still mark the atom pointed at. Not felt on the Quest yet |
| FR-I06 | Draw arrows by pinch-dragging from an electron source to a sink, snapping to lone pairs, bonds and atoms | Must | O2(e) | Built (14 Dec): an arrow is drawn by pressing on its start (an atom for its lone pair, or a bond) and letting go on its end (an atom or a bond), by mouse drag, trigger or pinch, or by picking the two in turn. While the press is held, the site under the ray is ringed and a faint arrow snaps to it, as the release there would draw it. Not tried on the Quest yet |
| FR-I07 | Exercise interactions: orient the molecule, set a dihedral by grabbing a bond and twisting, bring a reagent in along a direction. Targets get enlarged invisible colliders and commit on release | Must | O3 | Partly (14 Dec): orient the molecule by hand or mouse (VAL-ORIENT, VAL-POSE, the approach tasks, where the reagent waits and the substrate is turned to it); set a dihedral with the panel's dial (or ← →), or by holding the bond (or an atom that turns with it) and twisting: dragging across with the mouse, or rolling the hand about its ray in the headset; picks take an atom the ray passes within 1.6 radii of, so a hydrogen is as easy to take as a carbon; an arrow is committed on release, and so is a pick in the headset (the atom under the ray when the trigger or pinch lets go; on the desktop, the click). Not tried on the Quest |
| FR-I08 | First-run onboarding: "tap your desk", then ghost hands show grabbing and scrubbing. Each hint disappears once the user has done the action | Should | [Interaction §6](../build/05-interaction-and-ui.md#6-onboarding-first-run) | Partly (14 Dec). On the desktop: a card of first-run hints (look around, zoom, move along the profile, View, Exercise), each ticked off and gone once done, remembered in the browser; Got it closes them all. In the headset (`ui/xrHints.ts`): a card left of the energy panel lists tapping the desk (FR-I04), grabbing and scrubbing, each struck through once done and remembered, gone when all are; not tried on the Quest. Ghost hands: not built |

### 5.4 Panels (FR-U, owner K)

| ID | Requirement | Priority | Traces to | Status (4 Nov) |
|---|---|---|---|---|
| FR-U01 | Energy panel: the profile over the reaction coordinate (not time) with R, TS‡, I and P marked; a dot that follows playback; the scrub handle; the step name and the solvent; approach and departure segments shaded and named; a "qualitative" badge on scanned steps | Must | O2(b); UI-02 | Built (14 Dec): the profile over the reaction coordinate, ‡ with the barrier, reactants and products, each intermediate between steps as a dot with its name, the dot that follows playback, scrubbing, the approach and departure segments shaded and named, interpolated frames among them (R7b), and "scan · qualitative" over each scanned step; the caption names the step playing and the intermediate held |
| FR-U02 | 2D panel: the skeletal formula, drawn by the client from the package's 2D layout. Changing bonds are dashed in step with the 3D view, and the arrows appear in their windows. Hovering an atom in 3D highlights it in 2D, and the reverse | Must | O2(c); ADR-14 | Built (14 Dec) for every lesson that plays: the panel beside the energy panel draws the base SVG, the wedges and charges of the step's start and then of its end (switching at the TS), the changing bonds as the 3D view draws them, and the arrows with the 3D timing. Pointing at an atom in either view rings it in both, by mouse or by hand. Not for the stereochemistry lessons, whose isomer panel stays |
| FR-U03 | A lesson menu to choose a reaction and a step, and a lesson flow with captions | Must | Roadmap W5 | Partly: links to every lesson; captions name the step playing and the intermediate held. Choosing a step (14 Dec): a Step menu in the desktop's playback bar plays from a step's start and follows playback; in the headset, a press on the profile does |
| FR-U04 | Panels face the user and stay where they were placed | Must | [Interaction §2](../build/05-interaction-and-ui.md#2-scene-layout-mixed-reality) | Built (14 Dec): the energy panel sits under the molecule, facing the viewer when the stage is placed. Any panel (the energy, exercise and 2D panels) can be carried: in the headset by a press where it has no button or the grip, following the hand; on the desktop by dragging it there. It stays where it is let go, the exercise panel takes the energy panel's place wherever that is, and Recenter puts them all back. Not tried on the Quest yet |

### 5.5 Electron density (FR-D, owners E and K)

| ID | Requirement | Priority | Traces to | Status (4 Nov) |
|---|---|---|---|---|
| FR-D01 | Fit the electron density of SN2 and Diels–Alder on every keyframe as Gaussian splat sequences: the total density, and the deformation and frame-difference fields. The last two are computed on a grid in a comoving frame and fitted as separate positive and negative sets | Must | O4(a, c); ADR-05; C5 | Built (16 Dec) for SN2 and Diels–Alder, on 23 and 20 keyframes: the valence density as anisotropic splats (`orgoxr.splats`), and the deformation and frame-difference fields, the latter in a comoving frame, as isosurface meshes (`orgoxr density`). Not met to the letter: the two signed fields are not fitted as splats along the steps; one frame was tried, with relative L1 0.08 and 0.13 ([S06](../build/spikes/s06-density.md#free-splats-16-dec)) |
| FR-D02 | Report the fidelity: relative L1 error (normalized by the valence electron count) and isosurface distance at the displayed isovalues, against thresholds fixed at G2, and the raw electron count before renormalization | Must | O4(b) | Reported, keyframe by keyframe, in [density-fidelity.md](../build/density-fidelity.md): the raw electron count, the relative L1 error, the error along a line of sight and the surface distance of the splats, and how far each drawn isosurface lies from its field. The thresholds were not fixed at G2: those in the report are proposed after the fact, for the team to confirm |
| FR-D03 | Render the total density as one-colour splats, and the two-colour fields as ± isosurfaces or as two one-colour layers (decided at G2). Density has its own toggle | Must | O4(d); [visual design §7](../build/03-visual-design.md#7-electron-density) | Built: the total density as a one-colour splat cloud; the deformation (±0.1 e/Å³) and the change since the step began (±0.05) as ± isosurfaces, blue gain and red loss. The Density button and D go round the three views and off. The frame rate with density on is not measured on the Quest; by estimate the cloud covers 5 to 8 million pixels per eye, several times the cap of visual design §7 |
| FR-D04 | If G2 (Sun 22 Nov) is a no-go, show isosurfaces instead, and report O4 as partly met | Must | O4 | Taken on 14 Dec for the deformation field, and kept for the two signed fields; since 16 Dec the total density is splats |
| FR-D05 | Cross-check the automatic arrows with intrinsic bond orbitals (IBOs), shown as orbitals | Should | Build plan §4 | W8; first on the cut list |

### 5.6 Exercises (FR-X, owners E and K)

| ID | Requirement | Priority | Traces to | Status (4 Nov) |
|---|---|---|---|---|
| FR-X01 | Exercise types as defined in ADR-12 (template + topic + validator configuration), taken from the [exercise catalog](07-exercise-catalog.md#3-core-types-30): about 12 core types by demo day, up to the catalog's 30 afterwards | Must | O3(a); C2 | Built (14 and 16 Dec) past the ~12 core types of C2: 38 types, 28 of the catalog's 30 core types and 10 stretch types, with the arrows against the density change (WP5's T5.3) ([catalog](07-exercise-catalog.md)). Of the core 30, not yet: EX-R2-PROFILE and EX-R5-SYN, which wait on the chemistry |
| FR-X02 | Validators are pure functions of geometry and of answer keys precomputed by the pipeline: VAL-CIP, -EZ, -ORIENT, -RMSD, -DIHEDRAL, -AXEQ, -APPROACH, -ARROW, -CHOICE, -RANK, -PROFILE and -POSE, with the catalog's default tolerances | Must | O3(b); [catalog §2](07-exercise-catalog.md#2-validators) | Built: all twelve (`orgoxr.validators`, `client/src/exercise/validators.ts`); the compiler writes the answer keys into the manifest (`orgoxr.exercises`). VAL-POSE's option to measure only about the viewing axis is not built |
| FR-X03 | A Python reference and the client's TypeScript validators pass the same shared golden vectors | Must | O3(b), O5(b); ADR-08 | Built for the twelve validators: `validators/vectors/v1.json`, 57 cases worked out by hand (with the R/S reading of a changed structure), pass in pytest and vitest (the CI contracts job runs both) |
| FR-X04 | Every exercise has the same feedback loop: check → hint (two levels) → retry → the answer after three attempts | Must | Exercise catalog §2 | Built (`client/src/exercise/session.ts`): the answer is shown after the third wrong attempt |
| FR-X05 | Generate ≥ 20 variants per stereochemistry and conformation type with the RDKit variant generator | Should | O3(c); C2 | Built (14 Dec) for the R/S types: `orgoxr variants` writes 20 practice lessons, each an enantiomer pair of one carbon with H and three other groups, compiled at GFN2-xTB; they carry EX-S01, S02, S03, S05, S06, S07 and S08. And for the Newman types: 20 lessons X–CH₂–CH₂–Y, anti to gauche, with EX-C01, C02 and C04 |
| FR-X06 | Record attempts, time and hints per exercise on the device, without personal data | Should | Exercise catalog §2 | Built: every check, hint and shown answer goes to the browser's local storage, with no personal data (`client/src/exercise/log.ts`). Nothing reads it yet |
| FR-X07 | An arrow review tool that logs the reviewer's corrections | Should | Master plan §5; O1(f) | Built (14 Dec) in its simplest form, a sheet generated from the lessons: `orgoxr review` writes [docs/review/arrows.csv](../review/arrows.csv), each step's drawn set and every alternative its intermediates allow, in words, with columns for the verdict and a correction; `orgoxr review --score` counts a judged sheet and lists its corrections. Not yet judged |

### 5.7 Desktop and web version (FR-W, owner K)

| ID | Requirement | Priority | Traces to | Status (4 Nov) |
|---|---|---|---|---|
| FR-W01 | The same app runs in a desktop browser with the same lessons, panels and exercises, operated by mouse and keyboard ([interaction §3](../build/05-interaction-and-ui.md#3-actions), desktop column) | Must | O5(a); C3 | Built for SN2 playback |
| FR-W02 | It runs in current desktop Chrome, Edge and Firefox | Must | O5(c) | Partly (14 Dec): checked in a Chromium browser, and in Edge: all 104 authored lessons start without an error in headless Edge (`npm run screenshots`). Firefox not yet |
| FR-W03 | Validators give the same verdicts as on the headset | Must | O5(b) | By design (one codebase); golden vectors W7 |
| FR-W04 | A public deployment at a URL | Must | D4.3 | W10 |

### 5.8 Evaluation and course deliverables (FR-V)

| ID | Requirement | Priority | Traces to | Status (4 Nov) |
|---|---|---|---|---|
| FR-V01 | A technical evaluation: a metrics table for O1–O5 (gates, arrow agreement, density fidelity, frame times, load times, browser checks) | Must | O6(f); [evaluation plan §1](09-evaluation-plan.md#1-technical-evaluation) | Collected as we go in the spike reports. Table: W10–W12 |
| FR-V02 | The mid-demo (W6) shows all modules; demo day (W9) shows the four scenarios of proposal §2.3 | Must | O6(g) | W6, W9 |
| FR-V03 | The poster (Fri 8 Jan), and the final report with a demo video and the source code (Fri 15 Jan) | Must | Course | W9–W12 |
| FR-V04 | A usability study (10–15 participants; SUS, SSQ and VRSQ; completion, time and hints per type), after IRB3 approval | Won't | O6(a–e); C1 | Parked |

## 6. Non-functional requirements

### 6.1 Performance

| ID | Requirement | Measure | Traces to | Status (4 Nov) |
|---|---|---|---|---|
| NFR-01 | Every lesson runs at a locked frame rate, 72 or 90 Hz as chosen in S09, with no dropped frames: with density off, and for SN2 and Diels–Alder also with density on | OVR Metrics over a scripted 60 s run. p95 frame time within the budget (13.9 ms at 72 Hz, 11.1 ms at 90 Hz); no frame over twice the budget | O2(f), O4(d); C8; [quality §3](../build/07-quality.md#3-performance-weekly-on-the-quest-and-before-every-demo) | The client requests 72 Hz. The S09 measurements are still to be made |
| NFR-02 | A lesson loads in under 2 s on the Quest; the app starts in under 5 s; no hitch when a lesson starts | Timed on the device | Build plan §3 | Not measured yet |
| NFR-03 | No crash and no memory growth over a 20-minute session | Soak test before each demo | Build plan §3 | Not run yet |
| NFR-04 | No allocation per frame; no texture uploads during playback; about 20 draw calls per eye | Code review; performance runs | [Visual design §10–11](../build/03-visual-design.md#10-xr-settings) | Partly (14 Dec): during playback a frame makes no vectors, colours or arrays: the arrow curves are worked out in kept vectors (the same to the bit, checked on all 36,780 arrow frames of the fixtures), and the panel and the playback bar compare what they show field by field rather than through strings; the page's playback bar is not updated in the headset. The energy panel's texture is redrawn only when the play state, speed, caption or view options change. Left: a small object per frame for where playback is (`Timeline.place`), and the exercises' and hand code's own paths. Draw calls, on the desktop (14 Dec, `npm run screenshots`, a frame 2 s into each of the 104 authored lessons): median 8, most 22 (three stereochemistry lessons with several isomers and their labels), against about 20 per eye. Not counted on the Quest yet |

### 6.2 Correctness and honesty

| ID | Requirement | Measure | Traces to | Status (4 Nov) |
|---|---|---|---|---|
| NFR-05 | A lesson enters the lesson list only if all six correctness gates pass: topology, transition state, stereochemistry, physical sanity, arrows and chemistry review | Gates in the build; the review record | O1(b, c); build plan §3 | SN2, E2 and Diels–Alder pass gates 1–5; gate 6 pending |
| NFR-06 | The animation is honest about the computation. Smoothing never moves the reactive core beyond its limits. Scan and summary steps are labelled; interpolated or simplified segments carry a badge. Energies come from GFN2-xTB with implicit solvent and are shown as a profile to read qualitatively | Smoothing gates (e.g. no atom shifted by more than 0.03 Å); review | [04-animation §1](../build/04-animation.md#1-principles), §8 | Built for SN2 (B2.1, stage 7) |
| NFR-07 | No jumps, jitter or popping at any scrub speed; the joins between steps and segments are invisible | ≤ 0.15 Å per atom between frames (gate 4); the fastest atom's speed changes by at most 1.5× at a join | Build plan §3 | SN2: largest step 0.10 Å; 1.38× at the departure join |

### 6.3 Readability, look and comfort

| ID | Requirement | Measure | Traces to | Status (4 Nov) |
|---|---|---|---|---|
| NFR-08 | Forming and breaking bonds are legible at 50 cm; no arrow is hidden in the default view; labels and panel text are at least 1 cm tall at 50 cm | Storyboards; on-device check | Build plan §3 | Partly; the on-device check is pending |
| NFR-09 | Depth cues (ambient occlusion, lighting, outlines); no shimmering edges (4× MSAA); one palette and one set of proportions everywhere; colours that hold on a wooden, a white and a dark desk | The Friday [visual checklist](../build/03-visual-design.md#12-visual-checklist-friday-review) | Build plan §3 | Partly (14 Dec): lighting, outlines and 4× MSAA; a per-frame crowding shade in place of baked AO. The desk-colour check: on the Quest, not yet |
| NFR-10 | Event colours are never used for elements: arrows in Okabe–Ito orange (colour-blind safe), the TS in gold, δ−/δ+ in red/blue. Each also has a shape cue: dashes for partial bonds, δ or ⊕/⊖ glyphs for charges, brackets and ‡ for the TS. Atoms are never recoloured | Review of the palette file | [Visual design §5](../build/03-visual-design.md#5-palette) | Built for arrows, partial bonds and the TS |
| NFR-11 | Seated use, with everything within reach (30–60 cm); no locomotion and no leaning; sessions of up to 20 minutes | On-device check | [Interaction §1](../build/05-interaction-and-ui.md#1-principles) | To check on the Quest: the stage's centre sits 65 cm in front of the eyes, just beyond the 60 cm reach |

### 6.4 Platform and engineering

| ID | Requirement | Measure | Traces to | Status (4 Nov) |
|---|---|---|---|---|
| NFR-12 | The client runs on the Quest 3 in Quest Browser (WebXR `immersive-ar` with passthrough and hand tracking), and in current desktop Chrome, Edge and Firefox | Smoke test per platform | O2, O5(c) | Desktop checked in Chromium; the Quest test is under way |
| NFR-13 | Free or open-source software only; no cloud or HPC; the pipeline runs on the team's laptop in WSL2 | Licence list in the final report | [Master plan §3](00-master-plan.md#3-fixed-constraints); ADR-01 | Met so far |
| NFR-14 | Builds are reproducible: the same definition and inputs give a byte-identical package, with one-thread calculations and a pinned conda environment with a lock file | The committed SN2 package matches a fresh build | O1(e) | Built |
| NFR-15 | Contracts are versioned by semver. Lesson schema v1 and reaction definition v1 are frozen at G1; after that the schema only takes additive changes. Golden vectors v1 come before the validators | Schema validation in CI | [Master plan §11](00-master-plan.md#11-interfaces-contracts-between-the-two-halves) | Schema at `1.0.0-draft.2`; freeze at G1 |
| NFR-16 | Every pull request runs the pipeline tests, package validation and client tests in CI; desktop screenshot tests and validator parity join later | CI green | [Quality §1](../build/07-quality.md#1-automated-tests-ci-every-pr) | Partly (14 Dec): the pipeline, client and contracts jobs run; the contracts job runs the golden vectors in Python and in TypeScript (validator parity, ADR-08). A desktop screenshots job opens every authored lesson in headless Chrome (`client/scripts/screenshots.mjs`), fails a lesson that does not start or throws, and keeps the screenshots. Comparing them with stored images: not yet |
| NFR-17 | Every change goes through a pull request reviewed by the other member; nothing is pushed straight to `main`. Client pull requests record an on-device check with the fps | PR template | [Master plan §12](00-master-plan.md#12-way-of-working); quality §6 | In place |

### 6.5 Privacy, AI use and documentation

| ID | Requirement | Measure | Traces to | Status (4 Nov) |
|---|---|---|---|---|
| NFR-18 | No personal or participant data in the repository or collected by the app; the proposal PDF stays out of the repository. If the study resumes, its data is handled under KVKK on Koç storage only | Review of each pull request | Master plan §3, §12 | Met |
| NFR-19 | Every AI-generated change is reviewed and tested by a team member before it is merged, logged in [`docs/ai-usage.md`](../ai-usage.md), and disclosed in the final report (Koç's "Use of Generative AI" policy) | The log; pull request reviews | Master plan §3 | In place; the reviews of #39–#46 are pending |
| NFR-20 | Documentation is in English in `docs/`; each work package ends with its report section | — | ADR-11; master plan §12 | In place |

## 7. User-interface requirements

The first seven come from the design principles of the [exercise catalog §2](07-exercise-catalog.md#2-validators) (DP1–DP6), which come from the chemistry-education literature. The rest come from the [interaction principles](../build/05-interaction-and-ui.md#1-principles).

| ID | Requirement | From | Status (4 Nov) |
|---|---|---|---|
| UI-01 | **Predict, then check.** Every exercise first asks for a committed answer (a label, a drawing, a choice, a pose), and only then lets the student check it against the 3D model. Reaction exercises play the step only after the answer: EX-R3-ANTI plays the elimination once the anti-periplanar conformation is set | DP1 | W7–W8 |
| UI-02 | **The energy plot is part of the task.** The scrubber is the energy curve, drawn over the reaction coordinate, with R, TS‡, I and P labelled and ticks at the TS and the intermediates. Profile exercises (EX-R1-PROFILE, EX-R2-PROFILE, EX-C03) ask for a point on it | DP3 | Partly: ‡, reactants and products are labelled. Ticks and intermediate markers: W4 |
| UI-03 | **A transition state never looks like an intermediate.** The TS is a maximum, marked with ‡ on the curve and brackets around the molecule. An intermediate is a minimum between steps, where playback holds. The two never share a marker | DP3 | Partly: the TS. Intermediates: W5 |
| UI-04 | **Translate between representations.** The 2D skeletal drawing, with wedges and dashes, animates in step with the 3D model and is linked to it by highlighting both ways. Exercises translate wedge-dash and Newman drawings into 3D (EX-S08, EX-C04) | DP2 | Partly: the panel, linked both ways (FR-U02). Exercises EX-S08 and EX-C04: W8 |
| UI-05 | **Target the known arrow errors.** Arrow feedback says canonical, accepted alternative or wrong. A wrong answer names the error: an arrow from no electrons, electrons moved to a non-adjacent atom, a valence violation, a missing arrow | DP4 | W8 |
| UI-06 | **Rules as well as rotation.** R/S hints teach the CIP procedure (rank the substituents, then view with the lowest priority pointing away) next to the 3D view | DP5 | W7 |
| UI-07 | **The same task on every device.** The headset and the desktop have the same exercises, validators and feedback; only the input differs | DP6; O5 | By design (one app) |
| UI-08 | **Direct manipulation first.** The molecule and the energy curve are the controls; menus come second | Interaction §1 | Built for playback |
| UI-09 | **Quiet UI.** Panels are small, semi-opaque dark rounded rectangles that read over any background, in one typeface (Inter), with text at least 1 cm tall at 50 cm. They stay out of the way while the reaction plays | Interaction §1, §5 | Partly: the energy panel |
| UI-10 | **Shared colour meanings.** The panels use the 3D view's meanings: changing bonds tinted towards the arrow colour, arrows orange, the TS gold | Interaction §5 | Partly: the energy panel |

## 8. Acceptance criteria

These are the criteria of [master plan §6](00-master-plan.md#6-objectives-and-acceptance-criteria), with the changes of §3.2. All of them must hold by the date given. The build gates G1–G5 are the checks along the way ([roadmap §1](../build/06-roadmap.md#1-gates)).

**O1 Mechanism compiler** (due W6; requirements FR-P, NFR-05, NFR-14):

- (a) 8/8 modules are compiled from their definitions without hand-editing geometry; TS hints in the definition are allowed.
- (b) Each computed TS has exactly one imaginary frequency, and its mode moves the atoms of the bonds that form or break.
- (c) Each IRC or scan connects endpoints whose bond graphs match the definition's intermediates.
- (d) Steps without a TS are flagged `qualitative`.
- (e) Packages validate against schema v1, and rebuilding from the same inputs gives an identical manifest.
- (f) Arrow topology (C4):
  - on ≥ 500 labelled polar steps from mech-USPTO-31K or PMechDB, the decomposition reproduces the labelled arrow set for ≥ 95% of steps, where declared equivalent sets count as matches;
  - on our ~17 steps, agreement with an adjudicated instructor key is reported as n/N with a 95% CI.
- Measured by the pipeline test suite, the arrow benchmark script and the instructor's review sheet.
- **Today (16 Dec):** (a): all eight modules have a lesson; bromine addition is schematic, and hydroboration stops before its oxidation. (b), (c) and (e) hold for SN2, E2 and Diels–Alder. (f), on our own steps: the derived arrow sets contain every hand-written set, 94/94 (95% CI 96–100%), 58 of them as the only set. That key is ours, not yet the instructor's, and the public benchmark (FR-P13) is not run.

**O2 MR client** (feature-complete W7, release candidate W9; FR-L, FR-I, FR-U, NFR-01–04, NFR-08–11):

- (a) It loads every package.
- (b) The scrubber plays forward and backward.
- (c) The linked 2D panel highlights the same atoms and bonds.
- (d) Partial bonds are dashed, and breaking bonds fade.
- (e) Grab, rotate, scrub and arrow drawing work by hand, with Touch controllers and haptics as the fallback.
- (f) Every lesson holds the locked frame rate of NFR-01 over the scripted 60 s run with density off; SN2 and Diels–Alder also with density on (C8).
- Measured by the on-device test script and its logs.
- **Today:** (a), (b) and (d) for SN2; (e) without arrow drawing and haptics.

**O3 Exercise engine** (first types W7, core set by demo day W9; FR-X, UI-01–07):

- (a) About 12 core exercise types from the catalog (C2).
- (b) Each type has a validator that passes the shared golden vectors in Python and TypeScript.
- (c) Stereochemistry and conformation types generate ≥ 20 variants each, as a Should (C2).
- Measured by the parity suite and the catalog count.

**O4 Electron density** (go/no-go at G2, Sun 22 Nov; in the app by G4, Sun 13 Dec; FR-D):

- (a) Splat sequences for SN2 and Diels–Alder on every keyframe.
- (b) Fidelity: relative L1 error, normalized by the valence electron count, and isosurface distance at the displayed isovalues, both below thresholds fixed at G2. The raw electron count before renormalization is also reported against the proposal's < 1% target; it is not enough alone, because errors of opposite sign cancel (C5).
- (c) Deformation and frame-difference densities are computed on the grid in a comoving frame, split into positive and negative parts and fitted separately.
- (d) The locked frame rate holds with density visible at the closest viewing distance used in the lesson.
- If G2 is a no-go, isosurfaces replace the splats and O4 is reported as partly met.
- Measured by the fitting report and the on-device fps log.
- **Today (16 Dec):** (a) holds for the total density, on every keyframe of both lessons. (b) is reported in [density-fidelity.md](../build/density-fidelity.md): the raw count is within 0.6% on every keyframe, and the other measures within thresholds proposed there after the fact. (c) holds but for the fit: both signed fields are computed, in a comoving frame, and drawn as ± isosurfaces rather than splats. (d) is not measured.

**O5 Web version** (every lesson as it lands; public deployment W10; FR-W):

- (a) The same packages and the same exercises.
- (b) The validators pass the same golden vectors.
- (c) It runs in current desktop Chrome, Edge and Firefox.
- Under ADR-02 the web version is the desktop mode of the one app (C3). Measured by the parity suite and a browser smoke test.

**O6 Evaluation** (report W11–W12; FR-V):

- Kept:
  - (f) a technical metrics table for O1–O5;
  - (g) the final demo shows the four scenarios in proposal §2.3.
- Parked (C1):
  - (a) IRB3 approval before the first session, pilots included;
  - (b) 10–15 participants in four counterbalanced sequences;
  - (c) the SUS mean with a 95% CI;
  - (d) SSQ and VRSQ, and FMS, with the stop rate;
  - (e) completion rate, time and hints per exercise type, for Quest and web.

## 9. Questions for the instructor

These come from the [reaction catalog §4](06-reaction-catalog.md#4-questions-for-the-instructor-meeting-checklist-s12). Question 10 is updated for the parked study; questions 11–14 are new (12–14 are the catalog's 11–13). Answers go into the table at the meeting.

| # | Question | Answer |
|---|---|---|
| 1 | Which textbook and edition does CHEM 206/207 use? We follow its arrow and stereochemistry conventions | |
| 2 | Do you approve each default substrate in §4, or should we use the ones from your lectures? | |
| 3 | SN2: hydroxide in water, or a polar aprotic example (cyanide or iodide in acetone or DMSO)? The SN2 lesson is built with hydroxide in water; another nucleophile means rebuilding it | |
| 4 | Bromonium formation: two arrows or three? | |
| 5 | Proton transfers: separate steps, or summarized? | |
| 6 | Hydroboration: is the oxidation acceptable as a summary step? | |
| 7 | Diels–Alder: is either cyclic arrow direction accepted? | |
| 8 | Carbonyl addition: cyanohydrin formation or NaBH₄ reduction? | |
| 9 | Epoxide opening: 2,2-dimethyloxirane only, or also a chiral example? | |
| 10 | Could you or a TA look at the SN2 lesson and its arrows this week (gate 6), and review all compiled paths and arrows for 45 minutes in W6 (30 Nov – 6 Dec)? | |
| 11 | We plan about 12 core exercise types by demo day (§3.2, C2). Which matter most for your course: stereochemistry, conformations, arrows or reaction outcomes? | |
| 12 | At GFN2-xTB the separated reactants of E2 and Diels–Alder lie above the TS (by 1.5 and 8.2 kcal/mol), so those lessons start at the reactant complex, with no approach. Is that acceptable, or would you rather see the approach with a schematic profile, labelled as such? | |
| 13 | Carbonyl addition at GFN2-xTB: the addition of cyanide has no barrier and is about 60 kcal/mol too exothermic, and water cannot protonate the alkoxide. The lesson shows both steps as qualitative scans. Would you rather see hydride from NaBH₄ (question 8), protonation by HCN, or the energy profile hidden for this module? | |
| 14 | Bromine addition at GFN2-xTB: with one Br₂ in implicit CH₂Cl₂ the bromonium does not form. There is no TS; the bromonium and bromide lie about 24 kcal/mol above the Br₂ complex and collapse to the cis dibromide; and the free bromonium opens to a β-bromo carbocation. A second Br₂, Br₃⁻ leaving, does not converge at this level either. It is now built as a schematic lesson, labelled so (summary steps: structures and arrows, no computed path, no energies), for you to look at. Would you accept it? Or should we compute it with DFT? | |

## 10. Sign-off

| Role | Name | Covers | Decision | Date |
|---|---|---|---|---|
| Advisor | Barış Akgün | Requirements (§5–7), acceptance criteria (§8) and the changes in §3.2 | | |
| CHEM 206/207 instructor | | The reaction list and conventions (§4) and the answers in §9 | | |
| Team | Eyüp Ahmet Başaran, Kübra Rengin Çetin | The whole document | | |

The decision is one of: approved; approved with the changes listed in §11; not approved.

After the sign-off, version 1.0 is frozen at G1. Any later change goes through a pull request that adds a row to §11, and a change to a Must needs the advisor's agreement.

## 11. Change log

| Version | Date | Change |
|---|---|---|
| 1.0 draft | 16 Dec 2026 | Build status: the three density views (FR-D01–D04): the total density as Gaussian splats, the deformation and the change since the step began as isosurfaces; their fidelity report; and EX-D-COMPARE, the arrows against the change (FR-X01). No requirement changed |
| 1.0 draft | 16 Dec 2026 | Build status: summary steps (FR-P04), and with them bromine addition (R4) as a schematic lesson with three exercises (FR-X01); question 14 reworded. Package schema: a summary step has no `energy` array. No requirement changed |
| 1.0 draft | 14 Dec 2026 | Build status: headset picks commit on release (FR-I07). No requirement changed |
| 1.0 draft | 14 Dec 2026 | Build status: CI publishes the storyboards (FR-P12). No requirement changed |
| 1.0 draft | 14 Dec 2026 | Build status: first-run hints in the headset (FR-I08). No requirement changed |
| 1.0 draft | 14 Dec 2026 | Build status: draw calls counted on the desktop (NFR-04); the screenshot check now waits for real frames. No requirement changed |
| 1.0 draft | 14 Dec 2026 | Build status: the stage set down on the desk by hit test (FR-I04), untried on the Quest. No requirement changed |
| 1.0 draft | 14 Dec 2026 | Build status: a dihedral set by holding the bond and twisting (FR-I07). No requirement changed |
| 1.0 draft | 14 Dec 2026 | Build status: enlarged colliders for exercise picks; FR-I07's status brought up to date. No requirement changed |
| 1.0 draft | 14 Dec 2026 | Build status: a dragged arrow snaps a faint preview to the site under the ray (FR-I06). No requirement changed |
| 1.0 draft | 14 Dec 2026 | Build status: arrows drawn by press, drag and release (FR-I06). No requirement changed |
| 1.0 draft | 14 Dec 2026 | Build status: the molecule brightens while it could be grabbed and while it is held (FR-I05). No requirement changed |
| 1.0 draft | 14 Dec 2026 | Build status: a headless screenshot check of every lesson, run in CI (NFR-16); Edge checked (FR-W02). No requirement changed |
| 1.0 draft | 14 Dec 2026 | Build status: panels can be carried (FR-U04). No requirement changed |
| 1.0 draft | 14 Dec 2026 | Build status: no allocation per frame in playback (NFR-04, partly); NFR-16's status brought up to date (validator parity runs in CI). No requirement changed |
| 1.0 draft | 14 Dec 2026 | Build status: charge halos (FR-L07) and a crowding shade in place of baked AO (FR-L03, NFR-09). No requirement changed |
| 1.0 draft | 14 Dec 2026 | Build status: previous and next step (FR-L08) and scrub pulses (FR-I05); FR-U01's status brought up to date. No requirement changed |
| 1.0 draft | 14 Dec 2026 | Build status: first-run hints on the desktop (FR-I08, partly). No requirement changed |
| 1.0 draft | 14 Dec 2026 | Build status: a recording mode (FR-L12). No requirement changed |
| 1.0 draft | 14 Dec 2026 | Build status: lone-pair lobes (FR-L07). No requirement changed |
| 1.0 draft | 14 Dec 2026 | Build status: Newman practice variants (FR-X05), 20 generated conformation lessons. No requirement changed |
| 1.0 draft | 14 Dec 2026 | Build status: a step menu (FR-U03). No requirement changed |
| 1.0 draft | 14 Dec 2026 | Build status: storyboards (FR-P12) as a client page, ?storyboard. No requirement changed |
| 1.0 draft | 14 Dec 2026 | Build status: the arrow review sheet (FR-X07), 130 arrow sets of 94 steps, and its score. No requirement changed |
| 1.0 draft | 14 Dec 2026 | Build status: view options (FR-L09): hydrogens, arrows, labels, charges (FR-L07, partly), focus (FR-L10) and three drawing styles (FR-L03, partly), changing smoothly (FR-L11). No requirement changed |
| 1.0 draft | 14 Dec 2026 | Build status: matching a drawing (FR-X01, X02): EX-S08, the molecule turned to its wedge-dash drawing, and EX-C04, butane set to a Newman projection; VAL-POSE. 34 types. No requirement changed |
| 1.0 draft | 14 Dec 2026 | Build status: the variant generator (FR-X05) for the R/S types, 20 generated practice lessons. No requirement changed |
| 1.0 draft | 14 Dec 2026 | Build status: five stereochemistry types (FR-X01), to 32: both centres at once, superimposing a molecule on a copy or its enantiomer, how two isomers relate (and a meso isomer to its mirror image), swapping two groups to turn R into S, and E/Z; VAL-RMSD (FR-X02, X03). No requirement changed |
| 1.0 draft | 14 Dec 2026 | Build status: 14 more exercise types (FR-X01), to 27: points on the energy profile, the chair flip, conformations ranked by energy, s-cis butadiene, the nucleophile's approach (SN2 and Bürgi–Dunitz), endo or exo, SN1's two faces, and arrows for four more modules; VAL-EZ, -AXEQ, -APPROACH and -PROFILE (FR-X02, X03). No requirement changed |
| 1.0 draft | 14 Dec 2026 | Build status: drawing arrows as an exercise (FR-I06, VAL-ARROW) on SN2, E2 and Diels–Alder, checked against every arrow set the intermediates allow, with the error named when a set is wrong. No requirement changed |
| 1.0 draft | 14 Dec 2026 | Build status: seven more exercise types (FR-X01): ranking by CIP priority, butane's anti and gauche, and four predictions (SN2 product, E/Z, hydroboration and epoxide regiochemistry) that play the step once answered; VAL-RANK; atom picking by click or hand. No requirement changed |
| 1.0 draft | 14 Dec 2026 | Build status: the electron density (FR-D01–D04) for SN2 and Diels–Alder, as ± isosurfaces of the deformation density, the fallback of FR-D04: spike S06 found fixed splats unable to carry the field. O4 is partly met. No requirement changed |
| 1.0 draft | 14 Dec 2026 | Build status: arrows derived from the intermediates' bond-electron bookkeeping (FR-P08); every hand-written set is among them. No requirement changed |
| 1.0 draft | 14 Dec 2026 | Build status: the 2D panel (FR-U02): the skeletal formula beside the energy panel, its changing bonds and arrows in step with the 3D view, atoms linked both ways. No requirement changed |
| 1.0 draft | 14 Dec 2026 | Build status: the first exercises (FR-X01–X04, X06): R/S by turning the molecule (EX-S02, then EX-S01) and the E2 anti-periplanar conformation (EX-R3-ANTI), on the headset and the desktop, with Python and TypeScript validators that pass shared golden vectors. Two demo scenarios of proposal §2.3 now run. No requirement changed |
| 1.0 draft | 4 Nov 2026 | First version for sign-off: assembled from the plan and build documents, with the build status of W2. The five requirements that had no week (FR-P13, FR-I05, FR-I08, FR-X06, FR-X07) are placed on the [roadmap](../build/06-roadmap.md), within the same capacity |
| 1.0 draft | 26 Nov 2026 | Build status: Diels–Alder (R6) built (FR-P02, P03, P05, P06, P07, P08, P10, P12, NFR-05, O1); question 12 added on lessons without an approach. No requirement changed |
| 1.0 draft | 26 Nov 2026 | Build status: carbonyl addition (R8) built as two scan steps, with multi-step lessons in the pipeline and the client (FR-P04, P14, L08, U01, U03); question 13 added on R8's energies. No requirement changed |
| 1.0 draft | 26 Nov 2026 | Build status: hydroboration (R5) step 1 built; its summary step waits on a package decision (FR-P04). The bond-graph distance cross-check is asymmetric (02-reaction-pipeline, stage 5). No requirement changed |
| 1.0 draft | 26 Nov 2026 | Build status: SN1 (R2) built as three scan steps, the first a dissociation (FR-P04, P14). No requirement changed |
| 1.0 draft | 3 Dec 2026 | Build status: epoxide opening under base (R7a) built (FR-P03, P04, P06, P14). A saddle's second imaginary mode is nudged off, and an IRC that runs on through an intermediate that is no minimum ends at that intermediate. No requirement changed |
| 1.0 draft | 3 Dec 2026 | Build status: epoxide opening under acid (R7b) built (FR-P03, P04, P14, U01): an irc step after another step, joined by an interpolated bridge; molecules placed for later steps move with the one they were placed on. No requirement changed |
| 1.0 draft | 3 Dec 2026 | Build status: bromine addition (R4) tried and not built: at GFN2-xTB with one Br₂ the bromonium does not form; question 14 added. No requirement changed |
| 1.0 draft | 14 Dec 2026 | Build status: the 1,2-dichloroethane rotation (anti preferred) and methyl azide + ethylene added. No requirement changed |
| 1.0 draft | 14 Dec 2026 | Build status: the DMF C–N rotation (22.1 kcal/mol) and a thiirane ring closure added. No requirement changed |
| 1.0 draft | 14 Dec 2026 | Build status: hydroboration of propyne (syn, E) and the opening of ethylene oxide by ammonia added. No requirement changed |
| 1.0 draft | 14 Dec 2026 | Build status: butadiene + p-benzoquinone and + maleic anhydride (cis, gate 3) and diazomethane + acetylene added. No requirement changed |
| 1.0 draft | 14 Dec 2026 | Build status: 2,3-dimethylbutadiene and furan + ethylene (the diene series) and an oxa-Diels–Alder (acrolein as the diene) added. No requirement changed |
| 1.0 draft | 14 Dec 2026 | Build status: an intramolecular Diels–Alder (trans-fused), cyclopentadiene + ethylene, cyclohexadiene + ethylene (2.6 kcal/mol slower) and a pyrrolidinium ring closure added. No requirement changed |
| 1.0 draft | 14 Dec 2026 | Build status: butadiene (s-trans to s-cis) and ester (Z to E) rotations a sulfoxide elimination (32.3 kcal/mol against the amine oxide's 22.3) and an oxetane closure (the ring-size order 5 > 3 > 6 > 4) added; a selenoxide not shown (GFN2-xTB puts it above the amine oxide). No requirement changed |
| 1.0 draft | 14 Dec 2026 | Build status: four C1 rotations added: ethane (2.6 kcal/mol), an amide C–N bond (19.9), biphenyl (2.7) and 2,2'-dimethylbiphenyl (19.8); an ambident enolate pair (C-alkylation 0.47 kcal/mol ahead); and neighbouring-group participation by sulfur and nitrogen (episulfonium, aziridinium). In a conformation lesson, a named conformer no embedding comes near is turned to its dihedrals before it is minimized (a reaction step still holds such a conformer). No requirement changed |
| 1.0 draft | 14 Dec 2026 | Build status: a tetrahydropyran closure (the ring-size series: five fastest), butadiene + acrylonitrile, an 8π electrocyclic closure (conrotatory, trans), the carbonyl-ene reaction and the Meisenheimer [2,3]-rearrangement added. No requirement changed |
| 1.0 draft | 14 Dec 2026 | Build status: a β-keto acid decarboxylation, a water-assisted keto–enol tautomerization, the Hofmann elimination the Hofmann rule pair (trimethylammonium turns the regiochemistry: the Hofmann TS 3.8 kcal/mol lower), a tetrahydrofuran closure (faster than the epoxide's) and an antarafacial [1,7]-hydrogen shift added. No requirement changed |
| 1.0 draft | 14 Dec 2026 | Build status: the (R,R) Cope (E,E through a chair, beside the meso E,Z), a Diels–Alder with an alkyne, SN2s with azide, a thiolate and a phosphine, and chloroethane beside bromoethane (the leaving group) added. No requirement changed |
| 1.0 draft | 14 Dec 2026 | Build status: selectivity pairs added: furan endo/exo Diels–Alder (exo more stable, but the endo TS not lower at GFN2-xTB; instructor question 14), SN2 against E2 on 2-bromopropane (E2 TS 4.2 kcal/mol lower), bromoethane against neopentyl bromide (barriers 5.2 and 14.2), and a nitrile oxide cycloaddition. No requirement changed |
| 1.0 draft | 14 Dec 2026 | Build status: the Huisgen azide–alkyne cycloaddition (acetylene and propyne; the 1,5 TS within a kcal/mol of the 1,4), the Nazarov cyclization (conrotatory, trans), E1, an epoxide closure (SN2 within one molecule), an aldol addition (a scan), the Cope elimination (syn), the Finkelstein SN2, a nitrone cycloaddition and the anionic oxy-Cope (chair; the boat 6.2 kcal/mol higher) added. Gate 1 reads a Wiberg order across a three-centre π system (an azide's ends) as no bond. No requirement changed |
| 1.0 draft | 14 Dec 2026 | Build status: a Diels–Alder regiochemistry pair (para and meta; the meta TS 1.42 kcal/mol higher) and the trans-dimethylcyclobutene opening (E,E) added. No requirement changed |
| 1.0 draft | 14 Dec 2026 | Build status: hydroboration of propene (anti-Markovnikov; the Markovnikov TS 2.17 kcal/mol higher), an SN2 in a ring (cis to trans) and the Williamson ether synthesis added; a product complex that cannot be built is left out of the report. No requirement changed |
| 1.0 draft | 14 Dec 2026 | Build status: a hetero-Diels–Alder, an E2 at a tertiary carbon, an ene reaction, a carbocation 1,2-hydride shift and an E2 regiochemistry pair (Zaitsev and Hofmann) added, with no pipeline change. No requirement changed |
| 1.0 draft | 14 Dec 2026 | Build status: a 6π electrocyclic closure and a [1,5]-hydrogen shift added; gate 2's electrocyclic rule covers any one bond forming or breaking within one molecule. No requirement changed |
| 1.0 draft | 14 Dec 2026 | Build status: the parent Diels–Alder, a 1,3-dipolar cycloaddition (R11) and the Menshutkin SN2 added beyond the catalog; dihedrals named for a complex's molecule set its conformation. No requirement changed |
| 1.0 draft | 14 Dec 2026 | Build status: pericyclic reactions within one molecule added beyond the catalog (R9 Claisen and Cope, R10 electrocyclic ring opening); gate 2 judges a ring opening by its breaking bond's rate along the mode. No requirement changed |
| 1.0 draft | 14 Dec 2026 | Build status: the catalog's two optional comparisons built, E2 to the Z alkene and the exo Diels–Alder. No requirement changed |
| 1.0 draft | 3 Dec 2026 | Build status: the stereochemistry module built: nine lessons of static stereoisomers, with their relations (enantiomers, diastereomers, meso) in the package. No requirement changed |
| 1.0 draft | 3 Dec 2026 | Build status: the conformation modules built. Butane rotation (C1) and the chair flip (C2) run as irc steps that turn a dihedral, each TS found from a relaxed dihedral scan. No requirement changed |
