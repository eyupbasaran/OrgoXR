# S06 Electron density: the field, and whether fixed splats can carry it

**Date:** 14 Dec 2026. **Question (ADR-05):** can we compute the electron density along a lesson, and represent it with Gaussian splats the headset can draw?

**Update, 16 Dec:** splats whose places and shapes are free do carry the density. The last section, [Free splats](#free-splats-16-dec), has the numbers. The total density is now drawn as splats, and the rest of this page is the state of 14 Dec.

**Answer (14 Dec):**

- **The field, yes.** The deformation density Δρ along the SN2 and Diels–Alder paths comes from PySCF single points on the lesson's own frames. It takes about a minute per keyframe on one thread, and is now `orgoxr density`.
- **Fixed splats, no.** Fixed isotropic splats fitted by non-negative least squares leave half of Δρ⁺ and nearly all of Δρ⁻ unexplained. The full fit of ADR-05 (anisotropic splats, Adam on a GPU) needs PyTorch, which the environment does not have.
- **So the client draws ± isosurfaces of the same field**, the fallback named in ADR-05 and FR-D04. O4 is partly met.

## The field

- **Level.** B3LYP/def2-SVP with density fitting, in the lesson's solvent as PCM, on the xTB geometry of each keyframe (PySCF 2.14, one thread).
  - In the gas phase, the SCF of SN2's first frame did not converge: hydroxide sits 6.5 Å from the substrate there.
  - With PCM it converges in DIIS. An SCF that still does not converge is finished second order.
- **Field.** Δρ = ρ − Σ ρ_atom.
  - The free atoms are spherical and at the same level, B3LYP with fractional occupations (PySCF's `atom_ks`).
  - Subtracting Hartree–Fock atoms instead (PySCF's usual SAD guess) leaves a spurious difference at every nucleus, because the functional differs.
- **Cost.** One single point on SN2's TS (16 atoms, 152 basis functions) took 9 s in the gas phase and about 50 s with PCM, including Δρ on 43k grid points. Diels–Alder's TS (20 atoms, 208 functions) took 18 s in the gas phase.
- **Size.** Outside the atoms' balls, Δρ ranges from about −0.35 to +0.77 e/Å³ and moves 2.6–2.9 electrons (∫Δρ⁺ on the grid).
  - On the whole 48³ grid of `orgoxr density`, cores included, SN2 moves 3.9–4.2 electrons at its 22 keyframes.
  - There ∫Δρ is +0.94 to +1.10 e. That is hydroxide's extra electron: the free atoms are neutral and the lesson has charge −1.
  - For the neutral Diels–Alder, ∫Δρ is −0.075 to +0.054 e at its 20 keyframes (it has no approach, so its path is the whole step): how far the grid falls short of the whole field. It moves 4.72–4.80 electrons.

## Fixed splats

The spike script is `pipeline/spikes/s06_splats.py`. Its basis is fixed isotropic Gaussians tied to the atoms, 253 for SN2:

- one on each nucleus (σ 0.25 Å);
- twelve at 0.55 Å around each nucleus (0.35 Å for H) along the icosahedron's vertices (σ 0.3 Å);
- three along each bond that exists at some keyframe (σ 0.3 Å).

The weights were fitted by NNLS to Δρ⁺ and Δρ⁻ separately, on a 0.3 Å grid that leaves out the atoms' balls.

| SN2 frame | Grid points | Relative L1, Δρ⁺ | Relative L1, Δρ⁻ | Splats used (+ / −) |
|---|---|---|---|---|
| 0 (hydroxide 6.5 Å away) | 42,952 | 0.48 | 0.98 | 48 / 67 |
| 89 (TS) | 30,091 | 0.52 | 0.96 | 46 / 67 |
| 209 (bromide 6.5 Å away) | 40,741 | 0.66 | 0.99 | 43 / 77 |

What the table shows:

- **Δρ⁺** is the lone pairs and the bonds. Fixed lobes catch half of it at best.
- **Δρ⁻** is thin shells just outside the cores and depleted regions between them. It is almost entirely missed: NNLS gives up on it.
- **The gap is structural, not a lack of splats.** More fixed centres would not close it. The splats' positions and shapes would have to be fitted, which is ADR-05's plan with Adam on a GPU.
- **Thresholds.** ADR-05 fixes them at G2. Any reasonable one would be well below these numbers.

## What was built instead

- **Pipeline: `orgoxr density FILE --package FOLDER`.**
  - Computes Δρ at the first and last frames and 20 keyframes along the path.
  - Uses a cubic grid of 48³ around each keyframe's atoms.
  - Stores it as signed bytes of 0.004 e/Å³ in `density.json` beside the package: about 3.4 MB for SN2. It is a separate file, so `orgoxr build` stays fast and byte for byte reproducible.
- **Client.**
  - Draws ± isosurfaces at ±0.1 e/Å³ (at ±0.05 every C–H bond showed and hid the reaction), polygonized by marching cubes the first time the layer is shown.
  - Moves each vertex with its two nearest atoms at its keyframe (a vertex-shader shift), so a molecule that travels between keyframes carries its cloud instead of leaving a ghost.
  - Blue where bonding gathers electrons, red where it takes them away, as proposal §2.1 colours them.
  - Playback fades between the two keyframes around the frame shown, through four meshes, so nothing is rebuilt per frame.

## Free splats (16 Dec)

ADR-05's fit does not need PyTorch: the environment has JAX on the CPU, for Sella. `orgoxr.splats` fits anisotropic splats with Adam, from the intrinsic bond orbitals' centroids and second moments, one keyframe after another.

- **Total valence density: yes.** 116 splats on SN2 and the whole sequence of keyframes are within the count target of O4 with nothing renormalized. The numbers, keyframe by keyframe, are in [density-fidelity.md](../density-fidelity.md).
- **Deformation density: also yes, at one frame.** On SN2's TS, outside the atoms' balls, 150 free splats each for Δρ⁺ and Δρ⁻ (`SPACING` 0.2 Å, 3,000 steps from random places) leave these relative L1 errors:

| Part | Fixed splats (14 Dec) | Free splats | Time, one thread |
|---|---|---|---|
| Δρ⁺ | 0.52 | 0.08 | 104 s |
| Δρ⁻ | 0.96 | 0.13 | 126 s |

So the gap of 14 Dec was in the fixed places and shapes, as it said. The two signed fields are still drawn as ± isosurfaces: two colours of cloud do not blend in any order, as one does. Their meshes are now made by the pipeline on the field itself, within about 0.01 Å of it, rather than by marching cubes in the client.

## Open

- Signed splats (Δρ± and the change) along whole steps: not fitted. They would move between keyframes instead of fading, and take about 200 KB in place of 5 MB, but need sorting by depth to be drawn.
- **Not measured: the frame rate on the Quest with density on** (NFR-01), for any of the three views.
