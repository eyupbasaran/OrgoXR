"""GFN2-xTB through tblite, the method behind every structure and path (ADR-03).

`calculator` gives the ASE calculator that the optimizers, Sella and the IRC
drive. `SinglePoints` evaluates frames in-process and also returns Wiberg bond
orders and partial charges, which the ASE calculator does not expose.
"""

from __future__ import annotations

import os
from dataclasses import dataclass

# One thread by default (spike S02). Our molecules are small, so more threads barely help, and
# they cost reproducibility: OpenMP's summation order changes from run to run, and IRC branches
# then end at different points on flat stretches. With one thread, two builds are bitwise
# identical. When tblite's OpenMP threads and OpenBLAS's threads both default to all 16 logical
# CPUs, a force call even slows from 4 ms to 250-700 ms in WSL2. The OpenMP runtime arrives with
# tblite and reads its variable when it loads; OpenBLAS is already loaded with numpy, so it is
# limited at run time.
THREADS = int(os.environ.get("ORGOXR_THREADS", "1"))
os.environ.setdefault("OMP_NUM_THREADS", str(THREADS))

import numpy as np
from ase.units import Bohr, Hartree
from tblite.ase import TBLite
from tblite.interface import Calculator
from threadpoolctl import threadpool_limits

_blas_threads = threadpool_limits(limits=THREADS, user_api="blas")  # kept for the life of the process

METHOD = "GFN2-xTB"


@dataclass(frozen=True)
class Level:
    """Charge, spin and implicit solvent (ALPB) shared by every calculation of a lesson."""

    charge: int
    multiplicity: int
    solvent: str | None


def calculator(level: Level) -> TBLite:
    solvation = ("alpb", level.solvent) if level.solvent else None
    return TBLite(method=METHOD, charge=level.charge, multiplicity=level.multiplicity, solvation=solvation, verbosity=0)


@dataclass(frozen=True)
class SinglePoint:
    energy: float  # eV
    bond_orders: np.ndarray  # (atoms, atoms) Wiberg bond orders
    charges: np.ndarray  # (atoms,) partial charges, e


class SinglePoints:
    """Single points along a path; each one starts from the previous wavefunction."""

    def __init__(self, numbers, level: Level):
        self._numbers = np.asarray(numbers)
        self._level = level
        self._calc: Calculator | None = None
        self._result = None

    def __call__(self, positions) -> SinglePoint:
        bohr = np.asarray(positions, dtype=float) / Bohr
        if self._calc is None:
            self._calc = Calculator(METHOD, self._numbers, bohr, charge=self._level.charge, uhf=self._level.multiplicity - 1)
            self._calc.set("verbosity", 0)
            if self._level.solvent:
                self._calc.add("alpb-solvation", self._level.solvent)
        else:
            self._calc.update(bohr)
        self._result = self._calc.singlepoint(self._result)
        return SinglePoint(
            energy=float(self._result.get("energy")) * Hartree,
            bond_orders=self._result.get("bond-orders").sum(axis=-1),  # summed over spin channels
            charges=np.array(self._result.get("charges")),
        )
