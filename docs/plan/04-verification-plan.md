# Verification plan ("sağlama")

Part of the [master plan](00-master-plan.md). Every technical or empirical claim in the proposal is treated as a hypothesis. A claim is checked one of two ways:

- **on paper**: against the literature (theme notes in [`../lit-review/`](../lit-review/));
- **in practice**: by a time-boxed spike that ends in pass or fail and feeds a decision in the [decision log](05-decisions.md).

## 1. Claims ledger

Status values:

- **Open**: not checked yet.
- **Holds**: confirmed.
- **Holds with changes**: true, but the plan must change how we use or state it.
- **Refuted**: false.
- **Spike**: can only be settled by building it.

| ID | Claim (proposal section) | Checked by | Status | Finding / consequence |
|---|---|---|---|---|
| CL01 | GFN2-xTB with autodE or pysisyphus computes a reaction path for a typical textbook reaction "in minutes on a laptop" (§1.3) | Lit: reaction-path tooling; S02, S03 | Holds with changes | autodE cannot do TS search or IRC with xTB alone: it needs ORCA, Gaussian, NWChem or QChem, and it has no IRC. pysisyphus works but is unmaintained. Use ASE + tblite + Sella with pysisyphus as fallback (ADR-03). **Measured in S02:** SN2 takes 13 s from complexes to an IRC with bond orders on every point, well under the 5–30 min estimate ([S02](../build/spikes/s02-sn2.md)) |
| CL02 | Steps with no clean TS in implicit solvent (e.g., SN1 ionization) can be handled with constrained scans and labeled qualitative (§2.1) | Lit: reaction-path tooling; S03 | Holds with changes | Standard practice, optionally with a few explicit waters. But "an IRC that connects reactant and product" for all 8 reactions (O1) is impossible for SN1 ionization, carbocation capture and proton transfers. The criterion applies to saddle-point steps only; the rest are labeled scans. Br₂ addition may need a second Br₂ to find a TS |
| CL03 | Wiberg bond orders can be computed on every frame (~150 per step) (§2.1) | Lit: reaction-path tooling; S02 | Holds | xtb writes a `wbo` file by default, and tblite's Python API returns bond orders in-process. pysisyphus does not read them. The 150 frames come from resampling, because IRC point counts vary. **Measured in S02:** 436 single points for SN2 (16 atoms) take 1.5 s, and the C–O and C–Br orders change monotonically |
| CL04 | Curved arrows can be derived from bond-electron table differences between consecutive intermediates, with each arrow moving one pair (§2.1) | Lit: electron flow; S04 | Holds with changes | Unique for linear electron flow. Cyclic steps have exactly two sets: equivalent mirror images for Diels–Alder, but for hydroboration only the textbook set is chemically right, so a prior or an IBO check is needed. Bromonium formation has symmetric alternatives. The arrows come from the *definition*, and quantum chemistry gives only their timing; the report must say so (ADR-04) |
| CL05 | Show an arrow where the bond order crosses 0.5 (§2.1) | Lit: electron flow; S05 | Refuted | Fails for π bonds (2 → 1 never crosses 0.5), for polar σ bonds that start well below 1, and for non-integer starting values. Use normalized progress with the actual IRC-endpoint values, and show arrows over the TS region (CH07, ADR-04) |
| CL06 | "A product of two Gaussian functions is again a Gaussian, so the density can be initialized analytically from the basis functions" (§2.1) | Lit: density; S06 | Refuted as stated | Exact only for s-type primitives, whose products are isotropic, not anisotropic. p/d products are polynomial × Gaussian (sign-changing Hermite terms), and contraction coefficients and density-matrix elements can be negative. The Diels–Alder TS in def2-SVP has 7,503 envelopes and 30,240 Hermite terms. A non-negative mixture approximates the density arbitrarily well, but that is not an analytic initialization. Use IBO-based or promolecule initialization (CH08, ADR-05) |
| CL07 | The closed-form integral of each splat lets us check that the electron count is conserved (§2.1, O4 < 1%) | Lit: density; S06 | Holds with changes | The integral is closed-form and catches unconstrained mass. As a fidelity metric it is weak: exact after renormalization, cancelling errors, dominated by core electrons, trivially met by difference fields. In a toy fit, 10.8% L1 error came with only −0.77% count error. O4 now uses L1 and isosurface-distance metrics plus the raw count (CH08) |
| CL08 | Splats render in real time on the standalone headset (§2.1, risk "Low") | Lit: XR platform, density; S08 | Plausible, to measure | SqueezeMe renders ~180k Gaussians at 72 fps on Quest 3, and Spark's guidance is ≤ 1M splats in WebXR. We need ~10³ per frame, so count is not the bottleneck; overdraw at close range is (estimated 1.3–1.9 G fragments/s at full resolution). S08 tests fill rate, not count |
| CL09 | 3D Gaussian splatting made real-time rendering of large sets of anisotropic Gaussians practical on consumer hardware (§1.3, ref [14]) | Lit: density | Holds | True, and shown on Quest 3 too (SqueezeMe). For an absorbing density cloud, EWA-consistent physical opacity fits better than 3DGS's free opacity. [14] lacks its DOI (10.1145/3592433) and page range. No prior 3DGS work on molecular orbitals or electron densities was found |
| CL10 | Quest 3 hand tracking is reliable enough for grabbing, rotating and pinch-dragging arrows (§1.3, §2.1) | Lit: XR platform; S09 | Holds with changes | Meta's minimum hand-target size is ~22 mm at arm's length. The best fingertip-accuracy figure found is ~1.1 cm, measured on Quest 2; no Quest 3 study exists. Our 1–2 cm targets need enlarged colliders, snapping, a scalable molecule, commit on release, and controllers always available. S09 measures it |
| CL11 | No controlled study of learning reaction mechanisms in XR exists; published XR work in organic chemistry focuses on stereochemistry (§1.3) | Lit: XR in chemistry education | Refuted as written | Counter-examples: Elford, Lancaster & Jones 2023, a randomized handheld-AR mechanism study with no difference vs 2D; and Keller, Rumann & Habig 2021, a comparative AR study measuring cognitive load. The narrower claim still holds: no controlled *head-mounted* XR study of mechanism learning (CH16) |
| CL12 | Manipulating a model and getting feedback improves spatial-task performance in chemistry; passive viewing adds little (§1.1, refs [4], [5]) | Lit: chemistry education | Holds with changes | Strong evidence, but for *translating between diagrams* (Stull, Hegarty et al.). The active ingredient is checking one's own drawing against a model; verbal feedback alone did not help. Virtual and concrete models work equally well, and how natural the input mapping is did not matter. Enacting beats watching (Stull et al. 2018). [5] is mis-cited here: it compares a headset with a desktop, not manipulating with viewing. [4] is cited for a spatial-ability correlation that its abstract does not report |
| CL13 | Immersive VR shows a moderate overall benefit [9]; adding a headset can raise presence while lowering learning [5]; AR has no reliable advantage over 2D for stereochemistry [6] (§1.3) | Lit: XR in chemistry education, chemistry education | Holds with changes | Coban et al. 2022 themselves call the effect "small" (g = 0.38): 0.31 in higher education, and only 0.30 against computer-based instruction. [5] is correct: presence up, learning down. [6] found an interaction between sex and representation type, not a simple null. So "no reliable advantage" should become "mixed, moderated by learner characteristics"; the direction in the published paper is unconfirmed |
| CL14 | Deriving curved arrows from first-principles calculations has been demonstrated [15] (§1.3) | Lit: electron flow | Holds | [15] is correct (doi:10.1002/anie.201410637); the official title has an em dash. Its method, IBO tracking along the IRC, differs from ours. Also cite Knizia 2013 (the IBO method) and Klein & Knizia 2018 (the tracking protocol). ChemTube3D already publishes IBO teaching animations |
| CL15 | All software is free or open source (Unity Personal, Meta XR SDK, RDKit BSD, xTB LGPL, PySCF Apache 2.0, autodE MIT, three.js MIT) (§3) | Lit: reaction-path tooling, XR platform | Holds with changes | pysisyphus is GPL-3.0 and unmaintained. Sella is LGPL-3.0. geomeTRIC's licence has a no-AI-training clause. ORCA, which autodE would need, is proprietary. The Meta XR SDK is free but not open source and may not be redistributed. Under ADR-02 option B the client stack is MIT throughout |
| CL16 | SUS ≥ 68 is a meaningful usability target (§2.3) | Lit: evaluation | Holds with changes | 68 is Sauro's cross-study average (the 50th percentile), not a pass mark. At n = 12 the 95% CI is about ± 11 points, so the target is a point estimate reported with its CI and grade. A Turkish SUS-TR exists (Demirkol & Şeneler 2018); its psychometrics are unverified |
| CL17 | Ethics approval is obtainable before W7 when submitted in W3 (§2.5) | Lit: evaluation and Koç logistics; S11 | Refuted | IRB3's remaining 2026 meetings are 6 Nov (deadline 29 Oct) and 4 Dec (deadline 26 Nov). A W3 submission reaches only 4 Dec, and any revision then lands in January. There is no retroactive approval, and pilots need it too. Fast-tracked to Wed 28 Oct (CH01) |
| CL18 | A 10–15 student study in W8–W10 is feasible (§2.3) | Lit: evaluation and Koç logistics (academic calendar) | Holds with changes | Classes run until 8 Jan (+ 9–10 Jan) and finals are 11–22 Jan, so W8–W9 (14–27 Dec) are teaching weeks with students on campus. 1 Jan is the only holiday in the window. Recruitment may not use class time. Feasible only if approval arrives by 4 Dec |
| CL19 | Running on a Windows laptop with no cloud is sufficient for the pipeline (§3) | S01; lit: reaction-path tooling | Holds with changes | PySCF's install docs say it is not supported natively on Windows and WSL is required, so the pipeline runs in WSL2 (CH11). Total compute is estimated at a few CPU-hours for all modules |
| CL20 | No network connection or computation is needed during a session (§2.1) | Architecture | Holds | All content is precomputed into packages |

