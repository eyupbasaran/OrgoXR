# Rendering small molecules on Quest 3 with three.js/WebXR

*Research notes, state as of 25 Oct 2026. Scope: OrgoXR's 10–40-atom molecules in Quest Browser `immersive-ar` and on desktop.*

Frame budgets, profiling tools, Quest Browser features and IWSDK are covered in [xr_platform.md](<../../lit-review/research_notes/OrgoXR literatür ve teknik sağlama/xr_platform.md>) §2 and §4.

Tags: **[older]** = source before 2025; **[community]** = forum or blog; **[unverified]** = not confirmed in a primary source; **[inference]** = my own reasoning.

## 1. Geometry: impostors or instanced meshes

**Recommendation.** Use instanced triangle meshes, not ray-cast impostors:
- **Atoms:** one `InstancedMesh` of a sphere with about 1k triangles.
- **Bond halves:** one `InstancedMesh` of a 16–24-sided cylinder.
- **Normals:** compute them per fragment: `normalize(p − centre)` for spheres, the component perpendicular to the axis for cylinders.

Shading then looks like an impostor, but early-Z/LRZ and MSAA keep working on silhouettes and on ball–stick intersections. Keep `gl_FragDepth` and `discard` out of the opaque pass. [inference]

**Evidence.**
- **Viewers that use impostors.** Mol*, NGL and 3Dmol.js target 10⁴–10⁶ atoms. All three ray-cast a quad, discard misses and write `gl_FragDepthEXT`: [Mol*](https://github.com/molstar/molstar/blob/master/packages/graphics/src/gl/webgl/shader/spheres.frag.ts), [NGL](https://github.com/nglviewer/ngl/blob/master/src/shader/SphereImpostor.frag), [3Dmol.js](https://github.com/3dmol/3Dmol.js/blob/master/src/WebGL/shaders/lib/sphereimposter/sphereimposter.frag).
- **Mol*'s "approximate" mode** skips depth writes, trading artefacts for speed; it suits only geometry that does not overlap ([PR #863](https://github.com/molstar/molstar/pull/863), 2023). Ball-and-stick always overlaps.
- **Adreno LRZ.** Writing depth in the shader disables LRZ (low-resolution Z) completely; `discard` and blending disable it temporarily ([Igalia, 2022](https://blogs.igalia.com/dpiliaiev/adreno-lrz/), reverse-engineered Mesa driver) [older].
- **MiniMol**, a WebXR impostor viewer on Oculus Go, fell from 72 to 10–20 fps up close. The author blamed depth writes plus `discard` defeating early-Z ([2020](https://www.ibiblio.org/e-notes/webxr/mini-features.htm)) [older] [community].
- **MSAA.** Coverage is computed per triangle, so impostor silhouettes, which come from `discard` inside a quad, stay aliased under 4x MSAA [inference]. This is consistent with Meta's notes on per-triangle fragment shading ([GPU algorithms](https://developers.meta.com/horizon/documentation/native/android/gpu-improved-algorithms/), 2024).
- **ChimeraX** uses 10–2,000 triangles per atom and 24–160 per bond ([graphics](https://www.cgl.ucsf.edu/chimerax/docs/user/commands/graphics.html)).

**Numbers.**
- **Triangles: ≈220k per stereo frame,** about 15% of Meta's 1.5M guideline. Atoms are 40 × 1,280 (`IcosahedronGeometry(r, 7)`) and bonds ~50 × 2 halves × 32, ≈55k in all. That doubles for outline shells and again for two eyes, since there is no multiview.
- **Faceting.** Silhouette error is r(1 − cos π/N): 0.48 px for a 200-px atom with N = 32.
- **Fill.** The eye buffer is 2064×2208 (4.56 Mpx) per eye, 9.1 Mpx per stereo frame. A close-up molecule covering 30% of the view is ~2.7 Mpx/frame before overdraw. Without early-Z, hidden layers are shaded too.

## 2. Shading, tone mapping, AO, outlines

**Recommendation.** Use one custom `ShaderMaterial` for atoms, bonds and arrows:
- a camera-relative key light from the upper left;
- a hemisphere fill;
- a soft specular highlight (roughness ≈0.4, non-metal);
- a faint Fresnel rim;
- baked AO on the ambient term.

In XR, use no shadow maps, no SSAO and no post-processing. Use `NeutralToneMapping` and leave `outputBufferType` at its default, so tone mapping runs inside each material. A PMREM environment (`RoomEnvironment`, built once at load) is optional; keep it only if an on-device A/B test justifies the texture reads.

**AO:** bake per-atom directional AO offline for every IRC frame (4 SH coefficients) in the Python pipeline; bonds interpolate their atoms' values. **Outlines:** inverted-hull shells, meaning enlarged instances with front faces culled and a dark colour, given a constant pixel width in the vertex shader.

**Evidence.**
- **Meta's WebXR lighting advice:** use PBR sparingly, because texture reads bottleneck; use one directional light; shadow maps can make a scene fragment-bound ([best practices](https://developers.meta.com/horizon/documentation/web/webxr-perf-bp/)).
- **Intermediate render targets.**
  - Meta says rendering to an intermediate buffer forfeits FFR gains, and switching targets mid-frame disables FFR and MSAA ([FFR](https://developers.meta.com/horizon/documentation/web/webxr-ffr/)).
  - A three.js maintainer said EffectComposer does not support XR ([forum, 2023](https://discourse.threejs.org/t/webxr-not-working-with-effectcomposer/47761)) [older].
  - Mol* XR disables post-processing by default ([Mol* XR](https://molstar.org/xr)).
- **HDR output path.** `outputBufferType: HalfFloatType` adds an internal target plus a full-screen pass, in XR too ([PR #32461](https://github.com/mrdoob/three.js/pull/32461), Dec 2025; [WebGLRenderer.js](https://github.com/mrdoob/three.js/blob/dev/src/renderers/WebGLRenderer.js)).
- **Tone mappers.** ACES and AgX desaturate; Khronos PBR Neutral keeps base colours below 231/255 faithful ([model-viewer](https://modelviewer.dev/examples/tone-mapping)).
- **AO and edge cues.**
  - QuteMol's precomputed AO plus edge cueing strongly improved 3D understanding in real time ([Tarini et al., TVCG 2006](https://vcg.isti.cnr.it/Publications/2006/TCM06)) [older].
  - ChimeraX "soft" lighting is AO from 64 directions, cut to 8 in VR ([lighting](https://www.cgl.ucsf.edu/chimerax/docs/user/commands/lighting.html)).
- **Outline precedent.** 3Dmol.js outlines are enlarged impostors with width, push-back and a maximum-pixel clamp ([shader](https://github.com/3dmol/3Dmol.js/blob/master/src/WebGL/shaders/lib/sphereimposteroutline/sphereimposteroutline.vert)).

**Numbers.**
- AO bake size: 150 frames × 40 atoms × 4 half-floats = 48 KB per step.
- If live AO is ever needed, a sphere of radius R at distance d occludes a point by about cos θ·(R/d)², the standard sphere form factor.

## 3. Passthrough

**Recommendation.**
- **Framebuffer.** Use `immersive-ar`, clear to (0,0,0,0), and draw atoms at alpha 1. The compositor treats colour as premultiplied, so black with alpha a darkens the room (shadows) and colour with alpha 0 adds light (glow).
- **Grounding.** Draw per-atom blob shadows: instanced soft discs on the desk plane (from hit-test or plane detection), fading with height. No shadow-map or contact-shadow passes.
- **Hand occlusion.** Draw the tracked hand mesh depth-only (`colorWrite: false`). Keep environment-depth occlusion as an option, off by default.
- **Lighting.** Do not rely on lighting estimation.
- **Readability.** Use dark outlines and the §8 palette.

**Evidence.**
- **Premultiplied compositing.** The WebXR compositor assumes premultiplied colour whatever the context flag says ([WebXR](https://immersive-web.github.io/webxr/), [Layers](https://www.w3.org/TR/webxrlayers-1/)). `alpha-blend` means source-over onto the real world ([AR module](https://immersive-web.github.io/webxr-ar-module/)).
- **three.js blend modes** ([WebGLState.js](https://github.com/mrdoob/three.js/blob/dev/src/renderers/webgl/WebGLState.js)).
  - `NormalBlending` uses `blendFuncSeparate(SRC_ALPHA, ONE_MINUS_SRC_ALPHA, ONE, ONE_MINUS_SRC_ALPHA)`, giving premultiplied-correct output.
  - `AdditiveBlending` also adds to alpha, which partly hides the room behind glow. For pure light, use `CustomBlending` with alpha factors ZERO/ONE.
- **Meta on blending:** alpha blending suits opaque objects, additive blending looks holographic, and UI should stay readable against varied backgrounds ([Horizon OS passthrough](https://developers.meta.com/horizon/essentials/horizon-os-passthrough/), 2026-09-15).
- **Depth-sensing occlusion.**
  - three.js r187 with `depth-sensing` (`gpu-optimized`) inserts a full-screen pass writing `gl_FragDepth` ([WebXRDepthSensing.js](https://github.com/mrdoob/three.js/blob/dev/src/renderers/webxr/WebXRDepthSensing.js)).
  - IWSDK offers soft (default, blur radius 20), hard and min-max occlusion; custom shaders may be unsupported ([IWSDK](https://developers.meta.com/horizon/documentation/iwsdk/guides/15-depth-occlusion/), 2026-09-04).
  - Meta warns the Depth API can cost too much CPU/GPU or lag too much, and suggests depth-only hands or occluders instead ([occlusions](https://developers.meta.com/horizon/documentation/unity/unity-customize-passthrough-passthrough-occlusions/), 2026-10-07).
- **Lighting estimation.** `light-estimation` fails with a permissions-policy error on Quest 3 ([forum](https://communityforums.atmeta.com/discussions/dev-quest/feature-light-estimation-is-not-permitted-by-permissions-policy/1238655)) [community]. Status in Browser 152 is [unverified].

**Numbers.** None published for passthrough or depth occlusion; three.js depth occlusion adds a full-screen pass per eye.

## 4. WebXR performance settings

**Recommendation.**
- **Antialiasing:** `WebGLRenderer({ antialias: true })`, which gives 4x MSAA.
- **Resolution:** `setFramebufferScaleFactor(1.0)`. Try 1.2–1.35 only if text is soft and the GPU has headroom.
- **Foveation:** `setFoveation(0.3–0.5)`, not three.js's default of 1.0 (maximum). The periphery is mostly passthrough, so FFR saves little but blurs peripheral text [inference].
- **Frame rate:** query `supportedFrameRates`, then A/B test 90 Hz against 72 Hz in passthrough.
- **Draw calls:** keep to about 20 per eye, because three.js has no multiview.
- **Profiling:** OVR Metrics HUD, Chrome tracing and `ovrgpuprofiler`.

**Evidence.**
- **three.js projection layer.** `WebXRManager` passes `scaleFactor` to it, requests 4 samples when `antialias` is set, and defaults foveation to maximum ([source](https://github.com/mrdoob/three.js/blob/dev/src/renderers/webxr/WebXRManager.js)). A Meta engineer said Quest Browser renders XR MSAA through multisampled render-to-texture ([PR #24698](https://github.com/mrdoob/three.js/pull/24698), 2022) [older].
- **MSAA cost.** 4x MSAA is very cheap on Quest ([GPU algorithms](https://developers.meta.com/horizon/documentation/native/android/gpu-improved-algorithms/)). Do not go above 4x, which costs 0.5–1.5 ms/frame ([MSAA analysis](https://developers.meta.com/horizon/documentation/native/android/mobile-msaa-analysis/), older device).
- **Multiview.**
  - `OCULUS_multiview` (supports MSAA) saves 25–50% CPU in CPU-bound apps; GPU work stays per view ([web multiview](https://developers.meta.com/horizon/documentation/web/web-multiview/)).
  - Classic `WebGLRenderer` lacks multiview. `WebGPURenderer({ forceWebGL: true, multiview: true })` uses `OVR_multiview2` ([#30920](https://github.com/mrdoob/three.js/pull/30920)), but Quest `OCULUS_multiview` support was closed unmerged in Aug 2026 ([#34147](https://github.com/mrdoob/three.js/pull/34147)).
- **FFR artifacts** are most visible in high-contrast, text-heavy scenes ([FFR](https://developers.meta.com/horizon/documentation/web/webxr-ffr/)).
- **Frame rate.** The default is 72 fps; `updateTargetFrameRate()` changes it ([frames](https://developers.meta.com/horizon/documentation/web/webxr-frames/)). Meta recommends 72 Hz for passthrough, because the cameras then sync with the display on Quest 3/3S ([Unity passthrough](https://developers.meta.com/horizon/documentation/unity/unity-passthrough-bp/), 2025-12-09). Whether the browser does the same is [unverified].
- **Resolution.** On Quest 3 the native scale factor reported 1, yet 1.35 was needed for crisp text ([forum, Aug 2026](https://discourse.threejs.org/t/vr-web-applications-font-rendering-issues-bitmap-vs-sdf/93545)) [community]. Meta suggests 0.8–0.9 as a last resort, and app logic over 2 ms as an optimisation target ([workflow](https://developers.meta.com/horizon/documentation/web/webxr-perf-workflow/)).

**Numbers.** At 90 Hz the frame is 11.1 ms. Meta's GDC 2026 headroom (70% CPU, 80% GPU) gives 7.8 ms CPU and 8.9 ms GPU. Scale 1.35 renders 1.82× the pixels.

## 5. Text and 2D UI

**Recommendation.**
- **Labels:** troika-three-text with `outlineWidth` halos, drawn as `BatchedText` (one draw call), glyphs preloaded.
- **Menus:** IWSDK UIKit.
- **Skeletal-formula panel:** rasterise each step's RDKit SVG depictions into one texture atlas at load, so there are no per-frame uploads. Animate arrows and highlights as vector overlays. Spike a WebXR quad layer for maximum crispness.
- **Uploads:** upload textures before `renderer.render()`, never mid-frame.

**Evidence.**
- **troika** builds SDF glyphs in a worker (`sdfGlyphSize` defaults to 64). Preloading avoids pauses, and outlines aid readability on varied backgrounds ([docs](https://protectwise.github.io/troika/troika-three-text/); [BatchedText](https://github.com/protectwise/troika/blob/main/packages/troika-three-text/src/BatchedText.js)).
- **UIKit** uses Yoga layout, MSDF text and batching. Change properties rather than rebuilding component trees each frame, and limit overlapping transparent layers ([UIKit](https://developers.meta.com/horizon/documentation/iwsdk/concepts/spatial-ui/uikit/), 2026-09-04).
- **WebXR layers** skip double sampling, which improves text ([Meta layers](https://developer.oculus.com/documentation/oculus-browser/webxr-layers)) [older]. three.js has a `webxr_vr_layers` example. Layers composite in array order, so a quad layer ignores scene depth [inference].
- **SDF shimmer.** One Quest 3 developer saw SDF text shimmer at a distance ([forum](https://discourse.threejs.org/t/vr-web-applications-font-rendering-issues-bitmap-vs-sdf/93545)) [community].
- **Mid-frame uploads.** Texture operations during multisampled render-to-texture can discard the framebuffer (WebGL issue #2912, via [PR #24048](https://github.com/mrdoob/three.js/pull/24048)) [older].

**Numbers.** None; match texture resolution to the displayed size (UIKit).

## 6. Transparency

**Recommendation.**
- **Opaque by default:** partial bonds as instanced opaque dash segments (dash fill and radius encode bond order); arrows as opaque tubes.
- **Lone-pair lobes:** at most 8, front faces only, Fresnel-weighted alpha, `depthWrite: false`, sorted per object.
- **Density:** a single-colour medium with premultiplied "over" blending. Because C(1−∏(1−αᵢ)) + B∏(1−αᵢ) is order-independent, no sort is needed.
  - Cap the splat count and screen coverage.
  - If half resolution is needed, render that target before the main pass.
  - A two-colour (difference) cloud breaks order independence.
- **No weighted-blended OIT.**

**Evidence.**
- **Overdraw.** Back-to-front transparency causes heavy overdraw, particles are worst, and faded objects should be culled ([best practices](https://developers.meta.com/horizon/documentation/web/webxr-perf-bp/)).
- **LRZ.** Blending disables LRZ ([Igalia](https://blogs.igalia.com/dpiliaiev/adreno-lrz/)).
- **WBOIT** needs float MRT accumulation plus a composite pass ([McGuire & Bavoil 2013](https://www.jcgt.org/published/0002/02/09/paper.pdf)). three.js's `OITPassNode` exists only for WebGPURenderer ([docs](https://threejs.org/docs/pages/OITPassNode.html)).

**Numbers.** Starting cap [inference], to be tuned in spike S08: ≤3k splats and ≤2.5 Mpx of blended fragments per stereo frame (≈0.27 full-screen layers).

## 7. Engine structure and pitfalls

**Recommendation.** Use vanilla three.js + TypeScript, with IWSDK for grab, input and UI (or only `@iwsdk/xr-input`).
- **Version:** pin the three.js build that IWSDK uses.
- **No React Three Fiber.** Frame ordering is simpler without a reconciler: uploads before render, depth-only occluders, layers. R3F itself advises mutating refs in `useFrame` rather than setting state.
- **Shader warm-up:** before entering XR, run `renderer.compileAsync(scene, camera)` with every material variant visible, and keep light count and defines fixed.
- **Memory:** preallocate typed arrays, so nothing is allocated per frame.
- **Textures:** KTX2/Basis.

**Evidence.**
- `compileAsync` polls `KHR_parallel_shader_compile` ([WebGLRenderer.js](https://github.com/mrdoob/three.js/blob/dev/src/renderers/WebGLRenderer.js)).
- R3F's [pitfalls](https://r3f.docs.pmnd.rs/advanced/pitfalls) page.
- Meta recommends KTX2/Basis on Quest ([best practices](https://developers.meta.com/horizon/documentation/web/webxr-perf-bp/)).
- WebGPU in WebXR remains experimental ([xr_platform.md](<../../lit-review/research_notes/OrgoXR literatür ve teknik sağlama/xr_platform.md>) §4).

**Numbers.** None found for Quest Browser.

## 8. Aesthetics

**Recommendation.**
- **Proportions:** ball radius 0.3 × vdW; stick radius 0.15–0.2 Å, thinner than ChimeraX's, to leave room for dashes and arrows.
- **Scale:** fit the molecule to about ⅓ m.
- **Look:** soft key light, ambient light, AO and a thin dark outline, as in PyMOL `ray_trace_mode 1` or ChimeraX silhouettes.
- **Palette:** Jmol hues tuned for passthrough. Starting values are in the table below; tune them on wooden, white and dark desks. Carbon becomes charcoal because Jmol grey merges with real-world greys.
- **Arrow accents:** a hue no element uses (magenta or amber), slightly emissive.

**Evidence.**
- ChimeraX defaults: stick 0.2 Å and ball scale 0.3 ([size](https://www.cgl.ucsf.edu/chimerax/docs/user/commands/size.html)); silhouettes 1 px wide with depthJump 0.03 ([graphics](https://www.cgl.ucsf.edu/chimerax/docs/user/commands/graphics.html)).
- PyMOL outline modes 1–3 ([wiki](https://pymolwiki.org/index.php/Ray_trace_mode)).
- Mol* XR fits the scene to ⅓ m ([Mol* XR](https://molstar.org/xr)).

**Numbers.** Jmol defaults are from [3Dmol.js colors.ts](https://github.com/3dmol/3Dmol.js/blob/master/src/colors.ts). The OrgoXR column holds my proposals [inference].

| Element | Jmol | OrgoXR start |
|---|---|---|
| C | #909090 | #4A4F57 |
| H | #FFFFFF | #F2F2F2 |
| O | #FF0D0D | #E8303A |
| N | #3050F8 | #3A62F0 |
| S | #FFFF30 | #F2D23A |
| Cl | #1FF01F | #2FC84A |
| F / P / Br / I | #90E050 / #FF8000 / #A62929 / #940094 | Jmol |

## Ten rendering decisions (in priority order)

1. **Geometry:** instanced meshes with analytic normals; no impostors, no `discard` or `gl_FragDepth` in the opaque pass.
2. **Output:** `antialias: true` (4x MSAA), default 8-bit output, `NeutralToneMapping`, no post-processing in XR. Desktop uses the same pipeline.
3. **Shader:** one custom lit shader (key, hemisphere, specular, rim, AO). No shadow maps; PMREM only if A/B testing justifies it.
4. **AO:** bake per-atom directional AO for every IRC frame in the lesson pipeline.
5. **Outlines:** inverted-hull shells with constant pixel width; troika halos on labels.
6. **Transparency:** opaque partial-bond dashes and arrows; at most 8 translucent lobes; single-colour, sort-free density with coverage caps.
7. **Passthrough:** transparent clear; blob shadows on the desk plane; depth-only hand occluder; no lighting estimation; tuned palette.
8. **XR settings:** scale 1.0 (test up to 1.35 for text); foveation 0.3–0.5; A/B 72 vs 90 Hz in passthrough; about 20 draw calls per eye.
9. **Engine:** three.js + IWSDK (no R3F); `compileAsync` warm-up; zero per-frame allocation; KTX2.
10. **2D panel:** static atlas plus vector overlays; uploads only at frame start; quad-layer spike.

## Per-frame budget at 90 Hz

These are allocations, not measurements; verify them in spikes S08–S09 with OVR Metrics and `ovrgpuprofiler`. Targets: ≤7.8 ms CPU, ≤8.9 ms GPU.

| Item | CPU ms | GPU ms |
|---|---|---|
| Browser/XR overhead (poses, IPC) | 1.0 | — |
| Input, IWSDK systems, grab | 0.8 | — |
| IRC interpolation, bond orders, AO lookup | 0.2 | — |
| Instance-buffer uploads | 0.3 | — |
| Curved arrows (≤5 tubes) | 0.3 | 0.3 |
| Draw submission (~20 draws × 2 eyes) | 1.2 | — |
| Opaque atoms + bonds, 4x MSAA | — | 1.5 (≤3 close-up) |
| Outline shells | — | 0.4 |
| Dashes + blob shadows | — | 0.3 |
| Lone-pair lobes (≤8) | — | 0.3 |
| Density cloud (≤3k splats) | 0.5 | 2.5 |
| 2D panel, labels, menus | 0.3 | 0.5 |
| Hand occluder + hand visuals | 0.1 | 0.3 |
| MSAA store/resolve, clears | — | 0.8 |
| Reserve (GC, hitches, compositor share) | 2.0 | 2.0 |
| **Total** | **6.7** | **8.9** |

**Gaps.**
- No Quest measurements exist for impostors vs meshes, passthrough cost or depth-occlusion cost.
- The Quest 3 WebXR eye-buffer size at scale 1.0 is unconfirmed.
- I retrieved no concrete Molecular Nodes presets.
