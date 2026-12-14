"""Exercise validators (docs/plan/07-exercise-catalog.md §2): pure functions of the student's answer,
the geometry and an answer key the compiler worked out (`orgoxr.exercises`).

This is the reference. The client's validators (client/src/exercise/validators.ts) are a port, and
both must give the same verdicts on the shared golden vectors in validators/vectors/ (ADR-08). So
nothing here may depend on more than numpy, and every number in a verdict is rounded the same way.

Every validator returns a `Verdict`: whether the answer passes, and the value it measured (an angle
in degrees, a count of frames or of items), or None when it only compares labels.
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


def ez(answer: str, key: str) -> Verdict:
    """VAL-EZ: the chosen E or Z is the double bond's label, as RDKit reads it from the structure."""
    return Verdict(answer == key)


def profile(answer: int, targets, k: int = 3) -> Verdict:
    """VAL-PROFILE: the frame picked on the energy profile lies within `k` frames of a target (a TS: the step's
    highest point; or the highest point of the whole profile). Frames are counted through the lesson's steps
    in order. The measured value is how many frames the pick is from the nearest target."""
    measured = float(min(abs(answer - target) for target in targets))
    return Verdict(measured <= k, measured)


def approach(positions, nucleophile: int, centre: int, reference: int, low: float, high: float,
             plane=None, normal: float | None = None) -> Verdict:
    """VAL-APPROACH: the nucleophile comes in at an angle Nu–C–reference between `low` and `high` degrees (SN2:
    the leaving group, at least 160°; carbonyl addition: the oxygen, 95–120°, the Bürgi–Dunitz angle). With
    `plane` (three atoms) it must also come in within `normal` degrees of the normal to their plane, from
    either side: onto a face of the carbonyl, not along its plane. The measured value is the Nu–C–reference
    angle."""
    p = np.asarray(positions, float)
    attack = p[nucleophile] - p[centre]
    measured = round(angle(attack, p[reference] - p[centre]), DIGITS)
    passed = low <= measured <= high
    if plane is not None:
        a, b, c = (p[i] for i in plane)
        tilt = angle(attack, np.cross(b - a, c - a))
        passed = passed and min(tilt, 180.0 - tilt) <= normal
    return Verdict(passed, measured)


def axeq(positions, ring, atom: int, substituent: int, answer: str, tolerance: float = 30.0) -> Verdict:
    """VAL-AXEQ: the ring is a chair, and the bond from ring atom `atom` to `substituent` is axial or equatorial,
    as `answer` says. Axial is within `tolerance` degrees of the ring's normal (by Newell's method: the sum of
    the cross products of consecutive atoms about the ring's centre), either way; equatorial is any other. A
    chair has all six ring dihedrals at 30° or more, alternating in sign. The measured value is the angle
    between the bond and the normal, folded into [0, 90]."""
    p = np.asarray(positions, float)
    ring = list(ring)
    centre = p[ring].mean(axis=0)
    around = [p[i] - centre for i in ring]
    normal = sum(np.cross(around[k], around[(k + 1) % len(ring)]) for k in range(len(ring)))
    tilt = angle(p[substituent] - p[atom], normal)
    measured = round(min(tilt, 180.0 - tilt), DIGITS)
    turns = [dihedral_angle(p, *(ring[(k + j) % len(ring)] for j in range(4))) for k in range(len(ring))]
    chair = all(abs(t) >= 30.0 for t in turns) and all(a * b < 0 for a, b in zip(turns, turns[1:] + turns[:1]))
    return Verdict(chair and (measured <= tolerance) == (answer == "axial"), measured)


def rmsd(answer, key, tolerance: float = 0.5) -> Verdict:
    """VAL-RMSD: the molecule the student turned (`answer`, positions) lies on the target (`key`), atom by atom:
    the root-mean-square distance between corresponding atoms, each molecule centred on its own middle (the
    student supplies the turn; the client holds the two apart), is at most `tolerance` Å. The measured value
    is that RMSD."""
    a, b = np.asarray(answer, float), np.asarray(key, float)
    a, b = a - a.mean(axis=0), b - b.mean(axis=0)
    measured = round(float(np.sqrt(((a - b) ** 2).sum(axis=1).mean())), DIGITS)
    return Verdict(measured <= tolerance, measured)


def pose(answer, key, tolerance: float = 20.0) -> Verdict:
    """VAL-POSE: the way the student holds the molecule (`answer`, a quaternion x, y, z, w that takes the molecule's
    frame to the viewer's: x right, y up, z towards the viewer) lies within `tolerance` degrees of the target
    (`key`). The measured value is the angle of the turn between them, in [0, 180]; q and −q are the same turn."""
    a, b = np.asarray(answer, float), np.asarray(key, float)
    cos = abs(float(a @ b)) / (float(np.linalg.norm(a)) * float(np.linalg.norm(b)))
    measured = round(float(np.degrees(2.0 * np.arccos(min(1.0, cos)))), DIGITS)
    return Verdict(measured <= tolerance, measured)


def configuration(positions, centre: int, priorities) -> str:
    """R or S, from the 3D positions and the centre's neighbours in priority order: with the lowest priority
    pointing away, 1 → 2 → 3 runs clockwise for R, which is when the triple product of the bonds to 1, 2 and 3
    is negative. Not a validator, but VAL-CIP reads with it a structure the student changed (EX-S07), so the
    golden vectors check it too."""
    p = np.asarray(positions, float)
    v1, v2, v3 = (p[i] - p[centre] for i in priorities[:3])
    return "R" if float(np.cross(v1, v2) @ v3) < 0 else "S"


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
