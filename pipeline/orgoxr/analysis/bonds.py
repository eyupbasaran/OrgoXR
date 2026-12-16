"""Bonds along a path: graphs from Wiberg bond orders, cross-checked by distance
(pipeline stages 5 and 8, correctness gate 1).

Atoms are addressed by row index; a bond is a frozenset of two rows.
"""

from __future__ import annotations

import numpy as np
from ase.data import covalent_radii

BOND_ORDER = 0.5  # a Wiberg bond order above this is a bond
DISTANCE_SCALE = 1.3  # bonded atoms sit closer than 1.3 × the sum of their covalent radii
BONDED_SCALE = 1.15  # atoms closer than 1.15 × that sum are bonded, whatever their Wiberg order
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
    """How the bond graph at this geometry differs from `expected`, by Wiberg order and by distance.

    The distance cross-check is asymmetric. A pair closer than BONDED_SCALE × its radii sum is a bond
    the graph must have; a bond of the graph must be shorter than DISTANCE_SCALE × that sum. Between
    the two, the Wiberg order alone decides: BH3's π complex with an alkene holds B 1.96 Å over the
    C=C (1.23 × the radii sum) with a Wiberg order of 0.34, and is no σ bond yet.

    The two ends of a three-centre π system (the 1,3-dipole of an azide or ozone) share a Wiberg order
    across the centre: 0.66 between methyl azide's end nitrogens, 2.30 Å apart, 1.6 × their radii sum. A
    Wiberg bond between two atoms that `expected` bonds to one common neighbour, and that sit farther apart
    than DISTANCE_SCALE × their radii sum, is that 1,3 order, not a bond."""
    problems = []
    within = from_distances(numbers, positions)
    wiberg = {pair for pair in from_bond_orders(bond_orders) if pair in within or not _across(pair, expected)}
    near = from_distances(numbers, positions, BONDED_SCALE)
    for name, extra, missing in (("Wiberg", wiberg - expected, expected - wiberg),
                                 ("distance", near - expected, expected - within)):
        if extra:
            problems.append(f"{name} graph has extra bonds {sorted(sorted(b) for b in extra)}")
        if missing:
            problems.append(f"{name} graph lacks bonds {sorted(sorted(b) for b in missing)}")
    return problems


def _across(pair: Bond, graph: set[Bond]) -> bool:
    """Whether the two atoms of `pair` are both bonded, in `graph`, to one common atom."""
    a, b = tuple(pair)
    return any(frozenset((a, k)) in graph and frozenset((b, k)) in graph for k in {k for bond in graph for k in bond})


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
