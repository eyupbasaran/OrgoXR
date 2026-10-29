"""Where frames sit along a path (animation step 5) and when they play (step 10).

Two coordinates:

- the IRC coordinate s, mass-weighted, which the energy plot and the scrubber show;
- the visual arc length, which spaces the frames. Mass weighting would make
  hydrogen transfers look too fast and bromine too slow, so instead heavy atoms
  and reacting hydrogens count fully and spectator hydrogens a quarter.

The time map then decides how long each frame stays on screen: longer where the
bonds change fastest, so the region around the TS passes in slow motion, with
easing only where playback starts and stops (04-animation §3).
"""

from __future__ import annotations

import numpy as np
from scipy.ndimage import gaussian_filter1d

SPECTATOR_H_WEIGHT = 0.25  # start value, tuned by eye at the Friday reviews
PATH_SECONDS = 3.5  # the reactive segment at 1× speed (04-animation §3), start value
WARP = 2.0  # the slowest frame lasts up to 1 + WARP = 3 times as long as the fastest
WARP_SIGMA = 8.0  # frames; the warp is Gaussian-smoothed, so the slow-down never starts abruptly
EASE_SECONDS = 0.4  # the speed ramps over this long where playback starts and where it stops, start value


def visual_weights(numbers, spectators: list[int]) -> np.ndarray:
    """Per-row weights: 1, or SPECTATOR_H_WEIGHT for the spectator hydrogen rows."""
    weights = np.ones(len(numbers))
    weights[spectators] = SPECTATOR_H_WEIGHT
    return weights


def visual_arc_length(frames: np.ndarray, weights: np.ndarray) -> np.ndarray:
    """Cumulative weighted RMS displacement in Å, 0 at the first frame."""
    squared = (np.diff(frames, axis=0) ** 2).sum(axis=2)
    steps = np.sqrt(squared @ weights / weights.sum())
    return np.concatenate([[0.0], np.cumsum(steps)])


def irc_coordinate(frames: np.ndarray, masses: np.ndarray, ts_index: int) -> np.ndarray:
    """Mass-weighted arc length s in Å·√amu, 0 at the TS."""
    squared = (np.diff(frames, axis=0) ** 2).sum(axis=2)
    s = np.concatenate([[0.0], np.cumsum(np.sqrt(squared @ masses))])
    return s - s[ts_index]


def time_map(changing_orders: np.ndarray, seconds: float = PATH_SECONDS, ease: float = EASE_SECONDS) -> np.ndarray:
    """Playback time of each frame in seconds at 1× speed, from 0 to `seconds`.

    `changing_orders` holds the Wiberg orders of the bonds that change, one column per bond.
    Going from one frame to the next takes 1 + WARP·r/r_max time units, where r is how far
    those orders move between the two frames, Gaussian-smoothed over the frames. The speed
    then ramps up linearly over `ease` seconds at the start, and down over `ease` at the end.
    """
    change = gaussian_filter1d(np.abs(np.diff(changing_orders, axis=0)).sum(axis=1), WARP_SIGMA, mode="nearest")
    weight = 1 + WARP * change / change.max() if change.max() > 0 else np.ones_like(change)
    progress = np.concatenate([[0.0], np.cumsum(weight)])
    return seconds * _eased(progress / progress[-1], min(ease / seconds, 0.5))


def _eased(progress: np.ndarray, ramp: float) -> np.ndarray:
    """When each fraction of the path is reached, as a fraction of the playing time, if the speed
    rises linearly over the first `ramp` of the time and falls over the last `ramp`. With
    ramp = 0.5 this is the ease-in-out x = 2t², then 1 − 2(1 − t)², of 04-animation §3."""
    if ramp <= 0:
        return progress
    speed = 1 / (1 - ramp)  # the cruising speed that covers the whole path in the whole time
    edge = speed * ramp / 2  # the part of the path covered while speeding up
    early = np.sqrt(2 * ramp * progress / speed)
    late = 1 - np.sqrt(2 * ramp * np.clip(1 - progress, 0, None) / speed)
    return np.where(progress < edge, early, np.where(progress > 1 - edge, late, progress / speed + ramp / 2))
