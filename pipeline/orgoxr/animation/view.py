"""The preferred view of a step (animation step 11, 04-animation §6).

PCA of the core atoms over the step's frames gives three axes. The largest lies
horizontal, with the incoming group on the left, and the view looks along the
smallest, so the motion stays in the image plane. The view then rolls about the
horizontal axis to where the core atoms overlap least on screen, and turns so
that the rest of the molecule sits above the reacting bonds. The client keeps
rotation free: this is only where it starts.

A step with an anti-periplanar hint (E2) has its plane of motion named: the
H–C–C–leaving group plane at the TS faces the viewer, side-on, so the hydrogen
and the leaving group show on opposite sides of the forming π bond. The largest
axis of the core within that plane lies horizontal.
"""

from __future__ import annotations

import numpy as np
from scipy.spatial.transform import Rotation

ROLL_STEP = 5.0  # degrees between the rolls tried


def default_view(frames: np.ndarray, core: list[int], left: list[int], plane: list[int] | None = None,
                 at: int = 0) -> np.ndarray:
    """Quaternion [x, y, z, w] that turns package coordinates into the view frame: +x right,
    +y up, +z towards the viewer. `core`: rows that should not overlap on screen. `left`: rows
    to show on the left in the first frame, the incoming group. `plane`: rows whose plane at
    frame `at` should face the viewer (the anti-periplanar hint at the TS), if any."""
    points = frames[:, core].reshape(-1, 3)
    centre = points.mean(axis=0)
    _, axes = np.linalg.eigh(np.cov((points - centre).T))  # columns, by increasing variance
    smallest, middle, x = axes.T
    if plane:
        z = _normal(frames[at, plane])
        flat = (points - centre) - np.outer((points - centre) @ z, z)
        x = np.linalg.eigh(np.cov(flat.T))[1][:, -1]  # the largest axis within the plane
    if left and (frames[0, left].mean(axis=0) - centre) @ x > 0:
        x = -x
    if not plane:
        rolls = np.radians(np.arange(0.0, 180.0, ROLL_STEP))
        z = max((np.cos(a) * smallest + np.sin(a) * middle for a in rolls),
                key=lambda z: _gap(frames[:, core], x, np.cross(z, x)))
    y = np.cross(z, x)
    if (frames.mean(axis=(0, 1)) - centre) @ y < 0:
        y, z = -y, -z
    return Rotation.from_matrix(np.stack([x, y, z])).as_quat(canonical=True)


def _normal(points: np.ndarray) -> np.ndarray:
    """The unit normal of the plane that fits `points` best."""
    return np.linalg.svd(points - points.mean(axis=0))[2][-1]


def _gap(core_frames: np.ndarray, x: np.ndarray, y: np.ndarray) -> float:
    """The smallest distance between two core atoms on screen, over all frames."""
    screen = core_frames @ np.stack([x, y]).T  # (frames, core, 2)
    i, j = np.triu_indices(core_frames.shape[1], 1)
    return float(np.linalg.norm(screen[:, i] - screen[:, j], axis=-1).min())
