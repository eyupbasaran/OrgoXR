# Decision log

Part of the [master plan](00-master-plan.md). Each decision records:

- the context and the options considered;
- the criteria used to choose;
- the current lean or decision;
- the evidence behind it, and the date it must be decided by.

Status values:

- **Open**: no lean yet.
- **Proposed**: a lean, awaiting evidence or team agreement.
- **Accepted**: decided.
- **Superseded**: replaced by a later decision.

| ID | Decision | Status | Decide by |
|---|---|---|---|
| ADR-01 | Pipeline runs in WSL2 Ubuntu with a pinned conda-forge environment | Decided (S01, 26 Oct) | G0 (1 Nov) |
| ADR-02 | Client architecture: lean = one three.js/WebXR codebase (B), Unity single codebase (C) as fallback | Proposed | G1 (8 Nov) |
| ADR-03 | TS search and IRC engine: ASE + tblite + Sella primary, pysisyphus fallback; autodE ruled out | Decided (S02, 26 Oct) | G1 |
| ADR-04 | Arrow derivation and timing | Proposed | G1, timing confirmed W4 |
| ADR-05 | Density representation and fitting | Proposed | G2 (22 Nov) |
| ADR-06 | Lesson package and reaction definition formats | Proposed: package v1 draft out (29 Oct), K to review | v1 G1 |
| ADR-07 | Repository and workflow | Proposed | G0 |
| ADR-08 | Validator parity strategy | Proposed | G1 |
| ADR-09 | Usability study design | Proposed | **Tue 27 Oct** (the ethics package needs it) |
| ADR-10 | Reaction scope and chemistry conventions | Proposed | G1 (instructor sign-off) |
| ADR-11 | Documentation language and location | Proposed | G0 |
| ADR-12 | What counts as an "exercise type" | Proposed | G1 |

---

## ADR-01 Pipeline runtime

- **Context.** E's laptop runs Windows 11 Home. PySCF does not support native Windows, and xtb, pysisyphus and autodE are developed for Linux. The proposal requires no cloud.
- **Options.**
  - (a) Native Windows Python.
  - (b) WSL2 Ubuntu with conda-forge.
  - (c) Docker Desktop.
  - (d) A separate Linux machine.
- **Lean: (b).** WSL2 runs a real Linux kernel. Its CUDA passthrough lets PyTorch use the RTX 5060 for splat fitting. It is lighter than Docker Desktop, and Docker Desktop itself runs on WSL2 anyway.
  - The environment is described in `pipeline/environment.yml` with exact pins and exported as a lock file.
  - Scratch runs live in the WSL file system (`~/orgoxr-runs`), because xtb writes many small files and `/mnt/c` is slow.
- **Evidence.** S01. Reaction-path tooling theme of the lit review (OS support facts).
- **Outcome (S01, 26 Oct): (b).**
  - The pinned environment is in [`pipeline/environment.yml`](../../pipeline/environment.yml), and every build is in [`pipeline/environment.lock.yml`](../../pipeline/environment.lock.yml). Both rebuild the environment and pass every check.
  - ALPB works from tblite's Python API.
  - xtb stays at 6.4.1 next to tblite 0.7.0; both give the same energies.
  - jaxlib is the CPU build.

  Details in [spike S01](../build/spikes/s01-environment.md).

## ADR-02 Client architecture

