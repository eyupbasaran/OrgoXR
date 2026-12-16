# Animation

Part of the [build plan](README.md).

- **Owners:** E for the path data (pipeline), K for playback and rendering (client).
- **Evidence:** the evidence, sources and parameter origins are in [research/animation.md](research/animation.md).
- **Parameters:** values marked *start* are starting values to tune by eye at the Friday reviews.

## 1. Principles

1. **Geometry is computed; time is designed.** An IRC is a minimum-energy path, not a trajectory. Atom positions come from the calculation and are only cleaned within strict limits. How long each part takes is a design choice. The energy plot and scrubber therefore show the reaction coordinate (s_IRC), and a "true spacing" toggle removes the time warping.
2. **Signals line up with events.** Arrows grow exactly while their bond changes. Learning research finds cues help when they are coordinated in space and time with the events they point to.
3. **Honest and readable.** Never edit the reactive core beyond the smoothing limits. Badge anything interpolated or simplified. Avoid encodings that suggest things that are not there:
   - glows and lighting effects;
   - electron particles running along arrows;
   - a reactant that "homes in" on its target.
4. **Novices see everything.** Spectators are toned down, not hidden. Focus mode is opt-in.

## 2. From IRC to frames

Steps 1–12 run in the pipeline ([02-reaction-pipeline.md](02-reaction-pipeline.md) stages 5–10). The client only interpolates (ADR-15).