## 2. Spikes

Each spike has a question, a method, pass criteria, a time box and an owner. A spike that hits its time box without passing stops, and its result counts as a fail.

### S01 — Pipeline toolchain smoke test (E, W1, 0.5 FD, T2.0)
- **Question.** Does the pipeline stack install and run in WSL2 on E's laptop?
- **Method.** Install WSL2 Ubuntu and a conda-forge environment with RDKit, xtb, tblite, ASE, Sella, pysisyphus and PySCF. Install PyTorch with CUDA for later splat fitting. Run:
  - an xtb single point on water with ALPB(water), and the same through tblite's Python API, to check that ALPB is available there;
  - an RDKit parse, `AddHs` and embedding of an atom-mapped SMILES that contains a mapped explicit hydrogen — the maps must survive;
  - PySCF HF/STO-3G on water;
  - `torch.cuda.is_available()`.
- **Pass.** All four succeed. The environment file and versions are committed.
- **Feeds.** ADR-01.

### S02 — SN2 transition state and IRC (E, W1–W2, 1.5 FD, T2.2.1)
- **Question.** Can we find the SN2 TS and a clean IRC with GFN2-xTB in implicit water on the laptop, and get per-frame bond orders?
- **Method.**
  - System: (S)-2-bromobutane + HO⁻, ALPB(water).
  - TS guess from constrained O–C and C–Br distances with collinear O–C–Br.
  - Run two engines side by side (ADR-03):
    - (b) ASE + tblite → Sella TS → Sella IRC;
    - (a) pysisyphus: growing string → TS with exact xtb Hessians → IRC.
  - Frequency check; IRC in both directions; resample to ~150 frames by arc length; Wiberg bond orders per frame from tblite or the xtb `wbo` file. Record wall times.
