"""Bonds along a path: graphs from Wiberg bond orders, cross-checked by distance
(pipeline stages 5 and 8, correctness gate 1).

Atoms are addressed by row index; a bond is a frozenset of two rows.
"""

from __future__ import annotations

import numpy as np
from ase.data import covalent_radii

BOND_ORDER = 0.5  # a Wiberg bond order above this is a bond
DISTANCE_SCALE = 1.3  # bonded atoms sit closer than 1.3 × the sum of their covalent radii
CLASH_SCALE = 0.75  # non-bonded atoms closer than 0.75 × that sum clash (gate 4)

Bond = frozenset[int]


def from_bond_orders(bond_orders: np.ndarray, threshold: float = BOND_ORDER) -> set[Bond]:
    i, j = np.nonzero(np.triu(bond_orders, 1) > threshold)
    return {frozenset((int(a), int(b))) for a, b in zip(i, j)}


def from_distances(numbers, positions: np.ndarray, scale: float = DISTANCE_SCALE) -> set[Bond]:
    ratio = _distance_ratios(numbers, positions)
    i, j = np.nonzero(np.triu(ratio < scale, 1))
    return {frozenset((int(a), int(b))) for a, b in zip(i, j)}


def mismatch(expected: set[Bond], bond_orders: np.ndarray, numbers, positions: np.ndarray) -> list[str]:
    """How the bond graph at this geometry differs from `expected`, by Wiberg order and by distance."""
    problems = []
    for name, found in (("Wiberg", from_bond_orders(bond_orders)), ("distance", from_distances(numbers, positions))):
        if extra := found - expected:
            problems.append(f"{name} graph has extra bonds {sorted(sorted(b) for b in extra)}")
        if missing := expected - found:
            problems.append(f"{name} graph lacks bonds {sorted(sorted(b) for b in missing)}")
    return problems


def closest_contact(numbers, positions: np.ndarray, bonded: set[Bond]) -> float:
    """The smallest distance between non-bonded atoms, as a fraction of their covalent-radius sum."""
    ratio = _distance_ratios(numbers, positions)
    for bond in bonded:
        i, j = tuple(bond)
        ratio[i, j] = ratio[j, i] = np.inf
    np.fill_diagonal(ratio, np.inf)
    return float(ratio.min())


def is_monotonic(values, tolerance: float = 0.02) -> bool:
    """Whether a series only rises or only falls, ignoring dips smaller than `tolerance`."""
    values = np.asarray(values)
    rising = np.all(values >= np.maximum.accumulate(values) - tolerance)
    falling = np.all(values <= np.minimum.accumulate(values) + tolerance)
    return bool(rising or falling)


def _distance_ratios(numbers, positions: np.ndarray) -> np.ndarray:
    radii = covalent_radii[np.asarray(numbers)]
    distances = np.linalg.norm(positions[:, None] - positions[None], axis=-1)
    return distances / (radii[:, None] + radii[None])
