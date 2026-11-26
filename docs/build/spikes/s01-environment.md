# Spike S01: the compute environment in WSL2

**Result: pass, 26 Oct 2026.** Issue [#15](https://github.com/eyupbasaran/OrgoXR/issues/15). Feeds [ADR-01](../../plan/05-decisions.md#adr-01-pipeline-runtime).

**Question.** Does the pipeline stack install and run in WSL2 on E's laptop?

## Setup

- **Machine:**
  - Windows 11 Home with WSL2 Ubuntu 24.04 (kernel 6.18.54.1-microsoft-standard-WSL2);
  - 16 logical CPUs and 11 GB of RAM visible to WSL;
  - the RTX 5060 Laptop GPU is visible through `nvidia-smi`.
- **Conda:** Miniforge in `~/miniforge3` (conda 26.9.4, mamba 2.9.0).
- **Environment:** `orgoxr`, built from [`pipeline/environment.yml`](../../../pipeline/environment.yml). It takes 3.0 GB.
- **Lock file:** [`pipeline/environment.lock.yml`](../../../pipeline/environment.lock.yml) pins every build.
- **Scratch:** runs live in `~/orgoxr-runs`, on the WSL file system.

## Results

`python pipeline/spikes/s01_smoke.py`:

| Check | Result |
|---|---|
| Packages | numpy 2.5.4, scipy 1.18.1, RDKit 2026.09.1, ASE 3.29.0, Sella 2.6.0, tblite 0.7.0, PySCF 2.14.0, pysisyphus 1.0.0, geodesic-interpolate (commit 476aa04), JAX 0.12.0.1 |
| xtb 6.4.1: water, GFN2-xTB/ALPB(water) | E = −5.084828 Eh; solvation −9.07 kcal/mol |
| tblite Python API, same calculation | E = −5.084828 Eh, equal to 10⁻⁶ Eh; Wiberg O–H 0.871. The ASE calculator agrees with the API |
| RDKit: acetic acid with a mapped acidic H, then `AddHs` and ETKDGv3/MMFF94s | Map numbers 1–8 survive; H5 stays on O4 (0.980 Å) |
| PySCF HF/STO-3G water | E = −74.963023 Eh |
| GPU | Visible. PyTorch comes with spike S06 |
| Pipeline tests in WSL | 19 passed (12 of them existed before S02) |

Both rebuilds reproduce these results:

- an environment built from scratch from `environment.yml`;
- one built from `environment.lock.yml`.

Each passes every check and all tests.

## Findings

1. **ALPB works from Python**, through the API (`Calculator.add("alpb-solvation", "water")`) and through ASE (`TBLite(solvation=("alpb", "water"))`). The fallback of running the xtb binary for solvent is not needed.
2. **tblite returns bond orders with shape (atoms, atoms, spin channels).** `orgoxr.xtb` sums over the last axis.
3. **xtb stays at 6.4.1 (2022).** conda-forge's xtb 6.7.1 needs tblite 0.6, so the solver kept 6.4.1 next to tblite 0.7.0. We keep that combination: the energies agree to 10⁻⁶ Eh, and xtb only serves pysisyphus.
4. **jaxlib is pinned to its CPU build.** Sella uses JAX, and conda-forge picks the CUDA 13 build of jaxlib by default. Reasons for the CPU build:
   - Sella's arrays are tiny;
   - the CUDA build doubled the environment (6.0 GB against 3.0 GB);
   - JAX on the GPU reserves most of the GPU's memory the first time it runs, which would collide with splat fitting.

   `orgoxr.paths` also sets `JAX_PLATFORMS=cpu`.
5. **Thread settings decide speed and reproducibility.** S02 measured this; see [its findings](s02-sn2.md#findings).
6. **`threadpoolctl` is now an explicit dependency.** `orgoxr.xtb` uses it to limit OpenBLAS's threads at run time.

## Rebuild

From inside `pipeline/` in WSL:

```bash
conda env create -f environment.lock.yml
```

To change versions, edit `environment.yml`, rebuild from it, run the smoke test and the tests, then export the lock file again (`conda env export`). The header of `environment.lock.yml` explains the two hand edits the export needs:

- the editable `-e .` line for this package;
- the git source of geodesic-interpolate.
