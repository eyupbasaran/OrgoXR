# Density fidelity report (D5.2, FR-D02)

How true the three electron-density views are to the density they show: the total as Gaussian splats, the deformation and the change as isosurfaces. SN2 and Diels–Alder, every keyframe. Written 16 Dec 2026; the numbers are `checks` in each lesson's `density.json`, and `orgoxr density FILE --package FOLDER --report` prints the tables.

**What is not measured:** the frame rate on the Quest with density on (NFR-01, O4(d)).

## Summary

| Measure, the worst keyframe | SN2 (23 keyframes, 116 splats) | Diels–Alder (20 keyframes, 175 splats) | Threshold |
|---|---:|---:|---:|
| Electron count, nothing renormalized | 0.59% | 0.55% | 1% (proposal) |
| L1 of the splats, over the valence electrons | 4.5% | 4.5% | 5% |
| L1 where it is seen, outside the atoms' balls | 3.0% | 2.0% | 5% |
| L1 of the density summed along a line of sight | 2.7% | 2.9% | 5% |
| Distance between the 0.2 e/Å³ surfaces, mean | 0.008 Å | 0.005 Å | 0.05 Å |
| Drawn deformation surface from the field's, mean | 0.015 Å | 0.007 Å | 0.05 Å |
| Drawn change surface from the field's, mean | 0.013 Å | 0.029 Å | 0.05 Å |

Every keyframe of both lessons is within every threshold.

The thresholds are **proposed here, after seeing the numbers**. They were to be fixed at G2 (22 Nov) and were not, so "within" means within a threshold chosen with the result in hand. The count target is the proposal's own.

## What is compared with what

- **The reference** is the single point itself: B3LYP/def2-SVP in PySCF, with the lesson's solvent as PCM, on the lesson's GFN2-xTB geometry. This report says nothing about how good that density is, only how well the app shows it.
- **Valence electrons** are every occupied orbital but the cores: 1s, and for bromine up to 3d.
- **The splats** are checked on a grid of 0.2 Å, half a step off the points they were fitted to:
  - **Count error**: the sum of the splats' weights against the valence electrons. The weights are the electrons, since each Gaussian's integral is known in closed form, and nothing is renormalized. It is a weak test by itself, since errors of opposite sign cancel.
  - **L1**: ∫|f − ρ| over the valence electrons. **L1 seen** is the same outside the atoms' balls, over the electrons there. About half of the error is at the nuclei, inside the balls, where the valence orbitals have their inner nodes and cusps.
  - **L1 column**: the same for the density summed along a line of sight, which is what the cloud's opacity shows (the mean of three directions).
  - **Surface**: how far apart the 0.2 e/Å³ surfaces of the two densities lie, the mean, in Å. The cloud has no isovalue; this one is near its visible outline.
- **The isosurfaces** are triangle meshes whose vertices lie on the field's own surface. They are checked where they are worst, at the triangles' middles: the mean distance from the field's surface and the 95th percentile, in Å. For scale, an atom's ball is 0.36 to 0.56 Å in radius.
- **∫Δρ and ∫change** are the fields' whole integrals on the grid. The change must come to zero, since a step moves electrons and makes none. Δρ must come to minus the lesson's charge, since the free atoms are neutral: +1 for the SN2, 0 for the Diels–Alder. The nuclei's cusps on a 0.15 Å grid leave a few hundredths.

## Between keyframes

The app plays frames that were never computed: the splats move with their atoms and are interpolated. `pipeline/spikes/s06_free.py between` computes such frames and compares.

| Lesson | Frame | Between | Count error | L1 | L1 seen | L1 column | Surface |
|---|---:|---|---:|---:|---:|---:|---:|
| SN2 | 15 | 0 and 30 | +0.11% | 4.4% | 3.1% | 2.2% | 0.007 |
| SN2 | 91 | 89 and 93 | −0.02% | 4.3% | 2.4% | 2.3% | 0.006 |
| SN2 | 128 | 124 and 132 | +0.17% | 3.7% | 2.5% | 1.7% | 0.008 |
| SN2 | 194 | 179 and 209 | +0.25% | 4.2% | 2.3% | 2.5% | 0.005 |
| Diels–Alder | 50 | 46 and 55 | +0.40% | 3.7% | 1.8% | 2.2% | 0.004 |
| Diels–Alder | 98 | 94 and 102 | −0.27% | 3.2% | 1.6% | 1.8% | 0.004 |
| Diels–Alder | 145 | 141 and 149 | +0.26% | 4.4% | 1.8% | 2.9% | 0.004 |

They are as close as the fitted keyframes, even half way through the SN2's approach, where the keyframes are 30 frames and 3 Å apart.

The isosurfaces are not interpolated. Between keyframes both neighbours are drawn, each moved with its atoms, and one fades into the other, so in-between frames are a picture of the change and not a computed surface.

## What the numbers leave out

