# Architecture

Part of the [build plan](README.md).

## 1. System overview

```mermaid
flowchart LR
  subgraph Offline["Offline pipeline (Python, WSL2) — E"]
    DEF["Reaction definition<br/>content/reactions/*.yaml"] --> STR["Structures<br/>RDKit 3D, atom maps, CIP"]
    STR --> PATH["Paths<br/>TS + IRC, scans, approach/departure"]
    PATH --> ANA["Per-frame analysis<br/>energies, bond orders, charges"]
    ANA --> ANIM["Animation data<br/>align, smooth, time map, view"]
    ANA --> ARR["Arrows<br/>bond-electron matrices + timing"]
    STR --> DEP["2D depiction<br/>aligned across steps"]
    ANA -.-> DEN["Density: splats and ± surfaces<br/>SN2, Diels–Alder"]
    ANIM --> PKG["Lesson package<br/>manifest.json + lesson.bin"]
    ARR --> PKG
    DEP --> PKG
    DEN -.-> PKG
    PKG --> QA["QA<br/>checks + storyboard"]
  end
  subgraph Client["Client (TypeScript, three.js, WebXR) — K"]
    LOAD["Loader<br/>typed arrays"] --> TL["Timeline<br/>sample state at t"]
    TL --> REN["Renderers<br/>atoms, bonds, arrows, charges, density, labels"]
    TL --> UI["Panels<br/>energy scrubber, 2D drawing, menus"]
    IN["Input<br/>hands, controllers, mouse"] --> TL
    IN --> UI
  end
  PKG --> LOAD
  REN --> OUT["Quest 3 (immersive-ar)<br/>Desktop browser"]
  UI --> OUT
```

Two rules keep this simple and fast:

1. **All heavy work happens offline.** The client never computes chemistry. It interpolates between precomputed frames and draws.
2. **The lesson package is the only contract** between the two halves. Each half can change freely behind it.

## 2. Code layout

```text
pipeline/
  pyproject.toml, environment.yml
  orgoxr/
    build.py            orgoxr build: every stage of a definition's steps, the checks, the package
    gates.py            correctness gates 1–5 as checks on a built step
    definitions.py      load and validate reaction YAML
    structures.py       RDKit 3D, atom maps (incl. mapped H), CIP labels (also from 3D), conformers
    xtb.py              GFN2-xTB/ALPB through tblite: ASE calculator, single points with bond orders and charges
    paths/
      engine.py         calculator per copy of the atoms, Sella minimization, finite-difference Hessians
      complexes.py      reactant and product complexes placed on the TS hints; E2's anti-periplanar conformer
      ts.py             TS guess (relaxed scan or fixed lengths); Sella saddle search; frequency check
      irc.py            IRC both directions; endpoint optimization
      conformers.py     conformers named by dihedrals; relaxed dihedral scans, the TS guess of a conformation step
      scan.py           relaxed constrained scans for barrierless steps
      segments.py       geodesic bridges; approach and departure scans, one molecule or several at once
    analysis/
      bonds.py          bond graphs from Wiberg orders, cross-checked by distance; clashes; normalized progress per bond
      charges.py        partial charges per frame
      arrows.py         bond roles; the anchor bond that times each arrow; later bond-electron matrices → arrow sets (S04)
    animation/
      align.py          relabel equivalent hydrogens; remove global rotation and translation; pin the centre
      timing.py         IRC coordinate and visual arc length; time warping, holds
      smooth.py         resampling to 150 frames; smoothing
      view.py           preferred viewing orientation per step; Newman and chair views for conformation steps
      curves.py         curved-arrow anchors and Bézier shape; the bulge side, chosen at the TS
      segments.py       approach and departure: which molecules are pulled along which lines; scan points to frames
    depiction.py        2D layout shared by every intermediate; wedges; base SVG per step
    stereo.py           stereoisomers of a stereochemistry lesson, built and laid out in one row; mirror images
    density.py          PySCF density: total, deformation, change (SN2, Diels–Alder)
    splats.py           the total density as Gaussian splats (JAX)
    lesson.py           a lesson's manifest entries and frame arrays, from the definition and the computed frames
    package.py          write, read and validate lesson packages
    qa/                 automated checks and storyboard renders
    cli.py              orgoxr validate | info | build | package; later qa | storyboard
  spikes/               spike and prototype scripts with their checks (S01, S02, B1.1, …)
  tests/
schema/                 reaction.schema.json, lesson.schema.json
content/reactions/      r1-sn2.yaml, r3-e2.yaml, …
client/
  package.json, vite.config.ts, tsconfig.json
  src/
    main.ts
    app/                bootstrap, desktop/XR mode, settings, store
    xr/                 session, reference spaces, hands, controllers, input abstraction
    lesson/             loader, data model, timeline sampler
    render/             atoms, bonds, arrows, charges, lone pairs, labels, density, stage, lighting
    ui/                 energy scrubber, 2D panel, menus, HUD
    interact/           grab / rotate / scale, scrub, arrow drawing
    exercise/           exercise flow, panel, validators and the attempt log
    debug/              performance overlay, frame inspector
  public/lessons/       built packages, written here by `orgoxr build` or `orgoxr package` (not committed)
  tests/                vitest (unit), Playwright (desktop screenshots)
    fixtures/r1-sn2/    the SN2 package, committed; CI validates it
validators/vectors/     golden test vectors shared by Python and TypeScript
```