| # | Step | Settings |
|---|---|---|
| 1 | Optimize the TS with an exact Hessian, run the IRC both ways, optimize both ends. Keep the TS index and the energies | Sella IRC `dx` 0.05–0.1 Å·√amu, up to 1,000 steps, then a separate minimization. pysisyphus fallback: `step_length` 0.05, `max_cycles` 300 for shallow complexes |
| 2 | Order the frames reactant → TS → product. End each branch where its energy comes within 0.3 kcal/mol of its lowest point (or within a tenth of the branch's drop from the TS, when that is less: Diels–Alder climbs only 1 kcal/mol from its complex), or at its first turn sharper than 45° (mass-weighted), whichever is first: past that, the IRC only drifts or zigzags ([B1.1](spikes/b11-frames.md)). Attach a minimized end with a short geodesic bridge only if it lies lower by more than that tolerance; never with raw optimizer steps | geodesic-interpolate (MIT); `paths.irc.settled`, `paths.irc.flat`, `paths.segments.bridge` |
| 3 | Keep one atom order for the whole mechanism. Relabel equivalent spectator hydrogens (CH₃, CH₂) | Hungarian assignment (`scipy.optimize.linear_sum_assignment`). Without it, interpolation spins the rotors |
| 4 | Remove drift and rotation: mass-weighted Kabsch alignment applied sequentially outward from the TS. Pin the reactive centre by translation only, never by weighted rotation. The centre is the heavy atom shared by two reacting bonds (the SN2 carbon); or else the largest group of reacting heavy atoms that share a molecule at both ends, when no other group is as large (E2: the two carbons of the new π bond, not the arriving O or the leaving Br); or else the centroid of the reacting bonds' heavy atoms (Diels–Alder). It sits at the origin | `Rotation.align_vectors(..., weights=masses)` after removing centroids. This preserves the IRC's own Eckart frame |
| 5 | Resample by visual arc length to 150 frames, with the TS frame kept exact: each side of the TS gets evenly spaced frames. Positions between IRC points are interpolated linearly, since the points are much denser than the frames | Weights: heavy atoms and reacting H = 1, spectator H = 0.25 (*start*). Mass weighting would make H transfers look too fast and Br too slow |
| 6 | Smooth integrator noise only, with a tapered filter | x′ = x + τ(SG(x) − x); Savitzky–Golay window 9, order 3; τ = 0 at both ends and at the TS, with 5-frame ramps. Gates: per-atom shift ≤ 0.03 Å; no pair closer than its raw distance − 0.05 Å; energy change ≤ 0.3 kcal/mol; TS still the maximum. If a gate fails, halve the window. A turn of > 45° between consecutive displacements flags oscillation: rerun with a smaller step. `animation.smooth`; on SN2, window 9 passes with wide margins ([B2.1](spikes/b21-smoothing.md)) |
| 7 | Approach and departure: a relaxed scan that pulls the incoming group, and then the leaving group, straight out along its line to the reactive centre to 6.5 Å, starting from the first and the last frame of the path so that the segments join it seamlessly; 30 frames each, then aligned on the fragment that stays. When two molecules leave (E2: ethanol and bromide), one scan pulls both, each along its own line. A molecule joined by two reacting bonds (a dienophile) moves along the line between the midpoints of the two pairs | GFN2-xTB/ALPB, 0.25 Å steps; the line and the atom across the centre held, so the incoming group cannot home in or orbit; for a two-bond line both pairs and one more atom on each side, and the frames are aligned on the held atoms of the side that stays. Shaded and labelled on the energy plot ([stage 7](spikes/stage7-segments.md)) |
| 8 | Join steps. Merge intermediates closer than 0.05 Å RMSD; otherwise insert a 10–20-image geodesic bridge labelled "conformational adjustment (interpolated)". Align step k+1 to step k. Built so far for scan steps: a step that follows another starts on its last frame, in the same coordinates, so they join exactly with nothing to merge or bridge (R8); the build checks it. An irc step after a scan starts on the scan's last frame, and a geodesic bridge labelled interpolated joins it to the IRC (R7b: 65 of 150 frames, as the methanols settle around the protonated epoxide); the energy panel shades and labels it | `orgoxr.build`: "each step starts on the last frame of the one before" |
| 9 | Per frame: tblite bond orders and charges with the same solvent; normalized bond progress p; fragment charges; arrow progress | ADR-04 |
| 10 | Build the time map: importance warping, holds, easing at the boundaries (§3). Store t per frame | `animation.timing.time_map`, run when the package is written; t in seconds at 1× |
| 11 | Store the preferred view (§6) and each arrow's bulge frame (§5) | `animation.view` and `animation.curves`, run when the package is written ([B2.3](spikes/b23-arrows-depiction.md)) |
| 12 | Write positions (float32) plus per-frame s_IRC, t, energy, bond orders, charges, AO; bonds, arrows, labels and provenance | About 210 frames per step: 150 for the path + 30 approach + 30 departure |
| 13 | QA: scrub at 0.25× and 2× looking for kinks and flicker; storyboard; instructor sign-off | [07-quality.md](07-quality.md) |

**Client interpolation.**

- Positions use uniform Catmull–Rom between stored frames, with the end frames duplicated. Linear interpolation kinks the velocity at every stored frame, which is visible at 0.25×.
- Bond orders, charges, progress and energy are interpolated linearly.

## 3. Timing and playback

**Budget per step at 1× speed** (≈ 7 s, *start*):

| Phase | Duration |
|---|---|
| Reactant hold | 0.5 s |
| Approach | paced from the path (SN2: 1.3 s) |
| Reactive segment (around the TS) | 3.5 s |
| Departure | paced from the path (SN2: 1.6 s) |
| Product hold | 0.8 s |
| Intermediate between steps | 1.5 s hold, with its name shown (built: the panel's caption) |

- **Importance warping.** The time step of each frame is Δt ∝ 1 + 2r/r_max, where r is the summed bond-order change of the changing bonds at that frame. The weights are Gaussian-smoothed (σ = 8 frames), so the slowest part is at most 3× slower, and the slow-down never starts abruptly.
- **Segments keep the path's pace.** An approach or a departure plays so that its most-moving atom keeps the speed it has where the segment meets the path; each segment lasts 0.6–2.5 s. When another atom moves more than 1.4 times faster over that step (R7a: the methoxide's methyl turns as the path starts), the segment speeds up until it does not, so the fastest motion never changes pace by more than the 1.5 the pace check allows.
- **Easing.** Only where playback starts and stops. The speed ramps up linearly over the first 0.4 s (*start*) and down over the last 0.4 s, so the motion starts and ends like t², with the warped speed in between. With ramps of half the playing time, this becomes the full ease-in-out t′ = 2t² for t ≤ ½, 1 − 2(1 − t)² after. Easing inside the motion would misrepresent it.
- **No pause on the TS by default.** Students confuse transition states with intermediates, and a pause makes the TS look like a resting point. The TS passes in slow motion with its ‡ marker instead. The controls offer "jump to ‡", and an optional pause there.
- **Speeds and navigation.** 0.25×, 0.5×, 1×, 2×. Jump between R, ‡, I and P keyframes. Free scrubbing.
- **Looping is forward only:** 1 s hold at the end, then a 0.3 s cross-fade to the start. There is no automatic ping-pong, because playing backwards with forward arrows contradicts what the arrows mean. Scrubbing backwards un-draws the arrows.

## 4. Visual encodings

### Bonds

- **Unchanged bonds** (order changes by < 0.3 over the step) show their integer Lewis order as solid cylinders. They are never driven by the Wiberg bond order, so they cannot flicker.
  - Double bonds are two thinner cylinders (0.6× radius, ±0.12 Å apart, in the π plane) (*start*).
- **Changing bonds** use the smoothed bond order b:
  - floor(b) solid cylinders, plus one **dashed** cylinder for the fraction f = b − floor(b);
  - dash duty = clamp((f − 0.1)/0.8, 0, 1);
  - for f from 0.10 to 0.20 the dashes grow in radius from 0 to full. They stay opaque ([03-visual-design.md §6](03-visual-design.md#6-partial-bonds-arrows-lone-pairs-charges)).
- **Forming and breaking bonds share one dashed style**, as in the textbook transition-state convention. Each is tinted about 40% towards the arrow colour. The radius is constant, and bond order is never shown by colour.

### Charges

- **At stationary points** (reactant, intermediates, product), formal charges ⊕/⊖ from the bond-electron matrix.
- **During a step**, δ+/δ− from tblite charges summed per fragment, in three levels:
  - nothing below 0.15 e;
  - "δ" from 0.15 to 0.6 e;
  - a full glyph above 0.6 e.
- Charges are drawn as a soft halo plus a glyph. Atoms are never recoloured, because red and blue clash with O and N.

### Lone pairs

- Lone pairs are shown only on the atom currently giving electrons. The pair being given appears as a lobe pair where its arrow starts: about 0.6 Å out, perpendicular to the line to the atom it attacks, on the side the arrow bulges (§5).
- They fade as they are used. At most 8 lobes at a time.

### Transition state

- **Square brackets with ‡** appear around the molecule on frames within 1 kcal/mol of the TS energy, as in a textbook, or within a quarter of the barrier from the lowest frame before the TS when that is less. Diels–Alder at GFN2-xTB climbs only 1 kcal/mol from its complex, and with the fixed window the brackets would show from the first frame, making the complex look like the TS. Gate 5 uses the same frames as the TS region (`gates.ts_region`).
- The energy plot marks the peak.
- No glow, no colour change.

### Spectators and focus mode

- **Real motion stays.** Methyl rotations along the path are kept, but de-emphasized. An optional "simplified spectators" mode moves rotor hydrogens smoothly between the endpoint conformations (RMS change ≤ 0.15 Å) and shows a badge.
- **Core atoms are never edited:** atoms in bonds that change by ≥ 0.3, plus their neighbours. This keeps the SN2 inversion visible.
- **Focus mode** (toggle):
  - everything outside the core is desaturated by ~70% and drawn at 0.8× scale;
  - opacity stays ≥ 0.5, but desaturation and scale do the work, because transparency reads poorly over passthrough;
  - only spectator C–H hydrogens are hidden;
  - atoms that change or invert are never hidden.
- **Default for novices:** everything visible, spectators mildly desaturated.

### Representation changes

Radii and bond visibility interpolate over 0.4 s with ease-in-out. This is a UI transition, not reaction time.

## 5. Curved arrows

- **Anchors**, recomputed every frame from the current atom positions (*start*):

| End | Anchor |
|---|---|
| Source: lone pair | Atom + 0.6 Å along the bulge direction, which for these arrows is perpendicular to the line from the atom to its target. The attacking pair really points at the target, but an arrow started there shrinks to nothing as the bond forms: to 0.04 Å by the end of SN2 ([B2.3](spikes/b23-arrows-depiction.md)) |
| Source: bond | Bond midpoint + 0.2 Å towards the bulge side |
| Sink: forming bond | 45% of the way from the source atom to the target |
| Sink: lone pair being formed | 0.5 Å outside the atom, away from the breaking partner |
| Sink: bond that gains order | Its midpoint |

- **Shape.** A cubic Bézier from P0 to P3, with chord d and length L = |d|:
  - P1 = P0 + 0.33d + h·n̂ and P2 = P0 + 0.67d + h·n̂;
  - h = clamp(0.35L, 0.3 Å, 1.0 Å);
  - for a lone-pair source, P1 = P0 + 0.4L·n̂, a first leg straight out from the pair.
- **Bulge direction n̂** is chosen in the pipeline, at the TS:
  - Try 24 rotations about the chord; for a lone-pair source, about the line from the atom to its target.
  - Score each by clearance from the atom spheres along 24 samples of the curve, plus a preference for bulging away from the core and for being seen in profile.
  - Store the winner in a local frame of three atoms: the anchor bond's two atoms, plus the neighbour of either that stays furthest from their axis, heavy atoms first (a hydrogen would spin with its rotor). The arrow then moves with the atoms but never jitters.
  - In cyclic steps (Diels–Alder, hydroboration, bromonium), all arrows bulge outward from the ring centroid, with one rotation sense. A step is cyclic when its changing bonds close one ring, each atom in two of them. Its arrows then score bulging away from that ring's centroid with weight 1.0 (`curves.OUTWARD`), so it outweighs the clearance, instead of 0.2 from the core's centroid. Built for Diels–Alder; the rotation sense comes from the arrow set itself, which is one cycle.
- **Rendering**, with no allocation per frame:
  - One static tube mesh per arrow slot, with attributes for position along the curve and for angle. The vertex shader evaluates the Bézier and its frame from four control-point uniforms.
  - **Draw-on:** vertices past the growth fraction g collapse onto the tip, so no `discard` is needed.
  - **Head:** an instanced cone, 0.3 Å long, 0.15 Å radius, riding the tip.
  - **Occlusion:** a second pass with `depthFunc = GreaterDepth` at ~30% opacity shows any part hidden behind atoms (the "x-ray" pass), so an arrow is never lost.
- **Timing:**
  1. The step's arrows appear as 20%-opacity ghosts 0.8 s before their window.
  2. Each grows as g = smoothstep((p − 0.1)/0.8), where p is the normalized progress of its anchor bond. The head rides the tip.
  3. After completing, it holds 0.4 s, then fades to a 30% trail.

  Asynchronous steps, such as E2, then show their arrow order without any extra logic.
- **Style:**
  - colour Okabe–Ito orange `#E69F00`, colour-blind safe and used by no element;
  - full heads only, since every arrow moves an electron pair;
  - numerals when a step has three or more arrows;
  - tube radius 0.06 Å.

## 6. Default view and placement

- **View**, computed per step in the pipeline:
  - run PCA on the core-atom positions over the reactive segment;
  - look along the smallest axis, so the motion lies in the image plane, with the largest axis horizontal and the incoming group on the left;
  - the incoming group is where the step's first arrow starts;
  - roll about the horizontal axis to maximize the smallest projected distance between core atoms;
  - then turn so that the rest of the molecule sits above the reacting bonds;
  - a step with an anti-periplanar hint (E2) faces that H–C–C–Br plane at the TS instead, side-on, with the core's largest axis in the plane horizontal: the hydrogen and the bromine then show on opposite sides of the forming π bond. The Newman moment along C2–C3 (§7) is a camera move still to come;
  - a cycloaddition (two bonds forming between two molecules) is shown side-on at the TS: the larger molecule (the diene) below, the smaller (the dienophile) above, the line between the diene's two reacting atoms horizontal, so both new bonds stand side by side. The dienophile's substituents face the viewer, so in the endo adduct its anhydride sits over the diene's C2=C3, both in front, with the CH₂ bridge behind. The view looks up at the pair by 15°, which keeps the forming bonds clear of the dienophile; in passthrough the stage sits below the eyes, so the user sees it nearly side-on. Chosen by eye in the client from tilts of 30° below to 45° above, from both sides; the "incoming group on the left" rule does not apply;
  - a step that turns a dihedral (a conformation lesson) has views of its own. About an open chain (butane's C2–C3) the view looks along the bond, the Newman projection: the near carbon in front, its methyl straight up, turned 20° aside so the far carbon shows. The frames keep the near side still, so only the far side turns. In a ring (the chair flip) the ring is seen edge-on from 20° above, the substituted carbon on the right with its substituent up;
  - the definition can override it per step (planned; the definition format has no field for it yet);
  - on SN2, a strictly side-on view stacks the carbon's three substituents near one vertical line at the TS, so two partly overlap on screen. A small tilt about the vertical axis is a candidate for the Friday review ([B2.1](spikes/b21-smoothing.md)).
- **Placement in MR:**
  - 0.5–0.6 m ahead, centred just above the desk, about 20 cm below eye height (*start*, tuned in S09);
  - the plane of motion faces the user;
  - rotation is always free — the default view is a starting point, never a lock.
- **Conformer:** always the IRC-connected one, labelled "reactive conformer" (e.g., anti-periplanar for E2). A different global minimum only appears in a separate, labelled dihedral-scan pre-step. The conformation lessons (C1, C2) are made of such steps: irc steps that turn one dihedral, each TS found from a relaxed scan of it.

## 7. Choreography by reaction

What the viewer should notice, and how the default view shows it:

| Module | The moment to see | Default view and staging |
|---|---|---|
| R1 SN2 | Hydroxide arrives behind the carbon; the substituents flip like an umbrella; Br⁻ leaves | O–C–Br axis horizontal, nucleophile from the left, side-on; two arrows grow in sync with C–O and C–Br progress |
| R3 E2 | The base takes the anti-periplanar H as the π bond forms and Br leaves, in one concerted motion | Along C2–C3 at the start (Newman moment), then rolling to side-on; three numbered arrows |
| R6 Diels–Alder | Both new σ bonds form at once (at GFN2-xTB the endo TS is synchronous); the ring closes and the CH₂ becomes the bridge | Diene below, dienophile above, its anhydride towards the viewer over the diene's C2=C3 (endo), seen 15° from below; three arrows round the outside of the ring. Built: it starts from the stacked complex, as at GFN2-xTB the separated reactants lie above the TS |
| R8 Carbonyl addition | Cyanide comes in along the Bürgi–Dunitz angle; the carbon pyramidalizes | Carbonyl plane edge-on, so the approach angle is visible; optional angle readout. Built: the cyanide comes in from the left along one line, then the water's proton moves to the oxygen; the view is the general one, not yet edge-on |
| R5 Hydroboration | B and H add to the same face in one four-centre step | The four-membered TS in the image plane; textbook arrow set. Built (step 1): the cycloaddition view puts BH₃ above the alkene, B over C2 and the migrating H over C1, both bonds dashed at the TS |
| R2 SN1 | Ionization, a flat carbocation (held, labelled), attack from either face, proton loss | The cation is held 1.5 s so its planarity can be seen; the "qualitative" badge stays on. Built: the bromide leaves to the left along one line; at the hold the flat cation is seen nearly edge-on, the bromide and the waiting water on either side of it; each step keeps its own view. The water comes in on the face away from the bromide, so the lesson shows one face (tert-butyl's two give the same product) |
| R4 Br₂ addition | The bridging bromonium forms; Br⁻ attacks anti | The double bond in front, across the screen, the bromine above it and the ring behind, turned 25° and seen from 12° above, so both faces show. Built as a schematic: Br₂ comes straight down, one bromide leaves upwards, swings round to the far face, slowing as it arrives, and opens the ring from below; the panel shows a dashed line and "no energies" instead of a profile |
| R7 Epoxide opening | Base: attack at the less hindered carbon. Acid: protonation, then attack at the more substituted carbon | The two lessons share a view, so they can be compared. Built (base): the methoxide comes in from the left on the O–C–O line, and the ring opens at the CH₂; the playback holds on the alkoxide, then the methanol's proton moves over. Each step keeps the general view, which leaves the alkoxide oxygen partly behind a methyl; the shared view waits for the acid lesson. Built (acid): the epoxide takes the proton, methanol comes in behind the tertiary carbon as the ring opens, then the proton passes on; each step keeps the general view, so the two lessons do not share one yet |

## 8. Encoding rules (checklist)

1. Geometry is computed and time is designed: show s_IRC and label slow motion.
2. Never alter the reactive core beyond the smoothing limits; badge interpolated or simplified segments.
3. Unchanged bonds: solid, integer order, never driven by bond order.
4. Changing bonds: solid integer part plus a dashed fraction, mapped continuously.
5. Forming and breaking bonds share one dashed style, tinted towards the arrow colour.
6. Formal charges at stationary points; fragment δ± in three levels; halos, never recoloured atoms.
7. Lone pairs only on the current electron source, fading as used.
8. ‡ brackets only at the TS, in motion; intermediates are held and labelled.
9. Arrows run from a lone pair or bond to an atom or a forming-bond midpoint, bulge away from the core, avoid atoms, and show through occluders.
10. Arrows appear as ghosts first, then grow with their bond's progress, head at the tip.
11. One colour-blind-safe arrow hue, used by no element; numerals for three or more arrows.
12. No electron particles, no glows, no homing approach.
13. Focus mode works by desaturation and scale, and hides only spectator C–H.
14. Ease only at playback boundaries; keep the warp ≤ 3× and smooth.
15. Default view keeps the motion in the image plane, with the incoming group on the left; rotation is always free.
16. Loop forward only; reverse only by scrubbing, which un-draws the arrows.
