# Build roadmap

Part of the [build plan](README.md). It replaces the build tasks of [`docs/plan/01-wbs.md`](../plan/01-wbs.md) and the weekly plan in [`docs/plan/02-schedule.md`](../plan/02-schedule.md).

**Capacity** is unchanged: 4 focus days (FD, ≈ 5 h) per person per week in W1–W9 and 3 FD in W10–W12. Parking the ethics work and the formal study frees about 15 FD. That time now goes into visuals, animation and reactions.

**Rhythm:**

- Something visibly better on the headset every week.
- Every **Friday**, a short review: record a 30-second clip per lesson on the Quest and on the desktop, then check it against the [visual checklist](03-visual-design.md) and the [quality bar](README.md#3-quality-bar).
- Every **Sunday**, a gate or progress note in `docs/status/`.

## 1. Gates

| Gate | Date | What must be true |
|---|---|---|
| **G0** | Sun 1 Nov | Pipeline environment works. The SN2 TS and IRC are computed. A static molecule renders in passthrough on the Quest at a locked frame rate with the v1 look. Schema v0 drafted |
| **G1** | Sun 8 Nov | **SN2 plays on the Quest and on the desktop**: smooth motion, partial bonds, arrows, scrubber. Package v1 frozen. ADR-02 (client), ADR-03 (TS engine) and ADR-13 (rendering) decided |
| **G2** | Sun 22 Nov | Five reactions (SN2, E2, Diels–Alder, carbonyl addition, hydroboration) at visual v1. Energy and 2D panels. Density go/no-go (S06, S08) |
| **G3** | Sun 6 Dec | Mid-demo shown. **All 8 modules** plus conformations and stereochemistry, polished. Chemistry review done |
| **G4** | Sun 13 Dec | Density layer in the app. Exercise flow working. Every lesson holds the locked frame rate chosen in S09 (ADR-17) |
| **G5** | Demo day, week of 21 Dec | Release candidate, demo script rehearsed, videos recorded, poster draft |

## 2. Week by week

Each cell lists tasks with focus days (FD) in parentheses. "Review" means the Friday visual review plus coordination.

| Week | E — pipeline, chemistry, animation data | K — client, rendering, interaction | Weekly demo |
|---|---|---|---|
| **W1** 26 Oct – 1 Nov | WSL2 + environment, S01 (0.5) · SN2 structures, complex, TS and IRC with both engines, S02 (1.5) · Schema v0 (0.5) · Post-processing prototype: alignment and resampling (0.5) · Requirements doc start (0.5) · Review (0.5) | Vite/TS/three.js skeleton; desktop and immersive-ar entry; input stub (1.0) · Molecule renderer v1: instanced meshes, custom lit shader, palette, outlines (1.5) · Static SN2 reactant from a fixture; fps on the Quest (S09 part 1) (0.5) · Mood board and palette with E (0.5) · Review (0.5) | A static molecule floating above the desk at a locked frame rate |
| **W2** 2 – 8 Nov | Package writer + schema v1 (1.0) · Post-processing v1: smoothing, time map, view orientation (1.0) · Per-frame bond orders and charges (0.5) · SN2 arrows (hand-written) + 2D depiction (0.5) · Requirements doc D1.1 (0.5) · Review (0.5) | Loader, timeline, scrubber v1 (1.0) · Partial bonds driven by bond order (0.75) · Arrows v1: Bezier tubes that draw on (0.75) · Grab and rotate; desk placement; S09 verdict by Thu (1.0) · Review (0.5) | **SN2 animation on the Quest (G1)** |
| **W3** 9 – 15 Nov | TS guess builder, automation, correctness gates (1.5) · Approach/departure for E2 and Diels–Alder (0.25) · Arrow review sheet (0.25) · E2 and Diels–Alder (1.0) · Ambient occlusion baked per frame (0.5) · Review (0.5) | Visual polish v1: baked AO in the shader, rim, TS emphasis, labels (1.5) · Representations: ball-and-stick, stick, space-filling (0.75) · Hover, grab and haptic feedback (0.5) · UI mockups, D1.4 part (0.75) · Review (0.5) | "Beauty pass" video: SN2, E2, Diels–Alder |
| **W4** 16 – 22 Nov | Automatic arrows from bond-electron matrices + timing (1.0) · Carbonyl addition and hydroboration (1.0) · Butane scan (0.25) · Storyboard generator (0.75) · Density spike S06 (0.5) · Review (0.5) | Energy panel v1 (0.75) · 2D panel: client-drawn skeletal formula, synced (1.5) · Charge halos and lone pairs (0.75) · Density fill-rate spike S08 (0.5) · Review (0.5) | **Five reactions with panels (G2)** |
| **W5** 23 – 29 Nov | SN1 (scans) and Br₂ addition (2.0) · Joining multi-step paths; holds (0.5) · Chair flip (0.5) · Density fitting starts (0.5) · Review (0.5) | Focus mode; hide spectator H (0.5) · Reaction menu and lesson flow: multi-step, holds, captions (1.25) · Animated representation changes (0.5) · Desktop UI parity (0.75) · Density renderer starts (0.5) · Review (0.5) | Multi-step reactions (SN1, Br₂) |
| **W6** 30 Nov – 6 Dec | Epoxide opening, acid and base (1.5) · Chemistry review with the instructor + fixes (1.0) · Mid-demo prep (0.5) · Density fitting: SN2, Diels–Alder (0.5) · Review (0.5) | Performance pass on the device, every lesson (1.5) · Mid-demo build and video (0.75) · UI polish (1.0) · Review (0.75) | **Mid-demo: all modules (G3)** |
| **W7** 7 – 13 Dec | Density fitting finished and validated (1.0) · Validators: Python reference, TypeScript port, golden vectors (1.5) · Exercise content, first 6 types (0.75) · Stereo library (0.25) · Review (0.5) | Density views in the client: total, deformation, difference (1.5) · Exercise UI flow (1.5) · Attempt log (0.25) · Fixes (0.25) · Review (0.5) | **Density flowing in SN2 (G4)** |
| **W8** 14 – 20 Dec | Exercise content, 6 more types (1.0) · IBO cross-check shown as orbitals (should) (1.0) · Integration and fixes (1.5) · Review (0.5) | Arrow-drawing interaction and arrow exercises (1.5) · Recording/demo mode (0.75) · Onboarding with ghost hands (0.5) · Polish and fixes (0.75) · Review (0.5) | Exercises and arrow drawing |
| **W9** 21 – 27 Dec | Demo prep (1.0) · Poster draft (1.0) · Fixes (1.0) · Review (0.5) · *Buffer (0.5)* | Demo prep (1.0) · Poster draft (1.0) · Fixes (1.0) · Review (0.5) · *Buffer (0.5)* | **Demo day (G5)** |
| **W10** 28 Dec – 3 Jan | Final report (1.5) · Arrow benchmark, O1(f) (0.75) · Remaining exercise types or polish (0.25) · *Buffer (0.5)* | Final report (1.5) · Remaining exercise types or polish (1.0) · *Buffer (0.5)* | — |
| **W11** 4 – 10 Jan | Final poster + poster event, Fri 8 Jan (1.5) · Report (1.0) · *Buffer (0.5)* | Final poster + poster event (1.5) · Report (1.0) · *Buffer (0.5)* | Poster event |
| **W12** 11 – 17 Jan | Final report, video, code release (2.5) · *Buffer (0.5)* | Final report, video, code release (2.5) · *Buffer (0.5)* | Report due Fri 15 Jan |

**Totals:** E 45 FD and K 45 FD. About 33 FD each go into building; the rest is reviews, course deliverables and 2 FD of buffer each.

**Placed on 4 Nov 2026.** The [requirements document (D1.1)](../plan/10-requirements.md) found five requirements with no week. Each now has one, taken from work that is already done or from a lower priority, so the totals do not change:

| Requirement | Who, FD | Week | Time taken from |
|---|---|---|---|
| FR-I05: hover highlight, grab brightening and haptic pulses | K, 0.5 | W3 | "Two-hand scale; controller fallback", which the W2 client slice already does |
| FR-X07: an arrow review sheet, generated from the packages, with each arrow's verdict (canonical, accepted alternative or wrong) and any correction. It is also the instructor key for FR-P13 | E, 0.25 | W3 | Approach/departure segments: stage 7 did SN2 and the general method in W2, so E2 and Diels–Alder remain |
| FR-X06: an attempt log on the device (attempts, time, hints, measured values) | K, 0.25 | W7 | Fixes |
| FR-I08: first-run onboarding with ghost hands, ready for demo-day visitors | K, 0.5 | W8 | Polish and fixes |
| FR-P13: the arrow benchmark on ≥ 500 labelled steps from mech-USPTO-31K or PMechDB (licences checked first), and agreement with the instructor key, for O1(f) | E, 0.75 | W10 | Remaining exercise types or polish; the benchmark is a Must, the extra types are not |

The old WBS gave the benchmark to K (T2.4.5), so that both members know the arrow code (risk R15). Either of us can own it.

## 3. Critical path

The two halves meet every week through the lesson package, so the package schema and the SN2 lesson are the first priority on both sides.

```mermaid
flowchart LR
  ENV["E: environment W1"] --> SN2["E: SN2 TS + IRC W1"] --> PKG["E: package v1 W2"] --> AUTO["E: automation W3"] --> ALL["E: all modules W6"]
  SKEL["K: client skeleton W1"] --> RND["K: renderer v1 W1"] --> PLAY["K: playback W2"] --> POL["K: polish v1 W3"] --> PANELS["K: panels W4"] --> FLOW["K: lesson flow W5"]
  PKG --> PLAY
  ALL --> MID["Mid-demo W6"]
  FLOW --> MID
  MID --> DEN["Density W7"] --> DEMO["Demo day W9"]
```

## 4. Cut list

Applied in this order if a gate slips by more than three days:

1. The IBO cross-check visuals.
2. The chair flip becomes a schematic animation.
3. Animated representation changes; switching becomes instant.
4. Density for SN2 only; Diels–Alder shown as isosurfaces.
5. Exercises limited to 6 core types.
6. Approach/departure segments only for SN2, E2 and Diels–Alder.

The renderer quality bar, the eight reactions and smooth animation are **never** cut.

## 5. GitHub board

Issues #1–#25 follow the earlier plan. When this roadmap is accepted:

- the ethics issues (#5–#9) get a `parked` label and leave the W1 view;
- the build tasks above become issues, with Week, Owner, Estimate and Gate set on the board.