## 3. Lesson package v1

One folder per lesson: `manifest.json` plus a single `lesson.bin`. The manifest holds byte offsets into the binary file, so a lesson loads in two requests and the client decodes straight into typed arrays.

- **Source of truth:** [`schema/lesson.schema.json`](../../schema/lesson.schema.json). `orgoxr validate` checks a package against it and against itself: the binary's length and hash, buffer shapes, indices and segments. CI runs it on the committed packages.
- **Version:** `orgoxr.lesson/1.0.0-draft.2`. K reviews it from the client side, and it freezes as 1.0.0 at G1. After that, only additive changes are allowed.
- **Example:** [`client/tests/fixtures/r1-sn2/`](../../client/tests/fixtures/r1-sn2/), a real build of the SN2 lesson: the approach, the IRC path and the departure, 210 frames.
- **Conventions:**
  - Atoms are indices into `atoms[]`, in atom-map order, the same in every step. Bonds within a step are indices into that step's `bonds[]`.
  - Units are Å, kcal/mol, seconds and elementary charges.
  - Energies are relative to the first frame of the first step. With GFN2-xTB they are qualitative: the shape of the profile holds, the numbers do not.
  - Building the same lesson twice gives the same bytes.

### Manifest

| Field | Content |
|---|---|
| `schema`, `id`, `title`, `module` | The version; the definition's id, title and module |
| `provenance` | Compiler version; method (`GFN2-xTB/ALPB(water)`) and solvent; SHA-256 of the definition as canonical JSON, so comments and line endings do not change it; `qualitative_energies` |
| `binary` | `lesson.bin`, its length and its SHA-256 |
| `atoms[]` | Element and atom-map number; an optional display label |
| `intermediates[]` | Id, atom-mapped SMILES and name; per atom, the formal charge, the number of lone pairs and the CIP label (or null) |
| `steps[]` | One entry per elementary step, with the fields below |
| `stereo` | A stereochemistry lesson only: how each pair of isomers relates (enantiomers, diastereomers), which isomers are chiral, each isomer's E/Z double bonds, and the mirror planes x = constant between an isomer and its mirror image |
| `depiction_2d` | The 2D panel ([ADR-14](#decisions-specific-to-the-build)): `size` of the drawing; per intermediate, `coords` of each atom in the same units, y down, or null for a hydrogen left implicit (atoms keep their place through the whole lesson); per intermediate, the `stereo` bonds drawn as wedge or hash, narrow end first; per step, a `base_svg` with every drawn atom and the bonds that stay the same, without charges or wedges. The client draws the changing bonds, wedges, charges and arrows over it. Double-bond sides come with the first lesson that needs them |
| `exercises[]` | The answer keys of the lesson's exercises, in the order a student meets them (`orgoxr.exercises`): each key's type id (`EX-…`), template, validator and step, and what the validator needs, e.g. a stereocentre and its neighbours by CIP priority, or a dihedral, its target and the atoms the student turns. Only types the definition lists and the compiler can build |

Each entry of `steps[]` contains:

| Field | Content |
|---|---|
| `id`, `from`, `to`, `kind` | Step id, its two intermediates, and `irc` \| `scan` \| `summary` \| `static`. A summary step shows structures and arrows only: no path was computed, every frame is interpolated, `ts_frame` is null and there is no `energy` array. A static step is one stereoisomer of a stereochemistry lesson, from its intermediate to itself, one frame; the client shows every static step at once |
| `qualitative` | True for scans and summaries; the client badges them |
| `ts_frame` | Frame of the transition state, or null |
| `frames` | The frame `count`, and a buffer view (offset, dtype, shape) for each array of the binary layout below |
| `segments[]` | Consecutive frame ranges that together cover every frame: `approach` \| `path` \| `departure` \| `hold`, each marked computed or `interpolated` |
| `bonds[]` | Every bond of the step's two intermediates: the atom pair, the role (`forming` / `breaking` / `changing` / `spectator`) and the Lewis order at the start and at the end. Wiberg orders above 0.1 also appear between atoms that never bond (O···Br reaches 0.12 at the SN2 TS), so a pair is listed only if one of the intermediates has the bond. A bond is `changing` when its Lewis order changes between two non-zero values, or when its Wiberg order moves by 0.3 or more. Only the non-spectator bonds are driven by `bond_orders` ([04-animation.md §4](04-animation.md#bonds)) |
| `arrows[]` | Source (lone pair or bond) → sink (atom or bond); `anchor_bond`, the bond whose normalized progress times the arrow; `group`, the arrow set (sets in different groups are equivalent alternatives, and group 0 is shown by default); display `number`; `bulge`, the side it bulges to, chosen at the TS, as a direction in the frame of three atoms (e1 = unit(b − a), e3 = unit(e1 × (c − a)), e2 = e3 × e1). The client rebuilds the arrow on every frame from these and the anchor rules of [04-animation.md §5](04-animation.md#5-curved-arrows) |
| `focus[]` | Per atom: 1 in a forming, breaking or changing bond; 0.5 when bonded to such an atom; 0 otherwise. Focus mode tones down the zeros |
| `view` | Preferred orientation ([04-animation.md §6](04-animation.md#6-default-view-and-placement)): a quaternion `[x, y, z, w]` that rotates package coordinates into the view frame (+x right, +y up, +z towards the viewer), and the pivot placed at the centre of the stage, which is the reactive centre at the origin |
| `annotations[]` | Optional captions on frames |

### Binary layout

The arrays are little-endian and frame-major, one after another for each step. Each starts on a 4-byte boundary, so a view such as `new Float32Array(buffer, offset, length)` needs no copy. Read the f16 arrays as `Uint16Array`, then decode them with three.js `DataUtils.fromHalfFloat` or upload them as `HalfFloatType` textures.

| Array | Type and shape | Unit | SN2 |
|---|---|---|---|
| `positions` | f32 [frames, atoms, 3] | Å, with the reactive centre at the origin | 28.8 KB |
| `energy` | f32 [frames] | kcal/mol; absent in a summary step | 0.6 KB |
| `s` | f32 [frames] | Å·√amu for IRC steps, 0 at the TS; in a summary step the share of its frames gone by, 0 to 1 | 0.6 KB |
| `t` | f32 [frames] | seconds at 1× speed, 0 at the first frame: the time map, slower where bonds change and eased at both ends | 0.6 KB |
| `bond_orders` | f16 [frames, bonds] | Wiberg; in a summary step the Lewis orders, blended | 4.5 KB |
| `charges` | f16 [frames, atoms] | e; in a summary step the formal charges, blended | 4.8 KB |
| `ao` (later) | f16 [representations, frames, atoms, 4] | SH coefficients | — |

The SN2 package (150 frames, 16 atoms, 15 bonds) is 40 KB of binary and a 4 KB manifest. With approach and departure segments and baked AO, a step of 210 frames × 30 atoms comes to about 200 KB, so a whole lesson without density stays around 1–2 MB.

### Electron density

`orgoxr density` writes two more files beside the manifest, for SN2 and Diels–Alder: `density.json` ([`density.schema.json`](../../schema/density.schema.json), `orgoxr.density/0.2.0`) and `density.bin`. They are apart from the package because they need PySCF and take an hour, while `orgoxr build` takes a minute and gives the same bytes each time. The client reads density.json with the lesson and fetches density.bin, 5 to 7 MB, only when the layer is first shown.

| Array, per step | Type and shape | Content |
|---|---|---|
| `splats` | f32 [keyframes, splats, 10] | The valence density: each splat's electrons, its centre's offset from the atom it moves with (Å), and its covariance (Å²) |
| `deformation` | meshes | The density less the free atoms': its surfaces at ±0.1 e/Å³, at every keyframe |
| `change` | meshes | The density less the step's first frame's, carried along with the atoms: its surfaces at ±0.05 e/Å³ |

A field's meshes share four arrays, and `parts` says where each begins: `places`, u16 [vertices, 4], a vertex's x, y and z in the keyframe's cube and the weight of the nearer of its two nearest atoms; `normals`, i8 [vertices, 4]; `atoms`, u8 [vertices, 4], those two atoms; and `indices`, u16 [triangles, 3]. The client uses them where they lie in the file, with nothing to compute or copy.

density.json also has the checks of every keyframe ([density-fidelity.md](density-fidelity.md)), and the answer key of EX-D-COMPARE, which needs the change field and so cannot come from `orgoxr build`.

**Not in the SN2 package yet:**

- AO.

## 4. Client architecture

### Frame loop

The loop is `renderer.setAnimationLoop`, at the locked XR frame rate (72 or 90 Hz, ADR-17). Each frame runs these steps in order:

1. **Input.** Hands, controllers or mouse become normalized `pointer` and `grab` events.
2. **Interaction.** Update the molecule's pose, scrub position and UI state.
3. **Timeline.** Advance time t when playing, using the step's time map and the chosen speed.
4. **Sample the lesson at t.** Interpolate positions between stored frames (Catmull–Rom), bond orders and charges (linear), and arrow progress inside each arrow's window.
5. **Upload.** Write the sampled state into preallocated instance buffers (partial buffer updates).
6. **Render** the layers in fixed order:
   1. stage and contact shadow;
   2. opaque molecule (atoms and bonds);
   3. arrows;
   4. additive effects (charges);
   5. density;
   6. panels and text.

**No allocations happen inside the loop.** Scratch typed arrays are created when a lesson loads, which avoids garbage-collection hitches. Shaders are compiled and warmed up while a lesson loads, before playback starts.

### Modules

| Module | Responsibility |
|---|---|
| `app/store` | Small observable store: lesson, step, t, playing, speed, representation, toggles (hydrogens, labels, charges, density, focus), mode |
| `xr/` | Starts `immersive-ar` with hand tracking, hit test and anchors when available. Falls back to desktop. Unifies hands, controllers and mouse into one input model |
| `lesson/` | Fetch and decode; immutable data model; `sample(t, out)` fills a `LessonState` |
| `render/` | One renderer per element type. Atoms and bonds are drawn instanced in a single call each. See [03-visual-design.md](03-visual-design.md) |
| `ui/` | Energy scrubber with TS/intermediate markers; 2D skeletal panel drawn by the client; menus |
| `interact/` | Grab, rotate, two-hand scale, scrub, desk placement; arrow drawing later |

### Decisions specific to the build

| ID | Decision | Status |
|---|---|---|
| ADR-02 | One three.js/WebXR app (option B), gated by spike S09 | Proposed |
| ADR-13 | Instanced meshes with per-pixel normals, not impostors; one custom lit shader; ambient occlusion baked in the pipeline; inverted-hull outlines; Neutral tone mapping; 4x MSAA; no post-processing ([03-visual-design.md](03-visual-design.md)) | Decided |
| ADR-14 | 2D skeletal panel: per-step base depictions rendered as RDKit SVG by the pipeline and rasterized into an atlas at load; changing bonds, arrows and highlights drawn as vector overlays at the pipeline's 2D coordinates. No texture uploads during playback; no RDKit.js in the client | Proposed |
| ADR-15 | All animation shaping (alignment, smoothing, time warping, view orientation) happens in the pipeline. The client only interpolates | Proposed |
| ADR-16 | Vanilla three.js + TypeScript, with IWSDK for input, grabbing and UI. No React Three Fiber. The three.js build is pinned to IWSDK's | Proposed (confirmed by S09) |
| ADR-17 | Frame rate: A/B 72 Hz vs 90 Hz in passthrough during S09, then lock it | Open |

## 5. Development loop

- **Pipeline.** `orgoxr build content/reactions/r1-sn2.yaml` runs every stage in WSL and writes `client/public/lessons/r1-sn2/` when all its checks pass, in about 20 s for SN2. `orgoxr storyboard r1-sn2` (W4) will give a contact sheet of key frames.
- **Desktop.** Run `npm --prefix client run dev` and open Chrome at `http://localhost:5173`. The Immersive Web Emulator gives XR input on the desktop. Most iteration happens here.
- **Quest.**
  - USB with developer mode: run `adb reverse tcp:5173 tcp:5173`, then open `http://localhost:5173` in Quest Browser.
  - Without developer mode: `npm --prefix client run quest` serves HTTPS on the LAN with a self-signed certificate, and Quest Browser opens the Wi-Fi address after one warning ([client/README.md](../../client/README.md)).
  - Remote debugging via `chrome://inspect`. On-device check at least once a day.
- **Fixtures.** The SN2 package in `client/tests/fixtures/r1-sn2/` keeps the client independent of the pipeline. It is a real build, rewritten with `--out client/tests/fixtures/r1-sn2` when the pipeline changes; a pipeline test fails once it no longer matches the definition.
