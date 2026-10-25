"""IRC (pipeline stage 5): Sella's IRC both ways from the transition state,
then a minimization of the last point of each branch.

The IRC points are spaced by `dx` in mass-weighted coordinates. Even spacing for
the animation comes later, from resampling, not from the integrator.
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np
from ase import Atoms
from sella import IRC
from sella.optimize.irc import IRCInnerLoopConvergenceFailure

from .. import xtb
from . import engine

DX = 0.1  # Å·√amu between IRC points
FMAX = 0.05  # eV/Å: a branch ends when the forces fall below this past the TS


@dataclass
class Branch:
    direction: str
    positions: np.ndarray  # (points, atoms, 3); the first point is the one next to the TS
    energies: np.ndarray  # eV
    converged: bool
    stalled: bool  # Sella's inner loop failed on a flat stretch; the branch ends there
    end: engine.Result  # the last point, minimized


def follow(ts: Atoms, level: xtb.Level, dx: float = DX, fmax: float = FMAX, steps: int = 1000,
           end_fmax: float = 0.01, logfile: str | None = None) -> dict[str, Branch]:
    """Both branches of the IRC. One exact Hessian at the TS serves both directions."""
    atoms = engine.attach(ts, level)
    irc = IRC(atoms, logfile=logfile, dx=dx, eta=1e-4, gamma=0.1, hessian_function=lambda a: engine.hessian(a, level))
    branches = {}
    for direction in ("forward", "reverse"):
        positions, energies, converged, stalled = [], [], False, False
        try:
            for count, converged in enumerate(irc.irun(fmax=fmax, steps=steps, direction=direction)):
                if count:  # the first yield comes before any step, at the TS
                    positions.append(atoms.get_positions().copy())
                    energies.append(atoms.get_potential_energy())
        except IRCInnerLoopConvergenceFailure:
            stalled = True
        if not positions:
            raise RuntimeError(f"the {direction} IRC branch did not take a single step")
        last = Atoms(numbers=ts.numbers, positions=positions[-1])
        branches[direction] = Branch(direction, np.array(positions), np.array(energies), bool(converged), stalled,
                                     engine.minimize(last, level, fmax=end_fmax))
    return branches
