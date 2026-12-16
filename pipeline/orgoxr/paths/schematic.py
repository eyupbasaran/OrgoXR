"""Structures and motion for a summary step: what a lesson shows where no path was computed (FR-P04, ADR-10).

Only the step's two structures are relaxed at the method's level. One that is no minimum there is kept by
holding the distances its definition names (the bromonium ion opens at GFN2-xTB unless both C–Br bonds are
held), with everything else relaxed (`settle`). Between the two the atoms move by geodesic interpolation
(`paths.segments.bridge`), a drawing aid and not a path, and bond orders and charges are the Lewis
structures', blended along that motion (`blend`): no energy belongs to any of these frames. An ion that
must first get to the side it attacks from swings round the molecule (`swing`).
"""

from __future__ import annotations

from typing import TYPE_CHECKING

import numpy as np

if TYPE_CHECKING:  # only `settle` computes; the geometry below runs without tblite and Sella
    from ase import Atoms

    from .. import xtb
    from . import engine

FMAX = 0.02  # eV/Å for the structure shown
STEPS = 500
SWING_STEP = 0.12  # Å an ion moves between two frames of its swing: inside gate 4's 0.15 Å

Pair = tuple[int, int]


def settle(atoms: Atoms, held: dict[Pair, float], level: xtb.Level) -> engine.Result:
    """The structure with the distances of `held` at their values: the atoms they tie move there from where
    they are (`tied`), and everything else relaxes. They go in one move: pulled there in small steps, the
    Br–Br bond breaks on the way and GFN2-xTB's SCF stops converging."""
    from .ts import _relax_with_fixed

    work = atoms.copy()
    pairs = list(held)
    lengths = [float(held[pair]) for pair in pairs]
    work.set_positions(tied(work.get_positions(), work.numbers, pairs, lengths))
    return _relax_with_fixed(work, pairs, lengths, level, FMAX, STEPS)


def tied(positions: np.ndarray, numbers, pairs: list[Pair], lengths: list[float]) -> np.ndarray:
    """`positions` with each pair at its length, moving the paired atoms as little as possible and leaving the
    carbon skeleton alone (unless only carbons are paired): the bromine comes straight down onto the double
    bond, and the bromide leaves along the Br–Br line."""
    out = positions.copy()
    rows = sorted({k for pair in pairs for k in pair})
    free = [k for k in rows if numbers[k] != 6] or rows
    column = {k: 3 * n for n, k in enumerate(free)}
    for _ in range(50):
        vectors = np.array([out[j] - out[i] for i, j in pairs])
        current = np.linalg.norm(vectors, axis=1)
        error = np.asarray(lengths) - current
        if np.abs(error).max() < 1e-9:
            return out
        slope = np.zeros((len(pairs), 3 * len(free)))
        for n, (i, j) in enumerate(pairs):
            for k, sign in ((i, -1.0), (j, 1.0)):
                if k in column:
                    slope[n, column[k]:column[k] + 3] = sign * vectors[n] / current[n]
        out[free] += (np.linalg.pinv(slope) @ error).reshape(-1, 3)  # the smallest move that closes the error
    raise ValueError("the held distances cannot all be kept at once")


def swing(positions: np.ndarray, ion: int, goal: np.ndarray, about: np.ndarray) -> np.ndarray:
    """Frames that take the single atom `ion` from where it is to `goal` round the point `about`: its
    direction turns evenly the short way and its distance changes evenly, while nothing else moves. The
    first frame is `positions`, the last has the ion at `goal`."""
    a, b = positions[ion] - about, goal - about
    ra, rb = np.linalg.norm(a), np.linalg.norm(b)
    ua, ub = a / ra, b / rb
    angle = float(np.arccos(np.clip(ua @ ub, -1.0, 1.0)))
    if np.pi - angle < 0.02:
        raise ValueError("the ion would have to pass straight through the molecule")

    def at(u: np.ndarray) -> np.ndarray:
        ahead, behind = (np.sin(angle * u) / np.sin(angle), np.sin(angle * (1 - u)) / np.sin(angle)) if angle > 1e-6 else (u, 1 - u)
        return about + (ra + (rb - ra) * u)[:, None] * (behind[:, None] * ua + ahead[:, None] * ub)

    fine = at(np.linspace(0.0, 1.0, 2001))
    length = np.concatenate([[0.0], np.cumsum(np.linalg.norm(np.diff(fine, axis=0), axis=1))])
    count = max(2, int(np.ceil(length[-1] / SWING_STEP)) + 1)
    u = np.interp(np.linspace(0.0, length[-1], count), length, np.linspace(0.0, 1.0, 2001))  # evenly along the way
    frames = np.repeat(positions[None], count, axis=0)
    frames[:, ion] = at(u)
    frames[0, ion] = positions[ion]
    return frames


def progress(frames: np.ndarray, pair: Pair) -> np.ndarray | None:
    """How far, 0 to 1, the length of `pair` has gone from its first value to its last, never turning back and
    eased at both ends, so that the bond changes in the middle of the motion; None when it hardly changes."""
    length = np.linalg.norm(frames[:, pair[0]] - frames[:, pair[1]], axis=1)
    if abs(length[-1] - length[0]) < 0.02:
        return None
    u = np.maximum.accumulate(np.clip((length - length[0]) / (length[-1] - length[0]), 0.0, 1.0))
    return u * u * (3 - 2 * u)


def blend(frames: np.ndarray, orders: dict[Pair, tuple[int, int]], charges: tuple[np.ndarray, np.ndarray],
          ) -> tuple[np.ndarray, np.ndarray]:
    """Bond orders, (frames, atoms, atoms), and charges, (frames, atoms), of the two Lewis structures,
    blended along the motion. `orders` gives each bond's order in the first and the second structure: a
    bond that changes goes from one to the other as its own length does. The formal charges go with the
    mean of those bonds."""
    count, atoms = frames.shape[:2]
    along = {pair: progress(frames, pair) for pair, (a, b) in orders.items() if a != b}
    known = [p for p in along.values() if p is not None]
    mean = np.mean(known, axis=0) if known else np.linspace(0.0, 1.0, count)
    out = np.zeros((count, atoms, atoms))
    for (i, j), (a, b) in orders.items():
        p = along.get((i, j))
        out[:, i, j] = out[:, j, i] = a if a == b else a + (b - a) * (mean if p is None else p)
    return out, charges[0] + (charges[1] - charges[0]) * mean[:, None]
