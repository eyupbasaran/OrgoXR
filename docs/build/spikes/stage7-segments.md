# Stage 7: approach and departure for SN2

**Result: done, 4 Nov 2026.** Covers pipeline stage 7 ([02-reaction-pipeline.md](../02-reaction-pipeline.md)) and animation step 7 ([04-animation.md §2](../04-animation.md#2-from-irc-to-frames)), on the frames of [B2.1](b21-smoothing.md).

**Task.** Before this, the lesson started with the hydroxide already pressed against the carbon (O···C 3.47 Å) and ended with the bromide 4.4 Å away. The hydroxide should come in from separation and the bromide should leave, so that the path between them reads as an encounter.

Reproduce in the WSL2 environment, after [B2.1](b21-smoothing.md):

```bash
python pipeline/spikes/stage7_segments.py
orgoxr package content/reactions/r1-sn2.yaml --frames ~/orgoxr-runs/r1-sn2/stage7/frames.npz --out client/tests/fixtures/r1-sn2
```

It takes about 4 s and writes these files to `~/orgoxr-runs/r1-sn2/stage7/`:

- `frames.npz`, in the B1.1 layout, with a segment code for every frame;
- `package/`;
- `report.json`;
- the figure below.

## Method

1. **Relaxed scans** (`paths.segments.pull_apart`).
   - **Approach.** From the path's first frame, the hydroxide is pulled straight back along its O···C line, in 0.25 Å steps, until O and C are 6.5 Å apart.
   - **Departure.** From the last frame, the bromide is pulled out the same way.
   - **What is held.** At each point the O–C–Br line is held: the carbon, the moving atom, and the atom across the carbon (the bromine on the way in, the oxygen on the way out). Everything else relaxes with GFN2-xTB/ALPB(water). The incoming group therefore cannot home in or orbit, and the substrate cannot turn under it.
   - **Where the scans start.** Both start from the path's own end frames, not from minimized complexes, so they join the path without a seam.
2. **Frames.**
   - **Resampling.** Each scan is resampled to 30 frames by visual arc length.
   - **Alignment.** The frames are superposed (mass-weighted) onto the path's end frame using the fragment that stays, then pinned so the carbon is at the origin.
   - **Analysis.** tblite evaluates them again, giving energy, Wiberg bond orders and charges.
   - **The step.** 30 + 150 + 30 = 210 frames, as 04-animation planned. The reaction coordinate *s* continues through both segments as the mass-weighted arc length.
3. **Time map** (`animation.timing.time_map`).
   - **The path** keeps its time map (B2.1).
   - **Each segment** plays at the pace the path has where they meet: the atom that moves most in the segment (O on the way in, Br on the way out) keeps its speed across the join.
   - **Limits.** A segment lasts between 0.6 and 2.5 s.
   - **Easing** stays only where playback starts and stops.

## Checks

| Check | Result |
|---|---|
| 30 + 150 + 30 frames; the TS still exact | Pass. The TS is frame 89 |
| The fragments start and end 6.5 Å apart | Pass. O–C 6.50 Å at the first frame, C–Br 6.50 Å at the last |
| No homing: the moving atoms stay on their lines | Pass. At most 0.005 Å off the line |
| No atom moves more than 0.15 Å between frames (gate 4) | Pass. Largest step 0.10 Å |
| The pace carries across the joins | Pass. The fastest atom's speed changes by at most 1.38× at a join (limit 1.5) |
| The TS is the highest frame | Pass |
| The ends keep their bond graphs and stereo; no clash (gates 1, 3, 4) | Pass. S at the first frame, R at the last; closest contact 1.44 × the covalent-radius sum |
| The package validates | Pass. The committed package is byte-identical to the script's |

![Energy along the whole step and the speed of the fastest atom, against playback time](assets/stage7-segments.png)

## Numbers

| Quantity | Value |
|---|---|
| Scan points | 14 on the way in (3.47 → 6.50 Å), 10 on the way out (4.42 → 6.50 Å) |
| Ion–molecule complex | 5.6 kcal/mol below the separated reactants (GFN2-xTB/ALPB, qualitative) |
| TS | 4.8 kcal/mol above the separated reactants; 10.4 above the complex, as in S02 |
| Product side | The bromide is bound by only 0.3 kcal/mol: the energy is flat on the way out |
| Playing time at 1× | Approach 1.3 s, path 3.3 s, departure 1.6 s; 6.2 s in all |

## Findings

1. **Holding only the line's two atoms let the substrate turn.**
   - **What happened.** With just the carbon and the oxygen held, the relaxations turned 2-bromobutane about the carbon. Seen from the substrate, the hydroxide then drifted up to 0.79 Å off its line, which is exactly the homing 04-animation rules out.
   - **The fix.** Also holding the atom across the carbon keeps the drift under 0.005 Å.
2. **Pacing by visual arc length jolts at the joins.**
   - **What happened.** In the approach only the hydroxide moves. The same visual arc length per second therefore makes the oxygen faster there than at the start of the path: the first version jumped 1.74× in speed at the join.
   - **The fix.** Each segment is now paced by its lead atom.
   - **What is left.** The fastest atom's speed still changes by 1.38× at the departure join. A methyl hydrogen is still turning at the end of the IRC; then the bromide takes over as the fastest atom. That is a change of which atom is fastest, not a jump.
3. **The lesson now shows what a student expects:** the hydroxide coming in, an encounter complex, the barrier, and the bromide leaving.

   In implicit water the energy profile does not show the classic gas-phase double well. The complex lies 5.6 kcal/mol down, and the products are flat. The panel draws it as computed and labels both segments as scans.

## Next

- **The same for E2 and Diels–Alder** (W3), with their own lines: the base along the C–H bond for E2, and the dienophile along the forming bonds for Diels–Alder.
- **`orgoxr build`** (W3) runs S02, B1.1, B2.1, stage 7 and packaging as one command.
