"""Labels and rigid-body motion (animation steps 3 and 4).

- `relabel` lets equivalent spectator hydrogens (CH₃, CH₂) trade labels so that
  each moves as little as possible between frames. Without it, interpolation
  spins the rotors.
- `align` removes drift and rotation with mass-weighted Kabsch, frame by frame
  outward from the TS. That keeps the IRC's own Eckart frame.
- `pin` then translates every frame so the reactive centre stays still. The
  rotation is never weighted towards the reactive centre: that would fake a spin.
"""

from __future__ import annotations

from collections import Counter
from collections.abc import Iterator

import numpy as np
from scipy.optimize import linear_sum_assignment
from scipy.spatial.transform import Rotation

from ..definitions import Step


def outward(count: int, ts_index: int) -> Iterator[tuple[int, int]]:
    """(frame, neighbour) pairs that walk from the TS to both ends; the neighbour is always done first."""
    for k in range(ts_index + 1, count):
        yield k, k - 1
    for k in range(ts_index - 1, -1, -1):
        yield k, k + 1


def relabel(frames: np.ndarray, groups: list[list[int]], ts_index: int) -> tuple[np.ndarray, np.ndarray]:
    """Reorder each group of interchangeable rows so it moves least from the neighbouring frame.

    Returns the frames and, for each frame, the permutation applied to its rows:
    `new[k] = old[k][perms[k]]`, which per-atom data of frame k must follow too.
    Neighbouring frames must be close, as on an IRC, a scan or a geodesic path.
    """
    frames = frames.copy()
    perms = np.tile(np.arange(frames.shape[1]), (len(frames), 1))
    for k, ref in outward(len(frames), ts_index):
        for group in groups:
            rows = np.asarray(group)
            cost = ((frames[ref, rows][:, None] - frames[k, rows][None]) ** 2).sum(axis=-1)
            _, take = linear_sum_assignment(cost)
            frames[k, rows] = frames[k, rows[take]]
            perms[k, rows] = perms[k, rows[take]]
    return frames, perms


def align(frames: np.ndarray, masses: np.ndarray, ts_index: int) -> np.ndarray:
    """Mass-weighted Kabsch of each frame onto its aligned neighbour, outward from the TS.

    The TS frame keeps its orientation, and every frame keeps its centre of mass."""
    frames = frames.copy()
    weights = masses / masses.sum()
    for k, ref in outward(len(frames), ts_index):
        centre = weights @ frames[ref]
        moving = frames[k] - weights @ frames[k]
        rotation, _ = Rotation.align_vectors(frames[ref] - centre, moving, weights=masses)
        frames[k] = rotation.apply(moving) + centre
    return frames


def onto(frames: np.ndarray, target: np.ndarray, masses: np.ndarray) -> np.ndarray:
    """`frames` moved rigidly, all by the one mass-weighted Kabsch motion that puts the first on `target`."""
    weights = masses / masses.sum()
    centre, own = weights @ target, weights @ frames[0]
    rotation, _ = Rotation.align_vectors(target - centre, frames[0] - own, weights=masses)
    return np.array([rotation.apply(frame - own) + centre for frame in frames])


def held(frames: np.ndarray, masses: np.ndarray, rows: list[int]) -> np.ndarray:
    """Each frame moved rigidly so that its `rows` lie on those of the first frame as well as they can
    (mass-weighted Kabsch): a dihedral scan with the near side held still, the far side turning."""
    weights = masses[rows] / masses[rows].sum()
    target = frames[0, rows] - weights @ frames[0, rows]
    out = frames.copy()
    for k in range(1, len(frames)):
        own = weights @ frames[k, rows]
        rotation, _ = Rotation.align_vectors(target, frames[k, rows] - own, weights=masses[rows])
        out[k] = rotation.apply(frames[k] - own) + weights @ frames[0, rows]
    return out


def pin(frames: np.ndarray, rows: list[int]) -> np.ndarray:
    """Translate every frame so the centroid of `rows` sits at the origin."""
    return frames - frames[:, rows].mean(axis=1, keepdims=True)


def reactive_centre(step: Step, elements: dict[int, str],
                    molecules: tuple[list[set[int]], list[set[int]]] | None = None) -> list[int]:
    """Map numbers whose centroid stays still:

    - heavy atoms in more than one reacting bond (the SN2 carbon);
    - else, given `molecules` (the map numbers of each molecule at the start and at the end of
      the step), the largest group of reacting heavy atoms that share a molecule at both ends,
      when no other group is as large (E2: the two carbons of the new double bond, while the
      base arrives and the bromide leaves);
    - else every heavy atom of the reacting bonds (Diels–Alder: both ends of both new bonds).
    """
    counts = Counter(n for pair in step.forming | step.breaking for n in pair if elements[n] != "H")
    if shared := sorted(n for n, c in counts.items() if c > 1):
        return shared
    if molecules is not None:
        groups: dict[tuple[int, int], list[int]] = {}
        for n in sorted(counts):
            key = tuple(next(k for k, molecule in enumerate(end) if n in molecule) for end in molecules)
            groups.setdefault(key, []).append(n)
        sizes = sorted((len(group) for group in groups.values()), reverse=True)
        if len(sizes) > 1 and sizes[0] > sizes[1]:
            return max(groups.values(), key=len)
    return sorted(counts)
