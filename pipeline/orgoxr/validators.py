"""Exercise validators (docs/plan/07-exercise-catalog.md §2): pure functions of the student's answer,
the geometry and an answer key the compiler worked out (`orgoxr.exercises`).

This is the reference. The client's validators (client/src/exercise/validators.ts) are a port, and
both must give the same verdicts on the shared golden vectors in validators/vectors/ (ADR-08). So
nothing here may depend on more than numpy, and every number in a verdict is rounded the same way.

Every validator returns a `Verdict`: whether the answer passes, and the value it measured (an angle
in degrees), or None when it only compares labels.
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np

DIGITS = 3  # a measured value is rounded to this many decimals, in Python and in TypeScript alike


@dataclass(frozen=True)
class Verdict:
    passed: bool
    measured: float | None = None


def angle(u, v) -> float:
    """The angle between the vectors u and v, in degrees, in [0, 180]."""
    u, v = np.asarray(u, float), np.asarray(v, float)
    cos = float(u @ v) / (float(np.linalg.norm(u)) * float(np.linalg.norm(v)))
    return float(np.degrees(np.arccos(min(1.0, max(-1.0, cos)))))


def dihedral_angle(positions, a: int, b: int, c: int, d: int) -> float:
    """The a–b–c–d dihedral in degrees, in (−180, 180], as orgoxr.paths.conformers measures it."""
    p = np.asarray(positions, float)
    axis = (p[c] - p[b]) / np.linalg.norm(p[c] - p[b])
    v, w = p[a] - p[b], p[d] - p[c]
    v, w = v - (v @ axis) * axis, w - (w @ axis) * axis
    return float(np.degrees(np.arctan2(np.cross(axis, v) @ w, v @ w)))


def off(value: float, target: float) -> float:
    """How far the angle `value` is from `target`, the short way round, in degrees, in [0, 180]."""
    return abs((value - target + 180.0) % 360.0 - 180.0)


def cip(answer: str, key: str) -> Verdict:
    """VAL-CIP: the chosen R or S is the label the compiler read from the 3D structure."""
    return Verdict(answer == key)


def choice(answer: str, key: str) -> Verdict:
    """VAL-CHOICE: the chosen option is the answer key."""
    return Verdict(answer == key)


def orient(positions, centre: int, away: int, view, tolerance: float = 25.0) -> Verdict:
    """VAL-ORIENT: the bond from the stereocentre to its lowest-priority neighbour points away from the
    viewer. `view` is the direction the viewer looks in, towards the stereocentre; the angle between it
    and the bond must be at most `tolerance` degrees."""
    p = np.asarray(positions, float)
    measured = round(angle(p[away] - p[centre], view), DIGITS)
    return Verdict(measured <= tolerance, measured)


def dihedral(positions, quad, target: float, tolerance: float, absolute: bool = False) -> Verdict:
    """VAL-DIHEDRAL: the dihedral `quad` (a, b, c, d) lies within `tolerance` degrees of `target`, or, when
    `absolute`, of ±`target` (gauche either way round). The measured value is the dihedral itself, in
    (−180, 180]."""
    measured = round(dihedral_angle(positions, *quad), DIGITS)
    return Verdict(off(abs(measured) if absolute else measured, target) <= tolerance, measured)


def arrow(answer, sets) -> Verdict:
    """VAL-ARROW: the arrows drawn, as moves [source, sink] (["lp", atom] or ["bond", a, b] with a < b), are one
    of the accepted sets, in any order. The measured value is which set: 0 for the canonical (textbook) set, 1 or
    more for an accepted alternative (a cyclic step the other way round); None when it is none of them."""
    def key(moves):
        return sorted((tuple(source), tuple(sink)) for source, sink in moves)
    drawn = key(answer)
    match = next((k for k, moves in enumerate(sets) if key(moves) == drawn), None)
    return Verdict(match is not None, None if match is None else float(match))


def rank(answer, key) -> Verdict:
    """VAL-RANK: the items in the key's order. The measured value is how many sit in their place."""
    placed = sum(a == k for a, k in zip(answer, key))
    return Verdict(list(answer) == list(key), float(placed))


def turn(positions, axis, atoms, degrees: float) -> np.ndarray:
    """`positions` with `atoms` turned rigidly by `degrees` about the axis from atom axis[0] to atom
    axis[1], right-handed: how a conformation exercise sets a dihedral. Not a validator, but the
    client turns atoms the same way, so the golden vectors check it too."""
    p = np.array(positions, float)
    origin = p[axis[0]]
    k = (p[axis[1]] - origin) / np.linalg.norm(p[axis[1]] - origin)
    theta = np.radians(degrees)
    v = p[list(atoms)] - origin
    turned = (v * np.cos(theta) + np.cross(k, v) * np.sin(theta) + np.outer(v @ k, k) * (1 - np.cos(theta)))
    p[list(atoms)] = turned + origin
    return p