- **Pass.**
  - Exactly one imaginary frequency, and its mode is the O–C–Br antisymmetric motion.
  - The IRC endpoints have the expected bond graphs.
  - C–O and C–Br bond orders change monotonically.
  - Total wall time ≤ 60 min.
- **If it fails.** Try the other engine. Check charge and multiplicity. Try a different solvent model.
- **Feeds.** ADR-03, D2.1.

### S03 — Hard-step probe (E, W3, 0.5 FD, start of T2.2.4)
- **Question.** Which hard steps give a TS, which need a constrained scan, and which fail?
- **Method.** One attempt each, with a fixed time box:
  - SN1 ionization of t-BuBr in water;
  - bromonium formation from Br₂ + cyclopentene in CH₂Cl₂;
  - a proton transfer to a solvent water (epoxide or carbonyl module).
- **Pass.** Each step is classified as TS, scan or summary, and the result is written into the [reaction catalog](06-reaction-catalog.md).
- **Feeds.** Reaction catalog, R03.

### S04 — Arrows from bond-electron matrices (E, W1–W4, part of T2.3.2)
- **Question.** Does a bond-electron (BE) matrix difference reproduce textbook arrows?
- **Method.**
  - Build BE matrices from the atom-mapped SMILES of consecutive intermediates: bond orders off the diagonal, lone-pair electrons from formal charge and valence on the diagonal.
  - Compute R = E − B.
  - Decompose R into electron-pair moves and chain them.
  - Test on five steps: SN2, E2, Diels–Alder, cyanide addition to acetaldehyde, Br₂ step 1.
