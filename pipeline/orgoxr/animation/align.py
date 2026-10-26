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


def pin(frames: np.ndarray, rows: list[int]) -> np.ndarray:
    """Translate every frame so the centroid of `rows` sits at the origin."""
    return frames - frames[:, rows].mean(axis=1, keepdims=True)


def reactive_centre(step: Step, elements: dict[int, str]) -> list[int]:
    """Map numbers whose centroid stays still: heavy atoms in more than one reacting
    bond (the SN2 carbon), or else every heavy atom of the reacting bonds."""
    counts = Counter(n for pair in step.forming | step.breaking for n in pair if elements[n] != "H")
    return sorted(n for n, c in counts.items() if c > 1) or sorted(counts)
