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
MAX_TURN = 45.0  # degrees between consecutive IRC steps; a sharper turn means the branch has started to wander
FLAT = 0.3 / 23.060548  # eV (0.3 kcal/mol): this close to the bottom of a branch counts as the bottom
FLAT_SHARE = 0.1  # ... or this share of the branch's drop from the TS, when that is less (a barrier of 1 kcal/mol)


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


def flat(top: float, bottom: float) -> float:
    """How close to the bottom of a branch counts as the bottom, in eV: FLAT, or FLAT_SHARE of the
    branch's drop from the TS energy `top` when that is less. Diels–Alder at GFN2-xTB climbs only
    1 kcal/mol from its complex, and 0.3 kcal/mol would cut a third of that climb away."""
    return min(FLAT, FLAT_SHARE * (top - bottom))


def settled(points: np.ndarray, ts: np.ndarray, masses: np.ndarray, energies: np.ndarray, bottom: float,
            tolerance: float = FLAT) -> int:
    """How many leading points of a branch (ordered from the TS outward) to keep.

    Far from the TS the energy flattens. There the IRC only drifts, and once the gradient
    runs out Sella's IRC zigzags before it stalls (S02: turns of 60-170° between steps).
    Neither belongs in the animation. The branch therefore ends at whichever comes first:

    - the first point within `tolerance` (`flat`) of `bottom`, the lowest energy the branch
      reaches, its minimized end included; the approach and departure segments take over from there;
    - the first turn sharper than MAX_TURN, measured in mass-weighted coordinates like
      the IRC itself.
    """
    q = np.concatenate([ts[None], points]).reshape(len(points) + 1, -1) * np.sqrt(np.repeat(masses, 3))
    steps = np.diff(q, axis=0)
    cos = (steps[1:] * steps[:-1]).sum(axis=1) / (np.linalg.norm(steps[1:], axis=1) * np.linalg.norm(steps[:-1], axis=1))
    sharp = np.nonzero(cos < np.cos(np.radians(MAX_TURN)))[0]
    low = np.nonzero(energies <= bottom + tolerance)[0]
    ends = [int(sharp[0]) + 1] if len(sharp) else []
    ends += [int(low[0]) + 1] if len(low) else []
    return min(ends, default=len(points))


def join(branches: dict[str, Branch], ts: Atoms, reactant_side: str) -> tuple[np.ndarray, int]:
    """The IRC as one path, reactant end → TS → product end (animation step 2), and the TS index.
    `reactant_side` is the direction whose end has the step's first intermediate."""
    first = branches[reactant_side]
    last = branches["reverse" if reactant_side == "forward" else "forward"]
    return np.concatenate([first.positions[::-1], ts.positions[None], last.positions]), len(first.positions)
