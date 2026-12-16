# Interaction and UI

Part of the [build plan](README.md). Owner: K.

## 1. Principles

- **Direct manipulation first.** The molecule and the energy curve are the controls. Menus come second.
- **Everything within reach.** Seated use; content between 30 and 60 cm; no leaning, no locomotion.
- **One mental model on both platforms.** Desktop mode offers the same actions as the headset, through mouse and keys.
- **Quiet UI.** Panels are small and get out of the way while the reaction plays.

## 2. Scene layout (mixed reality)

```text
               [ info / controls ]          (right, ~30°, small)
[ 2D drawing ]        ⚛ molecule             (stage ~45 cm ahead, just above the desk)
   (left, ~30°)  ───── energy curve ─────    (below and in front of the molecule, slightly curved)
```

- **Stage.** A subtle disc on the desk, under the molecule, with a contact shadow. It shows where the molecule lives and where to reach.
- **Panels** turn to face the user and stay where they were placed. A recenter button puts everything back.

## 3. Actions

| Action | Hands | Touch controllers | Desktop |
|---|---|---|---|
| Place on desk | Look at the desk, pinch (hit test) | Point + trigger | — |
| Move / rotate molecule | Grab (pinch or palm), move and twist | Grip + move | Left-drag orbits the camera |
| Scale | Two-hand pinch, spread or close | Both grips | Mouse wheel |
| Scrub | Pinch the handle on the energy curve and slide; pinch on the curve to jump | Trigger on the handle | Drag the slider; ← / → one frame; Shift for fine steps |
| Play / pause | Button on the curve panel | A | Space |
| Speed (0.25×, 0.5×, 1×, 2×) | Panel | Panel | 1–4 |
| Previous / next step | Panel | Panel | PageUp / PageDown |
| Representation (ball-and-stick, stick, space-filling) | Panel | Panel | R |
| Toggles: hydrogens, labels, charges, arrows, focus | Panel | Panel | H, L, C, A, F |
| Electron density: total, bonding, change, off (SN2, Diels–Alder) | Panel: **Density** goes round them, and names the one shown | Panel | D |
| Reset pose / recenter | Panel | B | Home |

**Exercise interactions come later** ([06-roadmap.md](06-roadmap.md) W7–W8):

- orient the molecule;
- set a dihedral by grabbing a bond and twisting;
- draw arrows by pinch-dragging, with snapping to lone pairs, bonds and atoms;
- for exercise targets: enlarged invisible colliders and commit on release (see [ADR-02](../plan/05-decisions.md#adr-02-client-architecture) facts on hand-tracking precision).

## 4. Feedback

- **Hover.** A soft highlight on whatever a hand or ray would grab.
- **Grab.** Atoms brighten slightly while held. Controllers give a short haptic pulse when something is grabbed or snaps.
- **Scrubbing.** The handle shows ticks at the TS and at intermediates. With controllers, passing a tick gives a small haptic pulse.

## 5. Panels

- **Look.** Rounded rectangles with semi-opaque dark backgrounds, so they stay readable over any real background. One typeface (Inter, SDF-rendered). Text at least 1 cm tall at 50 cm.
- **Colour meanings, shared with the 3D view:**
  - changing bonds tinted towards the arrow colour;
  - arrows Okabe–Ito orange;
  - TS gold.

  The exact values are in the [visual design](03-visual-design.md), and the reasons in [04-animation.md](04-animation.md).
- **Energy panel.**
  - the curve over the reaction coordinate s_IRC (not time), with the R / TS‡ / I / P markers; approach and departure segments drawn as scan or dashed "interpolated";
  - a bright dot that follows playback;
  - the handle;
  - the step name and the solvent;
  - a "qualitative" badge on scanned steps.
- **2D panel.** The client draws the skeletal formula from the pipeline's 2D coordinates (ADR-14):
  - bonds change in step with 3D (dashed while partial);
  - arrows appear in 2D in their windows;
  - an atom hovered in 3D highlights in 2D, and vice versa.

## 6. Onboarding (first run)

1. "Tap your desk" places the stage.
2. A ghost hand shows how to grab and turn the molecule.
3. A ghost hand drags the scrubber handle.

Each hint disappears after the user has done the action once.

## 7. Desktop mode

- **Layout.** The 3D view sits in the centre, the 2D panel on the left, and the energy scrubber with the controls along the bottom.
- **Panels.** The same panels are drawn as HTML overlays rather than in-scene.
- **Use.** Desktop mode is both the no-headset version (O5) and the main development and review environment.