- **Context.** The proposal has two clients: Unity 6 + Meta XR SDK on Quest 3, and three.js in the browser. The study compares them. The exercise engine and validators would therefore exist twice (C# and TypeScript), and so would the renderer, scrubber, 2D panel, interactions and logging. K owns both clients.
- **Options.**

| | A. Unity (Quest) + three.js (web) | B. One WebXR / three.js codebase | C. One Unity codebase (Quest + Unity Web build) |
|---|---|---|---|
| Matches proposal | Yes | No (drops Unity) | Mostly (drops three.js) |
| Code written twice | Renderer, scrubber, 2D panel, exercise UI, validators, logging | Nothing; desktop is a second input mode of the same app | Input layer only (hands vs mouse) |
| Hand interaction and desk placement | Meta Interaction SDK + MRUK | Meta Immersive Web SDK 1.0 (grab, distance grab, ray, poke; planes, meshes, anchors); hit test without room scan | Meta Interaction SDK + MRUK |
| Performance on Quest | Native | Quest Browser, WebGL2. No published WebXR-vs-native benchmark → must be measured (S09) | Native |
| Gaussian splats | Quest: no maintained Unity renderer for standalone Quest. Web: Spark | Spark (MIT, WebGL2, WebXR support, animated splats) | Custom shader on Quest; no compute shaders on the web build |
| Study deployment | APK + URL | URL only | APK + URL |
| Toolchain on E's laptop (43 GB free) | Unity + Android SDK + Node | Node only | Unity + Android SDK |
| License of the stack | Meta SDK: free, not open source; cannot be redistributed | MIT throughout | Meta SDK as in A |
| Client effort for K | Highest | Lowest, if S09 passes | Middle |

- **Facts behind the table** (XR platform theme of the lit review, state as of 25 Oct 2026):
  - Meta XR SDK is at v207 (22 Sep 2026). Meta now recommends the OpenXR plugin; the Oculus XR plugin is deprecated.
  - Unity 6.0 LTS support ends Oct 2026, so a Unity path would use Unity 6.3 LTS (≥ 6000.3.3f1).
  - Quest Browser 152.1 supports immersive-ar passthrough, hand input, planes, anchors and hit tests. WebGPU inside WebXR is still experimental, so we target WebGL2.
  - Spark's guidance for Quest 3 is ≤ 1M splats. One community report says WebXR becomes unusable above ~100k. We need 1k–50k.
  - Meta's minimum hand-target size is ~22 mm at arm's length, and fingertip error is ~1 cm. Our 1–2 cm targets (lone pairs, bonds) therefore need enlarged invisible colliders, snapping, a scalable molecule, commit on release, and controllers always available.
- **Criteria (in order).**
  1. Risk to the W7 study freeze.
  2. Total K effort.
  3. Feedback parity between the conditions (R13).
  4. Interaction quality on the Quest.
  5. Fidelity to the proposal.
- **Lean: B, gated by spike S09 at G1; fallback C; A rejected.**
  - A writes the chemistry views, validators, interactions and logging twice. That is the biggest avoidable cost in the plan, and two implementations could behave differently across the two study arms.
  - B gives both arms the same code, needs no Unity or Android install, deploys the study by URL, and keeps the whole stack MIT.
  - **S09 go criteria for B:** in Quest Browser with passthrough,
    - a 30-atom molecule plus 50k animated splats at ≥ 72 fps;
    - pinch-drag arrow drawing hits ≥ 9 of 10 times, with enlarged colliders and snapping;
    - the molecule can be placed on the desk;
    - Touch-controller fallback with haptics works.
  - If only the splats fail, stay on B: reduce the splat count or use isosurfaces for density. If interaction or base performance fails, switch to C (Unity 6.3 LTS + Meta XR SDK v207 + OpenXR, plus a Unity Web build).
  - The stack change is reported to the advisor at G1 (Q4). Under B the proposal's "three.js web version" is kept, and the Unity client is replaced by the same three.js app running in WebXR.
- **Open items.**
  - Is the Immersive Web SDK compatible with Spark? The SDK pins a patched three.js.
  - Do mesh detection and haptics behave the same in the current Quest Browser?
  - Which stack do the team members know better (Q9)?
- **Consequence for the WBS (already applied).**
  - The WBS and schedule now assume B. The separate web build became a desktop mode of the one app (T3.3.5), and the client validators are TypeScript only (T4.1.3). This raised the buffers to E 2.75 FD and K 3.0 FD.
  - If G1 picks C, apply the delta in [WBS §7](01-wbs.md#7-delta-if-g1-picks-the-unity-fallback-adr-02-option-c), which adds about 1.75 FD for K.
- **Evidence.** S09 (primary), S07 (Unity fallback check); XR platform theme of the lit review (`xr_platform.md`).

## ADR-03 TS search and IRC engine

- **Context.** We need TS optimization, a frequency check and an IRC with GFN2-xTB in implicit solvent (ALPB) for 8–10 TS steps, plus constrained scans for 7–8 steps. Mechanisms are known in advance, so TS guesses can be built from the definition.
- **What the tooling theme found** (state as of 25 Oct 2026):
  - **autodE cannot do it with xTB alone.** Its TS step accepts only ORCA, Gaussian 09/16, NWChem or QChem as the high-level method, and raises `MethodUnavailable` otherwise. xTB is allowed only as the low-level method, with GBSA solvent only. It has no IRC; it uses a "quick reaction coordinate" check instead. Latest release v1.4.5 (Jun 2025), MIT.
  - **pysisyphus** covers the full xTB-only chain: growing string and NEB, TS optimizers (RS-P-RFO, RS-I-RFO, TRIM, dimer), IRC (EulerPC), and `--alpb` solvent. But its README says "consider pysisyphus to be unmaintained": the author left academia in Nov 2024, and the last release is v1.0.0 (Aug 2025). It is GPL-3.0 and does not read bond orders.
  - **ASE + tblite + Sella** is maintained: Sella v2.6.0 (Sep 2026, LGPL-3.0, saddle optimization and IRC), tblite 0.7.0 (Jul 2026). tblite's Python API returns Wiberg bond orders in-process (`Result.get("bond-orders")`). The Transition1x benchmark used ASE CI-NEB with tblite.
  - **Others.** geomeTRIC 1.1.1 has IRC and NEB, but its licence is a modified BSD with a no-AI-training clause. `xtb --path` gives only an estimated TS. ORCA is free for academics but proprietary, which breaks the free/open-source constraint.
  - **Accuracy of GFN2-xTB barriers** (Transition1x): TS geometries about 0.31 Å RMSD from DFT; barrier error median 2.7 and mean 10.4 kcal/mol. This confirms that energies must be presented as qualitative.
- **Options.**
  - (a) pysisyphus end to end: GSM/NEB → TS → IRC.
  - (b) ASE + tblite: CI-NEB or a constrained guess from definition hints → Sella TS → Sella IRC.
  - (c) geomeTRIC.
  - (d) autodE + ORCA. Rejected: proprietary.
- **Lean: (b) as the primary engine, (a) as fallback and as a growing-string guess generator.** S02 runs both on SN2 (and E2 if time allows); robustness then decides. Reasons for (b):
  - maintained;
  - permissive licences;
  - one Python process, with bond orders in-process;
  - TS guesses from definition hints are reliable for known mechanisms.

  pysisyphus is kept because its chain is complete and proven. It is called as a CLI subprocess with pinned versions, which keeps its GPL out of our code's licence.
- **To verify in S01/S02.**
  - tblite's implicit-solvent (ALPB) support from Python. If it is missing, use the xtb binary through ASE or pysisyphus.
  - Mapped explicit hydrogens surviving RDKit parsing, `AddHs` and embedding.
  - Measured runtimes on the laptop. The estimate is 5–30 min per clean step and a few CPU-hours for all modules.
- **Evidence.** S02, S03; reaction-path tooling theme of the lit review (`reaction_path_tooling.md`).
- **Outcome (S02, 26 Oct): (b) primary.** Details in [spike S02](../build/spikes/s02-sn2.md).
  - **Speed.** On SN2, engine (b) gives the TS (one imaginary frequency, −454.5 cm⁻¹), both IRC branches and bond orders on all 436 points in 13 s.
  - **Guess.** The TS guess comes from a relaxed scan of the forming bond. Holding the bonds at fixed TS-like lengths sent Sella to a wrong saddle, because this TS is early.
  - **Fallback.** pysisyphus (RS-P-RFO and EulerPC) from the same guess finds the same TS. It stays as the fallback.
  - **Growing string.** It failed between the loose complexes in implicit water, so it is not the guess generator for such steps.
  - **Threads.** One thread by default, so that builds are bitwise reproducible.
  - **ALPB.** The tblite and mapped-hydrogen checks passed in S01.

## ADR-04 Arrow derivation and timing

- **Context.** Proposal §2.1.
  - The arrows' topology follows from the bond-electron (BE) matrices of consecutive intermediates in the definition. The quantum-chemical path only tells us *when* each arrow happens (CL04).
  - Proposal reference [15] (Knizia & Klein 2015) gets arrows a different way: by tracking intrinsic bond orbitals (IBOs) along the IRC. The report must present [15] as motivation and as a possible cross-check, not as our method.
- **Lean.**
  1. **Topology.**
     - Compute R = E − B from the atom-mapped intermediates. Enumerate *all* minimal arrow sets.
     - For linear electron flow the set is unique: SN2, SN1, E2, carbonyl addition, epoxide opening, proton transfers.
     - For cyclic flow there are exactly two sets:
       - **Diels–Alder:** for a symmetric case the two are mirror images. Store both as equivalent.
       - **Hydroboration:** the two are not equivalent. The textbook set is π → C–B with B–H → C–H. Bookkeeping alone also accepts π → C–H with B–H → B–C. A chemistry prior (π electrons attack the electrophilic boron) or an IBO check picks the textbook set.
       - **Bromonium formation:** has symmetry-related alternatives. Flag it for review.
     - Keep Kekulé assignments consistent through the atom maps, so that no spurious π changes appear.
     - Before deriving arrows, check that each IRC endpoint's bonding matches its intended intermediate.
  2. **Timing.** This replaces the proposal's "bond order crosses 0.5" rule, which fails for π bonds (2 → 1) and for polar σ bonds that start well below 1.
     - Use normalized progress p(s) = (B(s) − B_R) / (B_P − B_R).
     - B_R and B_P are the actual IRC-endpoint Wiberg bond orders, read from the full matrix. xtb's printout omits orders below 0.10.
     - Smooth p(s). Ignore bonds with |B_P − B_R| < 0.3.
     - Show the arrow while 0.2 ≤ p ≤ 0.8, clipped to the transition-state region from the reaction-force profile, which needs only the energy curve.
     - Timing depends on the descriptor: ELF shows σ-bond formation in Diels–Alder *after* the TS. The report should state this.
  3. **Student arrows.**
     - Apply the student's arrows to the reactant BE matrix and compare with the next intermediate, modulo the declared equivalent sets.
     - Check adjacency, valence and that each source holds electrons.
     - Give three-level feedback: canonical, accepted alternative, or wrong with the error type (arrow from no electrons, electrons moved to a non-adjacent atom, valence violation, missing arrow). This is the model used by Pearson Mastering's mechanism grader.
  4. **Validation** (feeds O1(f); see master plan CH14).
     - (a) Benchmark the decomposition code on ≥ 500 labelled polar steps from mech-USPTO-31K or PMechDB. Dataset and MechFinder licences must be checked first.
     - (b) The instructor (and a TA if possible) draws the arrows blind and independently.
     - (c) Measure inter-rater agreement. Adjudicate a key that lists accepted alternatives.
     - (d) Score whole steps, modulo equivalences. Report results before and after manual review.
     - (e) Report agreement as n/N with a 95% CI.
  5. **Should / stretch: IBO cross-check.**
     - Use PySCF `pyscf.lo.ibo` (Apache-2.0) at B3LYP/def2-SVP, following Klein & Knizia 2018, on SN2 and Diels–Alder first (the density modules).
     - Estimated 0.5–1.5 h of compute per step in WSL2; the person time is mainly writing the tracker.
- **Evidence.** S04, S05; electron-flow theme of the lit review (`electron_flow_arrows.md`).

## ADR-05 Density representation and fitting

- **Context.** Proposal §2.1 and O4. The density theme of the lit review confirmed and sharpened the planning concerns (CL06, CL07):
  - **Initialization.** Analytic initialization is exact only for s-type primitives, and their products are *isotropic*, not anisotropic.
    - With p/d functions, products are polynomial × Gaussian: Hermite terms that change sign.
    - Contraction coefficients and off-diagonal density-matrix elements can be negative.
    - For the Diels–Alder TS in def2-SVP, the exact expansion has 7,503 Gaussian envelopes carrying 30,240 Hermite terms.
    - A finite non-negative mixture can only *approximate* the density, though arbitrarily well.
  - **Signed fields.** Deformation and difference densities are signed.
    - Subtracting two splat sets fails under alpha blending: compositing is nonlinear, and a negative α amplifies light instead of absorbing it.
    - Fit noise swamps the small difference. In a toy test, 0.7% per-frame L1 error became a 30% error in the frame difference with warm starts, and 75% with independent fits.
  - **Comoving frame.** A same-grid difference between frames mostly shows atoms moving. Lander et al. (Mol. Phys. 2023) showed this on identity SN2 and Diels–Alder, our two target reactions. The difference must be taken in a comoving frame.
  - **Metric.** "Electron-count error < 1%" is weak:
    - it is exact after renormalization;
    - errors of opposite sign cancel;
    - core electrons dominate it;
    - difference fields meet it trivially.
- **Lean.**
  - **Density.** PySCF single points on xTB geometries; the level is fixed in S06. Fit the *valence* density.
  - **Initialization.** One splat per localized bonding orbital (IBOs from `pyscf.lo.ibo`), matched to the orbital's centroid and second moments, then split into a few children. Alternatives: promolecule placement, or density-weighted EM/k-means as in gmconvert.
  - **Fit.**
    - Normalized splats, so the stored weight is the electron count.
    - Non-negative weights: softplus, or NNLS / KL multiplicative updates.
    - Means and Cholesky-factor covariances.
    - Loss: log-space, 1/ρ-weighted, or generalized KL.
    - Samples: a Becke grid, plus uniform box points, plus points near the displayed isovalues.
    - Densify where the residual is large; merge or prune with KL-based mixture reduction (Runnalls).
    - Optimizer: Adam on the GPU.
  - **Time.**
    - Splat identities are fixed across all frames, with warm starts.
    - Splats move with the atoms using Hirshfeld weights (the remapping of Lander et al. 2023), with a temporal regularizer. This follows Dynamic 3D Gaussians and SC-GS.
    - The client interpolates splat parameters linearly between keyframes.
  - **Signed fields.** Compute the deformation field and the comoving difference field exactly on the grid. Split each into positive and negative parts, and fit each part with non-negative splats. Render them as two colored media or as ± isosurfaces.
  - **Rendering.**
    - Use EWA-consistent physical opacity with the closed-form per-ray integral, instead of 3DGS's free opacity.
    - A single-color emission–absorption cloud is order-independent and needs no sorting. Two-color layers need a CPU sort (cheap at ≤ 10⁴ splats) or an order-independent approximation.
    - About 10³ splats per frame suffice. The bottleneck is fill rate (overdraw at close range), not splat count. On-device evidence: SqueezeMe renders ~180k Gaussians at 72 fps on Quest 3.
    - The first lever is rendering the density layer at half resolution.
    - Under ADR-02 option B, a small custom three.js instanced-quad shader may fit better than a general splat library, because we need physical opacity and two media rather than radiance-field splats.
  - **Metrics** (replacing the bare count criterion, O4):
    - relative L1 error normalized by the valence electron count;
    - isosurface distance at the displayed isovalues;
    - image error against a ray-marched reference;
    - difference-field error;
    - the raw electron count before and after normalization — the proposal's < 1% target, reported but not sufficient on its own.
  - **Data.** About 48–88 KB per frame per field, so 150 frames take a few MB in binary.
  - **Fallback.** ± isosurfaces (marching cubes) of the same fields.
- **Outcome (S06, 14 Dec): the fallback, for the deformation field.**
  - `orgoxr density` computes Δρ at keyframes (B3LYP/def2-SVP, PCM, against B3LYP free atoms) and stores it on grids beside the package.
  - The client draws its ± isosurfaces and fades between keyframes.
  - Fixed isotropic splats fitted by NNLS left relative L1 errors of about 0.5 on Δρ⁺ and 0.97 on Δρ⁻ on SN2. The splats would need free positions and covariances, and the environment has no PyTorch. The splats are not built, and O4 is reported as partly met (FR-D04).
  - Details in [spike S06](../build/spikes/s06-density.md).
- **Outcome (16 Dec): splats for the total density, isosurfaces for the signed fields.** O4's three views are built for SN2 and Diels–Alder.
  - **Total valence density: splats, as in the lean.** Anisotropic, non-negative weights, started from the IBOs' centroids and second moments, fitted with Adam on the generalized KL divergence, each keyframe warm-started from the one before. JAX on one CPU thread does it in about 40 s per keyframe; PyTorch and the GPU are not needed. Drawn as a one-colour emission–absorption cloud with the closed-form integral along each ray, so nothing is sorted.
  - **Deformation and change: ± isosurfaces, as triangle meshes made by the pipeline on the field itself** (`orgoxr.surfaces`; the client's marching cubes on stored grids, of 14 Dec, looked faceted and cost the headset time). The change is taken in a comoving frame: the first frame's density, shared out by Hirshfeld weights, travels with the atoms as in Lander et al. and also turns with their bonds.
  - Not done from the lean: the Hirshfeld remapping and temporal regularizer of the splats (a splat simply moves with one atom), splats for the signed fields, and the image error against a ray-marched reference (the error of the density summed along a line of sight takes its place).
  - Fidelity: [density-fidelity.md](../build/density-fidelity.md). The frame rate on the Quest is not measured.
- **Evidence.** S06, S08; density theme of the lit review (`density_gaussians.md`). The toy PyTorch fitter is kept in [`../lit-review/assets/gmm_toy.py`](../lit-review/assets/gmm_toy.py), with its results.

## ADR-06 Lesson package format

- **Context.** This is the contract between E's pipeline and K's clients (master plan §11). It must be compact, streamable and versioned.
- **Lean.**
  - One folder per lesson containing:
    - `manifest.json`, validated by a JSON Schema and versioned with semver;
    - binary little-endian buffers: positions float32, bond orders float16, splats packed;
    - optional glTF meshes for isosurfaces;
    - 2D depictions as JSON coordinates.
  - Rules:
    - Atom order is fixed by atom-map number across all steps.
    - Units: Å and kcal/mol (relative).
    - Only additive changes after v1.

Illustrative manifest (`jsonc`, not normative):

```jsonc
{
  "schema": "orgoxr.lesson/1.0.0",
  "id": "r1-sn2-2-bromobutane-hydroxide",
  "module": "R1",
  "title": "SN2: (S)-2-bromobutane + hydroxide",
  "provenance": { "compiler": "0.1.0", "method": "GFN2-xTB/ALPB(water)", "inputs_sha256": "…", "qualitative_energies": true },
  "atoms": [ { "index": 0, "element": "C", "map": 1 } ],
  "intermediates": [
    { "id": "I0", "smiles": "…", "formal_charges": [], "lone_pairs": [], "cip": { "2": "S" } },
    { "id": "I1", "smiles": "…", "cip": { "2": "R" } }
  ],
  "steps": [
    {
      "id": "s1", "from": "I0", "to": "I1",
      "kind": "irc",                      // irc | scan | summary
      "qualitative": false,
      "frames": { "count": 150, "positions": "s1/positions.f32" },
      "energy_kcal": "s1/energy.f32",
      "ts_frame": 74,
      "bond_orders": { "pairs": [[0, 1]], "values": "s1/wbo.f16" },
      "arrows": [
        { "id": "a1", "from": { "lone_pair": 5 }, "to": { "atom": 1 }, "window": [52, 96] },
        { "id": "a2", "from": { "bond": [1, 2] }, "to": { "atom": 2 }, "window": [48, 101] }
      ],
      "density": { "keyframes": [0, 5, 10], "splats": "s1/splats.bin", "views": ["total", "deformation", "difference"] }
    }
  ],
  "depiction_2d": { "I0": "depict/I0.json", "I1": "depict/I1.json" },
  "exercises": [ { "id": "e1", "type": "EX-R1-APPROACH", "params": {}, "answer": {} } ]
}
```

Illustrative reaction definition (YAML):

```yaml
id: r1-sn2-2-bromobutane-hydroxide
module: R1
source: "CHEM 206 textbook, SN2 section (to be filled in at T1.1.3)"
solvent: water            # implicit solvent model
charge: -1
multiplicity: 1
intermediates:            # stereo descriptors are re-checked by RDKit's CIP labeler at build time
  I0: "[CH3:1][C@H:2]([Br:3])[CH2:4][CH3:5].[OH-:6]"    # (S)-2-bromobutane + hydroxide
  I1: "[CH3:1][C@@H:2]([OH:6])[CH2:4][CH3:5].[Br-:3]"   # (R)-butan-2-ol + bromide
steps:
  - from: I0
    to: I1
    kind: irc
    hints: { forming: [[6, 2]], breaking: [[2, 3]], collinear: [6, 2, 3] }
exercises: [EX-R1-APPROACH, EX-R1-ARROWS, EX-R1-PRODUCT, EX-R1-PROFILE]
```

Hydrogens that move (proton transfers, hydride shifts) must carry their own atom-map numbers.

- **Package v1 draft (29 Oct).** `schema/lesson.schema.json` is at `1.0.0-draft.2`, and the SN2 package in `client/tests/fixtures/r1-sn2/` is a real build of it ([01-architecture.md §3](../build/01-architecture.md#3-lesson-package-v1)). It differs from the sketch above in five ways:
  - one `lesson.bin` with byte offsets, instead of a file per array;
  - arrows are timed by the progress of an anchor bond, not by frame windows (ADR-04);
  - `t` is playback time in seconds at 1× speed;
  - charges, lone pairs and CIP labels are per-atom arrays;
  - a step's bonds are those of its two intermediates, with their Lewis orders at both ends.

  K reviews it from the client side; it freezes as 1.0.0 at G1.

## ADR-07 Repository and workflow

- **Lean.**
  - One GitHub monorepo, with the layout in [08-dev-environment.md](08-dev-environment.md#5-repository-layout).
  - Git LFS for Unity binaries and built packages.
  - GitHub Actions for:
    - Python tests (pipeline, validators);
    - schema validation of every package;
    - TypeScript tests;
    - the golden-vector parity suite.
  - Unity tests run locally at first; CI later if time allows.
  - Branch protection on `main`: one approving review from the other member, CI green.
  - Conventional Commits. The PR template includes an AI-assistance checkbox and a log entry in `docs/ai-usage.md`.
- **Why.** It meets the proposal's AI-policy commitment (every AI-generated change reviewed and tested before merge) and keeps the contracts in one place.

## ADR-08 Validator parity

- **Lean.**
  - Validators are thin, pure functions over geometry and answer keys.
  - The compiler precomputes answer keys and tolerances into the package.
  - A shared `validators/vectors/*.json` suite of golden test cases runs against the Python reference and the client implementation: TypeScript (vitest) under ADR-02 option B, C# (Unity Test Framework) under option C.
  - A failing vector blocks merge.
  - Under ADR-02 option B or C only one client implementation is needed, but the Python reference and the vectors stay.
- **Evidence.** S10.

## ADR-09 Usability study design

- **Lean.** Details are in [09-evaluation-plan.md §3](09-evaluation-plan.md#3-usability-study).
  - **Design.** Within-subjects: Quest passthrough vs desktop. Full counterbalancing of platform order × exercise set gives 4 sequences × 3 participants (n = 12; up to 15). No concurrent think-aloud during timed tasks.
  - **Measures.**
    - SUS after each block (SUS-TR or English).
    - 16-item SSQ (Turkish version) at baseline and after each block, scored as SSQ and VRSQ.
    - FMS during headset use, which drives the stopping rule.
    - Telemetry: completion, time and hints.
    - A short interview.
    - A 5-item pre/post quiz, reported descriptively only.
  - **Dropped instruments.** Presence (not validated for mixed reality) and spatial-ability tests (time cost, no validated Turkish versions). Raw NASA-TLX is optional.
  - **Analysis.**
    - SUS mean with 95% CI (about ± 11 at n = 12).
    - Adjusted-Wald CIs for completion; geometric means for time.
    - Rule-of-three upper bound for stops.
    - No superiority, learning, safety or generalization claims.
  - **Session.** ≈ 65 min, ≤ 20 min in the headset.
  - **Eligibility.** Exclusions follow Meta's Quest 3 warnings, recorded as yes/no only.
  - **Ethics.** IRB3 through the CHR. Fast-track submission by Wed 28 Oct (CH01). Separate KVKK information notice and explicit-consent texts. Institutional storage only.
- **Evidence.** Evaluation theme of the lit review (`evaluation_ethics_logistics.md`); S11.

## ADR-10 Reaction scope and conventions

- **Lean.** Eight modules as listed in the [reaction catalog](06-reaction-catalog.md):
  - Substrates are chosen to stay small (≤ ~26 atoms).
  - Arrow and stereo conventions follow the CHEM 206/207 textbook.
  - Steps that are not computed (e.g., hydroboration's oxidation) appear as *summary* steps: arrows and structures, no path, clearly labeled. Built (16 Dec): the motion between the structures is interpolated, and a summary step has no energies in the package. Bromine addition is made of two.
  - Proton transfers to and from solvent are scans with explicit water if S03 shows that works; otherwise they are summary steps.
- **Decided with** the CHEM 206/207 instructor (S12).

## ADR-11 Documentation language and location

- **Lean.** Repository documents are in English (course deliverables and reports are in English). Team conversation can be in Turkish. Planning and research documents live in `docs/`; design documents in `docs/design/`; weekly status notes in `docs/status/`.

## ADR-12 Exercise type

- **Lean.** An exercise type is a unique combination of template, topic and validator configuration, with at least one authored instance that passes its golden vectors. Variants are generated instances of a type. O3 counts types; the catalog is in [07-exercise-catalog.md](07-exercise-catalog.md).
