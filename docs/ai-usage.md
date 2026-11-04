# AI usage log

This log meets two commitments. Under Koç University's ["Use of Generative AI" policy](https://it.ku.edu.tr/en/use-of-generative-ai/) and proposal §2.1:

- every AI-generated change is reviewed and tested by a team member before it is merged;
- AI use is disclosed in the final report.

Add one row per AI-assisted change.

| Date | Tool | What it produced | PR / commit | Reviewed by |
|---|---|---|---|---|
| 2026-10-25 | Claude Code (Claude Opus 5.5) | Planning documents in `docs/plan/`; literature-review theme notes and synthesis report in `docs/lit-review/` (via research subagents); toy density fitter in `docs/lit-review/assets/`; repository skeleton | Initial commit | Pending: E and K |
| 2026-10-25 | Claude Code (Claude Opus 5.5) | PR and issue templates, CI skeleton; repo labels, gate milestones and the W1–W2 WBS issues | PR #26 | E (2026-10-25) |
| 2026-10-26 | Claude Code (Claude Opus 5.5) | Build plan in `docs/build/` (overview, architecture, reaction pipeline, visual design, animation, interaction, roadmap, quality) and its research notes in `docs/build/research/` (via research subagents); priority note in `docs/plan/00-master-plan.md`; docs index | PR #27 | E (2026-10-26) |
| 2026-10-26 | Claude Code (Claude Opus 5.5) | Pipeline package skeleton (definitions loader and chemical checks, RDKit structure helpers, CLI, tests); reaction and lesson schemas v0; SN2 definition; CI pipeline job | Branch `feat/pipeline-skeleton` | Pending: E |
| 2026-10-26 | Claude Code (Claude Opus 5.5) | Spike S01: WSL2 conda environment, pinned `environment.yml` and lock file, smoke test. Spike S02: GFN2-xTB path stages (`xtb.py`, `paths/`, `analysis/bonds.py`, 3D helpers in `structures.py`), the S02 script and tests, both engines run on SN2. Spike reports in `docs/build/spikes/`; ADR-01 and ADR-03 outcomes; plan updates | Branch `feat/s01-s02-sn2` | Pending: E |
| 2026-10-26 | Claude Code (Claude Opus 5.5) | B1.1: animation steps 2–5 (`orgoxr/animation/`, `paths.irc.settled`, `paths/segments.py`); the B1.1 script, its plot and tests; the B1.1 report; animation, pipeline and architecture doc updates | Branch `feat/b11-align-resample` | Pending: E |
| 2026-10-29 | Claude Code (Claude Opus 5.5) | Package v1: lesson schema v1 draft; `orgoxr.lesson` and `orgoxr.package` (assembly, writer, reader, validator); bond roles and arrow anchors in `analysis/arrows.py`; lone pairs and Lewis bond orders in `structures.py`; the definition hash; `orgoxr package` and package checks in `orgoxr validate`; tests; the SN2 package in `client/tests/fixtures/r1-sn2/`; CI step; architecture, ADR-06, schema and pipeline doc updates | Branch `feat/package-v1` | Pending: E (code), K (schema) |
| 2026-10-29 | Claude Code (Claude Opus 5.5) | B2.1: gated tapered smoothing (`animation/smooth.py`), the time map (`animation/timing.py`) and the default view (`animation/view.py`), written into the package by `orgoxr.lesson`; the B2.1 script and its figures; tests; the SN2 package rebuilt; the B2.1 report; animation, architecture and pipeline doc updates | Branch `feat/b21-smoothing` | Pending: E |
| 2026-10-29 | Claude Code (Claude Opus 5.5) | B2.3: arrow shapes (`animation/curves.py`: anchors, Bézier, bulge chosen at the TS, three-atom frames) and the 2D depiction (`orgoxr/depiction.py`: shared layout, wedges, base SVG); schema draft.2; the B2.3 check script and its figures; tests; the SN2 package rebuilt; the B2.3 report; animation, architecture, schema and pipeline doc updates | Branch `feat/b23-arrows-depiction` | Pending: E (code), K (schema) |
| 2026-11-04 | Claude Code (Claude Opus 5.5) | Client, first WebXR slice: Vite + TypeScript + three.js app that plays the SN2 package on the desktop and in Quest 3 passthrough (package loader, timeline, ball-and-stick renderer with partial bonds, curved arrows mirroring `orgoxr.animation.curves`, ‡ brackets, 3D energy panel with scrubbing, controller/hand grab and scale, immersive-ar session); vitest tests; client README | Branch `feat/client-sn2-demo` | Pending: E, K |
