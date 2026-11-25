"""Approach and departure segments around a step's path (animation step 7), in geometry only.

The relaxed scans run with GFN2-xTB in `paths.segments.pull_apart`. This module decides what they
pull, and turns their points into frames:

- `lines` picks, at one end of a step, the fragments that arrive or leave: every molecule but
  the largest, each pulled straight away from it across the one reacting bond that joins them.
  A molecule that takes no part in the step (a water waiting for a later proton transfer) stays.
  The partner's neighbour most nearly opposite that bond is held as well, so the fragment cannot
  home in or orbit and the rest cannot turn under it (stage 7, finding 1). For SN2 this holds the
  bromine while the hydroxide comes in, and the oxygen while the bromide leaves. After an E2,
  the alcohol and the bromide leave the alkene together. When two reacting bonds join a molecule
  to the rest (Diels–Alder), its line runs between the midpoints of their two ends, both pairs
  are held, and so is one more atom on each side, which keeps both molecules from turning about
  the held pair: the dienophile comes straight down onto the diene, face to face.
- `frames` resamples a scan by visual arc length, superposes the fragment that stays on the
  path's end frame, and keeps the reactive centre where the path has it.
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np
from scipy.spatial.transform import Rotation

from .. import structures
from . import timing

FRAMES = 30  # per segment (04-animation §2, step 7)

Pair = tuple[int, int]


Rows = int | tuple[int, ...]  # one row, or the rows whose midpoint is the end of a line


@dataclass(frozen=True)
class Line:
    """A fragment pulled straight away from the rest, along the line from `fixed` to `moving`."""

    fixed: Rows  # row that stays put: the partner across the reacting bond; two rows for two bonds
    moving: Rows  # row of the fragment's atom in the reacting bond, or its two atoms in two bonds
    fragment: list[int]  # rows that move with it, sorted
    hold: tuple[int, ...]  # rows held in place besides `fixed` and `moving`

    @property
    def held(self) -> tuple[int, ...]:
        """Every row the scan holds in place: the ends of the line and `hold`."""
        return (*rows_of(self.fixed), *rows_of(self.moving), *self.hold)


def point(positions: np.ndarray, rows: Rows) -> np.ndarray:
    """Where an end of a line is: one row's position, or the midpoint of several, over any leading axes."""
    if isinstance(rows, (int, np.integer)):
        return positions[..., rows, :]
    return positions[..., list(rows), :].mean(axis=-2)


def lines(mol, row: dict[int, int], graph: set[frozenset[int]], pairs: list[Pair], frame: np.ndarray) -> list[Line]:
    """The lines for one end of a step: none when that end is a single molecule, else one for each
    molecule but the largest, which stays.

    `mol` is the end's intermediate with every atom map-numbered, `row` maps map numbers to rows,
    `graph` is that intermediate's bond graph in rows, `pairs` are the step's reacting bonds in rows
    (the forming ones at the start, the breaking ones at the end) and `frame` is the path's frame
    at that end."""
    fragments = [sorted(row[n] for n in found) for found in structures.fragments(mol)]
    if len(fragments) == 1:
        return []
    stays = fragments[sorted(range(len(fragments)), key=lambda k: len(fragments[k]))[-1]]
    found = []
    for small in fragments:
        if small is stays:
            continue
        across = [(a, b) for a, b in pairs if (a in small) != (b in small) and (a in stays or b in stays)]
        if not across and not any(a in small or b in small for a, b in pairs):
            continue  # it takes no part in the step (R8's water on the carbonyl oxygen): it stays with the rest
        if len(across) not in (1, 2):
            raise ValueError(f"{len(across)} reacting bonds join a leaving or arriving molecule to the rest: "
                             "only one or two are supported so far")
        ends = [(a, b) if a in small else (b, a) for a, b in sorted(across)]
        if len(ends) == 1:
            ((moving, fixed),) = ends
            neighbours = sorted(n for bond in graph if fixed in bond for n in bond if n != fixed and n in stays)
            hold = (max(neighbours, key=lambda n: _angle(frame, moving, fixed, n)),) if neighbours else ()
            found.append(Line(fixed, moving, small, hold))
            continue
        moving, fixed = tuple(a for a, _ in ends), tuple(b for _, b in ends)
        heavy = {row[atom.GetAtomMapNum()] for atom in mol.GetAtoms() if atom.GetAtomicNum() > 1}
        held = (_furthest(frame, graph, group, side, heavy) for group, side in ((fixed, stays), (moving, small)))
        found.append(Line(fixed, moving, small, tuple(k for k in held if k is not None)))
    return found


