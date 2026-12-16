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
SEGMENT_SECONDS = (0.6, 2.5)  # an approach or a departure lasts at least and at most this long
GLIDE_SECONDS = 2.5  # how long a summary step's ion takes to swing round to where it attacks from
GLIDE_EASE = 0.5  # ... over the last half of its way it slows to the pace of the attack
MAX_LAG = 1.4  # at a join, the path's fastest atom moves at most this many times faster than a segment's lead atom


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


def time_map(changing_orders: np.ndarray, seconds: float = PATH_SECONDS, ease: float = EASE_SECONDS,
             frames: np.ndarray | None = None, path: tuple[int, int] | None = None, glide: bool = False) -> np.ndarray:
    """Playback time of each frame in seconds at 1× speed, from 0.

    `changing_orders` holds the Wiberg orders of the bonds that change, one column per bond.
    Along the path, going from one frame to the next takes 1 + WARP·r/r_max time units, where r is
    how far those orders move between the two frames, Gaussian-smoothed; the path takes `seconds`.
    `path`, its first and last frame, leaves room for an approach before it and a departure after
    it, whose `frames` (positions) play at the pace the path has where they meet it: the atom that
    moves most in a segment keeps its speed across the join. The speed then ramps up linearly over
    `ease` seconds at the very start, and down over `ease` at the very end. With `glide` (a summary step,
    whose approach is an ion's long way round the molecule) the approach instead takes GLIDE_SECONDS and
    slows down to the path's pace as it arrives.
    """
    first, last = path if path is not None else (0, len(changing_orders) - 1)
    inner = changing_orders[first:last + 1]
    change = gaussian_filter1d(np.abs(np.diff(inner, axis=0)).sum(axis=1), WARP_SIGMA, mode="nearest")
    weight = 1 + WARP * change / change.max() if change.max() > 0 else np.ones_like(change)
    steps = seconds * weight / weight.sum()
    if first > 0:
        arrive = _gliding if glide else _paced
        steps = np.concatenate([arrive(frames[:first + 1], frames[first:first + 2], steps[0]), steps])
    if last < len(changing_orders) - 1:
        steps = np.concatenate([steps, _paced(frames[last:], frames[last - 1:last + 1], steps[-1])])
    time = np.concatenate([[0.0], np.cumsum(steps)])
    return time[-1] * _eased(time / time[-1], min(ease / time[-1], 0.5))


def _paced(segment: np.ndarray, join: np.ndarray, join_seconds: float) -> np.ndarray:
    """Seconds for each step of `segment`, so that its most-moving atom keeps the speed it has over
    `join`, the path's step next to the segment (`join_seconds` long). When another atom moves more
    than MAX_LAG times faster over that step (R7a: the methoxide's methyl turns as the path starts),
    the segment speeds up until it does not, so the pace still carries across the join. The segment
    lasts between the two SEGMENT_SECONDS, whatever the speed."""
    moves = np.linalg.norm(np.diff(segment, axis=0), axis=2)  # (steps, atoms)
    lead = int(np.argmax(moves.sum(axis=0)))
    fastest = np.linalg.norm(join[1] - join[0], axis=1).max()
    speed = max(np.linalg.norm(join[1, lead] - join[0, lead]), fastest / MAX_LAG) / join_seconds
    steps = moves[:, lead] / max(speed, 1e-9)
    shortest, longest = SEGMENT_SECONDS
    return steps * min(max(steps.sum(), shortest), longest) / steps.sum()


def _gliding(segment: np.ndarray, join: np.ndarray, join_seconds: float) -> np.ndarray:
    """Seconds for each step of `segment`, GLIDE_SECONDS in all: its most-moving atom cruises, then slows
    over the last GLIDE_EASE of its way to the speed of the fastest atom over `join`."""
    moves = np.linalg.norm(np.diff(segment, axis=0), axis=2)
    lead = int(np.argmax(moves.sum(axis=0)))
    way = np.cumsum(moves[:, lead]) / moves[:, lead].sum()
    arrival = np.linalg.norm(join[1] - join[0], axis=1).max() / join_seconds
    u = np.clip((1 - way) / GLIDE_EASE, 0.0, 1.0)
    share = u * u * (3 - 2 * u)  # 1 while cruising, 0 on arrival

    def seconds(cruise: float) -> np.ndarray:
        return moves[:, lead] / (arrival + (cruise - arrival) * share)

    low, high = arrival, max(arrival, moves[:, lead].sum() / GLIDE_SECONDS) * 100
    for _ in range(60):  # the cruising speed that makes it GLIDE_SECONDS long; no faster than it arrives when that is long enough
        middle = (low + high) / 2
        low, high = (middle, high) if seconds(middle).sum() > GLIDE_SECONDS else (low, middle)
    return seconds(high)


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
