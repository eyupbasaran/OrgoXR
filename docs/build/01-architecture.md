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
    ANA -.-> DEN["Density splats<br/>SN2, Diels–Alder"]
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
    definitions.py      load and validate reaction YAML
    structures.py       RDKit 3D, atom maps (incl. mapped H), CIP labels (also from 3D), conformers
    xtb.py              GFN2-xTB/ALPB through tblite: ASE calculator, single points with bond orders and charges
    paths/
      engine.py         calculator per copy of the atoms, Sella minimization, finite-difference Hessians
      complexes.py      reactant and product complexes placed on the TS hints
      ts.py             TS guess (relaxed scan or fixed lengths); Sella saddle search; frequency check
      irc.py            IRC both directions; endpoint optimization
      scan.py           relaxed constrained scans for barrierless steps
      segments.py       geodesic bridges; approach and departure segments
    analysis/
      bonds.py          bond graphs from Wiberg orders, cross-checked by distance; clashes; normalized progress per bond
      charges.py        partial charges per frame
      arrows.py         bond-electron matrices → arrow sets → timing windows
    animation/
      align.py          relabel equivalent hydrogens; remove global rotation and translation; pin the centre
      timing.py         IRC coordinate and visual arc length; time warping, holds
      smooth.py         resampling to 150 frames; smoothing
      view.py           preferred viewing orientation per step
    depiction.py        2D coordinates aligned across steps; bond drawing hints
    density/            PySCF density and splat fitting (SN2, Diels–Alder)
    package.py          write and validate the lesson package
    qa/                 automated checks and storyboard renders
    cli.py              orgoxr build | qa | storyboard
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
    exercises/          exercise flow and validators (later)
    debug/              performance overlay, frame inspector
  public/lessons/       built packages (copied by `npm run lessons`; not committed)
  tests/                vitest (unit), Playwright (desktop screenshots)
validators/vectors/     golden test vectors shared by Python and TypeScript
```

## 3. Lesson package v1

One folder per lesson: `manifest.json` plus a single `lesson.bin`. The manifest holds byte offsets into the binary file, so a lesson loads in two requests and the client decodes straight into typed arrays.

### Manifest (summary of fields)

| Field | Content |
|---|---|
| `schema`, `id`, `title`, `module`, `provenance` | Version; method (GFN2-xTB/ALPB); input hash; compiler version; `qualitative_energies` |
| `atoms[]` | Element, atom-map number, display label. The order is fixed for the whole lesson |
| `intermediates[]` | SMILES, formal charges, lone-pair counts, CIP labels |
| `steps[]` | One entry per elementary step, with the fields below |
| `depiction_2d` | 2D coordinates per atom for each intermediate, aligned so atoms keep their place across steps; bond drawing hints (double-bond side, wedge/hash); per step, a base SVG with atoms and unchanged bonds ([ADR-14](#decisions-specific-to-the-build)) |
| `exercises[]` | Later |

Each entry of `steps[]` contains:

| Field | Content |
|---|---|
| `kind` | `irc` \| `scan` \| `summary` |
| `segments[]` | Ranges of frames: `approach` \| `path` \| `departure` \| `hold` |
| `frames` | Count, plus offsets of `positions` (float32), `bond_orders` (float16), `charges` (float16), `ao` (float16, 4 SH coefficients per atom per representation), `energy` (float32), `s` (reaction coordinate, float32), `t` (playback time, float32) |
| `time_map` | Normalized playback time per frame (the time warping) |
| `ts_frame` | Frame of the transition state |
| `bonds[]` | Every atom pair whose order exceeds 0.1 anywhere; role (`forming` / `breaking` / `changing` / `spectator`); start and end orders |
| `arrows[]` | Source (bond or lone pair) → sink (atom or bond); anchor bond for timing; bulge direction in a local frame of the anchor atoms ([04-animation.md §5](04-animation.md#5-curved-arrows)); equivalence group; display number |
| `focus[]` | Per-atom weight (1 = reactive centre, 0 = far spectator), used by focus mode |
| `view` | Preferred orientation (quaternion) and pivot for the step |
| `annotations[]` | TS ‡, intermediate names, short captions |
| `density` | Optional: keyframes and splat buffers |

### Binary layout

The data is little-endian, with arrays laid out frame-major.

| Array | Size for 200 frames × 30 atoms × 40 bonds |
|---|---|
| positions `f32[frames × atoms × 3]` | 72 KB |
| bond orders `f16[frames × bonds]` | 16 KB |
| charges `f16[frames × atoms]` | 12 KB |
| ao `f16[representations × frames × atoms × 4]` | 96 KB (two representations) |
| energy `f32[frames]` | 1 KB |

That is about 200 KB per step, so a whole lesson without density stays around 1–2 MB. Density adds a few MB for SN2 and Diels–Alder.

The JSON Schema in `schema/lesson.schema.json` is the source of truth. CI validates every built package against it. After v1 (G1), only additive changes are allowed.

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

- **Pipeline.** Run `orgoxr build content/reactions/r1-sn2.yaml`, which writes `client/public/lessons/r1-sn2/`. Run `orgoxr storyboard r1-sn2` to get a contact sheet of key frames.
- **Desktop.** Run `npm run dev` and open Chrome. The Immersive Web Emulator gives XR input on the desktop. Most iteration happens here.
- **Quest.**
  - USB with developer mode: run `adb reverse tcp:5173 tcp:5173`, then open `http://localhost:5173` in Quest Browser.
  - Without developer mode: serve HTTPS on the LAN.
  - Remote debugging via `chrome://inspect`. On-device check at least once a day.
- **Fixtures.** A tiny SN2 lesson in `client/tests/fixtures/` keeps the client tests independent of the pipeline.
