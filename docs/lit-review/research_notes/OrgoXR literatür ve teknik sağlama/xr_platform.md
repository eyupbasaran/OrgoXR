# XR platform feasibility for OrgoXR: Quest 3 native Unity vs. WebXR/three.js vs. Unity-for-both (state as of 25 Oct 2026)

Research notes compiled 25 Oct 2026 from web search and page fetches. Where I could, I read Meta, Unity and GitHub pages directly. Meta labels some of its release-note summaries as AI-generated, so I checked version pages where possible. Tags used below:
- **[unverified]**: seen only in a search snippet, a secondary source or a community post, or not confirmed on the primary page.
- **(older)**: information from before 2026.
- **Inference**: my own reasoning, not a sourced fact.

Project constraints assumed throughout:
- Two people, 12 weeks (26 Oct 2026 – 15 Jan 2027).
- One Quest 3.
- A Windows 11 Home laptop with an RTX 5060 Laptop GPU and about 43 GB of free disk.
- Free/open-source software only.
- At least 72 fps standalone.
- A usability study with 10–15 students on both the headset and the web version.

---

## 1. Current state of the Meta XR SDK for Unity: Core SDK, Interaction SDK, MRUK, passthrough, OpenXR vs. Oculus XR, the recommended Unity 6 LTS, and whether Unity XRI + XR Hands is a viable alternative

### Takeaway
The Meta XR SDK for Unity is at **v207.0**. The Core SDK, Interaction SDK and MRUK package pages all read "Updated: Sep 22, 2026". Meta renumbered its versions during 2026: MRUK went from v85 (Feb 2026) to v203 (Jun 2026). Meta's Unity setup page (updated 19 Oct 2026) says to set the XR plugin to **OpenXR** and calls the **Oculus XR plugin deprecated**. The safest editor is **Unity 6.3 LTS (6000.3.x, supported until Dec 2027)**: Unity 6.0 LTS support ends in Oct 2026, and Meta v203+ requires at least 6000.0.66f2.

Unity XR Interaction Toolkit + XR Hands + "Unity OpenXR: Meta" (AR Foundation) is a viable, more portable alternative for passthrough, planes, anchors and hands. It loses Meta-only features such as microgestures. Meta's Interaction SDK "Essentials" can run on top of Unity XR Hands as a middle path.

