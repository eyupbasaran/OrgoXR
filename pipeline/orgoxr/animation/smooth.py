"""Resampling to evenly spaced frames (animation step 5). The tapered smoothing of step 6 follows in B2.1.

The path is cut at the TS, and each side gets frames evenly spaced in visual arc
length, so the TS itself is always one of the frames, unchanged. Between the
computed points the positions are interpolated linearly: IRC points are much
denser than the frames (0.1 Å·√amu apart), so the chords stay on the path.
"""

from __future__ import annotations

import numpy as np

FRAMES = 150


def targets(lengths: np.ndarray, ts_index: int, count: int = FRAMES) -> tuple[np.ndarray, int]:
    """`count` arc-length values, evenly spaced on each side of the TS, and the index of the TS among them."""
    total, at_ts = lengths[-1], lengths[ts_index]
    ts_frame = min(max(int(round((count - 1) * at_ts / total)), 1), count - 2)
    values = np.concatenate([np.linspace(0.0, at_ts, ts_frame + 1), np.linspace(at_ts, total, count - ts_frame)[1:]])
    return values, ts_frame


def resample(frames: np.ndarray, lengths: np.ndarray, values: np.ndarray) -> np.ndarray:
    """Positions at arc-length `values`, linear between the neighbouring computed points.
    A value that hits a computed point exactly (the ends, the TS) returns that point unchanged."""
    lower = np.clip(np.searchsorted(lengths, values, side="right") - 1, 0, len(lengths) - 2)
    fraction = ((values - lengths[lower]) / (lengths[lower + 1] - lengths[lower]))[:, None, None]
    return (1 - fraction) * frames[lower] + fraction * frames[lower + 1]
