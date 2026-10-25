"""Pieces shared by the path stages: a calculator on a copy of the atoms,
minimization with Sella, and finite-difference Hessians."""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np
from ase import Atoms
from sella import Sella

from .. import xtb

HESSIAN_DELTA = 0.005  # Å, central differences of the analytic forces


@dataclass
class Result:
    atoms: Atoms
    converged: bool
    steps: int


def attach(atoms: Atoms, level: xtb.Level) -> Atoms:
    """A copy of `atoms` with its own GFN2-xTB calculator."""
    atoms = atoms.copy()
    atoms.calc = xtb.calculator(level)
    return atoms


def hessian(atoms: Atoms, level: xtb.Level, delta: float = HESSIAN_DELTA) -> np.ndarray:
    """Cartesian Hessian in eV/Å², shape (3N, 3N)."""
    work = attach(atoms, level)
    x0 = work.get_positions().ravel()
    columns = []
    for k in range(x0.size):
        forces = []
        for sign in (1.0, -1.0):
            x = x0.copy()
            x[k] += sign * delta
            work.set_positions(x.reshape(-1, 3))
            forces.append(work.get_forces().ravel())
        columns.append((forces[1] - forces[0]) / (2 * delta))
    h = np.array(columns).T
    return 0.5 * (h + h.T)


def minimize(atoms: Atoms, level: xtb.Level, fmax: float = 0.01, steps: int = 1000, logfile: str | None = None) -> Result:
    work = attach(atoms, level)
    opt = Sella(work, order=0, internal=True, logfile=logfile)
    converged = opt.run(fmax=fmax, steps=steps)
    return Result(work, bool(converged), opt.nsteps)