def frames(points: np.ndarray, weights: np.ndarray, masses: np.ndarray, rest: list[int], joint: np.ndarray,
           centre: list[int], count: int = FRAMES) -> np.ndarray:
    """`count` + 1 frames evenly spaced in visual arc length along the scan `points`, the atoms in
    `rest` superposed (mass-weighted) on the `joint` frame of the path, and the reactive `centre`
    kept still: at the origin, as along the path, when it stays with the rest; when part of it
    arrives or leaves (Diels–Alder), the part that stays keeps its place in `joint`."""
    lengths = timing.visual_arc_length(points, weights)
    values = np.linspace(0.0, lengths[-1], count + 1)
    lower = np.clip(np.searchsorted(lengths, values, side="right") - 1, 0, len(lengths) - 2)
    fraction = ((values - lengths[lower]) / (lengths[lower + 1] - lengths[lower]))[:, None, None]
    resampled = (1 - fraction) * points[lower] + fraction * points[lower + 1]
    w = masses[rest] / masses[rest].sum()
    target = joint[rest] - w @ joint[rest]
    staying = [k for k in centre if k in rest]
    aligned = []
    for frame in resampled:
        moving = frame - w @ frame[rest]
        turn, _ = Rotation.align_vectors(target, moving[rest], weights=masses[rest])
        placed = turn.apply(moving) + w @ joint[rest]
        if len(staying) == len(centre):
            aligned.append(placed - placed[centre].mean(axis=0))
        elif staying:
            aligned.append(placed - (placed[staying].mean(axis=0) - joint[staying].mean(axis=0)))
        else:
            aligned.append(placed)
    return np.array(aligned)


def arc(frames: np.ndarray, masses: np.ndarray) -> np.ndarray:
    """Cumulative mass-weighted arc length, Å·√amu, 0 at the first frame."""
    squared = (np.diff(frames, axis=0) ** 2).sum(axis=2)
    return np.concatenate([[0.0], np.cumsum(np.sqrt(squared @ masses))])


def off_line(frames: np.ndarray, pulled: Line, joint: np.ndarray) -> float:
    """How far the pulled atom (or midpoint) strays, in Å, from the line through `fixed` and its place in `joint`."""
    axis = point(joint, pulled.moving) - point(joint, pulled.fixed)
    axis = axis / np.linalg.norm(axis)
    offset = point(frames, pulled.moving) - point(frames, pulled.fixed)
    return float(np.linalg.norm(offset - (offset @ axis)[:, None] * axis, axis=1).max(initial=0.0))


def rows_of(rows: Rows) -> tuple[int, ...]:
    """The rows of an end of a line, as a tuple."""
    return (rows,) if isinstance(rows, (int, np.integer)) else tuple(rows)


def _furthest(frame: np.ndarray, graph: set[frozenset[int]], ends: tuple[int, ...], side: list[int],
              heavy: set[int]) -> int | None:
    """Of the neighbours of `ends` within `side`, the one furthest from the axis through `ends`, heavy
    atoms first (a hydrogen would turn with its rotor): held with them, it keeps that molecule from
    turning about the axis. The lowest row wins a tie; None when the ends have no other neighbour."""
    a, b = (frame[k] for k in ends)
    axis = (b - a) / np.linalg.norm(b - a)
    neighbours = sorted({n for bond in graph if bond & set(ends) for n in bond} - set(ends) & set(side))
    neighbours = [n for n in neighbours if n in heavy] or neighbours

    def reach(n: int) -> float:
        offset = frame[n] - a
        return float(np.linalg.norm(offset - (offset @ axis) * axis))

    return max(neighbours, key=reach) if neighbours else None


def _angle(positions: np.ndarray, i: int, j: int, k: int) -> float:
    a, b = positions[i] - positions[j], positions[k] - positions[j]
    return float(np.degrees(np.arccos(np.clip(a @ b / np.linalg.norm(a) / np.linalg.norm(b), -1.0, 1.0))))
