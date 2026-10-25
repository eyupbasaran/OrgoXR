"""Reactant and product complexes for bimolecular steps (pipeline stage 3).

The partner that is not bonded to the reacting centre sits on the line of the
step's collinear hint: the nucleophile behind the carbon, opposite the leaving
group, or the leaving group behind the carbon, opposite the nucleophile. The
partner's own bonds tilt away from that line, as they would around a lone pair
that points at the carbon. `engine.minimize` then relaxes the complex.
"""

from __future__ import annotations

import numpy as np
from ase import Atoms
from ase.data import covalent_radii

from .. import definitions, structures
from ..definitions import ReactionDefinition, Step

GAP = 1.6  # Å between partner and centre, on top of the sum of their covalent radii
TILT = np.radians(70.0)  # between the partner's own bonds and the line of attack (110° at the partner)


def build(defn: ReactionDefinition, key: str, step: Step, seed: int = 0xC0FFEE) -> Atoms:
    """Intermediate `key` of `step` in its reactive pose, with atoms in map-number order."""
    if len(step.collinear) != 3:
        raise ValueError(f"step {step.id} needs a collinear hint to place its partner")
    first, centre, last = step.collinear
    mol = structures.embed(definitions.numbered(defn, key), seed)
    numbers, positions = structures.coordinates(mol)
    row = {number: i for i, number in enumerate(sorted(structures.atom_maps(mol)))}
    for partner, opposite in ((first, last), (last, first)):
        fragment = next(f for f in structures.fragments(mol) if partner in f)
        if centre in fragment:
            continue
        rows = [row[n] for n in sorted(fragment)]
        distance = covalent_radii[numbers[row[partner]]] + covalent_radii[numbers[row[centre]]] + GAP
        positions[rows] = place(positions[rows], rows.index(row[partner]), positions[row[centre]], positions[row[opposite]], distance)
    return Atoms(numbers=numbers, positions=positions)


def place(fragment: np.ndarray, k: int, centre: np.ndarray, opposite: np.ndarray, distance: float) -> np.ndarray:
    """Move a rigid fragment so that its atom `k` sits `distance` behind `centre`,
    on the line from `opposite` through `centre`."""
    axis = _unit(centre - opposite)
    moved = fragment - fragment[k]
    if len(fragment) > 1:
        own = _unit(np.delete(moved, k, axis=0).mean(axis=0))
        side = _unit(np.cross(axis, np.eye(3)[np.argmin(np.abs(axis))]))
        moved = moved @ _rotation(own, np.cos(TILT) * axis + np.sin(TILT) * side).T
    return moved + centre + distance * axis


def _unit(v: np.ndarray) -> np.ndarray:
    return v / np.linalg.norm(v)


def _rotation(a: np.ndarray, b: np.ndarray) -> np.ndarray:
    """The rotation matrix that turns unit vector `a` into unit vector `b`."""
    v, c = np.cross(a, b), float(a @ b)
    if np.linalg.norm(v) < 1e-9:
        if c > 0:
            return np.eye(3)
        p = _unit(np.cross(a, np.eye(3)[np.argmin(np.abs(a))]))
        return 2 * np.outer(p, p) - np.eye(3)
    vx = np.array([[0, -v[2], v[1]], [v[2], 0, -v[0]], [-v[1], v[0], 0]])
    return np.eye(3) + vx + vx @ vx / (1 + c)
