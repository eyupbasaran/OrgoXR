# B2.3: the shape of the SN2 arrows and the 2D depiction

**Result: done, 29 Oct 2026.** Issue [#35](https://github.com/eyupbasaran/OrgoXR/issues/35). Covers the arrow part of animation step 11 ([04-animation.md §5](../04-animation.md#5-curved-arrows)) and pipeline stage 11, the 2D depiction ([ADR-14](../01-architecture.md#decisions-specific-to-the-build)).

**Task.** The two hand-written SN2 arrows were already in the definition and in the package, with the bond that times each. Two things were missing for the client:

- **the arrows' shape:** which side each one bulges to, stored so the client can rebuild it on every frame;
- **the 2D panel:** coordinates and a base SVG per step for the atlas.

Reproduce in the WSL2 environment, after [B2.1](b21-smoothing.md):

```bash
orgoxr package content/reactions/r1-sn2.yaml --frames ~/orgoxr-runs/r1-sn2/b21/frames.npz --out client/tests/fixtures/r1-sn2
python pipeline/spikes/b23_shapes.py
```

The check script needs no quantum chemistry. It reads only the committed package and rebuilds what the client would draw. It writes these files to `~/orgoxr-runs/r1-sn2/b23/`:

- the two figures below;
- the base SVG;
- each arrow's length along the step, printed.

## Method

1. **Arrow shape (`animation.curves`).** The client rebuilds each arrow from the atom positions on every frame:
   - **Ends**, from the anchor rules:
     - a bond starts at its midpoint, 0.2 Å towards the bulge;
     - a forming bond ends 45% of the way from its source atom to the target;
     - a lone pair being formed ends 0.5 Å beyond its atom, away from the partner it leaves;
     - an arrow from a lone pair starts 0.6 Å out from its atom along the bulge direction (finding 1).
   - **Shape.** A cubic Bézier with height clamp(0.35 L, 0.3, 1.0) Å.
   - **Bulge side,** chosen once at the TS:
     - 24 directions around the chord are tried; for an arrow from a lone pair, around the line from the atom to its target.
     - Each scores min(clearance, 0.4 Å) + 0.2 · (bulging away from the core) + 0.2 · (the arrow's plane facing the default view).
     - Clearance is measured from atom spheres at the ball-and-stick radius (0.3 × van der Waals), skipping the first and last fifth of the curve. Those sit next to their atoms by design.
   - **Frame.** The winner is stored as components in a frame of three atoms: the anchor bond's two atoms, plus the neighbour of either that stays furthest from their axis over the whole path. Heavy atoms come first, because a hydrogen spins with its rotor and would turn the frame.
2. **2D depiction (`orgoxr.depiction`).**
   - **Atoms.** The drawing shows the heavy atoms, the hydrogens the definition maps itself and the hydrogen on each stereocentre. The other hydrogens stay implicit: their coordinates are `null`.
   - **Layout.** One layout serves the whole lesson. It comes from the union of the intermediates' bonds, with the reaction centre placed from the collinear hint:
     - HO on the left, the carbon in the middle, Br on the right;
     - the carbon's other substituents one up and two down, the largest up.

     RDKit lays out the rest. The result reads like a textbook SN2 transition state.
   - **Base SVG,** per step:
     - every drawn atom, and the bonds that stay the same through the step (here C1–C2, C2–C4 and C4–C5);
     - no charges and no wedges;
     - black on transparent, with bonds 45 units long.

     The client draws the rest over it at `coords`: the C–O and C–Br bonds, the wedge, the charges and the arrows.
   - **Stereo.** Per intermediate, the bond to the stereocentre's hydrogen is drawn as wedge or hash, as RDKit's wedging rules give it for the shared layout.

## Checks

| Check | Result |
|---|---|
| Arrow 1 (hydroxide's pair → C2) stays visible through the step | Chord 1.67 Å at the first frame, 1.20 at the TS, 0.94 at 90% formed, 0.88 at the last |
| Arrow 2 (C2–Br → Br) stays visible through the step | Chord 1.50, 1.65, 1.83, 2.72 Å |
| Frames of the bulges | Arrow 1: C2, O6, C4. Arrow 2: C2, Br3, C4 |
| The wedges encode the right configuration | Pass. Read back from the 2D coordinates and the hash, the configuration is S for I0 and R for I1 (test) |
| The base SVG holds only the unchanged bonds | Pass. 3 bonds, no background; 3.0 KB |
| The package validates; two builds are byte-identical | Pass. The manifest is now 8.5 KB, with the SVG inside |

![The two arrows rebuilt from the package, in the default view](assets/b23-arrows.png)

![The 2D panel composed from the package at I0, the TS and I1](assets/b23-depiction.png)

## Findings

1. **The planned lone-pair anchor makes the nucleophile's arrow vanish.**
   - **The problem.** 04-animation §5 started an arrow from a lone pair 0.6 Å out "along the lone pair". At the SN2 TS, the hydroxide pair that attacks points straight at the carbon (within 1°). The start and the end, 45% of the way to C, then lie on one line.
   - **What it did.** The arrow was 0.43 Å long at the TS and 0.04 Å at the end, a hook smaller than its own head.
   - **The new rule.** The pair being given now sits beside its atom, perpendicular to the line to its target, on the side the arrow bulges. The arrow then never gets shorter than 0.6 Å, and it starts where textbooks draw the lone-pair dots. The lone-pair lobe follows the same placement (04-animation §4), so lobe and arrow start agree.
2. **With fixed 2D positions, the panel shows the inversion as a swap of sides.**
   - The hydroxide takes the place of the bromide on the other side, while the hydrogen stays hashed. Read with CIP priorities, that is S → R.
   - The umbrella flip itself is left to the 3D view. Showing it in 2D would mean moving atoms within a step, which the static base SVG of ADR-14 does not allow.
3. **Smart App Control blocks RDKit's drawing library on the team's Windows laptop.** It blocks VTK too (B2.1).
   - The drawing module is now imported only when a base SVG is drawn, so `orgoxr validate` still runs on Windows.
   - Assembling packages runs in WSL and in CI, and the tests that need it skip themselves on Windows.

## Next

- **K, B2.6 ([#38](https://github.com/eyupbasaran/OrgoXR/issues/38)):** the arrows' frame atoms and bulge directions are in the SN2 package. The anchor rules to rebuild them are in 04-animation §5; `orgoxr.animation.curves` is the reference implementation.
- **K, 2D panel (W4):** the base SVG, `coords` and `stereo` are in the package. 2D arrows still need a bulge side; they come with the panel.
- **S04 ([#21](https://github.com/eyupbasaran/OrgoXR/issues/21)):** arrows derived from bond-electron matrices replace the hand-written ones.
- **Double-bond sides and ring layouts** come with the first lessons that need them (E2, Diels–Alder).
