# B1.1: the SN2 path as 150 animation frames

**Result: done, 26 Oct 2026.** Issue [#28](https://github.com/eyupbasaran/OrgoXR/issues/28). Covers animation steps 2–5 of [04-animation.md §2](../04-animation.md#2-from-irc-to-frames).

**Task.** Order the S02 IRC frames reactant → TS → product, relabel equivalent spectator hydrogens, align them with mass-weighted Kabsch outward from the TS (the reactive centre pinned by translation only), and resample to 150 frames by visual arc length with the TS frame kept exact.

Reproduce in the WSL2 environment, after [S02](s02-sn2.md):

```bash
python pipeline/spikes/b11_frames.py
```

It takes about 5 s and reads `~/orgoxr-runs/r1-sn2/s02/path.npz`. It writes these files to `~/orgoxr-runs/r1-sn2/b11/`:

- `frames.npz`: 150 frames with positions, energies, Wiberg bond orders, charges, *s* and an "interpolated" flag;
- `frames.extxyz`;
- `report.json`;
- the plot below.

## Method

The code is in `orgoxr.animation`, plus `paths.irc.settled` and `paths.segments.bridge`.

1. **Order and cut the tails (step 2).** S02 already joins the branches reactant → TS → product; the script checks this. Each branch then ends at whichever comes first:
   - the first point within 0.3 kcal/mol of the lowest energy the branch reaches;
   - its first turn sharper than 45° between consecutive steps, measured in mass-weighted coordinates.

   If the minimized end lies more than 0.3 kcal/mol below that point, a geodesic bridge leads to it. Its frames are flagged "interpolated".
2. **Relabel (step 3).** The interchangeable hydrogens of CH₃ and CH₂ are matched to the neighbouring frame by Hungarian assignment, working outward from the TS.
3. **Align and pin (step 4).**
   - Each frame is superposed on its already aligned neighbour by mass-weighted Kabsch, outward from the TS.
   - Every frame is then translated so that the SN2 carbon sits at the origin. The reactive centre is the heavy atom shared by the forming and the breaking bond.
4. **Resample (step 5).**
   - The visual arc length counts heavy atoms fully and spectator hydrogens at 0.25.
   - Each side of the TS gets frames evenly spaced in it, so the TS is one of the 150 frames, unchanged.
   - Between IRC points the positions are interpolated linearly. The points are dense (0.1 Å·√amu apart).
5. **Analysis.** tblite single points on the 150 frames give the energy, the bond orders and the charges.

## Checks

| Check | Result |
|---|---|
| The path runs reactant → TS → product | Pass |
| 150 frames; the TS and both ends exact | Pass. The TS is frame 59 |
| The reactive centre (C2) stays at the origin | Pass |
| No atom moves more than 0.15 Å between frames (gate 4) | Pass. Largest step 0.057 Å |
| No jumps: the largest atom step of a frame stays within 1.5× of its neighbour's | Pass. Largest ratio 1.20 |
| The TS is the highest frame | Pass. Barrier 10.45 kcal/mol, the same as S02 |
| The ends keep their bond graphs and stereo (gates 1 and 3) | Pass. S at the first frame, R at the last |
| No clash (gate 4) | Pass. Closest contact 1.44 × the sum of covalent radii |

![Per-atom step per frame, energy and bond orders over the 150 frames](assets/b11-frames.png)

The plot shows:

- the steps change smoothly everywhere;
- O approaches steadily up to the TS (frame 59);
- the C–O bond completes around frame 95. There the nucleophile stops and the departing bromide takes over the motion. This turn belongs to the minimum-energy path itself; it is not noise.

## Numbers

| Quantity | Value |
|---|---|
| IRC points kept | 74 of 214 on the reactant side, 142 of 221 on the product side |
| Cut points above the minimized ends | 0.28 and 0.29 kcal/mol, so no bridges were needed |
| First and last frame | O···C 3.47 Å; C···Br 4.42 Å |
| Visual arc length | 0.99 Å before the TS, 1.52 Å after it; 0.017 Å between frames |
| *s* (IRC coordinate) | −7.4 to +14.2 Å·√amu |
| Rigid motion the alignment removed | Up to 0.44° of rotation and 0.005 Å of drift |
| Relabelled frames | 0. On a continuous IRC the labels never swap; relabelling matters at joins |

## Findings

1. **The stalled IRC tails are noise and must go.**

   The first version resampled the whole IRC. It failed the jump check: the largest step ratio was 3.1. The two branch ends fill the S02 IRC with points where Sella's integrator zigzags on the flat stretch, and the visual arc length counts every zig and zag as path. Those points took a third of the 150 frames: a slow, jittery drift with no chemistry in it.
2. **Bridging to a minimum on a flat stretch makes things worse.**

   The second version cut the branches at the first sharp turn and bridged to the minimized ends. It passed narrowly, at a ratio of 1.49. But the wandering IRC had left the minimized reactant end closer to the carbon (3.46 Å) than the cut point (3.57 Å). The bridge therefore moved the hydroxide out, and the IRC then moved it back in.

   The rule now attaches a bridge only to a minimum that lies clearly lower. In ALPB(water) neither SN2 end does.
3. **Stage 7 should start from the path ends, not from the minimized complexes.**

   The approach and departure segments move the fragments apart from the first and last frame (O···C 3.47 Å, C···Br 4.42 Å). Played in order, the approach then runs into the path with no seam. The departing bromide's slow drift beyond 4.4 Å belongs to that segment, which gets its own 30 frames.
4. **The rigid motion in the kept part of the IRC is small** (0.44°). The 4–9° measured on the full IRC came from the tails.

## Next

- **B2.1 ([#33](https://github.com/eyupbasaran/OrgoXR/issues/33)):**
  - tapered smoothing with its gates;
  - the time map, with slower motion where the bonds change (around frames 40–95);
  - the default view, side-on to O–C–Br.
- **Stage 7:** approach and departure segments from the first and last frame.
- **Package v1 (W2):** `frames.npz` holds what the package's frame arrays need, except the ambient occlusion.
