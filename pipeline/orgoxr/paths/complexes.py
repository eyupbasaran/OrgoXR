"""Reactant and product complexes for bimolecular steps (pipeline stage 3).

The partner that is not bonded to the reacting centre sits on the line of the
step's collinear hint: the nucleophile behind the carbon, opposite the leaving
group, or the leaving group behind the carbon, opposite the nucleophile; for E2,
the base beyond the hydrogen it takes, in line with the C–H bond. The partner's
own bonds tilt away from that line, as they would around a lone pair that points
at the centre. `engine.minimize` then relaxes the complex.

An anti-periplanar hint (H, Cβ, Cα, leaving group) first turns the substrate
about its Cβ–Cα bond until the hydrogen and the leaving group are anti. Which of
Cβ's hydrogens ends up anti decides the alkene, E or Z. The definition's hydrogen
is that one only by name: the hydrogens the pipeline numbers on Cβ are
interchangeable with it, so it takes whichever place gives the product's alkene.
"""

from __future__ import annotations

import numpy as np
from ase import Atoms
from ase.data import covalent_radii
from scipy.spatial.transform import Rotation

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
    graph = {frozenset(row[n] for n in pair) for pair in structures.bonds(mol)}
    chain = [row[n] for n in step.anti_periplanar]
    if chain and all(frozenset(pair) in graph for pair in zip(chain, chain[1:])):
        other = step.target if key == step.source else step.source
        hydrogens = definitions.spectator_hydrogens(defn).get(step.anti_periplanar[1], [])
        siblings = [row[n] for n in hydrogens] if numbers[chain[0]] == 1 else []
        positions = anti_periplanar(positions, chain, graph, siblings, definitions.numbered(defn, other))
    for partner, opposite in ((first, last), (last, first)):
        fragment = next(f for f in structures.fragments(mol) if partner in f)
        if centre in fragment:
            continue
        rows = [row[n] for n in sorted(fragment)]
        distance = covalent_radii[numbers[row[partner]]] + covalent_radii[numbers[row[centre]]] + GAP
        positions[rows] = place(positions[rows], rows.index(row[partner]), positions[row[centre]], positions[row[opposite]], distance)
    return Atoms(numbers=numbers, positions=positions)


def anti_periplanar(positions: np.ndarray, chain: list[int], graph: set[frozenset[int]], siblings: list[int],
                    product) -> np.ndarray:
    """`positions` turned about the middle bond of `chain` (rows a, b, c, d) until a and d are anti
    (dihedral 180°), with a on whichever of its own place and its `siblings`' places gives the double
    bonds of `product` (the other intermediate, every atom numbered) their E/Z labels."""
    a, b, c, d = chain
    side = sorted(_side(graph, b, c))
    expected = structures.bond_labels(product)
    for other in (a, *siblings):
        trial = positions.copy()
        trial[[a, other]] = trial[[other, a]]
        axis = (trial[c] - trial[b]) / np.linalg.norm(trial[c] - trial[b])
        turn = Rotation.from_rotvec(np.radians(dihedral(trial, a, b, c, d) - 180.0) * axis)
        trial[side] = turn.apply(trial[side] - trial[b]) + trial[b]
        if structures.bond_labels_from_3d(product, trial) == expected:
            return trial
    raise ValueError(f"no anti-periplanar conformer gives the double bonds {expected}")


def dihedral(positions: np.ndarray, a: int, b: int, c: int, d: int) -> float:
    """The a–b–c–d dihedral in degrees, in (−180, 180]."""
    axis = (positions[c] - positions[b]) / np.linalg.norm(positions[c] - positions[b])
    v = positions[a] - positions[b]
    w = positions[d] - positions[c]
    v, w = v - (v @ axis) * axis, w - (w @ axis) * axis
    return float(np.degrees(np.arctan2(np.cross(axis, v) @ w, v @ w)))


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


def _side(graph: set[frozenset[int]], b: int, c: int) -> set[int]:
    """Rows on b's side of the bond b–c."""
    seen, todo = {b}, [b]
    while todo:
        atom = todo.pop()
        for pair in graph:
            if atom in pair:
                (other,) = pair - {atom}
                if other not in seen and {atom, other} != {b, c}:
                    seen.add(other)
                    todo.append(other)
    if c in seen:
        raise ValueError("the anti-periplanar bond is in a ring: rings cannot turn about it")
    return seen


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
