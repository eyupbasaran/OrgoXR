# Visual design and rendering

Part of the [build plan](README.md). Owner: K, with E for anything baked in the pipeline.

The evidence behind every technical choice here is in [research/rendering.md](research/rendering.md). The numbers in it are starting values, to be measured in spikes S08 and S09 and then fixed.

## 1. Art direction: a studio illustration, in your room

The look to aim for is a polished scientific illustration that happens to float above a real desk. Reference points:

- **Lighting and outlines:** PyMOL's outlined ray-trace mode, ChimeraX's soft lighting with silhouettes, and QuteMol's ambient occlusion with edge cues.
- **Presentation in XR:** Mol* XR.

Four principles:

1. **Form first.** Soft key light, ambient occlusion and a thin dark outline give every molecule clear 3D shape, even against a busy real background.
2. **Colour carries meaning.** Elements use one tuned palette. Only events use accent colours: arrows, transition state, charges. Nothing is coloured just for decoration.
3. **Restraint.** Show only what the step needs. Spectator atoms can fade (focus mode), and labels appear on demand.
4. **Motion with purpose.** How things move is defined in [04-animation.md](04-animation.md).

## 2. Representations

| Mode | Atoms | Bonds | Use |
|---|---|---|---|
| **Ball-and-stick** (default) | radius 0.3 × van der Waals | radius 0.17 Å; split colour, each half in its atom's colour | Mechanisms |
| Stick | radius equal to bond radius (0.2 Å) | 0.2 Å | Conformations, Newman views |
| Space-filling | van der Waals radius | hidden | Sterics, approach direction |

- **Scale.** The default fits the molecule to about ⅓ m across. Users can scale it with two hands.
- **Switching** between modes is animated: radii interpolate over 0.4 s ([04-animation.md](04-animation.md)). On the cut list, it becomes an instant switch.

## 3. Geometry and materials (ADR-13, decided)

**Geometry: instanced meshes, not impostors.**

- **Atoms:** one `InstancedMesh` of a ~1.3k-triangle sphere.
- **Bond halves:** one `InstancedMesh` of a 24-sided cylinder.
- **Normals:** computed per pixel (from the sphere centre, or perpendicular to the cylinder axis), so shading looks perfectly round.
- **Why not impostors:** writing depth from the shader (`gl_FragDepth`) or using `discard` in the opaque pass switches off early depth rejection on the Quest's GPU, and MSAA does not smooth impostor edges. A ball-and-stick molecule costs about 220k triangles per stereo frame, roughly 15% of Meta's guideline.

**One custom shader for atoms, bonds and arrows:**

- a camera-relative key light from the upper left;
- a hemisphere fill;
- a soft specular highlight (non-metal, roughness ≈ 0.4);
- a faint Fresnel rim;
- ambient occlusion baked into the ambient term (§4).

**Output settings:**

- `NeutralToneMapping` (ACES and AgX wash out element colours);
- `antialias: true`, which gives 4x MSAA and is cheap on Quest;
- the default 8-bit output;
- **no post-processing, no shadow maps, no SSAO in XR.**

A prefiltered environment map (`RoomEnvironment` through PMREM) stays optional. It is kept only if an on-device A/B test shows it is worth the texture reads. Desktop uses the same pipeline, so both modes look alike.

## 4. Ambient occlusion and outlines

- **Ambient occlusion is baked in the pipeline**, per atom and per frame. Each atom gets 4 spherical-harmonic coefficients describing its directional occlusion; bonds interpolate the values of their two atoms. Ball-and-stick and space-filling get separate bakes. The cost is about 48 KB per step per representation, stored as a new `ao` array in the lesson package ([01-architecture.md](01-architecture.md)). This is the cheapest way to get the depth that makes molecules look premium.
- **Outlines** are inverted-hull shells:
  - enlarged instances, front faces culled, dark colour `#1A1D22`;
  - widened in the vertex shader to a constant ~1.5 px.

  They keep the molecule readable against any desk and give the illustrated look.

## 5. Palette

