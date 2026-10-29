# B2.1: smoothing, time map and default view

**Result: done, 29 Oct 2026.** Issue [#33](https://github.com/eyupbasaran/OrgoXR/issues/33). Covers animation steps 6, 10 and 11 of [04-animation.md §2](../04-animation.md#2-from-irc-to-frames), on the frames of [B1.1](b11-frames.md).

**Task.** Three things, all written into the lesson package:

- smooth out integrator noise, within strict gates;
- give the frames a playing time that slows down where the bonds change;
- choose the view the client starts from.

Reproduce in the WSL2 environment, after [B1.1](b11-frames.md):

```bash
python pipeline/spikes/b21_smooth.py
orgoxr package content/reactions/r1-sn2.yaml --frames ~/orgoxr-runs/r1-sn2/b21/frames.npz --out client/tests/fixtures/r1-sn2
```

The script takes about 4 s and reads `~/orgoxr-runs/r1-sn2/b11/frames.npz`. It writes these files to `~/orgoxr-runs/r1-sn2/b21/`:

- `frames.npz`, in the B1.1 layout: the smoothed positions with their new energies, bond orders and charges;
- `package/`, the lesson package;
- `report.json`;
- the two figures below.

## Method

1. **Smoothing (step 6, `animation.smooth`).**
   - **Filter.** A Savitzky–Golay filter (window 9, order 3) runs along the frames and gives SG(x). Each frame then moves to x + τ(SG(x) − x).
   - **Taper.** The weight τ is 0 on the first frame, the TS and the last frame, and rises linearly to 1 over 5 frames, so those three frames stay exact. The filter is linear, so the reactive centre stays at the origin.
   - **Gates.** Each is measured against the B1.1 frames:
     - no atom moves more than 0.03 Å;
     - no pair of atoms comes more than 0.05 Å closer;
     - no frame's GFN2-xTB energy changes by more than 0.3 kcal/mol;
     - the TS stays the highest frame.

     If a gate fails, the window halves to 5; if that fails too, the frames stay as they were.
   - **Analysis.** tblite then evaluates the smoothed frames again. The reaction coordinate *s* stays that of B1.1.
2. **Time map (step 10, `animation.timing.time_map`).** It runs when the package is written.
   - **Warp.** Between two frames, r is how far the Wiberg orders of the changing bonds (C–O and C–Br here) move, Gaussian-smoothed with σ = 8 frames. The step takes 1 + 2r/r_max time units, so the fastest bond change plays at most 3× slower than the rest.
   - **Easing,** only at the two ends: the speed ramps up linearly over the first 0.4 s and down over the last 0.4 s, so the position follows 2t² inside each ramp. With ramps of half the playing time, this is the ease-in-out of 04-animation §3.
   - **Length.** The path takes 3.5 s at 1× speed.
3. **Default view (step 11, `animation.view`).** It runs when the package is written.
   - **Axes.** PCA of the core atoms (the atoms of the changing bonds and their neighbours) over all frames.
   - **Horizontal.** The largest axis lies horizontal. Its sign puts the start of the first arrow, the incoming hydroxide, on the left.
   - **Depth and roll.** The view looks along the smallest axis, so the motion lies in the image plane. It then rolls about the horizontal axis in 5° steps, to where the core atoms come least close on screen over all frames.
   - **Up.** It turns so that the rest of the molecule sits above the reacting bonds.
   - **Stored** as a quaternion, with the pivot at the reactive centre (the origin).

## Checks

| Check | Result |
|---|---|
| Smoothing passes its four gates | Pass, with window 9. Largest atom shift 0.0043 Å (gate 0.03); pairs at most 0.0037 Å closer (gate 0.05); energies change by at most 0.10 kcal/mol (gate 0.3); the TS still the highest frame |
| The TS and both ends unchanged | Pass, bit for bit |
| The reactive centre stays at the origin | Pass |
| No atom moves more than 0.15 Å between frames (gate 4) | Pass. Largest step 0.057 Å |
| No jumps: step ratio between neighbouring frames ≤ 1.5 | Pass. 1.13, down from 1.20 |
| No oscillation: turns between consecutive displacements ≤ 45° | Pass. Largest turn 15.4°, down from 22.8° |
| The TS is the highest frame | Pass. Barrier 10.45 kcal/mol |
| The ends keep their bond graphs and stereo; no clash (gates 1, 3 and 4) | Pass. S → R; closest contact 1.44 × the covalent-radius sum |
| Time map: 0 to 3.5 s, warp ≤ 3× | Pass. Warp 2.98× |
| Default view: hydroxide on the left, bromide on the right | Pass. O at x = −3.4 Å in the first frame, Br at +4.2 Å in the last |
| The package validates | Pass |

Two runs give bitwise identical frames. The package that `orgoxr package` writes from `frames.npz` is byte-identical to the one the script writes.

![What smoothing moved, the kinks before and after, and the playback speed over the 150 frames](assets/b21-frames.png)

The plot shows:

- **Smoothing is small:** at most 0.004 Å, a seventh of the gate.
- **It removes jitter, not shape.** The kink plot shows, per frame, how much any atom's step changes from one frame to the next. It loses its frame-to-frame noise, but the two humps stay, as an order-3 filter should keep them:
  - around frame 28, the hydroxide's hydrogen turns as it approaches;
  - around frame 95, the C–O bond completes (B1.1), the hydroxide stops, and the methyl hydrogens turn.
- **Playback slows to a third of its cruising speed** around frame 67, just after the TS: 25 against 74 frames per second at 1×.
  - The TS is early, so 76% of the C–O change and 66% of the C–Br change come after it.
  - The TS itself plays at 26 frames per second, still in slow motion, and is reached 1.34 s into the 3.5 s.

![The first frame, the TS and the last frame in the default view](assets/b21-view.png)

## Findings

1. **The B1.1 frames carried little noise.** Window 9 passed every gate at the first try, with wide margins. The gates will matter more on noisier paths, such as the relaxed scans of SN1.
2. **The slow motion follows the bonds, not the TS.** With an early TS, slowing down around the TS frame would rush the part where the bonds actually change. The ‡ marker still appears at the TS ([04-animation.md §4](../04-animation.md#transition-state)).
3. **A strictly side-on view cannot fully separate the umbrella.**
   - At the TS, the carbon's three substituents lie nearly in the plane perpendicular to O–C–Br. Any view that keeps that axis in the image plane stacks them along one vertical line.
   - The roll keeps them at different heights, but two carbons still overlap partly in the drawing.
   - On the headset, stereo depth and free rotation make up for it.
   - A small tilt about the vertical axis would show the umbrella better, at the price of motion leaving the image plane a little. That is for the Friday review.

## Next

- **K:** the SN2 package now carries `view` and the warped `t` ([01-architecture.md §3](../01-architecture.md#3-lesson-package-v1)).
- **B2.3 ([#35](https://github.com/eyupbasaran/OrgoXR/issues/35)):** arrow bulges and the 2D depiction.
- **B2.2 ([#34](https://github.com/eyupbasaran/OrgoXR/issues/34)):** fragment charges and δ levels.
- **Stage 7:** approach and departure segments, 1 s each at 1×. The easing then moves to their outer ends.
