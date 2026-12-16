# OrgoXR documentation

Planning and research documents for OrgoXR (Koç University, COMP 491, Fall 2026). The proposal PDF is kept out of the repository because it contains personal contact details.

**Status (25 Oct 2026): build phase.** The current plan is the [build plan](build/README.md). A product that works and looks excellent comes first: reactions, animations and 3D rendering. The ethics application and the formal usability study are parked.

Where to start reading:

1. [Build plan](build/README.md) — priorities, quality bar and the document map.
2. [Requirements (D1.1)](plan/10-requirements.md) — what the product must do, the reaction list and the acceptance criteria, for sign-off at G1.
3. [Roadmap](build/06-roadmap.md) — week by week, per person.
4. [Reaction pipeline](build/02-reaction-pipeline.md) and [architecture](build/01-architecture.md).
5. The verification record in [`plan/`](plan/00-master-plan.md) and the [synthesis report](<lit-review/reports/OrgoXR literatür ve teknik sağlama.md>), for the evidence behind the decisions.

## Design documents (`design/`)

[Design documents (D1.4)](design/README.md): use cases, data flow, module diagrams, sequences, states and the test suites, drawn from the system as built.

## Build plan (`build/`)

| Document | What it answers |
|---|---|
| [Overview](build/README.md) | What we build, priorities, quality bar, scope |
| [01 Architecture](build/01-architecture.md) | System overview, code layout, lesson package v1, client architecture, dev loop |
| [02 Reaction pipeline](build/02-reaction-pipeline.md) | Pipeline stages and settings, a recipe per reaction, correctness gates |
| [03 Visual design](build/03-visual-design.md) | Art direction, rendering techniques, palette, performance budget |
| [04 Animation](build/04-animation.md) | From IRC to smooth frames; timing; how bonds, arrows and charges are encoded |
| [05 Interaction and UI](build/05-interaction-and-ui.md) | Hands, controllers, mouse; panels; onboarding |
| [06 Roadmap](build/06-roadmap.md) | Gates G0–G5 and the weekly plan for E and K |
| [07 Quality](build/07-quality.md) | Tests, storyboards, performance runs, visual and chemistry review |
| [Arrow review](review/README.md) | The arrow review sheet for the chemistry review (FR-X07), and how to score it |
| [Spikes](build/spikes/) | Results of the spikes and prototypes so far: [S01](build/spikes/s01-environment.md) environment, [S02](build/spikes/s02-sn2.md) SN2 transition state and IRC, [B1.1](build/spikes/b11-frames.md) SN2 as 150 animation frames |

## Verification record (`plan/`)

This is the earlier planning set, plus the requirements document (D1.1). Its decisions (ADRs), the reaction and exercise catalogs, and the dev-environment guide still apply. Its schedule and WBS are superseded by [build/06-roadmap.md](build/06-roadmap.md).

| Document | What it answers |
|---|---|
| [00 Master plan](plan/00-master-plan.md) | Scope, acceptance criteria, what changed from the proposal, constraints |
| [01 WBS](plan/01-wbs.md) | Superseded for build tasks |
| [02 Schedule](plan/02-schedule.md) | Superseded |
| [03 Risk register](plan/03-risk-register.md) | Risks with triggers and mitigations |
| [04 Verification plan](plan/04-verification-plan.md) | Claims ledger (CL01–CL20), spikes S01–S12, gate checklists |
| [05 Decision log](plan/05-decisions.md) | ADR-01 to ADR-12 |
| [06 Reaction catalog](plan/06-reaction-catalog.md) | The eight modules as 17 elementary steps; questions for the instructor |
| [07 Exercise catalog](plan/07-exercise-catalog.md) | Exercise types, validators, tolerances |
| [08 Dev environment](plan/08-dev-environment.md) | Day-1 actions, pipeline in WSL2, client options, repository layout |
| [09 Evaluation plan](plan/09-evaluation-plan.md) | Technical evaluation; the parked study and ethics material |
| [10 Requirements (D1.1)](plan/10-requirements.md) | Functional, non-functional and UI requirements; the reaction list; acceptance criteria; the changes from the proposal and the questions for sign-off |

## Literature review (`lit-review/`)

- **Synthesis report:** [Evidence Trims OrgoXR's Claims, Rewires Its Plan](<lit-review/reports/OrgoXR literatür ve teknik sağlama.md>). It covers seven themes and has a verification table for the 22 proposal references.
- **Theme notes:** in [`lit-review/research_notes/OrgoXR literatür ve teknik sağlama/`](<lit-review/research_notes/OrgoXR literatür ve teknik sağlama/>).
- **Toy density fitter:** [`lit-review/assets/gmm_toy.py`](lit-review/assets/gmm_toy.py).