- **Pass.** At least four of the five match the textbook arrows. Ambiguous ones (Diels–Alder direction, bromonium) are flagged, not guessed.
- **Feeds.** ADR-04.

### S05 — Arrow timing rule (E, W4, 0.25 FD, T2.3.3)
- **Question.** Does the midpoint rule place arrows sensibly along the IRC?
- **Method.** On the SN2 IRC and one π step (Diels–Alder or hydroboration), plot each changing bond order. Mark where it crosses the midpoint between its start and end values. Compare the arrow windows with the TS frame.
- **Pass.** Every arrow window overlaps the TS region, and no window is empty.
- **Feeds.** ADR-04.

### S06 — Density as Gaussian splats (E, W3–W4, 1.5 FD, T5.0)
- **Question.** Can a few thousand anisotropic Gaussians represent the valence density of an SN2 frame accurately enough, fast enough?
- **Method.**
  - Compute the PySCF valence density (level set in ADR-05) on three frames: reactant, TS and product.
  - Sample from a Becke grid, uniform box points and points near the displayed isovalues.
  - Fit N = 250, 1,000 and 4,000 normalized Gaussians with non-negative weights. Compare IBO-based initialization (one splat per localized orbital, then split) with promolecule initialization.
  - Compute the deformation field on the grid, split it into positive and negative parts, and fit each with its own set.
  - Compute one frame difference in a comoving frame (Hirshfeld remap) and fit it the same way.
  - Report:
    - relative L1 error normalized by the valence electron count;
    - isosurface distance at the displayed isovalues;
    - raw electron count before and after normalization;
    - fit time on the RTX 5060.
  - Start from the toy PyTorch fitter in [`../lit-review/assets/gmm_toy.py`](../lit-review/assets/gmm_toy.py).
- **Pass.**
  - L1 error and isosurface distance below the thresholds proposed for G2, at an N that S08 renders at ≥ 72 fps.
  - ≤ 5 min per frame.
  - The deformation and difference pictures show the forming and breaking bonds, not just moving atoms.
- **Feeds.** G2, ADR-05.

