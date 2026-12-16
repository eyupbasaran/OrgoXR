"""Electron density along a lesson (objective O4, ADR-05), for the client to draw over the molecule.

`orgoxr density FILE --package FOLDER` adds `density.json` to a built lesson package. It is a step of its
own, after `orgoxr build`: the build stays fast and byte for byte reproducible, and density is computed only
for the lessons that show it (SN2 and Diels–Alder, O4).

**The field.** At keyframes along each step, a PySCF single point on the frame's geometry gives the
molecule's density matrix: B3LYP/def2-SVP with density fitting, one thread, in the lesson's solvent as a
polarizable continuum (PCM) or in the gas phase; an SCF that DIIS does not converge is finished second
order. The deformation density Δρ = ρ − Σ ρ_atom subtracts spherical free atoms at the same level (B3LYP,
fractional occupations: PySCF's `atom_ks`). What is left is where bonding moves electrons: Δρ is positive in
bonds and lone pairs, negative where the free atoms had density that the molecule moved elsewhere.

**What is stored.** Δρ on a cubic grid of `POINTS`³ around each keyframe's atoms, in e/Å³, as signed bytes
of `SCALE` (clipped at ±127 × SCALE, far above the isovalues drawn), base64 in the JSON. The client draws
± isosurfaces of it (marching cubes) and fades between keyframes. These are the fallback of ADR-05 and
FR-D04: spike S06 fitted the field with fixed isotropic splats and left relative L1 errors of about 0.5 on
Δρ⁺ and 0.97 on Δρ⁻ (docs/build/spikes/s06-density.md), so O4's splats are not built.

**Checks**, per keyframe: the electrons Δρ moves (∫Δρ⁺ on the grid), and ∫Δρ, which is zero for the whole
field and on the grid is not quite (the grid is finite and coarse near the nuclei); and the largest
quantization error outside the clipped core.
"""

from __future__ import annotations

import base64
import json
from pathlib import Path

import numpy as np

from . import definitions, package

SCHEMA = "orgoxr.density/0.1.0"
XC, BASIS = "b3lyp", "def2-svp"
BOHR = 0.529177210903  # Å
KEYFRAMES = 20  # along a step's path segment, besides its first and last frames
POINTS = 48  # grid points along each edge of a keyframe's cube
MARGIN = 2.4  # Å of grid beyond the outermost atoms
SCALE = 0.004  # e/Å³ per stored unit
ISOVALUE = 0.1  # e/Å³: the ± isosurfaces the client draws (0.05 showed every C–H bond and hid the reaction)
BALL = 0.3  # the client's ball radius, × the van der Waals radius (spike S06 leaves the balls out)
VAN_DER_WAALS = {"H": 1.2, "C": 1.7, "N": 1.55, "O": 1.52, "B": 1.92, "Cl": 1.75, "Br": 1.85, "S": 1.8}
PERMITTIVITY = {"water": 78.36, "methanol": 32.61, "ethanol": 24.85, "ch2cl2": 8.93, "thf": 7.43,
                "toluene": 2.37, "acetone": 20.49}


def deformation(elements: list[str], positions: np.ndarray, charge: int, spin: int, points: np.ndarray,
                solvent: str | None = None) -> np.ndarray:
    """Δρ = ρ − Σ ρ_atom at `points` (Å), in electrons per Å³, for atoms at `positions` (Å), in `solvent` (PCM)
    or the gas phase."""
    import scipy.linalg
    from pyscf import dft, gto, lib
    from pyscf.dft import numint
    from pyscf.scf import atom_ks

    lib.num_threads(1)
    mol = gto.M(atom=[(e, tuple(p)) for e, p in zip(elements, positions)], basis=BASIS, charge=charge, spin=spin,
                unit="Angstrom", verbose=0)
    mf = (dft.RKS(mol) if spin == 0 else dft.UKS(mol)).density_fit()
    mf.xc = XC
    mf.grids.level = 2
    mf.conv_tol = 1e-9
    mf.max_cycle = 150
    if solvent:
        mf = mf.PCM()
        mf.with_solvent.eps = PERMITTIVITY[solvent]
    mf.kernel()
    if not mf.converged:  # second order, from where DIIS stopped
        mf = mf.newton()
        mf.kernel(mf.make_rdm1())
    if not mf.converged:
        raise RuntimeError("the single point did not converge")
    dm = mf.make_rdm1()
    if dm.ndim == 3:
        dm = dm[0] + dm[1]
    free = atom_ks.get_atm_nrks(mol, xc=XC)
    blocks = []
    for ia in range(mol.natm):
        symbol = mol.atom_symbol(ia) if mol.atom_symbol(ia) in free else mol.atom_pure_symbol(ia)
        _, _, coefficients, occupations = free[symbol]
        blocks.append((coefficients * occupations) @ coefficients.T)
    atoms = scipy.linalg.block_diag(*blocks)
    values = np.empty(len(points))
    for start in range(0, len(points), 20000):  # in chunks, to keep the AO values small
        ao = numint.eval_ao(mol, points[start:start + 20000] / BOHR)
        values[start:start + 20000] = numint.eval_rho(mol, ao, dm - atoms)
    return values / BOHR ** 3


