"""Where frames sit along a path (animation step 5) and when they play (step 10).

Two coordinates:

- the IRC coordinate s, mass-weighted, which the energy plot and the scrubber show;
- the visual arc length, which spaces the frames. Mass weighting would make
  hydrogen transfers look too fast and bromine too slow, so instead heavy atoms
  and reacting hydrogens count fully and spectator hydrogens a quarter.

Playback time is spread evenly over the frames for now; importance warping and
easing follow in B2.1.
"""

from __future__ import annotations

import numpy as np

SPECTATOR_H_WEIGHT = 0.25  # start value, tuned by eye at the Friday reviews
PATH_SECONDS = 3.5  # the reactive segment at 1× speed (04-animation §3), start value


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


def playback_time(count: int, seconds: float = PATH_SECONDS) -> np.ndarray:
    """Seconds at 1× speed for `count` frames, evenly spaced from 0."""
    return np.linspace(0.0, seconds, count)
