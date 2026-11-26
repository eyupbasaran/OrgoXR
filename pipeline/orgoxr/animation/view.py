"""The preferred view of a step (animation step 11, 04-animation §6).

PCA of the core atoms over the step's frames gives three axes. The largest lies
horizontal, with the incoming group on the left, and the view looks along the
smallest, so the motion stays in the image plane. The view then rolls about the
horizontal axis to where the core atoms overlap least on screen, and turns so
that the rest of the molecule sits above the reacting bonds. The client keeps
rotation free: this is only where it starts.
"""

from __future__ import annotations

import numpy as np
from scipy.spatial.transform import Rotation

ROLL_STEP = 5.0  # degrees between the rolls tried


def default_view(frames: np.ndarray, core: list[int], left: list[int]) -> np.ndarray:
    """Quaternion [x, y, z, w] that turns package coordinates into the view frame: +x right,
    +y up, +z towards the viewer. `core`: rows that should not overlap on screen. `left`: rows
    to show on the left in the first frame, the incoming group."""
    points = frames[:, core].reshape(-1, 3)
    centre = points.mean(axis=0)
    _, axes = np.linalg.eigh(np.cov((points - centre).T))  # columns, by increasing variance
    smallest, middle, x = axes.T
    if left and (frames[0, left].mean(axis=0) - centre) @ x > 0:
        x = -x
    rolls = np.radians(np.arange(0.0, 180.0, ROLL_STEP))
    z = max((np.cos(a) * smallest + np.sin(a) * middle for a in rolls), key=lambda z: _gap(frames[:, core], x, np.cross(z, x)))
    y = np.cross(z, x)
    if (frames.mean(axis=(0, 1)) - centre) @ y < 0:
        y, z = -y, -z
    return Rotation.from_matrix(np.stack([x, y, z])).as_quat(canonical=True)


def _gap(core_frames: np.ndarray, x: np.ndarray, y: np.ndarray) -> float:
    """The smallest distance between two core atoms on screen, over all frames."""
    screen = core_frames @ np.stack([x, y]).T  # (frames, core, 2)
    i, j = np.triu_indices(core_frames.shape[1], 1)
    return float(np.linalg.norm(screen[:, i] - screen[:, j], axis=-1).min())