### S07 — Unity fallback check, conditional (K, W2, 0.5 FD reserve)
- **When.** Only if S09 looks at risk by Wed 4 Nov. Otherwise the time becomes buffer.
- **Question.** Does option C work on our headset, so that the fallback is real?
- **Method.** Unity 6.3 LTS (≥ 6000.3.3f1) + Meta XR SDK v207 with the OpenXR plugin:
  - a passthrough scene with a 30-atom ball-and-stick molecule;
  - hand grab;
  - OVR Metrics for 60 s.
- **Pass.**
  - ≥ 72 fps with p95 frame time ≤ 13.9 ms.
  - Build-and-deploy loop ≤ 5 min.
- **Feeds.** ADR-02.

### S08 — Splat rendering on Quest 3 (K, W3–W4, 1.5 FD, T5.5)
- **Question.** Can Quest 3 render a close-up density cloud in passthrough at ≥ 72 fps next to the molecule? The density theme shows that the limit is fill rate (overdraw), not splat count; about 10³ splats per frame suffice.
- **Method.**
  - Render 1k, 5k and 20k synthetic splats that fill most of the view at 30–50 cm.
  - Two modes: a single-color emission–absorption cloud (order-independent, no sort) and two-color ± layers (CPU sort).
  - Test the density layer at full and at half resolution, in the client stack chosen by ADR-02.
  - Measure frame time with OVR Metrics.
- **Pass.** ≥ 72 fps at 5k view-filling splats, in at least one mode, at full or half resolution.
- **Feeds.** G2, ADR-05, R06.

### S09 — WebXR client spike, primary (K, W1–W2, 1.75 FD, T3.1.2)
- **Question.** Can one three.js/WebXR app serve the Quest (immersive-ar passthrough) and the desktop browser well enough to replace two clients (ADR-02 option B)?
- **Method.** In Quest Browser with passthrough:
  - a 30-atom ball-and-stick molecule plus 50k animated splats (Spark, or a minimal instanced shader);
  - hand grab and rotate (Meta Immersive Web SDK, or our own);
  - pinch-drag between two 1.5 cm targets 5 cm apart, with enlarged colliders and snapping;
  - desk placement (hit test or planes);
  - Touch-controller fallback with haptics;
  - OVR Metrics for 60 s;
  - the same page on desktop with mouse controls;
  - then the raw SN2 frames from S02 (M2.1).
- **Pass (go for option B).**
  - ≥ 72 fps with p95 frame time ≤ 13.9 ms.
  - ≥ 9 of 10 pinch-drags hit the target for both team members.
  - Desk placement works.
  - Controller fallback works.
  - If only the splats fail, B still goes, with fewer splats or isosurfaces.
- **Fail → option C.** Interaction or base performance fails.
- **Decide by** Wed 4 Nov, so that S07 can run in W2 if needed.
- **Feeds.** ADR-02, R05.

### S10 — Validator parity (E, W4, 0.5 FD, T4.1.1)
- **Question.** Do the same validator inputs give the same verdicts in Python, C# and TypeScript?
- **Method.** Write golden vectors for VAL-DIHEDRAL and VAL-ARROW and run them in all three languages in CI.
- **Pass.** Identical verdicts, with floating-point tolerances documented.
- **Feeds.** ADR-08.

