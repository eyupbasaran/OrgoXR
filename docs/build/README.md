# OrgoXR build plan

| | |
|---|---|
| Version | 1.0 — 25 Oct 2026 |
| Supersedes | The priorities of [`docs/plan/`](../plan/). That folder stays as the record of the verification work and its decisions |
| Owners | Eyüp Ahmet Başaran (**E**) — pipeline, chemistry, animation data. Kübra Rengin Çetin (**K**) — client, rendering, interaction |

## 1. What we are building

A student puts on the Quest 3. Above their real desk floats a molecule, lit like a studio render. They reach out, grab it and turn it in their hand.

Below it is an energy curve with a handle. They pull the handle, and SN2 unfolds:

- the hydroxide drifts in from behind the carbon;
- the C–Br bond stretches, thins and breaks into a dashed partial bond;
- a new C–O bond grows in;
- the three substituents flip over like an umbrella in the wind;
- two curved arrows draw themselves along the path of the electrons, exactly while the bonds change;
- at the top of the curve, brackets and a ‡ mark the transition state;
- beside the molecule, a 2D skeletal drawing animates in step, the way the reaction appears on paper.

They let go, scrub back and play it again.

Every lesson is computed, not drawn by hand. An offline pipeline turns a reaction definition into a transition state, a reaction path, bond orders, curved arrows and an animation-ready package. The same app runs on the Quest and in a desktop browser.

## 2. Priorities (set 25 Oct 2026)

1. **Reactions that are right.** Every step is computed and checked: the transition state is verified, the endpoints match the definition, and the stereochemistry of each product is correct.
2. **Animations that look excellent.** Smooth, readable and beautiful, and honest about what the computation shows.
3. **3D models and rendering of premium quality,** at a locked frame rate on Quest 3.
4. **Natural interaction:** grab, rotate, scale, scrub.
5. **Exercises**, as a reduced core set built on top of a great core.

**Parked**, off the critical path: the ethics application, the formal usability study and learning measurement. The parked material stays in [`docs/plan/09-evaluation-plan.md`](../plan/09-evaluation-plan.md) and can be picked up later without changing the build.

**Fixed course dates**, unchanged:

- mid-demo to the advisor in W6 (30 Nov – 6 Dec);
- demo day in W9 (week of 21 Dec);
- poster on Fri 8 Jan;
- final report on Fri 15 Jan.

## 3. Quality bar

"Works" and "beautiful" are defined so they can be checked.

| Area | Bar | How we check |
|---|---|---|
| Frame rate | Locked, with no dropped frames in any lesson, at the rate chosen in S09: 72 Hz (Meta's recommendation for passthrough on Quest 3) or 90 Hz ([ADR-17](03-visual-design.md#10-xr-settings)) | OVR Metrics run per lesson, weekly ([07-quality.md](07-quality.md)) |
| Smoothness | No jumps, jitter or popping. Motion stays continuous when scrubbing at any speed, and the joins between steps are invisible | Frame-to-frame displacement check in the pipeline; Friday video review |
| Chemistry | Each step's endpoints match the definition; every TS has exactly one imaginary mode along the reacting bonds; product stereochemistry is as defined | Automated checks; chemistry review with the instructor or a TA |
| Readability | Bonds forming and breaking are legible at 50 cm. In the default view, arrows are never hidden behind atoms. Labels are at least 1 cm tall at 50 cm | Storyboard review; on-device check |
| Polish | Depth cues (ambient occlusion and lighting), no shimmering edges, one palette and one set of proportions everywhere, designed panels | Friday review against the [visual design](03-visual-design.md) checklist |
| Responsiveness | A lesson loads in < 2 s on the Quest; the app starts in < 5 s; no hitches when a lesson starts | Timed on device |
| Stability | No crash or memory growth over a 20-minute session | Soak test before each demo |

## 4. Scope for the semester

**Must:**

- 8 reaction modules (17 steps) plus the conformation and stereochemistry modules.
- A renderer with three representations: ball-and-stick, stick and space-filling.
- An animation system for bonds, arrows, charges and the transition state.
- An energy panel and a 2D panel.
- Quest and desktop modes.
- Electron density for SN2 and Diels–Alder.
- About 12 core exercise types.

**Should:**

- Approach and departure segments for every bimolecular step.
- A focus mode that dims spectator atoms.
- Animated morphing between representations.
- A recording mode for the demo videos.
- An IBO cross-check of the arrows, shown as orbitals.

**Later:** exercise types up to 30, the formal study, the Unity fallback, multi-user.

## 5. Documents

| Doc | Content |
|---|---|
| [01 Architecture](01-architecture.md) | System overview, code layout, the lesson package contract, client architecture, dev loop |
| [02 Reaction pipeline](02-reaction-pipeline.md) | From a reaction definition to an animation-ready lesson; one recipe per reaction |
| [03 Visual design](03-visual-design.md) | Art direction, materials, lighting, palette, rendering techniques, performance budget |
| [04 Animation](04-animation.md) | Path post-processing, timing, how bonds, arrows and charges are encoded, choreography |
| [05 Interaction and UI](05-interaction-and-ui.md) | Hands, controllers, mouse; scrubber, panels, menus |
| [06 Roadmap](06-roadmap.md) | Week by week, per person, with a demo every week |
| [07 Quality](07-quality.md) | Tests, visual QA, performance QA, chemistry review |
| [research/](research/) | Notes behind 03 and 04 |
| [spikes/](spikes/) | Spike and prototype results: [S01 environment](spikes/s01-environment.md), [S02 SN2 TS and IRC](spikes/s02-sn2.md), [B1.1 SN2 frames](spikes/b11-frames.md), [B2.1 smoothing, time map and view](spikes/b21-smoothing.md), [B2.3 arrows and 2D depiction](spikes/b23-arrows-depiction.md), [stage 7 approach and departure](spikes/stage7-segments.md) |
