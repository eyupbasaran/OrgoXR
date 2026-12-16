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

A cycloaddition (two bonds forming between two molecules, Diels–Alder) is shown
side-on, as a textbook draws it: the larger molecule (the diene) below, the
smaller (the dienophile) above it, and the line between the diene's two reacting
ends horizontal, so both new bonds stand side by side. The dienophile's own
substituents face the viewer: in the endo adduct they sit right over the diene's
π bond, which then faces the viewer too, and in an exo one they point away from
it. The view looks up at the pair by TILT, so the forming bonds show between the
two molecules instead of behind the dienophile. Tried by eye on Diels–Alder
against tilts from 30° below to 45° above, and from the other side.

An addition through a bridge (Br₂ on an alkene) has its double bond in front, across the screen, with the
bridging atom over it and the rest of the molecule behind; the view turns BRIDGE_TURN aside and looks down by
BRIDGE_TILT, so that both faces of the double bond show, and which one each bromine takes.

A conformation step has views of its own. Turning a dihedral a–b–c–d about an
open chain (butane), the view looks along c→b, the Newman projection: b in
front, a straight up, turned NEWMAN_TILT to the side so that c shows beside b.
Turning one in a ring (the chair flip), the ring is seen edge-on from CHAIR_TILT
above its mean plane, as a textbook draws a chair: the substituted atom on the
right, the atom across the ring on the left, and the substituent pointing up at
the start (an axial methyl straight up).
"""

from __future__ import annotations

import numpy as np
from scipy.spatial.transform import Rotation

ROLL_STEP = 5.0  # degrees between the rolls tried
TILT = -15.0  # degrees a cycloaddition's view looks up from side-on (start value, tried by eye)
BRIDGE_TURN = 25.0  # degrees a bridged addition's view turns aside from straight onto the double bond (start value)
BRIDGE_TILT = 12.0  # degrees it looks down (start value)
NEWMAN_TILT = 20.0  # degrees a Newman view turns aside from the bond, so the far carbon shows (start value)
CHAIR_TILT = 20.0  # degrees a ring's view looks down onto its mean plane (start value)


def default_view(frames: np.ndarray, core: list[int], left: list[int], plane: list[int] | None = None,
                 at: int = 0, stack: tuple[list[int], list[int], list[int]] | None = None) -> np.ndarray:
    """Quaternion [x, y, z, w] that turns package coordinates into the view frame: +x right,
    +y up, +z towards the viewer. `core`: rows that should not overlap on screen. `left`: rows
    to show on the left in the first frame, the incoming group. `plane`: rows whose plane at
    frame `at` should face the viewer (the anti-periplanar hint at the TS), if any. `stack`: for
    a cycloaddition, the forming atoms of the larger molecule (a₁, a₂), those of the smaller,
    shown above, and every row of the smaller; then `left` does not apply."""
    if stack:
        return _stacked(frames, stack, at)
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


def bridged(frames: np.ndarray, ends: tuple[int, int], atom: int, rest: list[int]) -> np.ndarray:
    """The view of an addition through a bridge at the first frame: the double bond `ends` across the screen,
    the bridging `atom` above it, and `rest`, the other atoms of the double bond's molecule, behind."""
    first = frames[0]
    middle = (first[ends[0]] + first[ends[1]]) / 2
    x = _unit(first[ends[1]] - first[ends[0]])
    y = first[atom] - middle
    y = _unit(y - (y @ x) * x)
    z = np.cross(x, y)
    if rest and (first[rest].mean(axis=0) - middle) @ z > 0:
        x, z = -x, -z
    turn, tilt = np.radians(BRIDGE_TURN), np.radians(BRIDGE_TILT)
    x, z = np.cos(turn) * x - np.sin(turn) * z, np.cos(turn) * z + np.sin(turn) * x
    z, y = np.cos(tilt) * z + np.sin(tilt) * y, np.cos(tilt) * y - np.sin(tilt) * z
    return Rotation.from_matrix(np.stack([x, y, z])).as_quat(canonical=True)


def newman(frames: np.ndarray, turning: list[int]) -> np.ndarray:
    """The view along the turning dihedral's bond c→b at the first frame, a straight up (see above)."""
    a, b, c, _ = turning
    first = frames[0]
    z = _unit(first[b] - first[c])  # the near atom b faces the viewer
    y = first[a] - first[b]
    y = _unit(y - (y @ z) * z)
    x = np.cross(y, z)
    tilt = np.radians(NEWMAN_TILT)
    z = np.cos(tilt) * z + np.sin(tilt) * x
    return Rotation.from_matrix(np.stack([np.cross(y, z), y, z])).as_quat(canonical=True)


def chair(frames: np.ndarray, ring: list[int], anchor: int, substituent: int | None) -> np.ndarray:
    """A ring seen edge-on from CHAIR_TILT above its mean plane at the first frame, `anchor` (the
    substituted atom) on the right and its `substituent` up (see above)."""
    first = frames[0]
    up = _normal(first[ring])
    if substituent is not None and (first[substituent] - first[anchor]) @ up < 0:
        up = -up
    across = max(ring, key=lambda k: np.linalg.norm(first[k] - first[anchor]))
    x = first[anchor] - first[across]
    x = _unit(x - (x @ up) * up)
    z = np.cross(x, up)
    tilt = np.radians(CHAIR_TILT)
    z = np.cos(tilt) * z + np.sin(tilt) * up
    return Rotation.from_matrix(np.stack([x, np.cross(z, x), z])).as_quat(canonical=True)


def _unit(v: np.ndarray) -> np.ndarray:
    return v / np.linalg.norm(v)


def _stacked(frames: np.ndarray, stack: tuple[list[int], list[int], list[int]], at: int) -> np.ndarray:
    """The cycloaddition view at frame `at`: the smaller molecule above the larger, a₁ → a₂ across the
    screen, the smaller molecule's substituents towards the viewer, looked at from TILT."""
    below, above, smaller = stack
    up = frames[at, above].mean(axis=0) - frames[at, below].mean(axis=0)
    up /= np.linalg.norm(up)
    x = frames[at, below[-1]] - frames[at, below[0]]
    x -= (x @ up) * up
    x /= np.linalg.norm(x)
    side = np.cross(x, up)  # towards the viewer when the view is side-on
    substituents = [k for k in smaller if k not in above]
    if substituents and (frames[at, substituents].mean(axis=0) - frames[at, above].mean(axis=0)) @ side < 0:
        x, side = -x, -side
    tilt = np.radians(TILT)
    z = np.cos(tilt) * side + np.sin(tilt) * up
    return Rotation.from_matrix(np.stack([x, np.cross(z, x), z])).as_quat(canonical=True)


def _normal(points: np.ndarray) -> np.ndarray:
    """The unit normal of the plane that fits `points` best."""
    return np.linalg.svd(points - points.mean(axis=0))[2][-1]


def _gap(core_frames: np.ndarray, x: np.ndarray, y: np.ndarray) -> float:
    """The smallest distance between two core atoms on screen, over all frames."""
    screen = core_frames @ np.stack([x, y]).T  # (frames, core, 2)
    i, j = np.triu_indices(core_frames.shape[1], 1)
    return float(np.linalg.norm(screen[:, i] - screen[:, j], axis=-1).min())
