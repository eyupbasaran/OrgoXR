# Reaction animation: from IRC/scan frames to smooth, honest 3D motion and electron-flow cues

*OrgoXR build research, checked 25–26 Oct 2026. This note extends `electron_flow_arrows.md` §4 and §9 (arrow timing from normalized bond-order progress, p) and `reaction_path_tooling.md` §10, without repeating them.*

**Labels:** **[doc]** documented default or API; **[sugg.]** my starting value, not from the literature (tune by eye); **(snippet)** seen only in a search summary; **(title-level)** only metadata checked.

## 1. Path post-processing

**Recommendation**
- **Assemble.** pysisyphus `finished_irc.trj` runs far-forward → TS → far-backward, with `ts_index` in `finished_irc_data.h5` ([source](https://github.com/eljost/pysisyphus/blob/master/pysisyphus/irc/IRC.py)) [doc]. Sella writes both directions to one trajectory [doc]: split it and reverse one branch (frame order unverified). Attach the endopt minima with short geodesic bridges, never with optimizer steps.
- **Rigid-body motion.** Use mass-weighted Kabsch, applied sequentially outward from the TS (frame k±1 onto frame k).
  - This keeps the IRC's own Eckart frame and removes only drift and optimizer rotations (inference).
  - Then add one global rotation for the view (§6) and a translation that pins the reactive centre (the SN2 carbon or the ring centroid).
  - Weighting the rotation towards the reactive centre fakes a spin, so use such weights only for translation.
  - API: `scipy.spatial.transform.Rotation.align_vectors(a, b, weights=m)`, applied after removing the mass-weighted centroids.
- **Visual arc length.** Reparametrize by Cartesian path length, weighting heavy atoms and reacting H at 1 and spectator H at 0.25 [sugg.]; mass-weighted steps make H transfers look fast and Br look slow. Keep s_IRC and E on every frame, and resample to 150 frames with the TS kept exact.
- **Smooth noise only.**
  - Filter: x′ = x + τ_k(SG(x) − x), with `savgol_filter(X, 9, 3, axis=0)`; τ = 0 at both ends and at the TS, with 5-frame ramps [sugg.].
  - Gates [sugg.]: per-atom shift ≤ 0.03 Å; no pair closer than its raw distance − 0.05 Å; tblite ΔE ≤ 0.3 kcal/mol; the TS is still the maximum. If a gate fails, halve the window.
  - A displacement-to-displacement angle above 45° flags integrator oscillation; rerun with a smaller step.
- **Geodesics interpolate; they do not smooth the IRC.** At this level of theory the IRC *is* the minimum-energy path (MEP), and a geodesic only approximates it. Use geodesics for approach/departure, bridges and sparse scans.
  - Python: `raw = redistribute(symbols, X, nimages, tol)`, then `g = Geodesic(symbols, raw, scaling, threshold=..., friction=...)`, then `g.smooth(tol=..., max_iter=...)`; the result is `g.path`.
  - CLI defaults [doc]: nimages 17, tol 0.002, maxiter 15, scaling 1.7, friction 0.01, dist-cutoff 3.
  - The README's Diels–Alder case can flip to the mirror image, so check signed volumes at stereocentres.
  - Fallback [doc]: `ase.mep.idpp_interpolate(images, fmax=0.1, steps=100)` or `NEB.interpolate(method='idpp')`.
- **Labels first.** Permute equivalent spectator H atoms (CH₃, CH₂) with `scipy.optimize.linear_sum_assignment`. Otherwise the interpolators spin the rotors [sugg.].
- **Multi-step joins.** Use one atom superset and order for the whole mechanism. After Kabsch, merge intermediates within 0.05 Å RMSD; otherwise insert a 10–20-image geodesic bridge labelled "conformational adjustment (interpolated)" [sugg.]. Align step k+1 to step k.

**Evidence**
- The Kabsch rotation satisfies the Eckart conditions: Kudin & Dymarsky 2005 ([doi](https://doi.org/10.1063/1.1929739)).
- Geodesics closely approximate MEPs: Zhu, Thompson & Martínez 2019 ([doi](https://doi.org/10.1063/1.5090303); [code](https://github.com/virtualzx-nad/geodesic-interpolate), MIT).
- IDPP: Smidstrup et al. 2014 ([doi](https://doi.org/10.1063/1.4878664)). ASE minimizes ½Σ(d−d_target)²/d⁴ ([neb.py](https://gitlab.com/ase/ase/-/blob/master/ase/mep/neb.py)).

## 2. Timing

**Recommendation**
- **Geometry is computed; time is designed.** An IRC is not a trajectory. The scrubber and energy plot use s_IRC, the warped time t_k is stored, and a "true spacing" toggle removes the warp.
- **Budget per step at 1×, about 7 s** [sugg.]: reactant hold 0.5 s, approach 1 s, reactive segment 3.5 s, departure 1 s, product hold 0.8 s. Hold intermediates 1.5 s with a label. Do not pause at the TS by default: show it in slow motion with ‡, and offer "jump to ‡" plus an optional pause.
- **Controls:** 0.25×, 0.5×, 1× and 2× speeds; R/‡/I/P keyframe steps; scrubbing.
- **Easing** only at playback boundaries: t′ = 2t² for t ≤ ½, 1 − 2(1−t)² otherwise (Dragicevic et al.).
- **Importance warp** [sugg.]: Δt_k ∝ 1 + 2r_k/max r, where r_k is the summed |ΔB| of the changing bonds. Gaussian-smooth it (σ = 8 frames), so the slow-down is at most 3× and never abrupt.
- **Loop** forward only (1 s end hold, 0.3 s cross-fade). No automatic ping-pong: reverse play with forward arrows contradicts arrow semantics. Backward scrubbing un-draws arrows.

**Evidence**
- Animations are often "too complex or too fast to be accurately perceived" (Tversky, Morrison & Bétrancourt 2002, [PDF](https://hci.stanford.edu/courses/cs448b/papers/Tversky_AnimationFacilitate_IJHCS02.pdf)).
- Dragicevic et al. 2011 (CHI; N = 12; 1 s transitions; [PDF](https://cs.au.dk/~elm/pdf/timedistort.pdf)):
  - slow-in/slow-out tracked best, though on real data it was not significantly better than adaptive slowing of complex frames;
  - the authors rank easing above slowing, and propose keeping velocity changes small (untested).
- Time-lapse playback improved understanding of a clock mechanism (Fischer, Lowe & Schwan; 2006 version on [eScholarship](https://escholarship.org/uc/item/9m22176h); 2008 article title-level).
- Learners chose slow speeds for micro-events (Meyer, Rasch & Schnotz 2010; snippet; [record](https://www.rlp-forschung.de/public/publications/58266)).
- iORA/webORA play DFT direct-dynamics trajectories rather than IRCs, with jump-to-TS and speed controls (Chen et al. 2023, [doi](https://doi.org/10.1021/acs.jchemed.2c00983)).
- Easing misrepresents chaotic molecular motion (Jantzen, McGill & Jenkinson 2024, [doi](https://doi.org/10.3389/fbinf.2024.1353807)), hence easing at boundaries only.

## 3. Spectator motion and focus mode

**Recommendation**
- **Honest cleanup:** Kabsch for drift, tapered smoothing for integrator jitter. Real rotor motion (methyl spins on the MEP) is kept but de-emphasized. An optional "simplified spectators" mode moves rotor H along a geodesic between endpoint conformations (RMS change ≤ 0.15 Å) and shows a visible badge [sugg.]. The reactive core is never edited.
- **Focus mode** [sugg.].
  - Core: atoms in bonds with |ΔB| ≥ 0.3, plus their neighbours, which keeps the SN2 inversion visible.
  - Other atoms: ~70 % desaturated, 0.8× scale, opacity ≥ 0.5. In passthrough, rely on desaturation and scale rather than transparency.
  - Hide only spectator C–H; never hide atoms that change or invert.
- **Novice default:** everything visible, spectators mildly desaturated; focus mode and a "build-up" view (core first, then context) are toggles.

**Evidence**
- Attention follows salient change (Lowe 2003, [doi](https://doi.org/10.1016/s0959-4752(02)00018-x)).
- Less important elements should be less saturated (Jantzen et al. 2024).
- Trajectory abstraction aided following events, while lens effects hindered tracing (Le Muzic et al. 2015, [TU Wien](https://www.cg.tuwien.ac.at/research/publications/2015/lemuzic_2015_timelapse)).
- Signalling helps retention strongly and transfer moderately (Schneider et al. 2018 meta-analysis; secondary summary [QIC-WD](https://qic-wd.org/node/672)).
- A pre-decomposed "composition" animation improved mental models (Lowe & Boucheix 2016; snippet; [doi](https://doi.org/10.1016/j.learninstruc.2016.06.005)).
- Counterweights:
  - implicit atoms lower novices' scores (Flynn & Featherstone 2017, [doi](https://doi.org/10.1039/c6rp00126b));
  - the most complex animation gave the most durable learning of basic concepts (Jenkinson & McGill 2012; snippet; [PMC](https://pmc.ncbi.nlm.nih.gov/articles/PMC3292069)).
- Iwasa 2015, review (abstract only, [doi](https://doi.org/10.1016/j.sbi.2015.03.015)).

## 4. Visual encodings

**Recommendation**
- **Unchanged bonds** (|ΔB| < 0.3): integer Lewis order, solid. Never driven by the Wiberg bond order (WBO), so they cannot flicker.
- **Changing bonds** [sugg.].
  - From the smoothed WBO b, draw floor(b) solid cylinders plus one dashed cylinder for the fraction f.
  - Dash duty = clamp((f − 0.1)/0.8, 0, 1); opacity ramps from 0 to 1 over f = 0.10–0.20. Because these mappings are continuous, no hysteresis is needed.
  - Use a constant radius and no colour for bond order.
  - Forming and breaking bonds share one style (the textbook TS convention), each tinted about 40 % towards its arrow's colour.
- **Charges** [sugg.].
  - At stationary points, show formal ⊕/⊖ from the bond–electron (BE) matrix.
  - During a step, show δ± from fragment-summed tblite charges ([`res.get("charges")`](https://tblite.readthedocs.io/en/latest/api/python.html); population method undocumented): nothing below 0.15, δ from 0.15 to 0.6, a full glyph above.
  - Draw a halo plus the glyph; never recolour atoms (red and blue clash with O and N).
- **Lone pairs:** only on the current electron source, as a lobe pair ~0.6 Å out (along the VSEPR direction, or towards the electrophile for a bare anion), fading as it is used. tblite's `localized-orbital-centers` might give positions (unverified).
- **TS:** a bracketed ‡ on frames within 1 kcal/mol of E_TS, plus an energy-plot marker [sugg.]. Intermediates get a hold and a label instead. Density display is off by default (see `density_gaussians.md`).
- **Risky encodings:** snapping thickness; pausing on the TS (TS/intermediate confusion); a homing approach (directed intent); per-atom charge numbers; electron particles along arrows (arrows are bookkeeping); glows or lighting.

**Evidence**
- OVITO draws fractional bonds as solid plus dashed cylinders (snippet, [manual](https://ovito.org/manual/reference/pipelines/visual_elements/bonds.html)). Jmol dashes "partial" bonds (snippet, [cookbook](https://journals.iucr.org/services/jtktcookbook.html)).
- ChemTube3D animates bond breaking and forming, charges and lone pairs, with 3D curly arrows ([press release](https://www.chemtube3d.com/pressrelease/)). It is reportedly IRC-based (snippet), and its IBO animations use IboView with JSmol ([AIBO](https://www.chemtube3d.com/aibointro/)).
- TS/intermediate confusion: Popova & Bretz 2018 ([doi](https://doi.org/10.1039/c8rp00063h)).
- Directed intent: Tasker & Dalton 2006 ([doi](https://doi.org/10.1039/b5rp90020d)).
- Attractions are local, and lighting effects do not exist at molecular scale (Jantzen et al. 2024).
- In Diels–Alder, spins move in opposite directions (Liu et al. 2018, [doi](https://doi.org/10.1038/s41467-018-03860-2)).
- Naive realism: Smallman & St. John 2005 ([doi](https://doi.org/10.1177/106480460501300303)).

## 5. Curved arrows in 3D

**Recommendation**
- **Anchors**, recomputed per frame [sugg.]: lone-pair source = atom + 0.6 Å along the lone pair; bond source = midpoint + 0.2 Å towards the bulge; forming-bond sink = 45 % of the way from source to target; lone-pair sink = 0.5 Å outside the atom, away from the breaking partner.
- **Shape** [sugg.]: cubic Bézier with chord d and L = |d|; P1 = P0 + 0.33d + h·n̂ (lone-pair source: P0 + 0.4L·û_LP); P2 = P0 + 0.67d + h·n̂; h = clamp(0.35L, 0.3, 1.0 Å).
- **Bulge direction n̂** [sugg.].
  - Try 24 rotations about d. Score each: clearance of 24 curve samples from the atom spheres (+ tube radius + 0.1 Å) + 0.5·(away from core) + 0.3·(seen in profile) − frame-to-frame change.
  - Compute it at the TS and store it in a local atom frame, so it moves with the atoms without jitter.
  - In cyclic steps (Diels–Alder, hydroboration, bromonium), all arrows bulge outward from the ring centroid with one rotation sense.
- **three.js** [sugg.]: `CubicBezierCurve3` → `TubeGeometry(curve, 48, 0.06, 8)`; a cone head (0.3 Å long, 0.15 Å radius) placed with `getPointAt(g)`/`getTangentAt(g)`; draw-on via `setDrawRange`; hidden parts in a second pass with `depthFunc = THREE.GreaterDepth` at ~30 % opacity.
- **Timing** [sugg.].
  1. Ghost the step's arrows at 20 % opacity, 0.8 s before the reactive window.
  2. Grow each arrow with g = smoothstep((p − 0.1)/0.8) of its anchor bond's progress p, with the head riding the tip.
  3. Hold 0.4 s, then fade to a 30 % trail.

  Asynchronous steps (E2) then show their arrow order automatically.
- **Colour:** one colour-blind-safe hue not used for any element (e.g. Okabe–Ito orange); numerals when there are three or more arrows; full heads only.

**Evidence**
- ChemTube3D uses 3D curly arrows (press release).
- Spreading-colour cues beat arrow cues and no cues, and cues worked when coordinated in space and time with relevant events (Boucheix & Lowe 2010; snippet; [doi](https://doi.org/10.1016/j.learninstruc.2009.02.015)). This supports growing arrows in sync with bond change.
- "Progressive path" relational cues: Boucheix et al. 2013 (title-level, [doi](https://doi.org/10.1016/j.learninstruc.2012.11.005)).
- I found no evaluation of animated 3D curved arrows.

## 6. Physical reading and default views

**Recommendation**
- **Full encounter.** IRC ends in ALPB are often loose complexes, so show separated → complex → TS → complex → separated.
  - Approach and departure: a GFN2-xTB/ALPB relaxed scan of the inter-fragment distance (ASE `FixBondLength`/`FixInternals`) out to 6–7 Å in 0.25 Å steps, densified geodesically to 30 frames [sugg.].
  - On the energy plot, label these "scan", or dashed "interpolated" if they are geodesic only.
- **Approach:** constant speed, orientation fixed from the complex; no homing.
- **Conformer:** the IRC-connected one, labelled "reactive conformer" (e.g. anti-periplanar for E2). A different global minimum is shown only in a separate, labelled dihedral-scan pre-step.
- **Default view** [sugg.].
  - Run PCA on the core-atom positions over the reactive segment.
  - Look along the smallest axis, with the largest axis horizontal and the incoming group on the left.
  - Roll to maximize the minimum projected core distance (viewpoint entropy is an alternative).
  - In MR, place the model 0.6 m ahead at eye height, motion plane facing the user, with per-step overrides in the lesson JSON.

**Evidence**
- Viewpoint entropy: Vázquez et al. 2006 (title-level, [doi](https://doi.org/10.1016/j.cag.2005.10.022)).
- Loose endpoints: `reaction_path_tooling.md` §5 and §9.
- Drawn conformation affects students' scores (Flynn & Featherstone 2017).

## 7. Practical numbers

- **pysisyphus IRC** [doc, source]:
  - Defaults: `step_length=0.1` (the docstring says "unweighted coordinates"), `max_cycles=125`, `rms_grad_thresh=1e-3`, `displ="energy"`, `displ_energy=1e-3`.
  - EulerPC is recommended; `endopt: fragments: True` suits weak complexes.
  - Suggested: step_length 0.05, and max_cycles 300 for shallow complexes [sugg.].
- **Sella `IRC`** [doc, source]:
  - Defaults: `dx=0.1` (Å·√amu), `eta=1e-4`, `gamma=0.1`, `ninner_iter=10`, `irctol=1e-2`; `run(fmax=0.05, fmax_inner=0.01, steps=None, direction='forward')`.
  - The wiki example uses `gamma=0.4, fmax=0.1, steps=1000`, and notes that a larger dx deviates more from the true IRC.
  - Suggested: dx 0.05–0.1, steps 1000, then a separate minimisation [sugg.].
  - ASE itself has no IRC (earlier notes; not re-checked).
- **Frames** [sugg.]:
  - Even spacing comes from resampling, not from the integrator.
  - Store 150 reactive frames + 2 × 30 approach/departure frames, about 210 per step.
  - Client positions: uniform Catmull–Rom, p(u) = ½[2P₁ + (P₂−P₀)u + (2P₀−5P₁+4P₂−P₃)u² + (−P₀+3P₁−3P₂+P₃)u³], with end frames duplicated.
  - WBO, charges, p and E: linear. Linear positions (as in Molecular Nodes' subframes) kink the velocity at every stored frame, which is visible at 0.25×. (three.js `CatmullRomCurve3` defaults: centripetal, tension 0.5.)
- **Sizes** (est.): positions 30 atoms × 210 × 12 B = 76 KB per step (38 KB as int16 at 1 mÅ); WBO 40 pairs × 210 × 2 B = 17 KB; ~20 steps ≈ 2 MB float32 (~1 MB int16) before compression. Store Å; tblite expects Bohr.

## (a) Recipe: IRC output → client-ready frames

1. Optimize the TS with an exact Hessian, run the IRC both ways, then endopt. Keep `ts_index` and the energies.
2. Order the path R…TS…P; attach the minima with geodesic bridges.
3. Unify atom order; relabel equivalent spectator H (Hungarian assignment).
4. Run sequential mass-weighted Kabsch outward from the TS; pin the reactive centre.
5. Resample by visual arc length to 150 frames, keeping the TS exact.
6. Apply tapered Savitzky–Golay smoothing, then the deviation, clash, chirality and energy gates.
7. Scan approach and departure to 6–7 Å; densify to 30 frames each; align.
8. Join steps: merge or bridge the intermediates; align step k+1 to step k.
9. Per frame: tblite WBOs and charges (same ALPB), then p, fragment charges and arrow progress g.
10. Build the time map (warp, easing, holds) and store t_k.
11. Store the PCA view and arrow bulge frames.
12. Export Float32 positions plus JSON (t_k, s_IRC, E, bonds, charges, arrows, labels, per-frame provenance).
13. QA: scrub at 0.25× and 2×, check kinks and flicker, and get instructor sign-off.

## (b) Visual-encoding rules

1. Geometry is computed; time is designed. Show s_IRC and label slow motion.
2. Never alter reactive-core geometry beyond the gates; badge interpolated or simplified segments.
3. Unchanged bonds: solid, integer order, never WBO-driven.
4. Changing bonds: a solid integer part plus a dashed fraction, mapped continuously.
5. Forming and breaking bonds share one dashed style, tinted with their arrow's colour.
6. Formal charges at stationary points; fragment δ± in three bins; halos, never recoloured atoms.
7. Lone pairs only on the current electron source, fading as used.
8. ‡ only at the TS, in motion; intermediates are held and labelled.
9. Arrows run lone pair/bond → atom or forming-bond midpoint, bulge away from the core, avoid atoms, and get an x-ray pass when occluded.
10. Arrows appear as ghosts first, then grow with their bond's progress, head at the tip.
11. One colour-blind-safe, non-element arrow hue; numerals when there are three or more arrows.
12. No electron particles, glows or homing approach.
13. Focus mode works by desaturation and scale, and hides only spectator C–H.
14. Ease only at boundaries; keep the warp ≤ 3× and smooth.
15. Default view: motion in the image plane, incoming group on the left, rotation always free.
16. Loop forward only; reverse only by scrubbing, which un-draws the arrows.

**Unverified:** IboView's animation features; iORA's bond-display rules; Schneider et al.'s effect sizes; Chevalier et al. 2014 on staggering (title only); tblite's localization scheme; Sella's frame order. I found no student study of animated 3D arrows or bond-order encodings.