Hues follow the Jmol convention, adjusted for passthrough. The values live in one file, `client/src/render/palette.ts`. They are checked on a wooden, a white and a dark desk at the W1 review.

| Element | Colour | Note |
|---|---|---|
| C | `#4A4F57` charcoal | Jmol's grey blends into real-world greys |
| H | `#F2F2F2` | |
| O | `#E8303A` | |
| N | `#3A62F0` | |
| B | `#FFB5B5` | Jmol |
| Cl | `#2FC84A` | |
| Br | `#A62929` | Jmol |
| S | `#F2D23A` | Not in the core reactions |

**Event accents.** No element uses these colours.

| Meaning | Colour | Rendering |
|---|---|---|
| Curved arrows | Okabe–Ito orange `#E69F00` (colour-blind safe) | Opaque tubes; changing bonds tinted ~40% towards it |
| Transition state | gold `#FFD54A` | Square brackets and ‡ label around the molecule; no glow ([04-animation.md](04-animation.md#transition-state)) |
| δ− / δ+ charge | red `#FF5A5A` / blue `#5AA9FF` | Soft halo plus a δ or ⊕/⊖ glyph; same convention as electrostatic potential maps; atoms are never recoloured |
| Selection / hover | white | Soft highlight (UI feedback only) |

## 6. Partial bonds, arrows, lone pairs, charges

- **Partial bonds** are opaque dash segments: dash fill and radius encode bond order. They are never transparent, which keeps them cheap and sharp. How they behave over time is in [04-animation.md](04-animation.md).
- **Arrows** are opaque tubes with cone heads, in the arrow colour. At most 5 at a time. Their shape, timing and the "x-ray" pass are in [04-animation.md §5](04-animation.md#5-curved-arrows).
- **Lone-pair lobes:**
  - translucent, Fresnel-weighted, front faces only, no depth write, sorted per object;
  - **at most 8**, and only on lone pairs that take part in the step.
- **Charge halos** are soft light halos with a glyph, in three levels ([04-animation.md](04-animation.md#charges)). They use custom blending that adds light without hiding the room (alpha factors zero/one). Standard additive blending would partly cover the passthrough.

## 7. Electron density

- **Total density** is a single-colour medium with premultiplied "over" blending. It needs no sorting, because the result does not depend on draw order. *Built (16 Dec):* a lavender cloud, `#B7A6F2`, which no element and no event uses; each splat covers 1 − exp(−κ × its integral along the line of sight), in closed form, so the whole cloud shows the density summed along each line (`client/src/render/cloud.ts`). It has 116 splats in SN2 and 175 in the Diels–Alder, far under the cap, but covers about 5 and 8 million pixels per eye at 0.5 m, by estimate (25 pixels per degree), several times the pixel cap above. If the Quest cannot hold its frame rate with it, the levers are `FAINT`, where a splat's patch ends, and drawing the layer at half resolution.
- **Starting caps:** ≤ 3,000 splats and ≤ 2.5 million blended pixels per stereo frame. Tuned in S08.
- **Two-colour fields** (deformation or difference density) do depend on order. They are drawn as ± isosurfaces, or as two separately drawn single-colour layers; G2 decides which, after S06 and S08. *Built:* ± isosurfaces, blue for gain and red for loss, at ±0.1 e/Å³ for the deformation and ±0.05 for the change. Their vertices and normals come from the field itself, so the surfaces are smooth.

## 8. Grounding, hands and passthrough

- **Framebuffer.** Clear to transparent (0,0,0,0). Atoms are drawn at alpha 1. The compositor treats colours as premultiplied, so black with alpha darkens the room and colour with zero alpha adds light.
- **Stage and shadows.**
  - A subtle disc marks the stage on the desk, found by hit test or plane detection.
  - Each atom casts an instanced soft blob shadow that fades with height. This replaces shadow maps.
- **Hands** occlude the molecule through a depth-only copy of the tracked hand mesh. Environment depth sensing stays an option, off by default: it adds a full-screen pass, and Meta warns about its cost.
- **No lighting estimation.** It is not available on Quest 3, per a community report.

## 9. Text, panels and the 2D drawing

- **Labels:** troika-three-text as one batched draw, with outline halos so they read on any background; Inter font; glyphs preloaded.
- **Menus and panels:** IWSDK UIKit (MSDF text, batched layout). Change properties instead of rebuilding component trees each frame.
- **2D skeletal panel (ADR-14, revised).**
  - **Static part:** the pipeline renders, per step, a base RDKit SVG with every atom and the bonds that do not change. The client rasterizes these into one texture atlas at load.
  - **Dynamic part:** the bonds that change, the 2D arrows and the highlights are drawn as vector overlays at the pipeline's 2D coordinates, so they animate in step with the 3D view.
  - **No texture uploads during playback.** Mid-frame uploads cause hitches on Quest.
  - **Spike:** a WebXR quad layer for extra-sharp text.

## 10. XR settings

| Setting | Value |
|---|---|
| Antialiasing | `antialias: true` (4x MSAA); never higher |
| Framebuffer scale | 1.0; try 1.2–1.35 only if text looks soft and the GPU has headroom (1.35 draws 1.82× the pixels) |
| Foveation | 0.3–0.5. three.js defaults to 1.0, the maximum, which blurs peripheral panels |
| **Frame rate (ADR-17)** | A/B test in S09. Meta recommends **72 Hz in passthrough on Quest 3**, so the cameras stay in sync with the display. 90 Hz only if it is smooth in Quest Browser. Either way the rate is locked, with no dropped frames |
| Draw calls | About 20 per eye; three.js has no multiview on Quest |
| Warm-up | `renderer.compileAsync()` with every material variant before entering XR; fixed light count and defines |
| Memory | Preallocated typed arrays; no allocation per frame; KTX2 textures |
| Engine (ADR-16) | Vanilla three.js + TypeScript, with IWSDK for input, grabbing and UI. No React Three Fiber. Pin the three.js build that IWSDK uses |

## 11. Frame budget (at 90 Hz; more headroom at 72 Hz)

These are allocations, not measurements. The targets are ≤ 7.8 ms CPU and ≤ 8.9 ms GPU at 90 Hz; at 72 Hz the frame is 13.9 ms.

| Item | CPU ms | GPU ms |
|---|---|---|
| Browser / XR overhead | 1.0 | — |
| Input, IWSDK systems, grab | 0.8 | — |
| Timeline sampling (positions, bond orders, AO) | 0.2 | — |
| Instance buffer uploads | 0.3 | — |
| Curved arrows (≤ 5) | 0.3 | 0.3 |
| Draw submission (~20 draws × 2 eyes) | 1.2 | — |
| Opaque atoms + bonds, 4x MSAA | — | 1.5 (≤ 3 close up) |
| Outline shells | — | 0.4 |
| Dashes + blob shadows | — | 0.3 |
| Lone-pair lobes (≤ 8) | — | 0.3 |
| Density cloud (≤ 3k splats) | 0.5 | 2.5 |
| 2D panel, labels, menus | 0.3 | 0.5 |
| Hand occluder and hands | 0.1 | 0.3 |
| MSAA resolve, clears | — | 0.8 |
| Reserve | 2.0 | 2.0 |
| **Total** | **6.7** | **8.9** |

## 12. Visual checklist (Friday review)

1. The molecule reads as 3D at a glance: AO visible, outline continuous, no flat-looking atoms.
2. No shimmering or jagged edges on bonds or outlines, even while moving.
3. Colours hold on a wooden, a white and a dark desk; carbon never disappears into the background.
4. Every bond that changes is visibly changing (dashes, radius); no bond pops in or out.
5. Arrows never pass through atoms, and none is hidden in the default view.
6. The transition state is unmistakable: [ ]‡ brackets around the molecule and the curve's peak marked — and there is no glow anywhere.
7. Labels and panel text are crisp at 50 cm; no shimmer at a distance.
8. The molecule sits *on* the desk: shadows present, stage visible, hands occlude correctly.
9. Representation switches, step changes and lesson starts have no hitch.
10. Frame rate is locked during the 60-second scripted run ([07-quality.md](07-quality.md)).
