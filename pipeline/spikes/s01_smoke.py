"""Spike S01 (issue #15): does the compute stack run in WSL2?

Run it in the conda environment from the repository root:

    python pipeline/spikes/s01_smoke.py

Each check prints one line. The script exits with 1 if a required check fails.
PyTorch is optional here: splat fitting needs it, and spike S06 installs it.
"""

from __future__ import annotations

import importlib
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time
from importlib import metadata
from pathlib import Path

os.environ.setdefault("JAX_PLATFORMS", "cpu")  # Sella uses JAX; keep it off the GPU

import numpy as np

HARTREE_KCAL = 627.509474
WATER_SYMBOLS = ["O", "H", "H"]
WATER_ANGSTROM = np.array([[0.0, 0.0, 0.1173], [0.0, 0.7572, -0.4692], [0.0, -0.7572, -0.4692]])
PACKAGES = ["numpy", "scipy", "rdkit", "ase", "sella", "tblite", "pyscf", "pysisyphus", "geodesic_interpolate", "jax", "orgoxr"]


def version(name: str) -> str:
    module = importlib.import_module(name)
    if hasattr(module, "__version__"):
        return module.__version__
    for dist in (name, name.replace("_", "-"), f"{name}-python"):
        try:
            return metadata.version(dist)
        except metadata.PackageNotFoundError:
            pass
    return "?"


def check_packages() -> str:
    return ", ".join(f"{name} {version(name)}" for name in PACKAGES)


def check_xtb() -> str:
    exe = shutil.which("xtb")
    if exe is None:
        raise RuntimeError("xtb is not on PATH")
    banner = subprocess.run([exe, "--version"], capture_output=True, text=True).stdout
    xtb_version = re.search(r"xtb version (\S+)", banner).group(1)
    energies = {}
    with tempfile.TemporaryDirectory() as tmp:
        xyz = Path(tmp) / "water.xyz"
        xyz.write_text(f"3\nwater\n" + "".join(f"{s} {x:.6f} {y:.6f} {z:.6f}\n" for s, (x, y, z) in zip(WATER_SYMBOLS, WATER_ANGSTROM)))
        for label, extra in (("gas", []), ("alpb", ["--alpb", "water"])):
            out = subprocess.run([exe, str(xyz), "--gfn", "2", "--sp", *extra], cwd=tmp, capture_output=True, text=True, check=True).stdout
            energies[label] = float(re.search(r"TOTAL ENERGY\s+(-?\d+\.\d+)", out).group(1))
    shift = (energies["alpb"] - energies["gas"]) * HARTREE_KCAL
    return f"xtb {xtb_version}: E(ALPB water) = {energies['alpb']:.6f} Eh, solvation {shift:+.2f} kcal/mol"


def check_tblite() -> str:
    from ase import Atoms
    from ase.units import Bohr, Hartree
    from tblite.ase import TBLite
    from tblite.interface import Calculator

    numbers = np.array([8, 1, 1])
    energies, bond_orders = {}, None
    for label, solvent in (("gas", None), ("alpb", "water")):
        calc = Calculator("GFN2-xTB", numbers, WATER_ANGSTROM / Bohr)
        calc.set("verbosity", 0)
        if solvent:
            calc.add("alpb-solvation", solvent)
        result = calc.singlepoint()
        energies[label] = float(result.get("energy"))
        bond_orders = result.get("bond-orders").sum(axis=-1)  # (atoms, atoms, spin channels)

    atoms = Atoms(WATER_SYMBOLS, WATER_ANGSTROM)
    atoms.calc = TBLite(method="GFN2-xTB", solvation=("alpb", "water"), verbosity=0)
    ase_energy = atoms.get_potential_energy() / Hartree
    if abs(ase_energy - energies["alpb"]) > 1e-8:
        raise RuntimeError(f"the ASE calculator gives {ase_energy:.8f} Eh, the API {energies['alpb']:.8f} Eh")
    shift = (energies["alpb"] - energies["gas"]) * HARTREE_KCAL
    return (f"E(ALPB water) = {energies['alpb']:.6f} Eh, solvation {shift:+.2f} kcal/mol, "
            f"Wiberg O-H {bond_orders[0, 1]:.3f}, ASE calculator agrees")


def check_rdkit() -> str:
    from orgoxr import structures

    mol = structures.parse("[CH3:1][C:2](=[O:3])[O:4][H:5]")  # acetic acid; the acidic H is mapped
    mol = structures.embed(structures.with_numbered_hydrogens(mol, first_map=6))
    maps = sorted(structures.atom_maps(mol))
    if maps != list(range(1, 9)):
        raise RuntimeError(f"map numbers after AddHs and embedding: {maps}")
    by_map = {a.GetAtomMapNum(): a.GetIdx() for a in mol.GetAtoms()}
    acidic_h = mol.GetAtomWithIdx(by_map[5])
    if [n.GetAtomMapNum() for n in acidic_h.GetNeighbors()] != [4]:
        raise RuntimeError("the mapped hydrogen lost its oxygen")
    distance = mol.GetConformer().GetAtomPosition(by_map[4]).Distance(mol.GetConformer().GetAtomPosition(by_map[5]))
    return f"maps 1-8 survive AddHs + ETKDGv3/MMFF94s; mapped H5 on O4 at {distance:.3f} A"


def check_pyscf() -> str:
    from pyscf import gto, scf

    atom = [[s, tuple(xyz)] for s, xyz in zip(WATER_SYMBOLS, WATER_ANGSTROM)]
    mol = gto.M(atom=atom, basis="sto-3g", verbose=0)
    energy = scf.RHF(mol).kernel()
    if not -75.1 < energy < -74.8:
        raise RuntimeError(f"HF/STO-3G energy {energy:.6f} Eh is outside the expected range")
    return f"HF/STO-3G water E = {energy:.6f} Eh"


def check_gpu() -> str:
    smi = shutil.which("nvidia-smi")
    gpu = subprocess.run([smi, "-L"], capture_output=True, text=True).stdout.strip() if smi else "no nvidia-smi"
    try:
        import torch
    except ImportError:
        return f"{gpu}; PyTorch not installed yet (spike S06)"
    return f"{gpu}; torch {torch.__version__}, CUDA available: {torch.cuda.is_available()}"


CHECKS = [
    ("packages", check_packages, True),
    ("xtb", check_xtb, True),
    ("tblite", check_tblite, True),
    ("rdkit", check_rdkit, True),
    ("pyscf", check_pyscf, True),
    ("gpu", check_gpu, False),
]


def main() -> int:
    failed = []
    for name, check, required in CHECKS:
        start = time.perf_counter()
        try:
            detail = check()
            status = "ok"
        except Exception as exc:  # report every check, then fail at the end
            detail = f"{type(exc).__name__}: {exc}"
            status = "FAIL" if required else "warn"
            if required:
                failed.append(name)
        print(f"{status:4s} {name:8s} {time.perf_counter() - start:6.2f} s  {detail}")
    print(f"Python {sys.version.split()[0]} on {os.uname().sysname} {os.uname().release}")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