- **The choice of reference for the change.** The first frame's density is shared out among the atoms by Hirshfeld weights and travels and turns with them. Another way of sharing would put some of the change elsewhere. It shows best at a new bond: the pair that hydroxide brings to the carbon travels with the oxygen, so the new O–C bond is not blue. The exercise EX-D-COMPARE says so to the student.
- **The geometry.** GFN2-xTB's, not B3LYP's.
- **Display.** The cloud's opacity (0.8 Å² per electron) and the two isovalues (±0.1 and ±0.05 e/Å³) were chosen by eye. Each splat also leaves out its faintest edge, below an optical depth of 0.015, to spare the headset's fill rate.

## SN2, (S)-2-bromobutane + hydroxide

**s1**: 116 splats, 40 valence electrons; B3LYP/def2-SVP, PySCF 2.14.0, density fitting, PCM(water)

| Frame | Count error | L1 | L1 seen | L1 column | Surface | Δρ moved | ∫Δρ | Δρ surface | Change moved | ∫change | Change surface |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 0 | +0.15% | 4.3% | 3.0% | 2.0% | 0.006 | 4.14 | +1.015 | 0.015 / 0.078 | 0.00 | +0.000 | 0.000 / 0.000 |
| 30 | +0.07% | 4.1% | 2.9% | 1.9% | 0.006 | 3.96 | +0.986 | 0.009 / 0.044 | 0.26 | +0.000 | 0.010 / 0.027 |
| 38 | −0.09% | 4.5% | 2.8% | 2.4% | 0.006 | 3.96 | +0.941 | 0.009 / 0.042 | 0.27 | +0.001 | 0.011 / 0.033 |
| 46 | +0.17% | 4.0% | 2.7% | 2.0% | 0.006 | 3.97 | +1.009 | 0.009 / 0.041 | 0.30 | +0.000 | 0.011 / 0.027 |
| 54 | +0.20% | 3.8% | 2.5% | 1.9% | 0.006 | 3.97 | +0.971 | 0.009 / 0.047 | 0.32 | −0.001 | 0.013 / 0.063 |
| 61 | −0.00% | 3.9% | 2.6% | 2.0% | 0.006 | 3.96 | +1.016 | 0.008 / 0.039 | 0.34 | +0.000 | 0.011 / 0.030 |
| 69 | +0.06% | 4.4% | 2.6% | 2.4% | 0.006 | 3.92 | +1.006 | 0.008 / 0.037 | 0.39 | +0.000 | 0.010 / 0.032 |
| 77 | +0.02% | 4.0% | 2.7% | 2.0% | 0.006 | 3.90 | +1.012 | 0.007 / 0.032 | 0.46 | +0.000 | 0.009 / 0.030 |
| 85 | +0.07% | 3.7% | 2.4% | 1.9% | 0.006 | 3.90 | +1.014 | 0.007 / 0.030 | 0.59 | +0.000 | 0.007 / 0.028 |
| 89 | −0.02% | 4.3% | 2.3% | 2.4% | 0.006 | 3.90 | +1.002 | 0.006 / 0.030 | 0.69 | +0.000 | 0.007 / 0.024 |
| 93 | −0.02% | 4.3% | 2.4% | 2.3% | 0.006 | 3.92 | +0.984 | 0.007 / 0.028 | 0.79 | +0.001 | 0.007 / 0.023 |
| 101 | −0.12% | 4.0% | 2.5% | 1.9% | 0.007 | 3.94 | +1.007 | 0.007 / 0.030 | 1.01 | −0.001 | 0.007 / 0.021 |
| 108 | −0.18% | 4.2% | 2.6% | 2.0% | 0.007 | 3.97 | +1.005 | 0.007 / 0.030 | 1.19 | −0.001 | 0.007 / 0.020 |
| 116 | +0.04% | 4.2% | 2.6% | 2.2% | 0.008 | 3.98 | +1.006 | 0.007 / 0.031 | 1.35 | +0.000 | 0.007 / 0.019 |
| 124 | +0.14% | 4.0% | 2.5% | 2.0% | 0.008 | 3.96 | +1.001 | 0.007 / 0.033 | 1.46 | −0.001 | 0.006 / 0.019 |
| 132 | +0.18% | 4.1% | 2.4% | 2.1% | 0.007 | 3.97 | +1.006 | 0.007 / 0.032 | 1.47 | −0.001 | 0.006 / 0.018 |
| 140 | +0.15% | 3.9% | 2.5% | 1.9% | 0.007 | 3.99 | +1.001 | 0.007 / 0.033 | 1.48 | +0.000 | 0.006 / 0.018 |
| 148 | −0.06% | 3.7% | 2.5% | 1.7% | 0.007 | 4.01 | +0.991 | 0.007 / 0.033 | 1.49 | −0.002 | 0.006 / 0.018 |
| 155 | −0.06% | 3.7% | 2.4% | 1.8% | 0.007 | 4.05 | +0.971 | 0.008 / 0.033 | 1.51 | +0.012 | 0.006 / 0.020 |
| 163 | +0.12% | 3.8% | 2.3% | 2.0% | 0.006 | 4.07 | +1.012 | 0.008 / 0.034 | 1.51 | −0.002 | 0.007 / 0.021 |
| 171 | −0.02% | 3.5% | 2.3% | 1.7% | 0.006 | 4.07 | +1.003 | 0.008 / 0.038 | 1.51 | −0.003 | 0.007 / 0.021 |
| 179 | −0.10% | 4.5% | 2.3% | 2.7% | 0.006 | 4.08 | +0.982 | 0.009 / 0.037 | 1.51 | −0.002 | 0.007 / 0.022 |
| 209 | +0.59% | 4.1% | 2.2% | 2.4% | 0.006 | 4.13 | +0.983 | 0.012 / 0.057 | 1.54 | −0.004 | 0.011 / 0.030 |

