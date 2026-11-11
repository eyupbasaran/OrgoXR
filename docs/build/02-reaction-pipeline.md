# Reaction pipeline

Part of the [build plan](README.md). Owner: E.

The pipeline turns a reaction definition into a lesson that is both **chemically right** and **ready to animate**. `orgoxr build FILE` runs the stages as one command; so far it handles `irc` steps with a collinear hint (SN2 and E2). The parameters below are starting values; spike S02 tunes them on SN2, and every change is recorded in the definition or in `pipeline/orgoxr/defaults.py`.

## 1. Stages

| # | Stage | What it does | Key settings (start values) | Checks before moving on |
|---|---|---|---|---|
| 1 | Definition | Load YAML: atom-mapped SMILES per intermediate (moving hydrogens mapped), solvent, charge, multiplicity, step kinds, TS hints (forming/breaking bonds, collinear or anti-periplanar constraints) | Schema `reaction.schema.json` ([ADR-06](../plan/05-decisions.md#adr-06-lesson-package-format)) | Schema-valid; maps consistent across intermediates; electron count conserved |
| 2 | Structures | RDKit parse that keeps atom maps; 3D embedding; force-field cleanup; conformer search; GFN2-xTB optimization of every intermediate | ETKDGv3, fixed seed, 50 conformers; MMFF94s (UFF when boron is present); GFN2-xTB with ALPB(solvent) | Atom maps survive; CIP labels as defined |
| 3 | Reactant and product complexes | For bimolecular steps, place the partners in a reactive pose using the TS hints, then optimize. An anti-periplanar hint first turns the substrate about Cβ–Cα until H and the leaving group are anti; of Cβ's hydrogens, the one that goes anti is the one that gives the product's E/Z (they are interchangeable). With three product molecules (E2) only the reactant complex is built: the IRC's product end stands for the other | e.g., SN2 nucleophile 3.0 Å behind the carbon, opposite the leaving group; E2 base on the C–H line, beyond the H | No clashes; complex is a minimum |
| 4 | TS search | Build a guess, then run a saddle optimization. For bimolecular steps the guess is the energy maximum of a relaxed scan of the forming bond: holding the bonds at fixed TS-like lengths failed on SN2, whose TS is early ([S02](spikes/s02-sn2.md)). The fixed-length guess is kept for intramolecular steps, to be tested in S03 | Scan in 0.1 Å steps down to 1.05 × the covalent-radius sum. Sella (order 1, internal coordinates) with tblite GFN2-xTB and an exact Hessian, to fmax 0.01 eV/Å. Fallback: pysisyphus RS-P-RFO from the same guess (its growing string failed between loose complexes) | Exactly one imaginary frequency below −100 cm⁻¹; its normal mode overlaps the forming/breaking bonds ≥ 0.5 |
| 5 | IRC | Follow the path both ways from the TS; optimize both ends. Branches usually end by stalling on flat stretches far from the TS; the last point is then the end | Sella IRC with `dx` 0.1 Å·√amu, up to 1,000 steps, then a separate minimization; pysisyphus fallback (EulerPC). Even spacing comes from resampling later, not from the integrator | End bond graphs match the definition (bonds where Wiberg order > 0.5, cross-checked by distance) |
| 6 | Barrierless steps | Relaxed constrained scan along the reaction coordinate; explicit solvent molecules where needed (proton transfers) | 0.05–0.1 Å steps; flag `qualitative` | Ends match the definition; energy curve has no jumps |
| 7 | Approach and departure | Reactants come in from separation before the path; products leave after it. A relaxed scan pulls the incoming group, and then the leaving group, straight out along its line to the reactive centre, holding that line in place so nothing homes in or orbits ([stage 7](spikes/stage7-segments.md)). Every molecule but the largest moves, each across the one reacting bond that joins it to the largest; after an E2 the ethanol and the bromide leave together, in proportion, and reach 6.5 Å at the same point. The scans start from the path's first and last frames, where the IRC has been cut (B1.1), not from the minimized complexes: in implicit solvent those can lie back towards the TS | `paths.segments.pull_apart`: 0.25 Å steps out to 6.5 Å; 30 frames each, by visual arc length | Marked as `approach` / `departure` segments in the package; no homing; the pace carries across the joins |
| 8 | Per-frame analysis | Single points on every frame: energy, full Wiberg bond-order matrix, partial charges | tblite Python API, same method and solvent | Bond orders continuous along the path |
| 9 | Animation data | Alignment, smoothing, resampling, time map, focus weights, preferred view (details in [04-animation.md](04-animation.md)). Baked ambient occlusion per atom and frame: 4 SH coefficients each, for ball-and-stick and for space-filling ([03-visual-design.md §4](03-visual-design.md#4-ambient-occlusion-and-outlines)) | ~210 frames per step (150 path + 2 × 30 approach/departure) | Smoothing gates of [04-animation.md §2](04-animation.md#2-from-irc-to-frames); endpoints and TS unchanged |
| 10 | Arrows | Bond-electron matrices of consecutive intermediates → all minimal arrow sets → equivalence groups → timing windows from normalized bond progress ([ADR-04](../plan/05-decisions.md#adr-04-arrow-derivation-and-timing)) | Ignore bonds whose order changes by < 0.3 | Every arrow window overlaps the TS region; textbook set chosen where sets are not equivalent |
| 11 | 2D depiction | 2D coordinates for each intermediate, aligned to one template so every atom keeps its 2D position across steps; bond drawing hints; per step, a base SVG of the atoms and unchanged bonds, used for the client's atlas (ADR-14) | RDKit depiction with matching 2D structure; CoordGen as fallback | Stable layout across steps (no atom jumps more than a bond length) |
| 12 | Density (SN2, Diels–Alder) | PySCF valence density on keyframes; splat fitting ([ADR-05](../plan/05-decisions.md#adr-05-density-representation-and-fitting)) | Keyframes every ~5 frames | L1 and isosurface-distance metrics |
| 13 | Package | Write `manifest.json` + `lesson.bin`; validate against the schema; record provenance and input hash | — | Schema-valid; reproducible hash |
| 14 | QA | Automated checks plus a storyboard contact sheet ([07-quality.md](07-quality.md)) | — | All checks green, storyboard reviewed |

**Caching.** Each stage caches its result under `~/orgoxr-runs/<lesson>/<stage>/`, keyed by a hash of its inputs, engine versions and settings. Changing only the arrow logic, for example, reruns stages 10 and 13 in seconds.

**Logs.** Every build writes `build-log.json` with timings, frequencies, check results and warnings. CI publishes these logs and the storyboards as artifacts.

## 2. Recipes per reaction

Substrates follow the [reaction catalog](../plan/06-reaction-catalog.md). "A/D" marks steps that get approach and departure segments. Target weeks refer to the [roadmap](06-roadmap.md).

| Module | System (solvent) | Steps | Special handling | Risk | Target |
|---|---|---|---|---|---|
| R1 SN2 | (S)-2-bromobutane + HO⁻ (water) | 1 irc + A/D | Collinear O–C–Br hint. The umbrella inversion is the visual centrepiece. Default view side-on to the O–C–Br axis | Low | W1–W2 |
| R3 E2 | 2-bromobutane + EtO⁻ (ethanol) | 1 irc + D | Start from the anti-periplanar conformer; H–C–C–Br 180° hint so the SN2 TS is avoided; view along C2–C3 for the Newman moment. Built in W3: no approach, because at GFN2-xTB the separated reactants lie 1.5 kcal/mol above the TS (the complex is 7.5 kcal/mol down, the barrier from it 6.2) | Medium | W3 |
| R6 Diels–Alder | cyclopentadiene + maleic anhydride (gas or toluene) | 1 irc + A/D | Endo approach; both bonds form slightly asynchronously; arrows in one equivalence group (either direction) | Low | W3 |
| R8 Carbonyl addition | CN⁻ + acetaldehyde (water) | 1 irc + A/D; 1 proton transfer (scan or summary) | Approach along the Bürgi–Dunitz angle; view shows the attack face | Low–medium | W4 |
| R5 Hydroboration | 1-methylcyclopentene + BH₃ (THF) | 1 irc + A/D; oxidation as a summary step | UFF for the starting geometry; the textbook arrow set is chosen; syn face visible | Medium | W4 |
| R2 SN1 | tert-butyl bromide in water | 3 scans | Ionization, capture and deprotonation as relaxed scans with explicit water; hold on the planar carbocation; energies qualitative | High | W5 |
| R4 Br₂ addition | cyclopentene + Br₂ (CH₂Cl₂) | Step 1 scan or summary; step 2 irc + D | A second Br₂ may be needed to find a TS for step 1, but the lesson shows the textbook single-Br₂ picture; anti attack visible | High | W5 |
| R7 Epoxide opening | 2,2-dimethyloxirane, base (CH₃O⁻) and acid (CH₃OH / H⁺) | Base: irc + PT. Acid: PT, irc, PT | Two lessons that share one substrate; side-by-side regiochemistry comparison | Medium–high | W6 |
| C1 Butane rotation | n-butane | 1 dihedral scan (0–360°, 10° steps) | Loops seamlessly; view along C2–C3 | Low | W4 |
| C2 Chair flip | methylcyclohexane | Chain-of-states or scan between the two chairs | Falls back to a schematic interpolation if too costly (cut list) | Medium | W5 |
| S Stereochemistry | Scaffold library ([catalog §3](../plan/06-reaction-catalog.md#3-non-reaction-modules)) | Static molecules | Conformers chosen for clear views | Low | W3 |

## 3. Correctness gates

A lesson enters the client's lesson list only if all of these pass:

1. **Topology.** Each step's first and last frames have the bond graphs of its two intermediates.
2. **Transition state.** Exactly one imaginary frequency, below −100 cm⁻¹, with a mode along the reacting bonds.
3. **Stereochemistry.** CIP labels assigned from the 3D coordinates of every intermediate match the definition, e.g. inversion in SN2 and trans product in Br₂ addition.
4. **Physical sanity.** No non-bonded pair closer than 0.75 × the sum of covalent radii in any frame. No jump between consecutive frames larger than 0.15 Å per atom after smoothing.
5. **Arrows.** Applying the arrow set to the first intermediate gives the next one, and every window overlaps the TS region.
6. **Chemistry review.** The instructor or a TA has seen the storyboard and the arrows. This happens in batches in W2 (SN2) and W6 (all modules).

`orgoxr build` checks gates 1–5 on every lesson it builds (`orgoxr.gates`), with the TS still the highest frame, the approach and departure segments and the schema. It writes the package to `client/public/lessons/` only when every check passes; otherwise the lesson stays in the work folder. Gate 5 checks the arrow sites against the bond graphs until the arrows come from bond-electron matrices (W4).

## 4. Compute budget

The first estimate was 5–30 minutes per clean step on the laptop, and a few CPU-hours for all modules including scans.

S02 measured 13 s for SN2 (16 atoms) from the complexes to an IRC with bond orders on every point. Hard steps and larger molecules will cost more, but the whole catalogue now looks like minutes, not hours.

The calculations run on one thread (`ORGOXR_THREADS`), because that keeps builds bitwise reproducible and is no slower at these sizes. Independent steps can run in parallel processes instead.

Density fitting runs on the RTX 5060 through CUDA in WSL2. Nothing needs a cloud machine.