def cube(positions: np.ndarray) -> tuple[np.ndarray, float]:
    """The corner (lowest x, y, z) and the spacing (Å) of the cubic grid around atoms at `positions`."""
    low, high = positions.min(0) - MARGIN, positions.max(0) + MARGIN
    edge = float((high - low).max())
    centre = (low + high) / 2
    return centre - edge / 2, edge / (POINTS - 1)


def points_of(corner: np.ndarray, spacing: float) -> np.ndarray:
    """The grid points, x fastest, then y, then z, as the client reads them."""
    axis = np.arange(POINTS) * spacing
    z, y, x = np.meshgrid(axis, axis, axis, indexing="ij")
    return np.stack([x, y, z], -1).reshape(-1, 3) + corner


def keyframes(step: dict) -> list[int]:
    """The frames density is computed at: KEYFRAMES along the path segment, and the step's first and last."""
    count = step["frames"]["count"]
    path = next((s for s in step["segments"] if s["kind"] == "path"), {"start": 0, "end": count - 1})
    along = np.linspace(path["start"], path["end"], KEYFRAMES).round().astype(int).tolist()
    return sorted({0, count - 1, path["start"], path["end"], *along})


def encode(values: np.ndarray) -> tuple[str, float]:
    """Δρ as base64 signed bytes of SCALE, and the largest error that leaves outside the clipped values."""
    stored = np.clip(np.round(values / SCALE), -127, 127).astype(np.int8)
    unclipped = np.abs(values) < 127 * SCALE
    error = float(np.abs(stored[unclipped] * SCALE - values[unclipped]).max()) if unclipped.any() else 0.0
    return base64.b64encode(stored.tobytes()).decode("ascii"), error


def compute(definition: str | Path, folder: str | Path, log=print) -> dict:
    """The density of the lesson package in `folder`, built from the definition at `definition`."""
    import pyscf

    defn = definitions.load(definition)
    stored = package.read(folder)
    elements = [atom["element"] for atom in stored.manifest["atoms"]]
    medium = f"PCM({defn.solvent})" if defn.solvent else "gas phase"
    result = {"schema": SCHEMA, "field": "deformation", "isovalue": ISOVALUE, "scale": SCALE, "points": POINTS,
              "method": f"B3LYP/def2-SVP, PySCF {pyscf.__version__}, density fitting, {medium}; "
                        "minus spherical B3LYP free atoms",
              "steps": []}
    for step in stored.manifest["steps"]:
        positions = stored.arrays[step["id"]]["positions"].astype(float)
        entry = {"id": step["id"], "keyframes": keyframes(step), "grids": [],
                 "checks": {"moved": [], "integral": [], "quantization": []}}
        for k in entry["keyframes"]:
            corner, spacing = cube(positions[k])
            values = deformation(elements, positions[k], defn.charge, defn.multiplicity - 1,
                                 points_of(corner, spacing), defn.solvent)
            data, error = encode(values)
            volume = spacing ** 3
            entry["grids"].append({"corner": [round(float(v), 4) + 0.0 for v in corner],
                                   "spacing": round(spacing, 6), "data": data})
            checks = entry["checks"]
            checks["moved"].append(round(float(np.maximum(values, 0).sum() * volume), 3))
            checks["integral"].append(round(float(values.sum() * volume), 3))
            checks["quantization"].append(round(error, 4))
            log(f"{step['id']} frame {k}: moves {checks['moved'][-1]:.3f} e, ∫Δρ {checks['integral'][-1]:+.3f} e, "
                f"spacing {spacing:.3f} Å, quantization ≤ {error:.4f} e/Å³")
        result["steps"].append(entry)
    return result


def write(result: dict, folder: str | Path) -> Path:
    path = Path(folder) / "density.json"
    path.write_text(json.dumps(result, separators=(",", ":")) + "\n", encoding="utf-8", newline="\n")
    return path