## Diels–Alder, cyclopentadiene + maleic anhydride, endo

**s1**: 175 splats, 62 valence electrons; B3LYP/def2-SVP, PySCF 2.14.0, density fitting, PCM(toluene)

| Frame | Count error | L1 | L1 seen | L1 column | Surface | Δρ moved | ∫Δρ | Δρ surface | Change moved | ∫change | Change surface |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 0 | −0.31% | 3.5% | 2.0% | 1.8% | 0.005 | 4.77 | +0.008 | 0.007 / 0.027 | 0.00 | +0.000 | 0.000 / 0.000 |
| 8 | −0.19% | 3.1% | 1.8% | 1.6% | 0.004 | 4.77 | +0.005 | 0.007 / 0.026 | 0.03 | +0.000 | 0.000 / 0.000 |
| 16 | −0.07% | 2.9% | 1.7% | 1.5% | 0.004 | 4.77 | +0.013 | 0.007 / 0.027 | 0.07 | +0.000 | 0.000 / 0.000 |
| 24 | −0.06% | 3.0% | 1.6% | 1.6% | 0.004 | 4.77 | +0.010 | 0.007 / 0.028 | 0.11 | +0.000 | 0.000 / 0.000 |
| 31 | +0.05% | 3.4% | 1.7% | 1.9% | 0.004 | 4.77 | +0.009 | 0.007 / 0.027 | 0.16 | +0.000 | 0.000 / 0.000 |
| 39 | +0.33% | 3.9% | 1.8% | 2.3% | 0.005 | 4.77 | +0.019 | 0.007 / 0.028 | 0.21 | +0.000 | 0.029 / 0.083 |
| 46 | +0.42% | 3.8% | 1.8% | 2.2% | 0.005 | 4.76 | +0.019 | 0.007 / 0.028 | 0.27 | +0.000 | 0.014 / 0.035 |
| 55 | +0.38% | 3.8% | 1.9% | 2.2% | 0.005 | 4.75 | −0.010 | 0.007 / 0.027 | 0.36 | −0.001 | 0.012 / 0.039 |
| 63 | +0.12% | 3.6% | 1.9% | 2.0% | 0.004 | 4.74 | +0.003 | 0.007 / 0.027 | 0.45 | +0.000 | 0.011 / 0.036 |
| 71 | −0.10% | 3.4% | 1.8% | 1.8% | 0.004 | 4.73 | +0.005 | 0.007 / 0.027 | 0.55 | +0.000 | 0.009 / 0.026 |
| 78 | −0.19% | 3.3% | 1.7% | 1.8% | 0.004 | 4.72 | +0.000 | 0.007 / 0.026 | 0.64 | −0.001 | 0.008 / 0.022 |
| 86 | −0.27% | 3.2% | 1.7% | 1.7% | 0.004 | 4.72 | +0.009 | 0.007 / 0.028 | 0.75 | +0.000 | 0.007 / 0.020 |
| 94 | −0.29% | 3.2% | 1.6% | 1.7% | 0.004 | 4.72 | −0.002 | 0.007 / 0.028 | 0.85 | +0.000 | 0.007 / 0.021 |
| 102 | −0.25% | 3.2% | 1.6% | 1.8% | 0.004 | 4.72 | +0.000 | 0.007 / 0.028 | 0.95 | +0.000 | 0.007 / 0.022 |
| 110 | −0.19% | 3.3% | 1.6% | 1.9% | 0.004 | 4.73 | +0.015 | 0.007 / 0.029 | 1.05 | +0.001 | 0.007 / 0.021 |
| 118 | −0.01% | 3.6% | 1.7% | 2.1% | 0.004 | 4.74 | +0.012 | 0.007 / 0.028 | 1.15 | +0.000 | 0.007 / 0.019 |
| 125 | +0.24% | 3.8% | 1.7% | 2.4% | 0.004 | 4.75 | −0.009 | 0.007 / 0.027 | 1.22 | −0.002 | 0.007 / 0.020 |
| 133 | +0.55% | 4.0% | 1.8% | 2.6% | 0.004 | 4.78 | −0.011 | 0.006 / 0.026 | 1.29 | −0.001 | 0.006 / 0.019 |
| 141 | +0.30% | 4.5% | 1.8% | 2.9% | 0.004 | 4.79 | +0.004 | 0.006 / 0.026 | 1.33 | +0.000 | 0.006 / 0.019 |
| 149 | +0.21% | 4.3% | 1.8% | 2.8% | 0.004 | 4.79 | +0.012 | 0.006 / 0.025 | 1.34 | +0.001 | 0.007 / 0.019 |