### Cited Findings
**Meta XR Core SDK**
- **v207.0 (Sep 22, 2026).** The release notes add:
  - an FOV simulation option (OVRManager and Immersive Debugger) for "Meta VR Glasses";
  - an experimental Device Readiness Check Tool;
  - a dockable SDK toolbar (Window > Meta > Meta XR SDK; toolbar right-click in Unity 6000.3+);
  - experimental "Meta XR Operator" AI tooling.

  The page does not state a minimum Unity version, OpenXR guidance or a license name. — [Meta XR Core SDK package page](https://developers.meta.com/horizon/downloads/package/meta-xr-core-sdk/)
- **v203.0 (Jun 3, 2026)** [unverified, search snippet; the 203.0 page was not fetched]:
  - minimum supported Unity is **6000.0.66f2**;
  - adds the `XR_META_temporal_pixel_synthesis` OpenXR extension and an "AI Runtime Optimizer Tool";
  - known issue: the `passthroughLayerResumed` event does not fire under Meta Quest Link, with a fix planned for v204.

  — [Meta XR Core SDK downloads](https://developers.meta.com/horizon/downloads/package/meta-xr-core-sdk/). The same 6000.0.66f2 minimum appears in the MRUK 203.0 notes — [MRUK 203.0](https://developers.meta.com/horizon/downloads/package/meta-xr-mr-utility-kit-upm/203.0/)
- **Version renumbering** [unverified, snippet]: Meta's release-notes hub shows an Apr 15, 2026 entry introducing a new OS versioning scheme ("OS 200, 201", used going forward). — [Meta release notes hub](https://developers.meta.com/updates)

**Unity project setup and editor versions**
- **Meta Unity project setup page (last updated 2026-10-19):**
  - "set **XR Plugin** to **OpenXR**";
  - "The **OculusXR** plugin is deprecated and no longer receives updates or support for the latest Meta VR features";
  - enable the **Meta XR** OpenXR feature group for both Standalone and Android;
  - URP is optional;
  - the Project Setup Tool may prompt a switch to Direct3D11 on Windows;
  - Meta VR CLI (`npx metavr`) needs Node.js 16+.

  The page gives no minimum Unity, OpenXR-plugin or SDK version. — [Meta Unity project setup](https://developers.meta.com/horizon/documentation/unity/unity-project-setup)
- **(older/possibly superseded) [unverified]:** a cached snippet of the same page gave minimum Unity 2022.3.15f1, "6.1 or later recommended", and Unity OpenXR Plugin "Recommended Version: 1.15.1 … Requires Unity 6 or later, Meta XR SDKs v74 or later". These figures do not appear on the current page. — [Meta Unity project setup (snippet)](https://developers.meta.com/horizon/documentation/unity/unity-project-setup?utm_id=DP)
- **Unity 6 support:** "Unity 6.0 LTS is supported through October 2026". Unity 6.3 LTS is the "Latest LTS release", "supported until December 2027". Unity also states "Update releases are the preferred choice for new and mid-cycle productions", while LTS suits teams "about to lock in production". — [Unity 6 support page](https://unity.com/releases/unity-6/support); [Unity blog: Unity 6.3 LTS is now available (late 2025)](https://unity.com/fr/blog/unity-6-3-lts-is-now-available)
- **Newer streams exist as of Oct 2026:** Unity docs show 6.5 (6000.5), 6.6 Beta and 6.7 Alpha. — [Unity 6.5 WebGPU page](https://docs.unity3d.com/6000.5/Documentation/Manual/WebGPU-limitations.html); [Unity 6.6 Beta page](https://docs.unity3d.com/6000.6/Documentation/Manual/WebGPU-limitations.html); [Unity 6.7 Alpha page](https://docs.unity3d.com/6000.7/Documentation/Manual/web-graphics-apis-intro.html)
- **Unity 6.3 LTS manual:** Unity supports development for Meta Quest 2, 3, 3S and Quest Pro, and has a Meta Quest build profile. — [Unity 6.3: Develop for Meta Quest](https://docs.unity3d.com/6000.3/Documentation/Manual/xr-meta-quest-develop.html); [Unity 6.3: Meta Quest build profile](https://docs.unity3d.com/6000.3/Documentation/Manual/xr-meta-quest-build-profile.html)
- **Unity issue UUM-131302:** license entitlement errors for Meta SDK packages after updating a project to the 6.3/6.4 streams. Marked fixed in **6000.3.3f1** and **6000.4.0b2**; the workaround was updating the Meta SDK to 83.0.1. — [Unity Issue Tracker](https://issuetracker.unity.com/issues/22497/license-entitlement-errors-appear-for-meta-sdk-package-after-updating-unity-editor-project-to-63-64-stream)

**Interaction SDK (ISDK)**
- **v207.0 (Sep 22, 2026).** The notes add:
  - gaze interactions;
  - `GazeMultiGrab` for two-handed rotate and scale;
  - an OS-style panel transformer;
  - microgesture swipe scrolling;
  - a **new "MR Tabletop sample scene"**;
  - "Fixed compilation errors on Unity 6.3 and later".

  The package has "no dependency on the Meta XR Core SDK". No license or minimum Unity version is shown. — [Meta XR Interaction SDK package page](https://developers.meta.com/horizon/downloads/package/meta-xr-interaction-sdk/)
- **ISDK overview (last updated 2026-10-07).** Interactions listed:
  - grab, release and snap;
  - poke (direct touch);
  - ray casting;
  - UI by direct touch or ray;
  - locomotion;
  - hand and body pose detection;
  - custom hand models;
  - an Interaction Rig and Quick Actions.

  Works "while using controllers or just your physical hands". "As of version 71, Interaction SDK added support for the Open XR hand skeleton"; as of v78 it "has deprecated the legacy OVR hand skeleton". — [ISDK overview](https://developers.meta.com/horizon/documentation/unity/unity-isdk-interaction-sdk-overview/)
- **ISDK "Essentials" on Unity XR:** the Essentials package does not depend on the Meta XR Core SDK and can be "paired with Unity's XR Hands if cross platform development is important". Not available on this path: microgestures, system-menu gestures, Capsense hands, multimodal input and Building Blocks. — [ISDK getting started with Unity XR](https://developers.meta.com/horizon/documentation/unity/unity-isdk-getting-started-unityxr/); [ISDK packages and requirements](https://developers.meta.com/vr/documentation/unity/unity-isdk-packages-and-requirements/)

**Mixed Reality Utility Kit (MRUK)**
- **Version history:**
  - **v85.0 (Feb 10, 2026):** Sceneless World Locking (no scene needed) and a Spatial Test Framework.
  - **v203.0 (Jun 3, 2026):** minimum Unity 6000.0.66f2, leak fixes, Scene Decorator deprecated.
  - **v207.0 (Sep 22, 2026):** `SceneNavigation.MinRegionArea`; shaders split into URP and BiRP variants "to fix compatibility with Unity 6.4"; "Scene model V2 (HiFi Scene) support is disabled. Scene V1 always loads".

  — [MRUK package page](https://developers.meta.com/horizon/downloads/package/meta-xr-mr-utility-kit-upm/); [MRUK 203.0](https://developers.meta.com/horizon/downloads/package/meta-xr-mr-utility-kit-upm/203.0/)
- **MRUK overview (last updated 2026-10-07):**
  - scene rooms, anchors, labels and EffectMesh;
  - spatial queries "to place content accurately on floors, walls, or other surfaces";
  - **Environment Raycasting** "using depth" under "Place Content without Scene";
  - Instant Placement;
  - tracking "physical objects like keyboards" with Trackable components;
  - World Lock Colocation.

  — [MRUK overview](https://developers.meta.com/horizon/documentation/unity/unity-mr-utility-kit-overview/)
- **(older, 2025)** MRUK v78.0 enabled planes on BED and STORAGE as functional surfaces. — [MRUK 78.0](https://developers.meta.com/horizon/downloads/package/meta-xr-mr-utility-kit-upm/78.0)

**Unity-native alternative: Unity OpenXR: Meta + AR Foundation + XR Hands**
- **Unity OpenXR: Meta package, versions:**
  - **2.4.1 (2026-04-08):** anchor subsystem updated for AR Foundation 6.4.0 deprecations; the 2.4.0 notes were corrected to say Planes supports the Horizon OS High Fidelity Scene capability.
  - **2.1.1 (2025-05-14):** stopped logging errors for a known Quest v74+ bounding-box query failure.
  - **2.1.0:** Boundary Visibility, which hides the boundary while passthrough is on.
  - **2.0:** requires Unity 6000.0, AR Foundation 6.0.1 and OpenXR Plug-in 1.10.0.

  — [meta-openxr 2.4 changelog](https://docs.unity3d.com/Packages/com.unity.xr.meta-openxr@2.4/changelog/CHANGELOG.html); [2.1 changelog](https://docs.unity3d.com/Packages/com.unity.xr.meta-openxr@2.1/changelog/CHANGELOG.html); [2.0 changelog](https://docs.unity3d.com/Packages/com.unity.xr.meta-openxr@2.0/changelog/CHANGELOG.html)
- **Bounding boxes on Quest** need Space Setup completed first. The provider reads the stored Scene Model and does not discover boxes at runtime. — [meta-openxr bounding boxes](https://docs.unity.cn/Packages/com.unity.xr.meta-openxr@2.0/manual/features/bounding-boxes.html)
- **XR Hands, versions:**
  - **1.7.0 (2025-10-16):** added `XRHandSubsystemConfiguration` and XR Hand Capture (record/replay).
  - **1.7.3 (2026-01-15):** the version listed for Unity 6000.3.
  - **1.8.0:** on the registry; pre-release notes add `graspFirm`, `pinchTouched` and `aimActivated` controls.

  — [XR Hands 1.7 changelog](https://docs.unity3d.com/Packages/com.unity.xr.hands@1.7/changelog/CHANGELOG.html); [XR Hands 1.8 changelog](https://docs.unity3d.com/Packages/com.unity.xr.hands@1.8/changelog/CHANGELOG.html); [Unity 6.3 manual: XR Hands](https://docs.unity3d.com/Manual/com.unity.xr.hands.html)

### Inferences
- **Native stack to pin for OrgoXR (options A or C):**
  - Unity **6.3 LTS**, at the latest 6000.3.x patch and no lower than 6000.3.3f1 because of UUM-131302;
  - the Unity OpenXR plugin with the Meta XR feature group;
  - Meta XR SDK **v207** (Core + ISDK + MRUK, or the All-in-One package).

  Freeze these versions after week 2. Meta shipped v203 in June, v205 tools in July and v207 in September, so expect at least one more release during the project.
- **Avoid 6.0 LTS and the 6.4+ streams.** 6.0 reaches end of support exactly when the project starts. MRUK 207 had to split shaders just to stay compatible with 6.4.
- **ISDK's new "MR Tabletop" sample** is the closest off-the-shelf starting point for a seated desk scenario. The sample's contents were not inspected.
- **Choose either ISDK or XRI, not both.** For a Quest-only native client, ISDK with the Core SDK is richer. XRI + XR Hands only pays off if portability beyond Quest matters, and OrgoXR does not need it.
- **Avoid HiFi Scene features.** Meta's scene-model direction was in flux in 2026: Unity's meta-openxr 2.4 added HiFi Scene planes, while MRUK 207 disabled HiFi Scene. Use only Scene V1 labels and depth raycasts.

### Gaps
- The current (Oct 2026) Unity OpenXR plugin version recommended by Meta is not confirmed; 1.15.1 comes only from an older snippet.
- The latest XR Interaction Toolkit 3.x version and date were not found.
- I did not confirm whether a v208 SDK had shipped by 25 Oct 2026.
- The license names shown on the ISDK and MRUK package pages were not visible in the fetches (see Section 7 for the Meta SDK license).
- I did not fetch the exact wording of the April 2026 versioning change.

---

## 2. Quest 3 (Snapdragon XR2 Gen 2) performance budgets and profiling tools

### Takeaway
Meta's official per-device table (updated 2026-05-11) gives these Quest 3 targets:
- 72 Hz target, with **90 Hz recommended** (13.8 ms per frame at 72 Hz);
- **under 200 draw calls** and **under 1.5 M triangles** per frame;
- an eye buffer of 2064×2208 per eye;
- 8 GB RAM.

Meta's GDC 2026 talk adds headroom targets: about 70% CPU, 80% GPU, about 5 GB memory, and hitches below 3%. Meta has published **no figures** for the cost of passthrough compositing or transparent overdraw. For OrgoXR, fill rate (semi-transparent bonds, density splats, panels close to the eyes) is the real risk, not draw calls or triangles. Profiling tools:
- OVR Metrics Tool;
- Meta Quest Developer Hub 6.5.2 (Performance Analyzer, Perfetto);
- RenderDoc Meta Fork 207.0 (Oct 22, 2026);
- `ovrgpuprofiler`.

### Cited Findings
- **Meta device comparison (last updated 2026-05-11).** Quest 3 vs. Quest 2:

  | | Quest 3 | Quest 2 |
  |---|---|---|
  | Chipset | Snapdragon XR2 Gen 2 | XR2 Gen 1 |
  | GPU | "~2.5x Quest 2 GPU" | baseline |
  | Refresh rates | 72, 80, 90, 120 Hz | 72, 80, 90, 120 Hz |
  | Target rate | "72 Hz target (90 Hz recommended)" | 72 Hz |
  | Frame budget | 13.8 ms | 13.8 ms |
  | Draw calls | under 200 | under 100 |
  | Triangles per frame | under 1.5M | under 750K |
  | Eye buffer | 2064 × 2208 per eye | 1832 × 1920 per eye |
  | RAM | 8 GB | 6 GB |
  | Passthrough | "Full color, high resolution" | grayscale |

  The page has no FFR, MSAA, AppSW or passthrough-cost entries. — [Meta device optimization comparison](https://developers.meta.com/horizon/resources/device-optimization-comparison/)
- **Meta Unity performance guide:**
  - interactive apps "must achieve a minimum of 72 FPS";
  - the draw-call budget depends on pipeline-state changes and main/render-thread capacity; Meta recommends instancing and a minimal set of shaders;
  - triangles that span multiple tiles cost more, because the vertex shader runs once per tile covered.

  — [Meta Unity performance](https://developers.meta.com/horizon/documentation/unity/unity-perf/)
- **Conflicting, unofficial or older budgets:**
  - a Unity Learn tutorial cites 500–1000 draw calls for Quest 3 — [Unity Learn: 3.2 Optimization](https://learn.unity.com/tutorial/3-2-optimization-2);
  - a third-party code-review page lists 200–300 draw calls (busy) or 700–1000 (light) and 1–2 M triangles — [third-party page](https://www.typingmind.com/skills/meta-quest-hz-unity-code-review).

  Treat both as non-authoritative.
- **Meta GDC 2026 Day 1 recap (Mar 10, 2026).** Targets:
  - "72 FPS minimum on Meta Quest 2, scaling up to 120Hz on Meta Quest 3";
  - "Keep hitches below 3%";
  - "13.9ms frame budget at 72 FPS";
  - "roughly 70% CPU, 80% GPU, and around 5GB memory on Quest 3".

  Techniques:
  - FFR is "especially valuable on Quest 2";
  - Application SpaceWarp can "render at half refresh rate while synthesizing intermediate frames";
  - Dynamic Resolution, with a minimum floor;
  - Shader Binary Cache: Asgard's Wrath 2 startup went from 7 minutes to 20 seconds.

  Tooling: MQDH bundles OVR Metrics, Perfetto traces, Logcat and ADB, and now ships a Perfetto MCP server. — [Meta blog: GDC 2026 Day 1](https://developers.meta.com/horizon/blog/gdc-2026-day-1-hands-agents-performance/)
- **Meta's "VR Performance Fundamentals for Quest 3/3S" talk** lists FFR, AppSW and Dynamic Resolution as Unity GPU techniques. — [Meta video page](https://developers.meta.com/resources/videos/VR-Performance-Fundamentals-for-Quest/)
- **Passthrough and transparency:**
  - **(community) [unverified]:** a developer reports that passthrough "seems to eat into the performance budget quite a bit" on Quest 3 even within Meta's draw-call and vertex ranges. No official answer was given. — [Meta forum thread](https://communityforums.atmeta.com/discussions/dev-unity/performance-expectations-with-passthrough/1333705)
  - Meta's passthrough sample uses `OVRManager.eyeFovPremultipliedAlphaModeEnabled` (premultiplied alpha off) to fix selective-passthrough artifacts. — [Meta Unity passthrough sample](https://developers.meta.com/horizon/documentation/unity/unity-sample-starter-passthrough)
  - Meta notes that premultiplied blending can cause flicker or halos with semi-transparent pixels. — [Meta blog: MR Motifs, passthrough transitioning](https://developers.meta.com/horizon/blog/mixed-reality-motifs-passthrough-transitioning-meta-quest-horizon/)
  - **(community):** translucent materials can let passthrough "bleed" through via destination alpha. The fix is a separate alpha blend term. — [Unity Discussions](https://discussions.unity.com/t/passthrough-layered-ontop-of-transparent-materials/1529347)
- **Splats are fill-rate bound:**
  - PlayCanvas: 3D Gaussian splatting is "particularly expensive in terms of fill rate"; disable anti-aliasing and device-pixel-ratio scaling. — [PlayCanvas splat performance](https://developer.playcanvas.com/user-manual/gaussian-splatting/building/performance)
  - Spark: many splats in a small screen area bottleneck blending; keep `antialias: false`; be careful with the pixel ratio. — [Spark performance docs](https://sparkjs.dev/docs/performance/)
- **Profiling tools:**
  - **OVR Metrics Tool** gives a "real-time graph overlay of app and device data as well as exportable reports".
  - **ovrgpuprofiler** is an on-device CLI for real-time GPU pipeline metrics and render-stage tracing.
  - **RenderDoc Meta Fork** gives low-level tile-renderer data for XR2 Gen 2 (Quest 3/3S), a draw-call trace of "up to 59 low-level metrics" per draw call, and works only with development builds.

  — [Meta tools overview](https://developers.meta.com/horizon/documentation/unreal/ts-book-tools/); [RenderDoc for Oculus doc](https://developers.meta.com/vr/documentation/unity/ts-renderdoc-for-oculus/)
- **RenderDoc Meta Fork versions:**
  - **207.0 (Oct 22, 2026):** "updated to v1.45", "adds per-render-stage GPU metrics and per-draw GPU timing on Quest". — [Meta release notes hub](https://developers.meta.com/horizon/release-notes/)
  - An earlier download, 68.18 (late July 2026), appeared in a search snippet. — [RenderDoc Meta Fork downloads](https://developers.meta.com/horizon/downloads/package/renderdoc-oculus/)
  - **(community):** compute-shader performance counters reported as zero in the fork. — [Meta forum, profiling tag](https://communityforums.atmeta.com/tag/profiling)
- **Meta Quest Developer Hub (MQDH):**
  - **6.5.2 (Sep 16, 2026):** Performance Analyzer trace presets; GPU profiling now off by default and enabled per headset; fixes for metrics on newer Horizon OS; a redesigned Casting window.
  - **6.4.0 (May 2026):** a headless Performance Analyzer CLI, `mqdh-perf`.

  — [MQDH Windows 6.5.2](https://developers.meta.com/vr/downloads/package/oculus-developer-hub-win/6.5.2/); [MQDH 6.4.0](https://developers.meta.com/horizon/downloads/package/oculus-developer-hub-win/6.4.0/)

### Inferences
- **OrgoXR's geometry is far below the Quest 3 budgets** if atoms and bonds are GPU-instanced: a 30-atom ball-and-stick molecule, a few Bezier tubes and one or two panels should take roughly 10–40 draw calls and well under 200k triangles. The binding constraints will be:
  - **fill rate and overdraw** from semi-transparent fractional or dashed bonds, density splats and alpha-blended panels very close to the eyes, on top of passthrough;
  - **CPU/JS time** for per-frame splat sorting and animation.
- **Suggested targets:**
  - lock 72 Hz as the floor and try 90 Hz (Meta's recommended rate) as a stretch;
  - enable FFR and dynamic resolution (native);
  - keep fractional bonds opaque-dashed rather than alpha-blended where possible;
  - render the density layer with a strict screen-coverage budget;
  - measure with OVR Metrics Tool on every lesson.
- **The isosurface fallback should be an opaque or single-layer transparent mesh,** so that it is always within budget.
- **Quest 3 has no eye tracking,** so eye-tracked foveation is unavailable. IWSDK documents that on Quest 3/3S "gaze is simulated with head direction" — [IWSDK 1.0 blog](https://developers.meta.com/vr/blog/immersive-web-sdk-1-0/).

### Gaps
- No official Meta numbers for the GPU or compositor cost of passthrough, or for transparent overdraw on Quest 3.
- No published FFR level definitions or savings for Quest 3 were retrieved.
- The current OVR Metrics Tool version is unknown.
- I did not verify whether the OVR Metrics overlay captures Quest Browser WebXR sessions.
- Adreno 740 is taken from the assignment brief; I did not re-verify it on Meta pages, which only say "~2.5x Quest 2 GPU".

---

## 3. Gaussian-splat renderer options and reported performance (native Unity, standalone Quest 3, WebXR)

### Takeaway
There is **no maintained, officially supported Unity splat renderer for standalone Quest 3**:
- **aras-p/UnityGaussianSplatting** is a "toy" project with no significant development since Dec 2023. It targets D3D12/Metal/Vulkan; mobile is untested; VR "reportedly" works on Quest 3; WebGPU does not work.
- **ninjamode's fork** states it "Works on desktop as well as Quest 3" (Unity 6000.3+) but offers "No support".
- **Meta's own splat support is in the Spatial SDK** (Android/Kotlin, not Unity). It advises staying under **150k splats** and allows one splat at a time.

On the web:
- **Spark** (World Labs; MIT; WebGL2; explicitly WebXR; fully dynamic, procedural splats via "Dyno"; v2.4.0 in Oct 2026) is the strongest option. Its own guidance budgets **≤1M splats on Quest 3**.
- **three.js r186's native `GaussianSplat`** targets WebGPU, which is still experimental inside WebXR on Quest.
- **PlayCanvas/SuperSplat** is capable but has no Quest numbers.
- **mkkellogg/GaussianSplats3D** is no longer actively developed and points users to Spark.

OrgoXR's 1k–50k animated splats sit well inside every reported budget, but near-field overdraw remains untested.

### Cited Findings
**Native Unity**
- **aras-p/UnityGaussianSplatting:**
  - "Status as of 2023 December: I'm not planning any significant further developments";
  - works only with D3D12, Metal or Vulkan; OpenGL/ES is problematic;
  - "Mobile may or might not work… Some Android devices do not work (#112)";
  - "Some virtual reality devices work (reportedly HTC Vive, Varjo Aero, Quest 3 and Quest Pro)";
  - WebGPU is not working yet (#65);
  - developed on Unity 2022.3; code under MIT.
  - **Benchmark:** the 6.1M-splat "bicycle" scene runs at 6.8 ms (147 fps) on an RTX 3080 Ti, with about 48 bytes of GPU memory per splat for sorting and view data.
  - The repository was not shown as archived; no releases are listed.

  — [aras-p/UnityGaussianSplatting](https://github.com/aras-p/UnityGaussianSplatting)
- **ninjamode/Unity-VR-Gaussian-Splatting (current README):**
  - "Requires Unity 6000.3 or later and D3D12, Metal or Vulkan"; "Works on desktop as well as Quest 3";
  - Built-in pipeline "doesnt need any special configuration, but is slower";
  - "This is a research project building on UnityGaussianSplatting. No support.";
  - MIT; 4D playback requires Unity AI Inference 2.6.x.

  — [ninjamode/Unity-VR-Gaussian-Splatting](https://github.com/ninjamode/Unity-VR-Gaussian-Splatting)
- **(older/unverified):** a search snippet attributed to an earlier README said "Quest 3 gets 72 fps stable until around 400k Gaussians with proper settings" and that VR support was upstreamed to aras-p. Neither statement appears in the current README. — [same repo, snippet](https://github.com/ninjamode/Unity-VR-Gaussian-Splatting)
- **World Labs' Unity export guide** recommends Vulkan, URP with HDR, and **Multi-view** rather than Single Pass Instanced, because SPI "causes black screens when the headset is active". — [World Labs docs: Unity export](https://docs.worldlabs.ai/marble/export/gaussian-splat/unity)
- **Meta Spatial SDK splats (last updated 2025-11-10; older):**
  - "Only available on Meta Quest 3 and Quest 3S";
  - "Only one splat can be rendered at a time";
  - "avoid using Gaussian splats with a splat count greater than 150k";
  - .ply and .spz only; hit detection "can be inconsistent".

  — [Meta Spatial SDK: Gaussian splats](https://developers.meta.com/horizon/documentation/spatial-sdk/spatial-sdk-splats/)
- **(community):** one developer reports that the Aras/ninjamode implementations worked over Quest Link but were not viable, because PC builds lack the MR features they needed. They then hit issues with Spatial SDK v0.9.2. — [Meta forum](https://communityforums.atmeta.com/discussions/Questions_Discussions/issues-with-gaussian-splatting-integration-in-meta-spatial-sdk-v0-9-2-%E2%80%93-standalo/1358674)

**Web (three.js / WebXR)**
- **Spark (World Labs):**
  - MIT; "built for THREE.js and WebGL2"; "runs in any web browser (desktop, mobile, and WebXR)";
  - formats: PLY (including compressed), SPZ, SPLAT, KSPLAT, SOG;
  - "Fully dynamic: each splat can be transformed and edited for animation";
  - real-time color editing, displacement and skeletal animation;
  - a GPU shader-graph system ("Dyno") that can "generate splats procedurally", compiled to GLSL;
  - README examples import three@0.180.0; the CDN snippet uses Spark 2.4.0.

  — [Spark GitHub](https://github.com/sparkjsdev/spark); [Spark overview](https://sparkjs.dev/docs/overview/)
- **Spark 2.0 (April 2026)** added a Level-of-Detail system to "stream and render huge 3DGS worlds on any device". — [World Labs: Spark 2.0](https://worldlabs.ai/blog/spark-2.0)
- **Spark 2.4.0 (article dated Oct 20, 2026):** SPZ v4 reading; a custom `PagedSplatsFetcher`. WebXR fixes:
  - "In WebXR, the LoD pixel limit now derives from the camera projection matrix";
  - splat size and AA blur are now sized per eye viewport.

  — [Radiance Fields: Spark 2.4.0](https://radiancefields.com/spark-2.4.0-reads-spz-v4-files-and-opens-paged-lod-to-custom-fetchers)
- **Spark performance guidance:**
  - Quest 3: "1 million splats or less, not too many splats concentrated in a small area";
  - Android phone: 1–2M; computer: 1–5M;
  - the per-splat transform "becomes a bottleneck on some systems" at about 1M;
  - for VR, `maxStdDev = Math.sqrt(5)` (default √8) is "perceptually very similar";
  - keep `antialias: false`.

  — [Spark performance](https://sparkjs.dev/docs/performance/)
- **three.js r186 native `GaussianSplat`** (examples/jsm/objects):
  - "merged in August"; the r186 release date is not stated;
  - loaders for ply, spz, splat, ksplat and glTF `KHR_gaussian_splatting`;
  - ray-against-ellipsoid raycasting; frustum culling;
  - storage buffers and a compute pre-pass for spherical harmonics (16 bytes per splat);
  - at the time, "Spark's newest tag remains v2.1.0".

  — [Radiance Fields: three.js r186 splat renderer](https://radiancefields.com/three.js-ships-its-native-gaussian-splat-renderer-and-splat-raycasting-in-r186)
- **[unverified, snippet]:** a companion article describes the r186 splat renderer as "for WebGPU", with color "SH0 only", "no level of detail, no streaming, no WASM and no web workers". — [Radiance Fields: r186 WebGPU splat renderer](https://radiancefields.com/three.js-merges-a-native-gaussian-splat-renderer-for-webgpu-in-r186)
- **mkkellogg/GaussianSplats3D:** the README says the project is no longer in active development and recommends Spark. It had earlier added WebXR support. — [GaussianSplats3D README](https://raw.githubusercontent.com/mkkellogg/GaussianSplats3D/main/README.md). Spark was formerly named "Forge" and renamed in June 2025. — [Radiance Fields: Forge renamed to Spark](https://radiancefields.com/forge-renamed-to-spark)
- **PlayCanvas / SuperSplat:**
  - SuperSplat auto-generates LODs for splats of 1M+ Gaussians;
  - the engine has a global splat budget;
  - 3DGS is "particularly expensive in terms of fill rate";
  - the engine has WebXR capabilities.

  — [PlayCanvas LOD streaming](https://developer.playcanvas.com/user-manual/gaussian-splatting/building/lod-streaming/); [PlayCanvas splat performance](https://developer.playcanvas.com/user-manual/gaussian-splatting/building/performance); [PlayCanvas XR capabilities](https://developer.playcanvas.com/user-manual/xr/capabilities/)
- **PlayCanvas v2.12.0** notes GPU-based center-buffer generation and refined SOG import "for better mobile performance". No Quest numbers. — [Radiance Fields: PlayCanvas v2.12.0](https://radiancefields.com/playcanvas-releases-v2-12-0)

**Reported Quest 3 numbers (mostly community)**
- **Babylon.js, WebXR:** "anything over aprox 100k splats starts becoming unusable in WebXR on Quest 3"; the bottleneck was splat rendering itself. — [Babylon.js forum](https://forum.babylonjs.com/t/the-future-of-gs-in-bbl/60666?page=2)
- **UploadVR hands-on:** Quest 3 struggled with many scenes, and SuperSplat's performance mode was needed. PC streaming of a 5M-splat scene ran at 30–40 fps on an RTX 4070 Super. — [UploadVR: best ways to view splats on Quest](https://www.uploadvr.com/the-best-ways-to-view-gaussian-splats-on-quest/)
- **(secondary, Jul 20, 2026):** the practical standalone Quest ceiling is "a few hundred thousand splats". — [vr.org](https://vr.org/articles/gaussian-splatting-vr-siggraph-2026)
- **(marketing):** Gracia claims to render splats "10 times faster" on Quest 3. — [Mixed News: Gracia](https://mixed-news.com/en/gracia-quest-3-hands-on/)

### Inferences
- **OrgoXR's density layer is not a captured 3DGS scene.** It is a procedurally defined set of anisotropic Gaussians (a few thousand to tens of thousands), animated over about 150 frames. LoD and streaming are irrelevant. What matters is:
  1. per-frame update or interpolation of centers, covariances and opacities;
  2. a per-frame back-to-front sort, which is cheap at 50k or fewer;
  3. a strict screen-coverage/fill budget, because the molecule sits about 40–60 cm from the eyes and may cover a large part of the field of view.
- **50k splats is about 20× under Spark's Quest 3 budget and 3× under Meta's Spatial SDK guidance.** Count alone is not the risk; overdraw is. The Babylon report suggests WebXR on Quest 3 can degrade around 100k.
- **Data size:** 150 frames × 50k splats is 7.5M splat-frames. At about 20 B each (float16 position and scale, int8 rotation, RGBA8) that is about 150 MB, and several times more as JSON text.
  - Store the density animation as **binary keyframes** (for example 15–30, interpolated on the GPU) or as fixed centers with animated weights.
  - Do not store it as per-frame JSON.
  - glTF `KHR_gaussian_splatting` or SPZ are candidate containers. Their animation support is unverified.
- **Option B:** Spark's procedural/dynamic path fits directly.
- **Options A/C:** a **custom instanced-quad splat shader** (CPU or GPU sort) is lower-risk than aras-p or ninjamode on standalone Quest. A non-compute version is needed anyway for Unity Web (Section 8).
- **Treat splats as an optional, performance-gated layer** with the isosurface fallback, as the proposal already plans.

### Gaps
- No rigorous standalone Quest 3 benchmark exists, in Unity or WebXR, for near-field, full-FOV or animated splats.
- The ninjamode "400k @ 72 fps" claim is no longer on the README.
- three.js r186's release date and WebGL2 support for `GaussianSplat` are unconfirmed.
- Spark's compatibility with IWSDK's pinned `super-three` build (Section 4) is unverified.
- No PlayCanvas Quest 3 frame-rate data was found.

---

## 4. WebXR in Meta Quest Browser: passthrough, hand input, plane/mesh detection, anchors, performance vs. native, Meta's Immersive Web SDK, @react-three/xr, and running a study from a URL

### Takeaway
Quest Browser is at **152.1 (Oct 2, 2026)**; since 144 (Mar 2026) its version numbers follow Chromium milestones. It supports:
- **immersive-ar passthrough**;
- **hand input**;
- **plane detection and anchors**, from the room setup;
- **depth-based hit testing that needs no room scan** on Quest 3/3S (Browser 40.4, Oct 2025);
- depth sensing.

WebGPU inside WebXR is still **experimental**: first enabled in 146.0, with space-warp, foveation and composition layers added for WebGPU through Oct 2026.

Meta now ships an official, MIT-licensed three.js framework, the **Immersive Web SDK (IWSDK) 1.0** (package Sep 24, 2026; blog Oct 14, 2026). It provides:
- grab (one-hand, two-hand, distance), ray, poke and gaze-and-pinch;
- plane and mesh detection, anchors and depth occlusion;
- spatial UI;
- desktop mouse/keyboard emulation.

A study build can be served as a static HTTPS site or a PWA. I found no rigorous WebXR-vs-native performance benchmark.

### Cited Findings
**Quest Browser releases**
- **Release history:**
  - **152.1 (Oct 2, 2026):** experimental WebGPU composition layers in WebXR, behind "webxr experiments" in chrome://flags.
  - **150.1 (Aug 28, 2026):** experimental WebGPU foveation in WebXR.
  - **149.1 (Jul 27, 2026):** WebGPU space-warp layers.
  - **146.0 (Apr 21, 2026):** "Experimental WebGPU and WebXR depth projection support"; fixes for lens calibration and WebXR bounded-floor issues; Chromium 146.
  - **144 (Mar 2, 2026):** Chromium 144.
  - **42.3 (Feb 18, 2026):** "controller haptics in permissions settings".

  No 2026 entry mentions immersive-ar, hand input, plane or mesh detection, anchors or hit testing; these predate 2026. — [Meta Browser release notes](https://developers.meta.com/horizon/release-notes/web/); [Browser 146.0](https://developers.meta.com/horizon/downloads/package/browser/146.0/); [Browser 149.1](https://developers.meta.com/horizon/downloads/package/browser/149.1/); [Browser 150.1](https://developers.meta.com/vr/downloads/package/browser/150.1/); [Browser 152.1](https://developers.meta.com/vr/downloads/package/browser/152.1?view=full_width)

**Mixed-reality features**
- **(older, Quest 2/Pro-era page)** Meta's WebXR mixed-reality doc:
  - passthrough via `requestSession("immersive-ar")`;
  - `"plane-detection"` as a feature descriptor;
  - anchors with persistent handles (`requestPersistentHandle` / `restorePersistentAnchor`);
  - room objects such as "your desk" come from room setup and are exposed as planes ("always horizontal or vertical rectangles").

  — [Meta WebXR mixed reality](https://developers.meta.com/vr/documentation/web/webxr-mixed-reality/)
- **UploadVR (Oct 10, 2025; older):** with Horizon Browser 40.4, WebXR hit testing on Quest 3/3S "uses Meta's Depth API under the hood, not the Scene Mesh", so no room scan is required. The approach suits "simple stationary objects and interfaces". The Depth API works "up to around 5 meters". — [UploadVR](https://www.uploadvr.com/quest-browser-depth-api-webxr-hit-testing-instant-placement/)

**Immersive Web SDK (IWSDK)**
- **Scene-understanding guide (last updated 2026-07-22):**
  - uses plane detection, mesh detection and anchors;
  - "If you are running on a Meta Horizon OS device, ensure that the room scan (environment setup) is finished";
  - semantic classification "such as `table`, `chair`, or `wall`", following the WebXR semantic-labels registry;
  - `sessionMode: SessionMode.ImmersiveAR`;
  - "Not all WebXR implementations support all features".

  — [IWSDK: scene understanding](https://developers.meta.com/horizon/documentation/iwsdk/guides/11-scene-understanding/)
- **IWSDK 1.0 blog (Oct 14, 2026):**
  - input: grab with one hand, two hands or from a distance; ray pointing; poke; gaze selection confirmed by "pinch with either hand";
  - scene: plane and mesh detection, anchors, depth occlusion, camera access, spatial audio;
  - Havok physics in a Web Worker; spatial UI via UIKitML;
  - a desktop emulator with a "Gaze + Hands" mode; an MCP server and agent skills;
  - devices: Quest 3/3S, desktop browsers via the emulator, and "Meta VR Glasses, shipping spring 2027";
  - apps must be served over HTTPS or packaged as a PWA.
  - The only performance figure is an agent-driven test that ran until a game "holds 90 FPS" on Quest 3.

  — [IWSDK 1.0 blog](https://developers.meta.com/vr/blog/immersive-web-sdk-1-0/)
- **IWSDK package v1.0 ("Updated: Sep 24, 2026")** [unverified, snippet]: release notes say to use `"three": "npm:super-three@0.181.0"` so the app and IWSDK share one Three.js instance; Havok runs "in a Web Worker at a fixed 60 Hz by default". — [IWSDK v1.0 package](https://developers.meta.com/vr/downloads/package/immersive-web-sdk/v1.0/)
- **IWSDK GitHub:**
  - "IWSDK is licensed under the MIT License";
  - packages `@iwsdk/core`, `@iwsdk/create`, `@iwsdk/locomotor`, `@iwsdk/xr-input` and `@iwsdk/vite-plugin-dev` (XR emulation and dev browser);
  - the main branch pins `three@npm:super-three@0.185.0`, which differs from the v1.0 notes;
  - "automatically provide mouse-and-keyboard emulation on desktop browsers".

  — [facebook/immersive-web-sdk](https://github.com/facebook/immersive-web-sdk)
- **`@iwsdk/xr-input`** was released separately so it can "plug into your existing Three.js WebXR projects". — [Meta blog: Accelerate VR development with AI & IWSDK](https://developers.meta.com/horizon/blog/accelerate-vr-development-with-ai-and-immersive-web-sdk/)

**Other WebXR libraries and feature status**
- **@react-three/xr v6** (reintroduced with v6.1): plane detection, hit testing, DOM overlay and anchors; hands and controllers as defaults; a Meta testing emulator. — [pmndrs: Reintroducing @react-three/xr](https://pmnd.rs/blog/reintroducing-react-three-xr/)
- **Mesh detection status is unsettled** [unverified]:
  - the xrblocks library calls WebXR Mesh Detection experimental, behind `chrome://flags/#webxr-mesh-detection` on Chrome 148+ for Android XR or Quest 3/3S — [xrblocks mesh README](https://cdn.jsdelivr.net/npm/xrblocks@0.18.0/src/world/mesh/README.md);
  - a Sep 2026 arXiv analysis lists mesh detection as "Experimental (Behind flags)" and the 25-joint Hand Input API as "Broad support" — [arXiv 2609.03666](https://arxiv.org/pdf/2609.03666);
  - IWSDK, by contrast, documents mesh detection as a feature.
- **Camera access conflicts across sources:** community posts report that requesting `camera-access` in `immersive-ar` is rejected on Quest Browser — [Meta forum](https://communityforums.atmeta.com/discussions/Questions_Discussions/request-webxr-raw-camera-access-camera-access-feature-in-quest-browser/1367463). This contradicts IWSDK 1.0 listing "camera access". OrgoXR does not need camera access.

**Unity on the web (relevant to option C)**
- **Unity does not officially target WebXR.** The manual states that Unity "does not directly support XR on WebGL" and points to Needle Engine, SimpleWebXR and WebXR Export (older manual versions, 2020–2022). — [Unity manual 2020.2: XR](https://docs.unity3d.com/2020.2/Documentation/Manual/XR.html); [Unity manual 2022.2: XR](https://docs-alpha.unity3d.com/2022.2/Documentation/Manual/XR.html)
- A Unity forum post quotes Unity's FAQ: "no plans" for WebXR. — [Unity Discussions: WebXR support](https://discussions.unity.com/t/webxr-support/1548382)

### Inferences
- **Option B covers OrgoXR's MR needs:**
  - passthrough via immersive-ar;
  - hands via WebXR Hand Input, IWSDK or @react-three/xr;
  - desk placement via depth hit testing with no room scan, or via planes labelled `table` after room setup;
  - Touch controllers through WebXR input sources. Haptics behavior in Quest Browser is [unverified]; note the 42.3 haptics permission.
  - Anchors are unnecessary for a single seated session.
- **Render with WebGL2 on Quest Browser** (three.js WebGLRenderer + Spark). WebGPU-in-WebXR features are experimental and some sit behind flags. Do not use three.js r186's WebGPU-only splat class on the headset.
- **IWSDK is attractive but brand new:** 1.0 shipped 2–6 weeks before project start, and its `super-three` pin differs between the release notes (0.181) and main (0.185). Pin exact versions in week 1 and confirm Spark runs on the same three.js instance.
- **Lighter fallbacks:** plain three.js + `@iwsdk/xr-input`, or @react-three/xr v6.
- **IWSDK's desktop emulator is a development tool.** The desktop study arm still needs a proper mouse/trackpad interaction mode (orbit, drag, click-to-draw arrows). The engine, validators, renderer and logging stay shared.
- **Study deployment:** a static build on any HTTPS host, cached as a PWA for offline sessions, or served from the laptop. One option is USB `adb reverse` to `localhost`, which is a secure context [unverified for Quest Browser].
- **Browser version drift:** Quest Browser updates itself (144 → 152 in seven months). Freeze a tested build and re-check on the headset right before the study.

### Gaps
- I found no official, current (2026) Meta feature matrix for Quest Browser WebXR on Quest 3: whether plane, mesh, depth and hand features are on by default and which semantic labels are exposed.
- No WebXR-vs-native frame-time benchmark on Quest 3 was found.
- Controller haptics behavior in Quest Browser 152 is unverified.
- Remote debugging (`chrome://inspect`) requirements were not checked.

---

## 5. Hand-tracking precision for 1–2 cm targets and pinch-drag drawing, Meta's recommended target sizes, and when to fall back to Touch controllers

### Takeaway
Meta's hands UI guidance (updated 2026-09-24):
- a **48 dp minimum hit target**, "roughly 22mm of physical hand-tracking target" at touch distance (42–46 cm);
- a **2.5°–3° minimum angular collider** for touch or ray;
- **12 mm spacing** between interactables;
- 7 mm button travel;
- 60×60 dp for primary controls.

The best peer-reviewed accuracy figure I found is a **~1.1 cm mean fingertip error** (Quest 2, 2024). OrgoXR's 1–2 cm atoms, bonds and lone pairs are therefore **at or below** reliable size. Required mitigations:
- invisible enlarged colliders;
- magnetic snapping of arrow endpoints;
- a scalable molecule;
- commit-on-release;
- Touch controllers (ray + trigger, with haptics) as an always-available fallback.

### Cited Findings
- **Meta hands UI best practices (last updated 2026-09-24):**
  - minimum hit target "48dp at panel scale", which is the invisible collider, not the visual; "roughly 22mm of physical hand-tracking target";
  - "roughly 4 to 6dp of padding" around smaller visuals;
  - minimum angular collider "roughly 2.5° to 3°";
  - "12mm between adjacent interactables";
  - direct touch "between 42cm and 46cm"; indirect (ray or gaze) at about 0.8–3 m; avoid the 0.5–0.8 m handoff zone;
  - default button travel 7 mm;
  - hover and pressed states plus "a distinct audio cue for every successful selection, because hands have no haptics";
  - frequently used elements in the lower half of panels.

  — [Meta: Hands UI best practices](https://developers.meta.com/horizon/design/hands-ui-best-practices/)
- **"Minimum hit target of 60x60 dp for primary controls"** for hand tracking, plus invisible "hit slop" for small elements. — [Meta: Hit targets](https://developers.meta.com/horizon/design/styles_inputs_hit_targets/); [Meta Android apps design requirements](https://developers.meta.com/horizon/documentation/android-apps/design-requirements)
- **Meta hands limitations and mitigations (last updated 2026-09-14):**
  - **Tracking volume:** hands are lost when resting at the thighs or too close to the headset.
  - **Occlusion and confidence:** the hand is hidden when pose confidence drops; "The more one hand covers the other, the lower the accuracy", so favor one-handed interactions; physical objects held in the hand also occlude.
  - **Lighting:** low light reduces accuracy.
  - **Speed:** rapid movement reduces accuracy; "maintain a predictable target speed".
  - **User traits:** long nails, rings, tattoos and sleeves affect tracking; "pinch with ray casting may work better than poke when nails are long"; "using a controller can serve as a reliable fallback option".

  — [Meta: Hands limitations & mitigations](https://developers.meta.com/vr/design/hands-limitations-mitigations/)
- **Meta guidance on hands vs. controllers:** hand tracking suits UI and social apps; "for fast-paced games or precision aiming, controllers typically provide a better experience". Support both from the start and keep the core interaction model input-agnostic [snippet-level]. — [Meta: hand tracking overview](https://developers.meta.com/vr/documentation/unreal/unreal-hand-tracking-overview/); [Meta: Horizon OS input](https://developers.meta.com/horizon/essentials/horizon-os-input/)
- **Meta GDC 2026 (Mar 10, 2026):**
  - hand tracking improved after "major upgrades late last year" (no figures given);
  - "fermata" guidance: end a gesture with the hand held still so the cameras detect the pose;
  - tracking is most reliable with hands in front of the body and visible;
  - the ISDK UI Set now has Figma and Unity templates.

  — [Meta blog: GDC 2026 Day 1](https://developers.meta.com/horizon/blog/gdc-2026-day-1-hands-agents-performance/)
- **Quest 2 accuracy study (Abdlkarim et al., *Behavior Research Methods*, 2024; older):** "average fingertip positional error of 1.1cm, an average finger joint angle error of 9.6° and an average temporal delay of 45.0 ms". — [PMC10830632](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC10830632/)
- **Schneider et al., "Accuracy Evaluation of Touch Tasks in Commodity VR and AR HMDs", SUI 2021 (older):** HTC Vive had lower spatial accuracy than Oculus Quest and Leap Motion. A search snippet gave means of about 16 mm (SD 9) for Quest, 13 mm (SD 6) for Leap and 37 mm (SD 20) for Vive; these numbers are not on the abstract page [unverified]. — [arXiv 2109.10607](https://arxiv.org/abs/2109.10607)
- **[unverified, secondary]:** Fast Motion Mode (60 Hz hand tracking) increases jitter and slightly lowers accuracy on all Quest headsets (UploadVR, via search summary). — [UploadVR: PS VR2 vs. Quest 3 hand tracking](https://uploadvr.com/playstation-vr2-hand-tracking-compared-to-quest-3-waltz-of-the-wizard)

### Inferences
**Scale and targets**
- **Make the default molecule scale at least 2.5 cm per Å.** A C–C bond (1.54 Å) then measures at least 3.9 cm. Give every pickable atom, bond midpoint and lone-pair lobe an invisible collider of at least 22 mm, even when the visual is 1 cm. Where colliders would overlap the 12 mm spacing rule, resolve the hit by nearest-center plus intent (dwell or highlight). Allow two-handed scaling up to 2–3× for dense regions.

**Curved-arrow drawing (pinch-drag)**
1. Start on a pinch over a highlighted electron source (bond or lone pair).
2. Show a live Bezier preview.
3. Magnetically snap the end to the nearest valid sink within about 2–3 cm.
4. Commit on pinch release, with a short hold before release (fermata).
5. Allow one-tap undo.

Score validity against the answer key, not raw endpoint geometry, so tracking noise does not cost the student points.

**Newman and approach-vector tasks**
- Use constrained single-axis rotation handles at least 22 mm in size, with detents every 60°, including the anti-periplanar 180°.
- Make the energy-diagram scrubber handle at least 22 mm, with snapping to stationary points.

**Desk occlusion**
- Seated users rest their hands on the desk and hold pens, which causes occlusion and lost tracking. Place the interaction volume 10–25 cm above the desk and in front of the torso, keeping within 42–46 cm reach.

**When to fall back to controllers**
Offer Touch (ray + trigger, with haptic ticks on snap and commit) at all times. Prompt a switch when:
- hand-tracking confidence keeps dropping;
- lighting is poor;
- there are three or more failed attempts on the same target;
- the user prefers controllers (offer this at onboarding).

Log the input modality per action so the study can analyse it.

**Platform independence**
Hand-tracking accuracy is an OS-level property. Precision does not differ between native and WebXR; only the interaction toolkit maturity differs.

### Gaps
- I found no peer-reviewed Quest 3 fingertip-accuracy figure, and none for Horizon OS 2026 hand tracking.
- Meta gives no numeric guidance on pinch-drag path precision or thresholds for switching to controllers.
- No published study tests drawing curved arrows with hand tracking on molecules.

---

## 6. Windows development setup: Quest Link/Air Link with an RTX 50-series laptop GPU, Meta XR Simulator, developer mode and account/organization requirements, MQDH, adb sideloading

### Takeaway
"Meta Horizon Link" requires Windows 10/11. Its GPU table lists the RTX 50-series, but the extracted page does not clearly show which column (supported or not) each series falls in. RTX 50 laptops (5060/5070) commonly show a "not supported" banner. Community members say the banner can be ignored, but some users report disconnects. On hybrid-graphics laptops, set the Link app to the "High performance" GPU.

Do not let the schedule depend on Link: build-and-run APKs, use **Meta XR Simulator 207.1 (Oct 14, 2026)**, and use **MQDH 6.5.2**. Developer mode needs:
- a verified developer account;
- membership in a team/organization on the Developer Dashboard;
- an age of 18 or over.

Organization verification (admin government ID or business documents) is mandatory for publishing. Meta's reply to a bug report says it is also needed to enable developer mode. Do it before 26 Oct.

### Cited Findings
**Quest Link / Air Link**
- **Meta Horizon Link PC requirements:**
  - Windows 10 or 11;
  - recommended: Intel i7 or Ryzen 7, 16 GB RAM, "Nvidia RTX 20 series" or "AMD Radeon RX 6000";
  - "NVIDIA GeForce RTX 2050 is not supported"; "NVIDIA 3050 (laptop) and 3050ti GPUs are not recommended";
  - the RTX 50-series appears in the table, but the extracted text does not preserve which column it falls under;
  - USB-C recommended; a 3 m data and power cable recommended;
  - no laptop- or Optimus-specific notes.

  — [Meta Help: Windows PC requirements for Meta Horizon Link](https://www.meta.com/help/quest/140991407990979/)
- **RTX 50-series support history (community):**
  - **April 2025:** a Meta community manager said the 50-series "isn't part of the list" — [Meta forum: NVIDIA 50 series support](https://communityforums.atmeta.com/discussions/OtherTroubleshooting/nvidia-50-series-support-for-quest-link-app/1313135).
  - **August 2025:** "unable to guarantee that your new GPU will work" — [Meta forum: QuestLink isn't compatible with RTX 5060](https://communityforums.atmeta.com/discussions/PairingConnection/questlink-isnt-compatible-with-rtx-5060/1327557).
  - **March 2026:** a post says the official page now lists RTX 20/30/40/50 as supported with some exceptions; others say "50 series works, but you'll get the blue banner that can safely be ignored" — [Meta forum: RTX 50/Blackwell supported?](https://communityforums.atmeta.com/discussions/OtherTroubleshooting/meta-quest-link-gpu-compatibility-%E2%80%93-rtx-50--blackwell-supported/1369126).
  - **August 2026:** an RTX 5070 laptop showed the same warning — [Meta forum: Alienware RTX 5070 laptop](https://communityforums.atmeta.com/other-troubleshooting-14/is-my-laptop-supported-for-quest-3-alienware-arora-16x-rtx-5070-8gb-intel-ultra-9-275hx-178646).
  - **(older)** Road to VR's table, from an older Meta spec sheet, lists "RTX 20/30*/40/50 series (all)" as supported. — [Road to VR](https://www.roadtovr.com/oculus-quest-pc-requirements-oculus-link-minimum-specs/)
- **Hybrid graphics (community):** Meta community managers say laptops often use the integrated GPU, a "very common cause of performance problems" with Link. The fix is Windows Settings > System > Display > Graphics > Quest Link app > High performance. Some users had to disable the iGPU for Air Link to work. — [Meta forum: graphics driver issue](https://communityforums.atmeta.com/discussions/PairingConnection/graphic-driver-issue-from-meta-link-with-my-laptop/1346105/replies/1346167); [Meta forum: Air Link with onboard + primary GPU](https://communityforums.atmeta.com/pcvr-link-development-122/quest-air-link-not-working-on-laptop-with-onboard-gpu-and-primary-gpu-126466)
- **Known SDK issue [unverified, snippet]:** in Core SDK v203, `passthroughLayerResumed` does not fire under Quest Link, with a fix planned for v204. — [Meta XR Core SDK downloads](https://developers.meta.com/horizon/downloads/package/meta-xr-core-sdk/)

**Meta XR Simulator**
- **Release history:**
  - **207.1 (Oct 14, 2026):** adds AMD GPU support and "grab and pinch from camera-tracked hands"; fixes Play Mode memory growth.
    - Known issue: after updating the Unity OpenXR package with the Editor open, the simulator won't connect until the Editor restarts.
    - Known issue: VRS recording doesn't capture interactions.
  - **207.0 (Sep 24, 2026):** "Look and Pinch" and camera-driven hand tracking.
  - **205.0 (Jul 23, 2026):** Meta XR Operator support.
  - A Linux alpha also exists (Oct 2026).
- **Requirements:** Windows 10+ (64-bit); macOS ARM requires OpenXR Plugin 1.13.0+.

— [Meta XR Simulator (Windows) 207.1](https://developers.meta.com/vr/downloads/package/meta-xr-simulator-windows/207.1/); [XR Simulator getting started (updated Sep 3, 2026)](https://developers.meta.com/vr/documentation/unity/xrsim-getting-started/); [Meta XR Simulator 205.0](https://developers.meta.com/horizon/downloads/package/meta-xr-simulator-windows/205.0/); [Meta release notes hub (Oct 2026 entries)](https://developers.meta.com/horizon/release-notes/)

**Developer mode, verification, MQDH and sideloading**
- **Developer mode (page last updated 2026-08-06).** Prerequisites:
  - "you must belong to (or have created) a developer team";
  - a verified registered developer account;
  - "at least 18 years old";
  - no device restrictions.

  Steps:
  1. Turn on Developer Mode in the Meta Horizon phone app (headset > Headset Settings > Developer Mode).
  2. Connect over USB-C and enable MTP notification.
  3. Accept "Always allow from this computer" for USB debugging.
  4. On Windows, install the Oculus ADB Drivers (right-click the `.inf` > Install), after which "ADB can communicate with the headset to push builds".

  — [Meta: Device setup (Quest)](https://developers.meta.com/vr/documentation/native/android/mobile-device-setup-quest/)
- **Organization verification (page last updated 2026-08-24):**
  - "all Meta Quest developers must undergo developer organization verification";
  - admin verification uses a "government-issued ID" (typically minutes); business verification uses incorporation or license documents;
  - without verification an organization cannot publish, update apps or submit the Data Use Checkup.

  — [Meta: Organization verification](https://developers.meta.com/horizon/resources/publish-organization-verification/)
- **Meta's reply in a Quest 3S bug investigation:** "your organization must be verified in the Developer Dashboard to enable Developer Mode". — [Meta feedback investigation](https://developers.meta.com/horizon/feedback/vr/investigations/1140973032424639/)
- **(community):** some users still don't see the toggle despite verification; one notes that if Settings > System > Developer exists, developer mode is already on. — [Meta forum](https://communityforums.atmeta.com/discussions/Questions_Discussions/developer-mode-toggle-still-missing-on-quest-3-even-after-account--org-both-show/1322016)
- **MQDH:** 6.5.2 (Sep 16, 2026) and 6.4.0 (May 2026; `mqdh-perf` CLI), as covered in Section 2. MQDH bundles ADB, Logcat, OVR Metrics and Perfetto. — [MQDH Windows 6.5.2](https://developers.meta.com/vr/downloads/package/oculus-developer-hub-win/6.5.2/); [Meta blog: GDC 2026 Day 1](https://developers.meta.com/horizon/blog/gdc-2026-day-1-hands-agents-performance/)

### Inferences
**Week-0 checklist (before 26 Oct)**
1. Create the Meta developer account and organization, and verify one student as admin with a government ID.
2. Enable developer mode on the Quest 3 and install the Oculus ADB driver.
3. Install MQDH 6.5.2.
4. Test Link once with the latest NVIDIA driver and the Link app set to "High performance".

If Link is unreliable on the RTX 5060 Laptop, iterate with:
- Unity Play Mode in Meta XR Simulator 207.1;
- Build-and-Run APKs over USB (a few minutes per build; not measured).

Virtual Desktop is paid, so it conflicts with the free-only rule. Free alternatives such as ALVR were not researched.

**Option B setup is lighter**
- No Link and no APK builds: develop in a desktop browser with IWSDK's emulator, then open the dev-server URL on the Quest.
- Developer mode is still useful for USB access (`adb reverse`, logs) [unverified for Quest Browser remote debugging].

**Disk space**
Unity 6.3 with the Android module (SDK/NDK/JDK), the Meta packages, the project Library folder and MQDH can plausibly take a substantial part of the ~43 GB free [unverified sizes]. Option B needs only Node.js plus a browser.

**Sideloading for the study**
With one headset under the team's own organization, sideloading via `adb install` or MQDH is enough. Store or release-channel distribution is unnecessary.

### Gaps
- Air Link network and router requirements were not found.
- There is no official Meta statement on RTX 5060 Laptop support specifically.
- Exact `adb install` and MQDH sideload steps were not fetched; they are standard.
- Meta's rules for developer mode on headsets owned by an institution were not checked.

---

## 7. Licensing: Unity Personal, the Meta SDK license, and what open-sourcing implies

### Takeaway
**Unity Personal** is free for individuals and organizations with under $200K in revenue plus funds raised in the last 12 months. The splash screen is optional for Unity 6 projects, and the Runtime Fee is cancelled. The **Meta XR SDK** is proprietary under the **Meta Platform Technologies SDK License Agreement**:
- royalty-free, but revocable;
- for use with Meta-approved products;
- it may not be redistributed in a way that subjects it to an open-source license.

OrgoXR's own code can be MIT/Apache, but Meta packages must be referenced through the package manager, not vendored into the repository. Option B's stack is entirely MIT: three.js (MIT is common knowledge, not re-verified here), Spark, IWSDK and GaussianSplats3D. That is the cleanest route to open-sourcing.

### Cited Findings
- **Unity Personal:** for "individuals and small organizations with less than $200K USD of revenue and funds raised in the last 12 months". The threshold was raised from $100K with the Unity 6 launch (announced Sep 2024). "For projects made with Unity 6, the splash screen will be optional"; the Runtime Fee is cancelled. — [Unity Personal](https://unity.com/products/unity-personal); [Unity pricing updates](https://unity.com/pricing-updates)
- **Third-party roundup (Aug 4, 2026)** confirms the same $200K threshold for 2026, and notes that Personal cannot publish to consoles or Apple Vision Pro. — [Engines Database: State of Unity licensing 2026](https://enginesdatabase.com/blog/state-of-unity-licensing-in-2026/)
- **Meta Platform Technologies SDK License Agreement:**
  - a "limited, royalty-free, non-exclusive, non-transferrable, non-sublicensable… revocable copyright license to use and reproduce the SDK" to develop and distribute your app;
  - use only with "MPT approved hardware and software products" unless the documentation allows otherwise;
  - libraries may be redistributed as part of your app;
  - sample code may be modified and redistributed, keeping Meta's copyright notice and license files;
  - "You may not redistribute the SDK in any way that would make the SDK or MPT subject to the terms of any open source license".

  — [Meta Platform Technologies SDK License Agreement](https://developers.meta.com/horizon/licenses/oculussdk/)
- **The Meta XR All-in-One SDK on the Unity Asset Store** is a "Restricted Asset" under the Asset Store EULA, and its use "is subject to the Meta Platform Technologies SDK License Agreement". — [Unity Asset Store: Meta XR All-in-One SDK](https://assetstore.unity.com/packages/tools/integration/meta-xr-all-in-one-sdk-269657)
- **Web and splat libraries:**
  - IWSDK: "licensed under the MIT License" — [IWSDK GitHub](https://github.com/facebook/immersive-web-sdk)
  - Spark: MIT — [Spark GitHub](https://github.com/sparkjsdev/spark)
  - ninjamode fork: package code MIT — [ninjamode](https://github.com/ninjamode/Unity-VR-Gaussian-Splatting)
  - aras-p viewer: MIT, but the original 3DGS *training* software is for non-commercial use and needs an INRIA license for commercial use; the MIT license does not cover how PLY files were produced — [aras-p](https://github.com/aras-p/UnityGaussianSplatting)

### Inferences
- **"Free/open-source software only":**
  - Unity Personal and the Meta SDK are free but not open source. The project brief must decide whether "free" is enough; it appears to be.
  - OrgoXR's revenue is zero, so Unity Personal applies.
  - Option B uses only OSI-licensed (MIT) runtime components.
- **INRIA restriction does not apply.** OrgoXR's density splats are generated offline from quantum-chemistry data, not trained with INRIA's 3DGS software.
- **If OrgoXR is open-sourced under options A or C:**
  - license the team's C# code as MIT or Apache-2.0;
  - list Meta packages in `Packages/manifest.json` (via the Asset Store or Meta's npm scoped registry) and do not commit them;
  - do not relicense Meta samples; keep their notices;
  - note in the README that building requires accepting Meta's SDK license.
- **The Meta license's "MPT approved hardware" clause** does not restrict the desktop web build, because that build would not include the Meta SDK. In option C, assembly definitions or the build profile must exclude Meta packages from the Web target.

### Gaps
- The three.js license was not re-verified in this session (widely documented as MIT).
- No legal review was done of Koç University IP rules or Meta license term changes after 2026.
- I did not check whether Unity Student or Education plans are available to the team.

---

## 8. Architecture comparison of options A, B and C, and the recommendation for OrgoXR

### Takeaway
**Recommendation: option B.** Build one TypeScript three.js/WebXR codebase that runs as `immersive-ar` (passthrough + hands) in Quest Browser and as a mouse-driven 3D app on desktop:
- built on **IWSDK 1.0**, or on plain three.js with `@iwsdk/xr-input`;
- rendering density with **Spark** or a small custom instanced-splat shader, on WebGL2;
- deployed as one static HTTPS/PWA build that both study arms use.

Gate it with an on-device **performance and interaction spike in weeks 1–2**. If the spike fails, fall back to **option C**: Unity 6.3 LTS + Meta XR SDK v207 for Quest, plus a Unity Web (WebGL2) desktop build. Do **not** fall back to option A, which doubles the client work for a two-person, twelve-week team.

### Cited Findings
**Option C web-build specifics**
- **Unity 6.3 LTS docs:** WebGPU is not enabled by default and is "experimental and not recommended for production". It does not support RWBuffer in compute (structured buffers only), wave intrinsics, async compute or synchronous GPU readback. — [Unity 6.3: WebGPU limitations](https://docs.unity3d.com/6000.3/Documentation/Manual/WebGPU-limitations.html); [Unity 6.3: Enable WebGPU](https://docs.unity3d.com/Manual/WebGPU-enable.html)
- **Conflicting [unverified, third-party]:** a 2026-09-01 article claims WebGPU is no longer experimental "from Unity 6000.6". The official 6.6 Beta limitations page still calls it experimental. — [cinevva news](https://app.cinevva.com/de/news/2026-09-01-unity-6-6-webgpu-production); [Unity 6.6 Beta: WebGPU limitations](https://docs.unity3d.com/6000.6/Documentation/Manual/WebGPU-limitations.html)
- **De-Panther WebXR Export** (community): supports Unity 6000.0.23f1+, is tested on Quest Browser, and calls itself experimental. A mirror listing shows its last push in Feb 2025, so its 2026 maintenance status is unverified. — [De-Panther/unity-webxr-export](https://github.com/De-Panther/unity-webxr-export)
- **(community):** a Unity 6.3 WebXR build stopped rendering on Quest Browser with no errors logged; no fix was found. — [Unity Discussions](https://discussions.unity.com/t/webxr-unity-build-failing-to-render-on-quest-browser-after-working-previously/1715164)
- **aras-p's splat renderer** does not work on WebGPU (#65), and WebGL2 has no compute shaders, so compute-based Unity splat renderers are not portable to Unity Web. — [aras-p](https://github.com/aras-p/UnityGaussianSplatting)

**Supporting facts for the table** are cited in Sections 1–7:
- [Meta Unity project setup](https://developers.meta.com/horizon/documentation/unity/unity-project-setup);
- [ISDK 207 notes](https://developers.meta.com/horizon/downloads/package/meta-xr-interaction-sdk/);
- [MRUK overview](https://developers.meta.com/horizon/documentation/unity/unity-mr-utility-kit-overview/);
- [IWSDK 1.0 blog](https://developers.meta.com/vr/blog/immersive-web-sdk-1-0/);
- [IWSDK scene understanding](https://developers.meta.com/horizon/documentation/iwsdk/guides/11-scene-understanding/);
- [UploadVR hit test via depth](https://www.uploadvr.com/quest-browser-depth-api-webxr-hit-testing-instant-placement/);
- [Quest Browser release notes](https://developers.meta.com/horizon/release-notes/web/);
- [Meta device budgets](https://developers.meta.com/horizon/resources/device-optimization-comparison/);
- [Spark performance](https://sparkjs.dev/docs/performance/);
- [Meta Spatial SDK splats](https://developers.meta.com/horizon/documentation/spatial-sdk/spatial-sdk-splats/);
- [Meta Link requirements](https://www.meta.com/help/quest/140991407990979/);
- [Meta XR Simulator 207.1](https://developers.meta.com/vr/downloads/package/meta-xr-simulator-windows/207.1/);
- [Meta SDK license](https://developers.meta.com/horizon/licenses/oculussdk/);
- [IWSDK MIT license](https://github.com/facebook/immersive-web-sdk).

#### Annotated source register (consolidated; dates as shown on the pages)

**Meta (primary)**

| Source | Date / version | What it gives |
|---|---|---|
| [Meta XR Core SDK package](https://developers.meta.com/horizon/downloads/package/meta-xr-core-sdk/) | v207.0, Sep 22, 2026 | Latest Core SDK notes |
| [Meta XR Interaction SDK package](https://developers.meta.com/horizon/downloads/package/meta-xr-interaction-sdk/) | v207.0, Sep 22, 2026 | Gaze, MR Tabletop sample, Unity 6.3 fix |
| [MRUK package](https://developers.meta.com/horizon/downloads/package/meta-xr-mr-utility-kit-upm/) | v207.0, Sep 22, 2026 | HiFi Scene disabled, Unity 6.4 shader split |
| [MRUK 203.0](https://developers.meta.com/horizon/downloads/package/meta-xr-mr-utility-kit-upm/203.0/) | Jun 3, 2026 | Minimum Unity 6000.0.66f2 |
| [MRUK overview](https://developers.meta.com/horizon/documentation/unity/unity-mr-utility-kit-overview/) | updated 2026-10-07 | Environment raycasting, Instant Placement |
| [ISDK overview](https://developers.meta.com/horizon/documentation/unity/unity-isdk-interaction-sdk-overview/) | updated 2026-10-07 | Interaction list, OpenXR hand skeleton since v71 |
| [ISDK with Unity XR](https://developers.meta.com/horizon/documentation/unity/unity-isdk-getting-started-unityxr/) | undated | Essentials on XR Hands, feature gaps |
| [Meta Unity project setup](https://developers.meta.com/horizon/documentation/unity/unity-project-setup) | updated 2026-10-19 | OpenXR recommended, Oculus XR deprecated |
| [Device optimization comparison](https://developers.meta.com/horizon/resources/device-optimization-comparison/) | updated 2026-05-11 | Quest 3 budgets (official) |
| [Meta Unity performance](https://developers.meta.com/horizon/documentation/unity/unity-perf/) | undated | 72 FPS minimum, tile-cost note |
| [GDC 2026 Day 1 blog](https://developers.meta.com/horizon/blog/gdc-2026-day-1-hands-agents-performance/) | Mar 10, 2026 | Utilization targets, AppSW, FFR, MQDH tools |
| [Meta release notes hub](https://developers.meta.com/horizon/release-notes/) | Oct 2026 entries | RenderDoc Meta Fork 207.0 (Oct 22, 2026), XR Simulator builds |
| [RenderDoc for Oculus doc](https://developers.meta.com/vr/documentation/unity/ts-renderdoc-for-oculus/) | undated | Draw-call trace, dev builds only |
| [MQDH 6.5.2](https://developers.meta.com/vr/downloads/package/oculus-developer-hub-win/6.5.2/) | Sep 16, 2026 | Performance Analyzer changes |
| [Meta XR Simulator 207.1](https://developers.meta.com/vr/downloads/package/meta-xr-simulator-windows/207.1/) | Oct 14, 2026 | Camera-hand pinch/grab, AMD support |
| [XR Simulator getting started](https://developers.meta.com/vr/documentation/unity/xrsim-getting-started/) | Sep 3, 2026 | Requirements |
| [Quest Browser release notes](https://developers.meta.com/horizon/release-notes/web/) | through 152.1, Oct 2, 2026 | AI-summarized by Meta |
| [IWSDK 1.0 blog](https://developers.meta.com/vr/blog/immersive-web-sdk-1-0/) | Oct 14, 2026 | IWSDK features and devices |
| [IWSDK v1.0 package](https://developers.meta.com/vr/downloads/package/immersive-web-sdk/v1.0/) | Sep 24, 2026 | Release notes (snippet only) |
| [IWSDK scene understanding](https://developers.meta.com/horizon/documentation/iwsdk/guides/11-scene-understanding/) | updated 2026-07-22 | Planes, meshes, anchors, room-scan note |
| [IWSDK GitHub](https://github.com/facebook/immersive-web-sdk) | main branch, Oct 2026 | MIT; super-three 0.185.0 |
| [Meta WebXR mixed reality](https://developers.meta.com/vr/documentation/web/webxr-mixed-reality/) | older, Quest 2/Pro era | immersive-ar, planes, anchors |
| [Hands UI best practices](https://developers.meta.com/horizon/design/hands-ui-best-practices/) | updated 2026-09-24 | Target sizes and distances |
| [Hands limitations & mitigations](https://developers.meta.com/vr/design/hands-limitations-mitigations/) | updated 2026-09-14 | Occlusion, lighting, fallback |
| [Meta Spatial SDK splats](https://developers.meta.com/horizon/documentation/spatial-sdk/spatial-sdk-splats/) | updated 2025-11-10 | ≤150k splats, one at a time |
| [Device setup (Quest)](https://developers.meta.com/vr/documentation/native/android/mobile-device-setup-quest/) | updated 2026-08-06 | Developer-mode prerequisites, ADB driver |
| [Organization verification](https://developers.meta.com/horizon/resources/publish-organization-verification/) | updated 2026-08-24 | Verification paths and consequences |
| [Meta SDK license](https://developers.meta.com/horizon/licenses/oculussdk/) | current | License terms |
| [Meta Horizon Link PC requirements](https://www.meta.com/help/quest/140991407990979/) | "updated a week ago" as of fetch | Table ambiguous for RTX 50 |

**Unity (primary)**

| Source | Date / version | What it gives |
|---|---|---|
| [Unity 6 support](https://unity.com/releases/unity-6/support) | current | 6.0 LTS through Oct 2026; 6.3 LTS until Dec 2027 |
| [Unity 6.3 LTS blog](https://unity.com/fr/blog/unity-6-3-lts-is-now-available) | late 2025 | 6.3 LTS announcement |
| [Unity 6.3: Develop for Meta Quest](https://docs.unity3d.com/6000.3/Documentation/Manual/xr-meta-quest-develop.html) | 6.3 LTS | Supported Quest devices |
| [Unity 6.3: WebGPU limitations](https://docs.unity3d.com/6000.3/Documentation/Manual/WebGPU-limitations.html) | 6.3 LTS | WebGPU experimental |
| [UUM-131302](https://issuetracker.unity.com/issues/22497/license-entitlement-errors-appear-for-meta-sdk-package-after-updating-unity-editor-project-to-63-64-stream) | fixed 6000.3.3f1 / 6000.4.0b2 | Meta SDK entitlement errors |
| [meta-openxr 2.4 changelog](https://docs.unity3d.com/Packages/com.unity.xr.meta-openxr@2.4/changelog/CHANGELOG.html) | 2.4.1, 2026-04-08 | AR Foundation path for Quest |
| [XR Hands 1.7 changelog](https://docs.unity3d.com/Packages/com.unity.xr.hands@1.7/changelog/CHANGELOG.html) | 1.7.0 2025-10-16; 1.7.3 2026-01-15 | Hand capture, editor support |
| [XR Hands 1.8 changelog](https://docs.unity3d.com/Packages/com.unity.xr.hands@1.8/changelog/CHANGELOG.html) | 1.8.0 | New XRHandDevice controls |
| [Unity Personal](https://unity.com/products/unity-personal) | undated | $200K threshold |
| [Unity pricing updates](https://unity.com/pricing-updates) | undated | Splash optional, Runtime Fee cancelled |

**Repositories and splat ecosystem**

| Source | Date / version | What it gives |
|---|---|---|
| [aras-p/UnityGaussianSplatting](https://github.com/aras-p/UnityGaussianSplatting) | dormant since Dec 2023 | Platform statements, desktop benchmark |
| [ninjamode/Unity-VR-Gaussian-Splatting](https://github.com/ninjamode/Unity-VR-Gaussian-Splatting) | requires Unity 6000.3; "No support" | Quest 3 claim |
| [sparkjsdev/spark](https://github.com/sparkjsdev/spark) | 2.4.0 via CDN snippet | MIT, WebGL2, dynamic splats |
| [Spark overview](https://sparkjs.dev/docs/overview/) | 2.x docs | WebXR support, Dyno |
| [Spark performance](https://sparkjs.dev/docs/performance/) | 2.x docs | Quest 3 ≤1M splats |
| [World Labs: Spark 2.0](https://worldlabs.ai/blog/spark-2.0) | Apr 2026 | LoD streaming |
| [Radiance Fields: Spark 2.4.0](https://radiancefields.com/spark-2.4.0-reads-spz-v4-files-and-opens-paged-lod-to-custom-fetchers) | Oct 20, 2026 | Trade press, PR-based |
| [Radiance Fields: three.js r186](https://radiancefields.com/three.js-ships-its-native-gaussian-splat-renderer-and-splat-raycasting-in-r186) | byline Sep 9, 2026 / metadata Oct 23, 2026 | Native GaussianSplat class |
| [GaussianSplats3D README](https://raw.githubusercontent.com/mkkellogg/GaussianSplats3D/main/README.md) | current | Inactive, points to Spark |
| [PlayCanvas splat performance](https://developer.playcanvas.com/user-manual/gaussian-splatting/building/performance) | undated | Fill-rate guidance |
| [PlayCanvas LOD streaming](https://developer.playcanvas.com/user-manual/gaussian-splatting/building/lod-streaming/) | undated | Auto-LoD, splat budget |
| [De-Panther/unity-webxr-export](https://github.com/De-Panther/unity-webxr-export) | experimental; last push Feb 2025 [unverified] | Community Unity WebXR exporter |
| [pmndrs: @react-three/xr v6](https://pmnd.rs/blog/reintroducing-react-three-xr/) | v6.1 | React WebXR alternative |

**Research and benchmarks**

| Source | Date | What it gives |
|---|---|---|
| [Abdlkarim et al., Behavior Research Methods (PMC10830632)](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC10830632/) | 2024 | Quest 2: 1.1 cm fingertip error, 45 ms delay |
| [Schneider et al., SUI 2021 (arXiv 2109.10607)](https://arxiv.org/abs/2109.10607) | 2021 | Touch accuracy across HMDs |
| [arXiv 2609.03666](https://arxiv.org/pdf/2609.03666) | Sep 2026 | WebXR vs. engines; secondary feature table |
| [UploadVR: hit test via Depth API](https://www.uploadvr.com/quest-browser-depth-api-webxr-hit-testing-instant-placement/) | Oct 10, 2025 | Browser 40.4 change |
| [UploadVR: splats on Quest](https://www.uploadvr.com/the-best-ways-to-view-gaussian-splats-on-quest/) | undated | Hands-on splat tests |
| [vr.org splat article](https://vr.org/articles/gaussian-splatting-vr-siggraph-2026) | Jul 20, 2026 | Secondary splat ceiling estimate |
| [Babylon.js forum](https://forum.babylonjs.com/t/the-future-of-gs-in-bbl/60666?page=2) | undated | Community: ~100k splats in WebXR |

**Community (anecdotal)**
- Meta forum threads on RTX 50-series Link support (Apr 2025, Aug 2025, Mar 2026, Aug 2026), hybrid-GPU problems, passthrough cost and RenderDoc counters, all linked in Sections 2 and 6.
- Unity Discussions threads on transparent passthrough bleed and a Unity 6.3 WebXR build failing on Quest Browser, linked in Sections 2 and 8.

### Inferences

#### Comparison table (synthesis; citations point to the evidence above)

| Dimension | **A**: Unity 6 + Meta XR SDK on Quest, plus a separate three.js desktop app | **B**: one three.js/WebXR codebase (Quest Browser immersive-ar + desktop) | **C**: one Unity codebase → Quest APK + Unity Web desktop build |
|---|---|---|---|
| **Passthrough** | Native OpenXR + Meta XR feature group; most mature, with Building Blocks and samples ([setup](https://developers.meta.com/horizon/documentation/unity/unity-project-setup)) | `immersive-ar` session in Quest Browser ([Meta WebXR MR](https://developers.meta.com/vr/documentation/web/webxr-mixed-reality/)); IWSDK `SessionMode.ImmersiveAR` ([IWSDK](https://developers.meta.com/horizon/documentation/iwsdk/guides/11-scene-understanding/)) | Same as A on Quest; not needed on desktop |
| **Hands: grab and rotate** | ISDK grab/snap, poke, ray, pose detection; new MR Tabletop sample (v207) ([ISDK](https://developers.meta.com/horizon/downloads/package/meta-xr-interaction-sdk/)) | IWSDK 1.0 one-hand, two-hand and distance grab, ray, poke, gaze-pinch ([IWSDK 1.0](https://developers.meta.com/vr/blog/immersive-web-sdk-1-0/)); or @react-three/xr v6 | Same as A on Quest; desktop needs a separate mouse input layer |
| **Pinch-drag arrow drawing** | Custom, built on ISDK pose and pinch data; no built-in | Custom, built on WebXR joints and IWSDK input; no built-in | Same as A |
| **Desk/table detection** | MRUK scene labels, surface queries, depth-based Environment Raycasting without Scene ([MRUK](https://developers.meta.com/horizon/documentation/unity/unity-mr-utility-kit-overview/)); HiFi Scene disabled in v207 | Planes with semantic labels such as `table` after room setup ([IWSDK](https://developers.meta.com/horizon/documentation/iwsdk/guides/11-scene-understanding/)); depth hit test without a room scan since Browser 40.4 ([UploadVR](https://www.uploadvr.com/quest-browser-depth-api-webxr-hit-testing-instant-placement/)); mesh-detection default status unclear | Same as A |
| **Performance at 72–90 Hz** | Most headroom: Vulkan, FFR, AppSW, dynamic resolution, full profiler chain ([GDC 2026](https://developers.meta.com/horizon/blog/gdc-2026-day-1-hands-agents-performance/)) | Less headroom (JS, WebGL2, browser); OrgoXR's scene is far below the [budgets](https://developers.meta.com/horizon/resources/device-optimization-comparison/); WebGPU in WebXR experimental ([Browser notes](https://developers.meta.com/horizon/release-notes/web/)); no rigorous native-vs-web benchmark found | Same as A on Quest; desktop WebGL2 is fine apart from Unity Web download size and startup |
| **Gaussian splats** | No maintained Quest renderer: aras-p dormant ([repo](https://github.com/aras-p/UnityGaussianSplatting)), ninjamode "No support" ([repo](https://github.com/ninjamode/Unity-VR-Gaussian-Splatting)); custom instanced quads advisable | Spark: MIT, WebGL2, WebXR, procedural and dynamic splats, ≤1M on Quest 3 ([Spark](https://sparkjs.dev/docs/performance/)); or custom shader; r186 `GaussianSplat` is WebGPU-oriented | Quest as A. Web build: compute-based renderers fail on WebGL2 and WebGPU is experimental ([Unity docs](https://docs.unity3d.com/6000.3/Documentation/Manual/WebGPU-limitations.html)), so a custom non-compute renderer must serve both targets |
| **Profiling** | OVR Metrics, MQDH Performance Analyzer, Perfetto, RenderDoc Meta Fork 207 | Browser DevTools plus OVR Metrics overlay (browser coverage unverified); weaker GPU insight | Same as A on Quest |
| **Workflow and iteration speed** | Two toolchains and two languages; Android builds; Link on RTX 5060 Laptop uncertain ([Link req.](https://www.meta.com/help/quest/140991407990979/)); XR Simulator 207.1 helps | Fastest: hot reload, desktop emulation ([IWSDK GitHub](https://github.com/facebook/immersive-web-sdk)), open a URL on the Quest; no APKs, no Link | One language, two build targets; Unity Web builds are slow; Link uncertainty as A |
| **Study deployment** | APK sideload (developer mode, verified org) plus a separate desktop URL | One URL (HTTPS/PWA) for both arms; offline via PWA or local server; Browser auto-update drift is a risk | APK plus a Unity Web URL |
| **Code duplication** | **High**: exercise engine, validators, interactions, rendering and logging all written twice (C# + JS) | **None** | **Low**: shared C#; platform-specific input and rendering behind assembly definitions or the build profile |
| **Licensing / open-source** | Unity Personal + proprietary Meta SDK (no vendoring) + MIT web code | All MIT | Unity Personal + Meta SDK; Web build must exclude Meta packages |
| **Risk for 2 people in 12 weeks** | **Highest**: two clients, consistency bugs between arms | **Medium**: new IWSDK, performance ceiling, WebXR feature variance; mitigated by a spike | **Medium**: Unity Web quirks, input abstraction, Link, disk space |

#### Recommendation and reasoning
1. **Scope.** Two people have about 24 person-weeks in total. Option A means building, polishing and validating two clients plus all the chemistry logic twice, and the arms must behave identically for the study to be fair. A small divergence in a validator, for example the anti-periplanar tolerance, would confound the headset-vs-web comparison. Options B and C both remove this duplication.
2. **Study validity.** In option B the headset and desktop arms run the same exercise engine, lesson loader, scoring and logging code. Only the input adapter and the presentation mode differ. That is the cleanest design for comparing the two conditions.
3. **Feasibility as of Oct 2026.** Meta now provides a first-party, MIT-licensed WebXR framework (IWSDK 1.0) with hand grab, ray, poke and pinch, scene understanding and spatial UI ([IWSDK 1.0](https://developers.meta.com/vr/blog/immersive-web-sdk-1-0/)). Spark handles procedural, dynamic splats in WebGL2 inside WebXR ([Spark](https://sparkjs.dev/docs/overview/)). The scene is light against Meta's budgets, and the splat counts are far below Spark's Quest 3 guidance.
4. **Development hardware.** Option B avoids two risks entirely: Link on an RTX 50 laptop (mixed reports) and a large Unity + Android install on about 43 GB of free disk. Development happens in a desktop browser and is checked on the Quest over a URL.
5. **Open science.** Option B is an all-MIT stack, so OrgoXR can be published openly without the Meta SDK redistribution constraints.

#### Week 1–2 spike: go/no-go criteria (target: about 8 Nov 2026)
**Spike content:** a Quest 3 Browser immersive-ar session with:
- hands;
- a 30-atom instanced molecule with dashed/fractional bonds;
- four Bezier-tube arrows;
- one UI panel and a scrubber;
- 50k animated splats covering about a third of the field of view at roughly 50 cm.

**Go if all of the following hold:**
- **72 fps sustained**, measured with OVR Metrics or the WebXR frame timing, ideally with headroom at 90 Hz;
- hand grab and rotate work smoothly;
- pinch-drag arrow drawing with 22 mm colliders and snapping succeeds in at least about 9 of 10 self-trials;
- placement on the desk works (depth hit test or room-setup plane);
- controller fallback with haptics works.

**If only the splat test fails:** stay on B. Reduce splat count or coverage, or ship isosurfaces on the headset and splats on desktop.

**If the base interactions or performance fail:** switch to option C. Use Unity 6.3 LTS + Meta XR SDK v207 (ISDK, MRUK) for Quest, and a Unity Web WebGL2 build for desktop with a custom non-compute splat shader. Keep the chemistry engine in pure C# with no Unity dependency so it carries over unchanged.

#### Risks to track under option B
- **IWSDK maturity:** 1.0 is about a month old, and the `super-three` pin differs between the notes (0.181) and main (0.185). Pin exact versions and fall back to three.js + `@iwsdk/xr-input` if needed.
- **Spark vs. three.js fork compatibility:** unverified.
- **Room setup:** semantic `table` planes require it, so the team should run Space Setup once in the study room. Always provide manual placement.
- **Browser drift:** Quest Browser auto-updates (144 → 152 in 2026), so re-validate before the study.
- **Haptics and permissions:** check the 42.3 haptics permission.
- **Offline operation:** WebXR needs a secure context (HTTPS, PWA or localhost).
- **Weaker GPU profiling:** budget time for manual A/B tests.

#### If option A is kept despite this advice
Reduce duplication by making the validators data-driven: precompute the answer keys (R/S labels, valid arrow source→sink pairs, target dihedral windows, approach cones) into the JSON lesson packages. Then each client only compares the user's input against tolerances. Share one golden test-vector file that both the C# and JS implementations must pass in CI.

### Gaps
- No head-to-head frame-time benchmark of WebXR vs. native Unity on Quest 3 for comparable mixed-reality scenes; the spike above is meant to fill this gap.
- No first-hand evidence on whether Meta XR SDK packages compile cleanly into a Unity Web build without heavy conditional compilation (relevant to option C).
- IWSDK 1.0's stability under real projects is unknown because it is too new for community reports.
- The team's prior skills (C#/Unity vs. TypeScript/three.js) are not known to me and could shift the A/B/C balance.