### S11 — Ethics route and deadline (K, Mon 26 Oct, 0.25 FD, T1.2.1)
- **Already known** from the lit review:
  - CHR pre-screening → IRB3;
  - e-mail plus a wet-signed hard copy;
  - IRB3 meetings 6 Nov (deadline 29 Oct) and 4 Dec (deadline 26 Nov);
  - no retroactive approval;
  - the required documents (see the [evaluation plan §2](09-evaluation-plan.md#2-ethics-review-fast-track)).
- **Still to confirm.**
  - Level II (expedited, rolling) or Level III (meeting)?
  - Is the deadline effectively Wed 28 Oct before 13:00?
  - Can the hard copy follow on Fri 30 Oct?
  - IRB2 or IRB3?
  - Which CITI modules are needed?
- **Method.** E-mail to chr@ku.edu.tr on Monday morning (draft in the evaluation plan §5); the advisor in cc.
- **Pass.** Answers by Tue 27 Oct, early enough to submit on Wed 28 Oct.
- **Feeds.** R01, CH01, schedule.

### S12 — Instructor alignment (E + K, W1–W2, part of T1.1.3)
- **Question.** Does the CHEM 206/207 instructor agree with the reaction list, substrates, arrow conventions and summary-step policy, and can they review in W6?
- **Method.** A 30-minute meeting with the [reaction catalog](06-reaction-catalog.md) as a one-page handout.
- **Pass.** Signed-off list and a booked W6 review slot.
- **Feeds.** ADR-10, D1.1, R10.

## 3. Literature checks

Seven themes run in parallel; their notes are in [`../lit-review/`](../lit-review/). Each theme also verifies the proposal references that fall under it. When the notes are in, this ledger is updated, and every claim whose status changes produces a plan change (master plan §4) or a new decision.

## 4. Gates

### G0 — Sun 1 Nov: plan accepted, environment works
- [ ] Plan v1 reviewed by E and K. Q1, Q2 and Q8 answered; Q3–Q7 under way.
- [x] S01 passes ([report](../build/spikes/s01-environment.md), 26 Oct).
- [x] S02: SN2 TS found ([report](../build/spikes/s02-sn2.md), 26 Oct).
- [ ] S09: WebXR passthrough page with a molecule on the Quest at ≥ 72 fps, with first interaction results.
- [x] Schema v0 drafted (T1.3.1, 26 Oct); the v1 draft followed on 29 Oct ([architecture §3](../build/01-architecture.md#3-lesson-package-v1)).
- [ ] **Ethics application submitted by Wed 28 Oct before 13:00** (D1.3), or the CHR has confirmed rolling Level II review and a submission date (S11).
- [ ] Instructor contacted (S12 under way).
- [ ] Repository created and docs moved in (T1.4.1).

### G1 — Sun 8 Nov: vertical slice and scope freeze
- [ ] D2.1: the SN2 package validates against schema v1.
- [ ] M2.1: SN2 frames play on the Quest.
- [ ] D1.1: requirements and reaction list signed off by the instructor, possibly with listed changes.
- [ ] D1.2: repository, web page and workspace live.
- [ ] IRB3 outcome of the 6 Nov meeting known (approved, or revisions planned for the 26 Nov resubmission).
- [ ] ADR-02, -03, -06, -08, -09, -10 and -12 decided.
- [ ] Velocity for W1–W2 ≥ 0.8, or the plan is re-cut.
- [ ] Each member has built and run the other half once (R15).

### G2 — Sun 22 Nov: density go/no-go
- [ ] **Go** if S06 and S08 pass with a common splat budget N.
- [ ] **No-go**: switch O4 to isosurfaces (T3.2.5) and record O4 as partially met.
- [ ] S03 classification written into the reaction catalog.
- [ ] Golden vectors v1 (T4.1.1).

### G3 — Sun 6 Dec: content complete
- [ ] M2.2: 8/8 modules compiled. Instructor review done; arrow agreement computed.
- [ ] ≥ 10 exercise types end to end on the Quest.
- [ ] Ethics approval received (4 Dec at the latest).
- [ ] Mid-demo held; feedback logged as issues.
- [ ] Recruitment announcement sent.

### G4 — Sun 13 Dec: study build freeze
- [ ] Study build (Quest + web subset) frozen and tagged.
- [ ] Parity suite green for every study exercise type.
- [ ] Every study lesson ≥ 72 fps on the device.
- [ ] ≥ 2 pilots done; protocol final.
- [ ] ≥ 12 participants booked.

### G5 — demo day (week of 21 Dec)
- [ ] D3.3 release candidate.
- [ ] Density visible on the device for SN2, and for Diels–Alder unless G2 was a no-go.
- [ ] D6.1 poster draft.
- [ ] Demo script for the four proposal scenarios rehearsed twice.
