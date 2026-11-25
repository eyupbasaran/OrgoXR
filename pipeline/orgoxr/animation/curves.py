"""The shape of the curved arrows (animation step 11, 04-animation §5).

The client rebuilds each arrow on every frame from the atom positions. Its ends
follow the anchor rules below, and a cubic Bézier joins them, bulging to one
side. That side is chosen here, once, at the TS: of 24 directions, the one whose
curve keeps clearest of the atoms, with a preference for bulging away from the
core and for facing the default view. It is stored in a frame of three atoms,
so the arrow moves with them and never jitters.

Anchors, in Å:

- a lone pair starts 0.6 out from its atom along the bulge direction, which for
  these arrows is perpendicular to the line from the atom to its target. The
  attacking pair really points at the target, but an arrow started there would
  shrink to nothing as the bond forms;
- a bond starts at its midpoint, 0.2 towards the bulge;
- a forming bond ends 45% of the way from its source atom to the target;
- a lone pair being formed ends 0.5 beyond its atom, away from the partner it leaves;
- a bond that gains order ends at its midpoint.
"""

from __future__ import annotations

import numpy as np
from rdkit import Chem

LONE_PAIR_OUT, BOND_OUT, FORMING_AT, FORMED_OUT = 0.6, 0.2, 0.45, 0.5
ROTATIONS, SAMPLES = 24, 24  # bulge directions tried; points along the curve checked
ENDS = 0.2  # the first and last fifth of the curve sit next to their atoms by design, so clearance skips them
CLEARANCE_CAP = 0.4  # Å; clearance beyond this earns nothing more
AWAY, FACING = 0.2, 0.2  # weights of the two preferences against clearance in Å (start values)
OUTWARD = 1.0  # the weight of bulging away from the ring in a cyclic step, where it outweighs clearance
BALL = 0.3  # ball-and-stick radius as a fraction of the van der Waals radius (03-visual-design §1)


def axes(positions: np.ndarray, atoms: list[int]) -> np.ndarray:
    """Rows e1, e2, e3 of the frame of three atoms a, b, c: e1 along a→b, e3 normal to their plane."""
    a, b, c = (positions[i] for i in atoms)
    e1 = _unit(b - a)
    e3 = _unit(np.cross(e1, c - a))
    return np.stack([e1, np.cross(e3, e1), e3])


def frame_atoms(frames: np.ndarray, pair: tuple[int, int], neighbours: dict[int, set[int]], numbers) -> list[int]:
    """The anchor pair plus the neighbour of either atom that stays furthest from their axis over
    all frames, heavy atoms first: hydrogens spin on their rotors and would turn the frame."""
    a, b = pair
    candidates = sorted((neighbours[a] | neighbours[b]) - {a, b})

    def reach(c: int) -> float:
        axis = frames[:, b] - frames[:, a]
        axis /= np.linalg.norm(axis, axis=1, keepdims=True)
        offset = frames[:, c] - frames[:, a]
        return float(np.linalg.norm(offset - (offset * axis).sum(axis=1, keepdims=True) * axis, axis=1).min())

    heavy = [c for c in candidates if numbers[c] > 1]
    pool = heavy if heavy and max(map(reach, heavy)) > 0.5 else candidates
    return [a, b, max(pool, key=reach)]


def ends(positions: np.ndarray, arrow: dict, anchor: tuple[int, int], bulge: np.ndarray):
    """Start and end point of an arrow (sites as rows), from the anchor rules."""
    source, sink = arrow["from"], arrow["to"]
    if "lone_pair" in source:
        start = positions[source["lone_pair"]] + LONE_PAIR_OUT * bulge
    else:
        start = positions[source["bond"]].mean(axis=0) + BOND_OUT * bulge
    if "bond" in sink:
        return start, positions[sink["bond"]].mean(axis=0)
    target = sink.get("atom", sink.get("lone_pair"))
    partner = anchor[0] if anchor[1] == target else anchor[1]
    if "bond" in source and target in source["bond"]:
        return start, positions[target] + FORMED_OUT * _unit(positions[target] - positions[partner])
    return start, positions[partner] + FORMING_AT * (positions[target] - positions[partner])


def control_points(start: np.ndarray, end: np.ndarray, bulge: np.ndarray, from_lone_pair: bool = False) -> np.ndarray:
    """The four Bézier control points: height clamp(0.35 L, 0.3, 1.0) Å along the bulge, and a first
    leg straight out along it when the arrow starts at a lone pair."""
    chord = end - start
    length = float(np.linalg.norm(chord))
    height = float(np.clip(0.35 * length, 0.3, 1.0))
    first = start + 0.4 * length * bulge if from_lone_pair else start + 0.33 * chord + height * bulge
    return np.array([start, first, start + 0.67 * chord + height * bulge, end])


def curve(points: np.ndarray, count: int = SAMPLES) -> np.ndarray:
    t = np.linspace(0.0, 1.0, count)[:, None]
    p0, p1, p2, p3 = points
    return (1 - t) ** 3 * p0 + 3 * (1 - t) ** 2 * t * p1 + 3 * (1 - t) * t ** 2 * p2 + t ** 3 * p3


def bulge(positions: np.ndarray, numbers, arrow: dict, anchor: tuple[int, int], core: list[int],
          viewer: np.ndarray, away: float = AWAY) -> np.ndarray:
    """The bulge direction at one geometry (the TS): the best of ROTATIONS directions around the
    arrow's axis. `viewer` points from the molecule towards the default view's camera. The arrow
    prefers to bulge away from the centroid of `core`, with weight `away`: in a cyclic step `core`
    is the ring of changing bonds and `away` is OUTWARD, so every arrow curves round the outside of
    the ring, as a textbook draws the Diels–Alder arrows."""
    radii = BALL * np.array([Chem.GetPeriodicTable().GetRvdw(int(z)) for z in numbers])
    source = arrow["from"]
    if "lone_pair" in source:  # around the line from the atom to its target, so the pair sits beside it
        atom = source["lone_pair"]
        axis = _unit(positions[anchor[0] if anchor[1] == atom else anchor[1]] - positions[atom])
    else:
        start, end = ends(positions, arrow, anchor, np.zeros(3))
        axis = _unit(end - start)
    reference = viewer - (viewer @ axis) * axis
    first = _unit(reference) if np.linalg.norm(reference) > 1e-6 else _unit(np.cross(axis, [0.0, 0.0, 1.0]))
    second = np.cross(axis, first)
    centre = positions[core].mean(axis=0)
    best, best_score = first, -np.inf
    for angle in np.linspace(0.0, 2 * np.pi, ROTATIONS, endpoint=False):
        direction = np.cos(angle) * first + np.sin(angle) * second
        start, end = ends(positions, arrow, anchor, direction)
        points = curve(control_points(start, end, direction, "lone_pair" in source))
        inner = points[int(ENDS * SAMPLES):SAMPLES - int(ENDS * SAMPLES)]
        clearance = (np.linalg.norm(inner[:, None] - positions[None], axis=2) - radii[None]).min()
        outward = direction @ _unit((start + end) / 2 - centre)
        facing = abs(_unit(np.cross(end - start, direction)) @ viewer)
        score = min(clearance, CLEARANCE_CAP) + away * outward + FACING * facing
        if score > best_score + 1e-12:
            best, best_score = direction, score
    return best


def _unit(v: np.ndarray) -> np.ndarray:
    return v / np.linalg.norm(v)
