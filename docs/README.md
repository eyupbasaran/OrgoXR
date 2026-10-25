# OrgoXR documentation

Planning and research documents for OrgoXR (Koç University, COMP 491, Fall 2026). The proposal is [`../COMP491_Proposal_OrgoXR.pdf`](../COMP491_Proposal_OrgoXR.pdf).

**Status: Phase 0 — planning and verification** (plan v0.2, 25 Oct 2026). Week 1 runs 26 Oct – 1 Nov 2026. Nothing here is final until both team members accept it at gate G0 (Sun 1 Nov). Scope freezes at G1 (Sun 8 Nov).

> **Time-critical:** the ethics application should reach Koç's CHR by **Wed 28 Oct before 13:00**, for the 6 Nov IRB3 meeting. See the [evaluation plan §2](plan/09-evaluation-plan.md#2-ethics-review-fast-track) and the [week-1 day plan](plan/02-schedule.md#4-week-1-day-by-day).

Where to start reading:

1. [Master plan §4](plan/00-master-plan.md#4-what-planning-changed-and-why): what changed from the proposal.
2. The [ethics fast track](plan/09-evaluation-plan.md#2-ethics-review-fast-track).
3. The [schedule](plan/02-schedule.md).
4. The [synthesis report](<lit-review/reports/OrgoXR literatür ve teknik sağlama.md>).

## Plan (`plan/`)

| Document | What it answers |
|---|---|
| [00 Master plan](plan/00-master-plan.md) | Scope, acceptance criteria, what changed from the proposal, phases and gates, critical path, capacity, way of working, open questions |
| [01 WBS](plan/01-wbs.md) | Every task: owner, estimate, dependencies, output |
| [02 Schedule](plan/02-schedule.md) | Calendar, Gantt chart, per-person weekly plan, week 1 day by day |
| [03 Risk register](plan/03-risk-register.md) | 25 risks with triggers, mitigations and owners |
| [04 Verification plan](plan/04-verification-plan.md) | Claims ledger (CL01–CL20), spikes S01–S12, gate checklists |
| [05 Decision log](plan/05-decisions.md) | ADR-01 to ADR-12, including the client-architecture decision |
| [06 Reaction catalog](plan/06-reaction-catalog.md) | The eight modules broken into 17 elementary steps; questions for the instructor |
| [07 Exercise catalog](plan/07-exercise-catalog.md) | What "an exercise type" means; 30 core types; validators and tolerances |
| [08 Dev environment](plan/08-dev-environment.md) | Day-1 actions, pipeline in WSL2, client options, repository layout, disk budget |
| [09 Evaluation plan](plan/09-evaluation-plan.md) | Technical evaluation and usability-study protocol outline |

## Literature review (`lit-review/`)

- **Synthesis report:** [Evidence Trims OrgoXR's Claims, Rewires Its Plan](<lit-review/reports/OrgoXR literatür ve teknik sağlama.md>). It covers all seven themes, a verification table for the 22 proposal references, and the additional citations the final report should use.
- **Toy density fitter** used as evidence in the density theme and as the starting point for spike S06: [`lit-review/assets/gmm_toy.py`](lit-review/assets/gmm_toy.py)
- **Theme notes**, one file per theme, in [`lit-review/research_notes/OrgoXR literatür ve teknik sağlama/`](<lit-review/research_notes/OrgoXR literatür ve teknik sağlama/>):

| Theme | File |
|---|---|
| Chemistry-education research on mechanisms, curved arrows and spatial ability | `chem_education.md` |
| XR in chemistry education; existing tools | `xr_chem_tools.md` |
| GFN2-xTB reaction-path tooling | `reaction_path_tooling.md` |
| Curved arrows from first principles and from bond-electron matrices | `electron_flow_arrows.md` |
| Electron density as Gaussian splats | `density_gaussians.md` |
| Quest 3, Unity and WebXR platform feasibility | `xr_platform.md` |
| Evaluation instruments, ethics and Koç logistics | `evaluation_ethics_logistics.md` |

Each theme file also checks the proposal references that belong to its theme.
