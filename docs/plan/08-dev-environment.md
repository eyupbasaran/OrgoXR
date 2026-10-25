# Development environment

Part of the [master plan](00-master-plan.md). Versions are the state found on 25 Oct 2026 (XR platform and reaction-path tooling themes of the [lit review](../lit-review/)). Exact pins go into the repository's lock files after spikes S01, S07 and S09.

## 1. Machines

| | E's laptop (checked 25 Oct 2026) | K's machine |
|---|---|---|
| CPU / RAM | Intel i5-13450HX / 24 GB | unknown (Q2) |
| GPU | NVIDIA RTX 5060 Laptop (+ Intel UHD) | unknown |
| OS | Windows 11 Home | unknown |
| Free disk | **~43 GB on C:** | unknown |
| Present | git, GitHub CLI, Python 3.11 (Windows), Unity Hub (no editor) | — |
| Missing | WSL2, conda, Node.js, adb, Meta Quest Link | — |

## 2. Day-1 actions (Mon 26 Oct)

These have lead times, so do them first.

1. **Free disk space.** Target ≥ 80 GB free on C:, or use an external SSD for large caches. See the budget in §6.
2. **Meta developer account.** Create the account, then create or join an organization on the Meta Developer Dashboard (developers.meta.com).
   - Developer mode on the Quest needs a verified account, organization membership and age 18+.
   - Organization verification (an admin's government ID) is required for publishing. Meta's reply to a bug report says it is also needed to enable developer mode, so start it on day 1.
   - Then enable developer mode in the Meta Horizon phone app.
3. **WSL2 on E's laptop.** In an elevated terminal, then reboot:

   ```bash
   wsl --install -d Ubuntu-24.04
   ```

## 3. Pipeline (WSL2 Ubuntu)

- **Package manager.** Miniforge (conda-forge by default) or micromamba.
- **Environment** `pipeline/environment.yml`, pinned after S01. Candidate contents:
  - `python=3.12`, `rdkit`, `xtb`, `pyscf`, `numpy`, `scipy`, `networkx`, `pyyaml`, `jsonschema`, `pytest`, `jupyterlab`, `matplotlib`;
  - `ase`, `tblite` (Python API), `sella`, and `pysisyphus` as the fallback engine (versions after S01/S02). `autode` is not needed: without a commercial code it cannot do the TS step (ADR-03);
  - xtb 6.7.1 is the latest stable release. Use ALPB, which is xtb's main implicit-solvent model since 6.3.3; GBSA is legacy. Use the `bar1mol` reference state for production runs;
  - `torch` with CUDA from the PyTorch wheel index, for splat fitting. RTX 50-series (Blackwell) GPUs need CUDA 12.8+ builds.
- **GPU in WSL2.** The Windows NVIDIA driver exposes CUDA to WSL2. Do not install a Linux NVIDIA driver inside WSL. Check with:

  ```bash
  python -c "import torch; print(torch.cuda.is_available(), torch.cuda.get_device_name(0))"
  ```

- **Where files live.**
  - Clone the repository inside WSL (e.g., `~/src/orgoxr`) and edit it with VS Code's Remote-WSL extension.
  - Keep calculation scratch in `~/orgoxr-runs`. xtb writes many small files, and `/mnt/c` is slow.
  - Built packages are copied to wherever the client reads them.
- **Smoke test (S01).** All four must succeed:
  1. An xtb single point on water with ALPB(water).
  2. An RDKit embedding of an atom-mapped SMILES.
  3. PySCF HF/STO-3G on water.
  4. The `torch` CUDA check above.

## 4. Client

### Option B (current lean, ADR-02): one three.js / WebXR app

- **Toolchain.**
  - Current Node.js LTS.
  - Vite + TypeScript + three.js. If the Meta Immersive Web SDK is used, its pinned three.js build decides the version.
  - Spark (World Labs, MIT) for Gaussian splats.
  - Meta Immersive Web SDK 1.0 (MIT) or @react-three/xr for XR interactions. Whether IWSDK and Spark work together is checked in S09.
  - vitest for unit and parity tests.
- **Serving to the Quest.** WebXR needs a secure context (HTTPS or `localhost`). Two ways:
  - **USB.** Connect the Quest with developer mode on, run the command below, and open `http://localhost:5173` in Quest Browser. This needs no network, which matches the proposal's offline requirement.

    ```bash
    adb reverse tcp:5173 tcp:5173
    ```

  - **LAN.** Serve HTTPS (Vite's basic-ssl plugin or a mkcert certificate) and accept the certificate on the Quest.
- **Debugging.** With the Quest connected over USB, open `chrome://inspect` on the laptop to remote-debug Quest Browser tabs.
- **Performance.** OVR Metrics Tool overlay on the headset. Quest 3 targets:
  - 72 Hz minimum, 90 Hz recommended;
  - 13.8 ms per frame;
  - < 200 draw calls and ≤ 1.5M triangles per frame.

  Meta publishes no figures for passthrough or overdraw cost, so measure fill rate.
- **Study deployment.** Serve the build from the laptop over USB (`adb reverse`). Alternatively, install it as a PWA in Quest Browser with all assets cached. GitHub Pages hosts the public version.

### Option C (fallback): one Unity codebase

- **Editor.** Unity 6.3 LTS, ≥ 6000.3.3f1; that patch fixes a license error with Meta packages. Unity 6.0 LTS support ends in Oct 2026. Add Android Build Support (OpenJDK, SDK and NDK).
- **Meta packages.**
  - Meta XR SDK v207: Core SDK, Interaction SDK, MR Utility Kit. Interaction SDK v207 includes an "MR Tabletop" sample.
  - OpenXR plugin with Meta's OpenXR feature group. The Oculus XR plugin is deprecated.
  - Reference these packages in `Packages/manifest.json`; never commit them. The Meta SDK license forbids redistributing them under an open-source license.
- **Tools.**
  - Meta Quest Developer Hub 6.5.x: device manager, adb, Perfetto traces.
  - RenderDoc Meta Fork for GPU captures.
  - Meta XR Simulator 207.1 for testing without the headset.
- **Quest Link** on an RTX 50-series laptop shows a "not supported" banner. Users report it still works, with occasional disconnects. On hybrid-graphics laptops, set the Link app to "High performance" in Windows graphics settings. Plan around direct APK builds rather than Link.
- **Splats.** No maintained Unity Gaussian-splat renderer supports standalone Quest. A custom shader would be needed (risk R06).

## 5. Repository layout

```text
orgoxr/
  pipeline/        Python mechanism compiler (runs in WSL2)
  schema/          JSON Schemas: reaction definition, lesson package, golden vectors, telemetry
  content/         reaction definitions (YAML) and exercise definitions
  validators/      golden vectors (JSON) and the Python reference implementation
  client/          the client app: three.js/WebXR (option B) or a Unity project (option C)
  tools/review/    arrow review tool
  study/           protocol and blank forms; never participant data
  docs/            plan, lit review, design documents, status notes, ai-usage log
```

- **Built packages.** Kept out of git history. They are attached to GitHub releases, or stored with Git LFS if needed.
- **CI (GitHub Actions).** Python tests (pipeline, validators), schema validation of every package, client unit tests, and the golden-vector parity suite.
- **Branch protection on `main`.** One approving review from the other member, and CI green (ADR-07).

## 6. Disk budget for E's laptop

| Item | Option B | Option C |
|---|---|---|
| WSL2 Ubuntu + conda env incl. PyTorch CUDA | ~10–12 GB | ~10–12 GB |
| Node.js + node_modules | ~1–2 GB | ~1 GB |
| Unity 6.3 + Android SDK/NDK | — | ~12–15 GB |
| Unity project Library folder | — | ~3–6 GB |
| Meta Quest Developer Hub / Link | ~1 GB (MQDH for adb) | ~3–4 GB |
| **Total** | **~15 GB** | **~30–40 GB** |

With ~43 GB free, option C would nearly fill the disk. Under either option, free space first (§2, step 1).
