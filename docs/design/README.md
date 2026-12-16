# Design documents (D1.4)

The design set that proposal §2.8 lists, drawn from the system as it is built (14 Dec 2026), not as first planned. The diagrams are Mermaid, so GitHub draws them and they change with the code in the same pull request.

- **The lesson package schema** takes the place of an ER diagram: [`schema/lesson.schema.json`](../../schema/lesson.schema.json). It is described in [architecture §3](../build/01-architecture.md#3-lesson-package-v1).
- **The test plan** is [quality](../build/07-quality.md), with the suites as they run below.
- **UI mockups** are the running client itself, rather than Figma.

Where the build changed the proposal, the diagrams follow the build:

- one three.js/WebXR app for the headset and the desktop, not Unity plus a web version (C3);
- Sella with GFN2-xTB through tblite, not autodE or pysisyphus;
- splats for the total density, but ± isosurfaces for the two signed fields ([ADR-05](../plan/05-decisions.md#adr-05-density-representation-and-fitting)).

## 1. Use cases

```mermaid
flowchart LR
  student([Student])
  instructor([Instructor or TA])
  author([Content author])
  subgraph App["OrgoXR app: Quest 3 or desktop browser"]
    play[Play a reaction forward and back on its energy profile]
    turn[Grab, turn and scale the molecule]
    link[Point at an atom in 3D or in the 2D drawing]
    density[Show the electron density]
    exercise[Solve an exercise: orient, rank, label, set a conformation, predict, draw arrows]
  end
  subgraph Pipeline["Mechanism compiler: orgoxr, offline"]
    define[Write a reaction definition]
    build[Compile a lesson: orgoxr build]
    dens[Add density: orgoxr density]
    arrows[Check the arrows: orgoxr arrows]
    review[Review the lesson and its arrows]
  end
  student --- play & turn & link & density & exercise
  instructor --- review & play
  author --- define & build & dens & arrows
```

## 2. Data flow

```mermaid
flowchart LR
  yaml["Reaction definition<br/>content/reactions/*.yaml<br/>atom-mapped SMILES, steps, hints"] --> check["definitions:<br/>parse, check, derive missing arrows"]
  check --> rdkit["RDKit: 3D structures, CIP labels,<br/>complexes, conformers"]
  rdkit --> path["xTB (tblite) + Sella:<br/>TS search, IRC, relaxed scans"]
  path --> frames["animation: align, resample,<br/>smooth, time map, segments"]
  frames --> lesson["lesson.assemble:<br/>bond roles, arrows, 2D depiction,<br/>exercise answer keys"]
  lesson --> gates{"gates 1–5"}
  gates -- pass --> pkg["Lesson package<br/>manifest.json + lesson.bin"]
  gates -- fail --> work["work folder only"]
  pkg --> pyscf["orgoxr density:<br/>PySCF B3LYP/def2-SVP,<br/>splats, and isosurface meshes"]
  pyscf --> dj["density.json + density.bin"]
  pkg --> client["Client (three.js / WebXR)"]
  dj --> client
  client --> log["Attempt log<br/>(local storage, no personal data)"]
```

## 3. Modules (class diagram)

```mermaid
classDiagram
  direction LR
  class main {
    scene graph, frame loop
  }
  class LessonTimeline {
    playing, speed, clock
    place(time) Place
    seek(time)
  }
  class MoleculeView {
    update(positions, frame)
    atomAt(ray) number
  }
  class ArrowView {
    update(positions, frame, time)
  }
  class EnergyPanel {
    setState(), setCursor(), setDensity()
    hit(uv) PanelAction
  }
  class IsomerPanel
  class SkeletalPanel {
    load(renderer)
    update(step, frame, time)
    atomAt(uv), highlight(atom)
  }
  class DensityView {
    show(mode), next
    update(step, frame, positions)
  }
  class ExerciseController {
    onAction(action)
    pick(ray) bool
    update(seconds) bool
  }
  class Run {
    task, attempts, hints, outcome
    check(verdict), hint(), next()
  }
  class ExercisePanel {
    show(view), setDial(value)
    hit(uv) PanelAction
  }
  class validators {
    cip, choice, orient, dihedral, rank, arrow, turn
  }
  class Pointers {
    hands and controllers
    buzz()
  }
  class MousePointer
  class MouseTurner
  main --> LessonTimeline
  main --> MoleculeView
  main --> ArrowView
  main --> EnergyPanel
  main --> IsomerPanel
  main --> SkeletalPanel
  main --> DensityView
  DensityView --> SplatCloud
  main --> ExerciseController
  main --> Pointers
  main --> MousePointer
  main --> MouseTurner
  ExerciseController --> Run
  ExerciseController --> ExercisePanel
  ExerciseController --> validators
  ExerciseController --> MoleculeView
  Pointers ..> EnergyPanel : hit
  Pointers ..> ExercisePanel : hit
```

The pipeline's modules, by the stage they serve ([reaction pipeline](../build/02-reaction-pipeline.md)):

```mermaid
classDiagram
  direction LR
  class definitions {
    load()
    check()
    numbered()
  }
  class structures {
    bonds()
    cip_labels()
    bond_labels()
    embed()
  }
  class build {
    build(definition, out)
  }
  class paths {
    complexes
    conformers
    ts
    irc
    segments
    engine
  }
  class animation {
    align
    smooth
    timing
    view
    curves
    segments
  }
  class analysis_bonds {
    Wiberg graphs
    mismatches
  }
  class analysis_arrows {
    push()
    derive()
    role()
    anchor()
  }
  class gates {
    topology
    TS
    stereo
    sanity
    arrows
  }
  class lesson {
    assemble()
  }
  class depiction {
    depict(): 2D layout and SVGs
  }
  class exercises {
    keys(): answer keys
  }
  class validators {
    the reference validators
  }
  class package {
    write()
    read()
    validate()
  }
  class density {
    compute()
    write()
    validate()
  }
  class splats {
    sequence()
    check()
  }
  class surfaces {
    surface()
    distance()
  }
  build --> definitions
  build --> paths
  build --> animation
  build --> gates
  build --> lesson
  build --> package
  lesson --> depiction
  lesson --> exercises
  lesson --> analysis_arrows
  exercises --> validators
  gates --> analysis_bonds
  definitions --> analysis_arrows
  definitions --> structures
  density --> package
  density --> splats
  density --> surfaces
  density --> exercises
```

## 4. Sequences

**A reaction is compiled and reviewed.**

```mermaid
sequenceDiagram
  actor Author
  participant CLI as orgoxr
  participant Defs as definitions
  participant Path as paths (xTB + Sella)
  participant Gates as gates
  participant Pkg as package
  actor Reviewer
  Author->>CLI: orgoxr validate r1-sn2.yaml
  CLI->>Defs: load, check (arrows derived where missing, gate 5 bookkeeping)
  Defs-->>CLI: problems or OK
  Author->>CLI: orgoxr build r1-sn2.yaml
  CLI->>Path: complex, TS search, frequencies, IRC, approach and departure scans
  Path-->>CLI: frames, energies, Wiberg orders
  CLI->>Gates: topology, TS mode, stereo from 3D, sanity, arrow windows
  alt every gate passes
    CLI->>Pkg: write manifest.json and lesson.bin
  else a gate fails
    CLI-->>Author: report.json, package only in the work folder
  end
  Author->>CLI: orgoxr density r1-sn2.yaml (optional)
  Reviewer->>Pkg: opens the lesson in the app, signs off (gate 6)
```

**A student solves an exercise.**

```mermaid
sequenceDiagram
  actor Student
  participant Input as Pointers / mouse
  participant EC as ExerciseController
  participant Run
  participant V as validators
  participant Panel as ExercisePanel
  participant Log as attempt log
  Student->>Input: presses Exercise on the panel
  Input->>EC: onAction(exercise)
  EC->>Panel: show(prompt, buttons, dial)
  Student->>Input: turns the molecule, turns the dial, or picks an atom
  Input->>EC: twist / pick / spin
  Student->>Input: presses Check (or R/S, E/Z)
  Input->>EC: onAction(check)
  EC->>V: orient / dihedral / cip / choice / rank / arrow (geometry on screen, answer key)
  V-->>EC: verdict (passed, measured)
  EC->>Run: check(verdict)
  EC->>Log: record(attempt, measured, hints, seconds)
  alt passed, or shown after three tries
    EC->>Panel: feedback, Next or Done
    opt the key says then: play
      EC->>EC: end, play the step from its start
    end
  else wrong
    EC->>Panel: what was off, Hint
  end
```

Drawing arrows, the proposal's own example, follows the same sequence. The student picks a start and an end for each arrow, and the check is VAL-ARROW against every set the intermediates allow (`analysis.arrows.derive`).

## 5. States

**A task of an exercise** (FR-X04):

```mermaid
stateDiagram-v2
  [*] --> Open
  Open --> Open: hint (up to two levels)
  Open --> Open: wrong answer (attempts < 3)
  Open --> Passed: right answer
  Open --> Shown: third wrong answer
  Passed --> [*]: Next / Done
  Shown --> [*]: Next / Done
  Passed --> Playing: key says then play
  Shown --> Playing: key says then play
  Playing --> [*]
```

**Playback:**

```mermaid
stateDiagram-v2
  [*] --> StartHold
  StartHold --> Step: 0.6 s at 1×
  Step --> IntermediateHold: a step ends, more follow
  IntermediateHold --> Step: 1.5 s at 1×
  Step --> EndHold: the last step ends
  EndHold --> StartHold: 1.4 s at 1×, loop
  Step --> Paused: Pause, or scrub
  Paused --> Step: Play
  Step --> Exercise: Exercise
  Paused --> Exercise: Exercise
  Exercise --> Paused: Exit
  Exercise --> Step: answered, then play
```

## 6. Tests

| Suite | Where | What it covers | Runs |
|---|---|---|---|
| Pipeline units and gates | `pipeline/tests` (pytest) | definitions, structures, paths, animation, gates, packages, derived arrows, exercise keys, density fields and splats | CI on every PR (without the xTB build) |
| Byte-identical rebuild | `test_build_reproduces_the_committed_lesson` | `orgoxr build` of every committed lesson gives the same bytes | in WSL, before each PR (needs tblite and Sella) |
| Validator parity | `validators/vectors/v1.json` in pytest and vitest | the same verdicts in Python and TypeScript | CI |
| Client units | `client/tests` (vitest) | decoding, timeline, arrows, labels, exercises, the 2D panel's geometry, density surfaces and cloud | CI |
| Schema | `orgoxr validate` | every definition and committed package | CI |
| In the browser | preview of the dev server | every new feature, by hand, with screenshots in its PR | each PR |
| On the Quest | OVR Metrics, scripted run | frame rate (NFR-01) | not run yet |
