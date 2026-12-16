# pipeline

The mechanism compiler. It turns reaction definitions in [`content/reactions/`](../content/reactions/) into lesson packages. The design is in [docs/build/02-reaction-pipeline.md](../docs/build/02-reaction-pipeline.md) and [docs/build/04-animation.md](../docs/build/04-animation.md).

## What works today

- **`orgoxr build FILE`** computes a lesson from its definition alone and writes the package only if every check passes:
  - all the stages below, for `irc` steps with a collinear hint (SN2, E2) or two bonds forming between two
    molecules (Diels–Alder);
  - correctness gates 1–5 (`orgoxr.gates`), the TS still the highest frame, the segments and the schema. Gate 5
    applies the arrows to the first intermediate, one electron pair each, and checks that every arrow grows while
    the step passes its TS;
  - `scan` steps, one after another: a relaxed scan stands for the path, and the lesson labels it qualitative.
    A first step joins two molecules (scanned out from the product) or breaks one bond (SN1's ionization); a step
    that follows another starts on its last frame;
  - an `irc` step after another starts on its last frame, joined to its IRC by a geodesic bridge that the lesson
    labels interpolated (R7b);
  - an `irc` step that turns a dihedral and changes no bond (a conformation lesson): the conformers are named by
    dihedrals, the TS guess is the top of a relaxed scan of the step's dihedral (`paths.conformers`), and the IRC
    must end at the two conformers;
  - SN2, SN1, E2, hydroboration, Diels–Alder, both epoxide openings and the carbonyl addition build in 10–55 s each,
    byte for byte the committed packages.
- **E2** (`content/reactions/r3-e2.yaml`): the substrate turned anti-periplanar, the base on the line of the C–H
  bond it breaks, one concerted TS (−412.3 cm⁻¹), and ethanol and bromide leaving the alkene together. Gate 3
  reads the alkene's E/Z from 3D as well as the R/S labels.
- **Diels–Alder** (`content/reactions/r6-diels-alder.yaml`): the maleic anhydride stacked face to face on the
  cyclopentadiene in the pose whose product labels are the definition's (endo), both C–C bonds scanned shut
  together, one synchronous TS, and the endo adduct with its four stereocentres checked by gate 3. No approach:
  at GFN2-xTB the separated reactants lie above the TS, as in E2.
- **Hydroboration** (`content/reactions/r5-hydroboration.yaml`), step 1: BH₃ stacked on the alkene, B over the less
  substituted carbon, one four-centre TS. The embedding falls back to UFF for boron. The oxidation (a summary step)
  is not built: it needs atoms that join the lesson at a step.
- **Carbonyl addition** (`content/reactions/r8-cyanohydrin.yaml`): two scans, since at GFN2-xTB neither step has a TS.
  Cyanide comes in at the Bürgi–Dunitz angle along the line of its new bond (scanned out from the alkoxide and
  played inwards), then the water on the oxygen gives up its proton. The energies are far off (catalog §2, R8).
- **SN1** (`content/reactions/r2-sn1.yaml`): three scans with two explicit waters, both placed before the first step
  by the later steps' hints. The bromide is pulled out along the C–Br line to the flat cation, the first water's O
  is scanned onto it, and its proton onto the second water. Where the scan jumps (a methyl snapping round), the
  frames between come from geodesic interpolation (`paths.segments.bridge`, seeded).
- **Epoxide opening under base** (`content/reactions/r7a-epoxide-base.yaml`): methoxide comes in from 6.5 Å onto the
  CH₂, one SN2 TS opens the ring, then the methanol's proton moves to the alkoxide (a scan). At GFN2-xTB the alkoxide
  is no minimum next to the methanol: the IRC runs on into the proton transfer, so step 1 ends where it last has the
  alkoxide's bonds.
- **Epoxide opening under acid** (`content/reactions/r7b-epoxide-acid.yaml`): protonated methanol gives the epoxide
  oxygen its proton (a scan), methanol opens the ring at the tertiary carbon through a loose TS, and a third methanol
  takes the proton (a scan). The methanols are placed before step 1, each moving with the molecule it was placed on.
- **The DMF and 1,2-dichloroethane rotations, a thiirane closure, methyl azide + ethylene** (`c1j-…`, `c1k-…`,
  `r1ah-…`, `r11j-…`).
- **Hydroboration of propyne and the opening of ethylene oxide by ammonia** (`r5e-…`, `r7c-…`).
- **Butadiene + p-benzoquinone and + maleic anhydride, diazomethane + acetylene** (`r6w-…`, `r6x-…`, `r11i-…`).
- **The diene series and an oxa-Diels–Alder** (`r6s-…` 2,3-dimethylbutadiene, `r6t-…` furan, `r6v-…` acrolein as
  the diene).
- **An intramolecular Diels–Alder, cyclopentadiene and cyclohexadiene + ethylene, and a pyrrolidinium closure**
  (`r6n-…`, `r6p-…`, `r6q-…`, `r1ae-…`).
- **Butadiene and ester rotations, a sulfoxide elimination and an oxetane closure** (`c1g-…`, `c1h-…`, `r3o-…`,
  `r1aa-…`).
- **Four more rotations** (`c1b-…` ethane, `c1c-…` an amide C–N bond, `c1d-…` biphenyl, `c1e-…`
  2,2'-dimethylbiphenyl), an ambident enolate's C- and O-alkylation (`r1w-…`, `r1x-…`), and
  neighbouring-group participation in a sulfur and a nitrogen mustard (`r1y-…`, `r1z-…`). In a conformation lesson, a
  named conformer that no embedding comes within 30° of (a cis amide: ETKDG embeds amides trans) is turned to its dihedrals before it is
  minimized.
- **A β-keto acid decarboxylation, a water-assisted keto–enol tautomerization and the Hofmann elimination**
  (`r8c-…`, `r8d-…`, `r3i-…`), the Hofmann rule as a pair with an ammonium leaving group (`r3j-…`, `r3k-…`), a
  tetrahydrofuran closure (`r1s-…`) and an antarafacial [1,7]-hydrogen shift (`r9j-…`); a tetrahydropyran closure
  (`r1t-…`), butadiene + acrylonitrile (`r6m-…`), an 8π closure (`r10f-…`), the carbonyl-ene reaction
  (`r9l-…`) and the Meisenheimer [2,3]-rearrangement (`r9m-…`).
- **The (R,R) Cope, a Diels–Alder with an alkyne, and SN2s with azide, a thiolate and a phosphine** (`r9i-…`,
  `r6k-…`, `r1m-…`, `r1n-…`, `r1p-…`), and chloroethane beside bromoethane for the leaving group (`r1q-…`).
- **Selectivity pairs** on the same atoms or under the same conditions: furan Diels–Alder endo and exo (`r6h-…`,
  `r6i-…`), SN2 against E2 (`r1h-…`, `r3h-…`), bromoethane against neopentyl bromide (`r1i-…`, `r1j-…`); and a
  nitrile oxide cycloaddition (`r11g-…`).
- **Huisgen azide–alkyne cycloadditions, the Nazarov cyclization, E1, an epoxide closure, an aldol addition, the
  Cope elimination, the Finkelstein SN2, a nitrone cycloaddition and the anionic oxy-Cope** (`r11b-…`, `r11d-…`,
  `r10d-…`, `r2c-…`, `r1e-…`, `r8b-…`, `r3g-…`, `r1g-…`, `r11f-…`, `r9e-…`). Gate 1 reads a Wiberg order across a three-centre π
  system (an azide's two ends, bonded to one common atom and 1.6 × their radii apart) as no bond.
- **Hydroboration of propene, an SN2 in a ring, the Williamson ether synthesis and a Diels–Alder regiochemistry pair**
  (`r5b-…`, `r1c-…`, `r1d-…`, `r6e-…` para, `r6f-…` meta), and the trans-cyclobutene opening to the E,E diene
  (`r10c-…`). A
  product complex the build cannot place or converge is left out of the report.
- **A hetero-Diels–Alder, an E2 at a tertiary carbon, an ene reaction and a carbocation hydride shift**
  (`r6d-…`, `r3c-…`, `r9d-…`, `r2b-…`), and an E2 regiochemistry pair (`r3d-…` Zaitsev, `r3e-…` Hofmann): built with no
  pipeline change.
- **More cycloadditions and an SN2 with a neutral nucleophile** (`r6c-diels-alder-butadiene.yaml`, `r11-dipolar-cycloaddition.yaml`,
  `r1b-menshutkin.yaml`): butadiene is turned s-cis by the dihedral its definition names.
- **Pericyclic reactions within one molecule** (`r9-claisen.yaml`, `r9b-cope.yaml`, `r10-electrocyclic.yaml`):
  nothing is placed, and the TS guess shortens the forming bond, or stretches the breaking one when nothing forms.
  The Cope's chair and the conrotatory opening show in their products' E/Z, which gate 3 reads from 3D. A
  conformation that is no minimum (a triene s-cis,s-cis) is held at its named dihedrals; a ring closure whose scan has
  no maximum gets its TS guess from the product, by stretching the new bond (`r10b-hexatriene.yaml`). Also a [1,5]-
  hydrogen shift (`r9c-hydrogen-shift.yaml`).
- **E2 to the Z alkene** (`r3b-e2-z.yaml`) and **the exo Diels–Alder** (`r6b-diels-alder-exo.yaml`): the catalog's two
  comparisons. Only the product's labels change; the anti-periplanar hint and the stacked placement follow them.
- **Butane rotation** (`content/reactions/c1-butane.yaml`) and **the chair flip**
  (`content/reactions/c2-chair-flip.yaml`): three and two irc steps through the eclipsed conformations and the two
  half-chairs, in the gas phase, in 14 and 24 s (catalog §3).
- **Stereochemistry** (`content/reactions/s1-bromobutane.yaml` to `s9-butene.yaml`): nine lessons of `static` steps, one
  stereoisomer each, minimized and laid out in one row (`orgoxr.stereo`), an enantiomer as the mirror image of its
  partner. The package's `stereo` says which pairs are enantiomers or diastereomers and which isomers are meso. About a
  second each.
- **Definition tools.**
  - `orgoxr validate FILE...` checks reaction definitions:
    - against `schema/reaction.schema.json`;
    - for chemical consistency: every heavy atom mapped, charge and hydrogen balance, bond changes matching the hints, CIP labels matching RDKit's labeler, arrows pointing at existing lone pairs, atoms and bonds.
  - `orgoxr info FILE` prints the atom order (hydrogens get stable map numbers), stereocentres and steps.
- **Path stages 3–5 and 8 with GFN2-xTB/ALPB** (`orgoxr.xtb`, `orgoxr.paths`, `orgoxr.analysis`):
  - reactant and product complexes: on the line of a collinear hint, or stacked face to face for a cycloaddition;
  - a TS guess from a relaxed scan of the forming bond, or of both forming bonds together;
  - Sella saddle search and the frequency check; a second imaginary mode is nudged off, and a saddle off the reacting
    bonds is searched again from across the scan's snap;
  - the IRC both ways;
  - bond graphs, Wiberg bond orders and charges on every point.

  [Spike S02](../docs/build/spikes/s02-sn2.md) runs them on SN2.
- **Animation steps 2–6, 10 and 11** (`orgoxr.animation`, with `paths.irc.settled` and `paths.segments`):
  - cut the stalled IRC tails;
  - relabel equivalent hydrogens;
  - mass-weighted Kabsch outward from the TS, with the reactive centre pinned;
  - resample to 150 frames by visual arc length, keeping the TS frame exact;
  - tapered Savitzky–Golay smoothing within its four gates;
  - the time map (slower where bonds change, eased at both ends) and the default view, worked out when the package is written;
  - the shape of the curved arrows: the side each one bulges to, chosen at the TS, outward from the ring in a
    cyclic step;
  - approach and departure segments around the path: relaxed scans out to 6.5 Å, paced from the path ([stage 7](../docs/build/spikes/stage7-segments.md)).

  [B1.1](../docs/build/spikes/b11-frames.md) turns the S02 path into SN2 frames, and [B2.1](../docs/build/spikes/b21-smoothing.md) smooths them.
- **Summary steps** (`build.summary_step`, `orgoxr.paths.schematic`): a step no path was computed for, shown as structures and arrows. Its ends are relaxed at GFN2-xTB, one that is no minimum with the definition's `held` distances kept; the motion between them is interpolated, a lone ion first swinging round to the side it attacks from; bond orders and charges are the Lewis structures'; there are no energies. Bromine addition (R4) is the first lesson of them.
- **2D depiction** (`orgoxr.depiction`): one layout for the whole lesson, the wedges of each intermediate and a base SVG per step ([B2.3](../docs/build/spikes/b23-arrows-depiction.md)).
- **Exercises** (`orgoxr.exercises`, `orgoxr.validators`): the answer keys of the exercise types a definition lists, written into the manifest (38 types with EX-D-COMPARE, which `orgoxr density` writes; the [exercise catalog](../docs/plan/07-exercise-catalog.md) lists them). The validators are the reference for the client's; both pass the golden vectors in [`validators/vectors/`](../validators/vectors/).
- **Arrow review** (`orgoxr review`, `orgoxr.review`, FR-X07): writes [docs/review/arrows.csv](../docs/review/arrows.csv), every arrow set the lessons draw and every alternative the structures allow, in words, for a chemist's verdict; `orgoxr review --score SHEET` counts the verdicts of a judged sheet. See [docs/review](../docs/review/README.md).
- **Practice variants** (`orgoxr variants`, `orgoxr.variants`, FR-X05): writes 20 generated stereochemistry definitions, `content/reactions/v-rs-01.yaml` to `v-rs-20.yaml`. Each is one carbon with H and three other groups from a fixed list, as its two enantiomers. The list is shuffled with a fixed seed, so the command writes the same files again. Sets that would fall apart on one carbon (a halogen with OH), the authored lessons' molecules, and sets that CIP rule 1a cannot rank are left out. `orgoxr build` compiles each like any other definition, in a few seconds. The variants carry EX-S01, S02, S03, S05, S06, S07 and S08. It also writes 20 Newman practice lessons, `v-nm-01.yaml` to `v-nm-20.yaml`: X–CH₂–CH₂–Y turned from anti to gauche, with EX-C01, C02 and C04; a pair whose build fails a gate is left out by name, with the reason (`NEWMAN_LEFT_OUT`).
- **Arrows from the structures** (`orgoxr arrows FILE…`, `analysis.arrows.derive`): every arrow set that turns a step's first intermediate into its second, one electron pair per arrow; a definition may leave out arrows its intermediates imply uniquely. Every hand-written set in `content/reactions/` is among the derived ones.
- **Electron density** (`orgoxr density FILE --package FOLDER`, `orgoxr.density`, needs PySCF and JAX): at the first and last frames, the TS and 20 keyframes along each step's path, a B3LYP/def2-SVP single point (PCM in the lesson's solvent) gives three views, written to `density.json` and `density.bin` beside the package ([schema](../schema/density.schema.json)).
  - The **total** valence density, as anisotropic Gaussian splats with non-negative weights (`orgoxr.splats`): started from the intrinsic bond orbitals, fitted with Adam, each keyframe from the one before.
  - The **deformation** density, against B3LYP free atoms, and the **change** since the step's first frame, in a frame that moves with the atoms; both as triangle meshes of their ± isosurfaces, made on the field itself (`orgoxr.surfaces`).
  - Three to four minutes per keyframe on one thread, about half of it the single point. `--cache FOLDER` keeps the orbitals, so that a second run repeats only the fields; `--report` prints how true each view is, which [density-fidelity.md](../docs/build/density-fidelity.md) discusses. `orgoxr validate` checks the files with their package.
  - SN2 and Diels–Alder have it. It also writes the key of EX-D-COMPARE, the arrows against the change. [Spike S06](../docs/build/spikes/s06-density.md) has the trials.
- **Lesson packages** (`orgoxr.lesson`, `orgoxr.package`, schema v1 draft):
  - `orgoxr package FILE --frames FRAMES.npz` writes `manifest.json` and `lesson.bin` from a step's frames;
  - `orgoxr validate` also checks packages (folders), against the schema and for internal consistency.

  The [SN2 package](../client/tests/fixtures/r1-sn2/) is built from the stage 7 frames.

The spike scripts below stay as the record of how each stage was worked out, with their plots; `orgoxr build` runs the same stages, the same way, in one command.

## Setup

The **definition and package tools** (RDKit, no quantum chemistry) also run on Windows:

```bash
python -m venv pipeline/.venv
pipeline/.venv/Scripts/python -m pip install -e "./pipeline[dev]"
pipeline/.venv/Scripts/python -m pytest pipeline
pipeline/.venv/Scripts/orgoxr validate content/reactions/*.yaml client/tests/fixtures/*/
```

On Windows, Smart App Control can block RDKit's DLLs: sometimes only the first time they load, sometimes for good, as on our laptop since 4 Nov. Then use the WSL environment below; CI is not affected.

The **compute stack** (xtb, tblite, Sella, pysisyphus, PySCF) runs in WSL2 Ubuntu (ADR-01). Create the environment from inside `pipeline/`, with Miniforge installed in WSL:

```bash
conda env create -f environment.lock.yml
conda activate orgoxr
```

`environment.yml` lists the pinned top-level packages, and `environment.lock.yml` pins every build. See [spike S01](../docs/build/spikes/s01-environment.md) for why some pins look the way they do (xtb 6.4.1, the CPU build of jaxlib).

Then, from the repository root inside WSL:

```bash
python pipeline/spikes/s01_smoke.py   # the toolchain smoke test
python -m pytest pipeline             # all tests, including the GFN2-xTB ones and full builds of every lesson (about 2 min)
orgoxr build content/reactions/r1-sn2.yaml  # SN2 from its definition (about 20 s)
```

`orgoxr build` writes the package to `client/public/lessons/r1-sn2/`; add `--out client/tests/fixtures/r1-sn2` to refresh the committed copy. The frames, the package and `report.json` (every check, the stage timings) go to `~/orgoxr-runs/r1-sn2/build/`, and `orgoxr package content/reactions/r1-sn2.yaml --frames ~/orgoxr-runs/r1-sn2/build/s1-frames.npz` rewrites the package from those frames.

The spike scripts, one stage at a time, with their reports and plots:

```bash
python pipeline/spikes/s02_sn2.py     # SN2 TS and IRC with both engines (about 1 min)
python pipeline/spikes/b11_frames.py  # the S02 path as 150 animation frames (about 5 s)
python pipeline/spikes/b21_smooth.py  # those frames smoothed, with the time map and view checked (about 4 s)
python pipeline/spikes/stage7_segments.py  # approach and departure around them (about 4 s)
```

Then write the SN2 lesson package from those frames, into `client/public/lessons/r1-sn2/`. Add `--out client/tests/fixtures/r1-sn2` to refresh the committed copy.

```bash
orgoxr package content/reactions/r1-sn2.yaml --frames ~/orgoxr-runs/r1-sn2/stage7/frames.npz
python pipeline/spikes/b23_shapes.py   # the arrows and the 2D panel rebuilt from the committed package
```

Tests that need tblite and Sella skip themselves where those are missing, as in CI.

## Threads

Calculations run on one thread by default. That makes two builds bitwise identical, and at these sizes it is no slower (S02). `ORGOXR_THREADS=n` changes it. Never leave OpenMP and OpenBLAS at their defaults on the laptop: with all 16 logical CPUs each, a force call takes 250–700 ms instead of 4 ms.
