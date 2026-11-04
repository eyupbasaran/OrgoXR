"""Segments around the path (animation steps 2, 7 and 8; pipeline stage 7).

- `bridge`: geodesic interpolation between nearby geometries, such as the last clean IRC
  point and the minimized end. Geodesic interpolation (Zhu et al., J. Chem. Phys. 2019)
  keeps bond lengths and avoids clashes along the way; linear interpolation would shorten
  a rotating O–H halfway through. Frames made this way are labelled "interpolated".
- `pull_apart`: the relaxed scan behind the approach and departure segments. It moves one
  fragment straight away from the other, holding the two atoms of that line in place, plus
  an atom that pins the other fragment's orientation, so the incoming group never homes in
  or orbits. Everything else relaxes.
"""

from __future__ import annotations

import logging

import numpy as np
from ase import Atoms
from ase.constraints import FixAtoms
from ase.data import chemical_symbols
from ase.optimize import BFGS
from geodesic_interpolate.geodesic import Geodesic
from geodesic_interpolate.interpolation import redistribute

from .. import xtb

SPACING = 0.05  # Å: roughly how far the farthest-moving atom travels between images
QUIET = logging.DEBUG  # geodesic-interpolate logs its progress at the level it is given
APART = 6.5  # Å between the two atoms of the line where an approach starts and a departure ends
SCAN_STEP = 0.25  # Å between the points of the scan


def bridge(numbers, start: np.ndarray, end: np.ndarray, spacing: float = SPACING) -> np.ndarray:
    """Images from `start` to `end`, both included, placed in the frame of `start`."""
    symbols = [chemical_symbols[n] for n in numbers]
    distance = np.linalg.norm(_superpose(end, start) - start, axis=1).max()
    images = max(3, int(np.ceil(distance / spacing)) + 1)
    raw = redistribute(symbols, np.array([start, end]), images, tol=1e-2)
    path = Geodesic(symbols, raw, 1.7, threshold=3.0, friction=1e-2, log_level=QUIET).smooth(tol=2e-3, max_iter=15, log_level=QUIET)
    placed = np.array([_superpose(image, start, like=path[0]) for image in path])
    placed[0] = start
    return placed


def pull_apart(atoms: Atoms, fixed: int, moving: int, fragment: list[int], level: xtb.Level, hold: tuple[int, ...] = (),
               end: float = APART, step: float = SCAN_STEP, fmax: float = 0.05,
               steps: int = 300) -> tuple[np.ndarray, np.ndarray]:
    """Move `fragment`, which holds `moving`, straight away from `fixed` in `step` Å steps until the two
    are `end` Å apart, relaxing everything else at each point. `fixed`, `moving` and the atoms in `hold`
    stay where they are put: with only `fixed` held, the other fragment would turn about it.
    Returns the positions and energies (eV) of the points, nearest first; the first point is `atoms` itself."""
    work = atoms.copy()
    work.calc = xtb.calculator(level)
    positions = work.get_positions()
    direction = positions[moving] - positions[fixed]
    start = float(np.linalg.norm(direction))
    direction /= start
    points, energies = [positions.copy()], [work.get_potential_energy()]
    for distance in [*np.arange(start + step, end - 1e-6, step), end]:
        positions = points[-1].copy()
        positions[fragment] += (distance - np.linalg.norm(positions[moving] - positions[fixed])) * direction
        work.set_constraint()
        work.set_positions(positions)
        work.set_constraint(FixAtoms(indices=[fixed, moving, *hold]))
        BFGS(work, logfile=None).run(fmax=fmax, steps=steps)
        points.append(work.get_positions())
        energies.append(work.get_potential_energy())
    work.set_constraint()
    return np.array(points), np.array(energies)


def _superpose(moving: np.ndarray, target: np.ndarray, like: np.ndarray | None = None) -> np.ndarray:
    """Apply to `moving` the rigid motion (Kabsch, unweighted) that best maps `like`, by default
    `moving` itself, onto `target`."""
    like = moving if like is None else like
    a, b = like - like.mean(axis=0), target - target.mean(axis=0)
    u, _, vt = np.linalg.svd(a.T @ b)
    d = np.sign(np.linalg.det(u @ vt))
    rotation = u @ np.diag([1.0, 1.0, d]) @ vt
    return (moving - like.mean(axis=0)) @ rotation + target.mean(axis=0)
