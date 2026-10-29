"""Resampling to evenly spaced frames (animation step 5) and tapered smoothing (step 6).

The path is cut at the TS, and each side gets frames evenly spaced in visual arc
length, so the TS itself is always one of the frames, unchanged. Between the
computed points the positions are interpolated linearly: IRC points are much
denser than the frames (0.1 Å·√amu apart), so the chords stay on the path.

Smoothing then removes integrator noise, and only that. A Savitzky–Golay filter
along the frames fades out towards both ends and the TS, which stay exact. Four
gates keep it honest:

- no atom moves more than 0.03 Å;
- no pair comes more than 0.05 Å closer;
- no frame's energy changes by more than 0.3 kcal/mol;
- the TS stays the highest frame.

When a gate fails, the window is halved. When the smallest window fails too,
the frames stay as they were.
"""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass

import numpy as np
from scipy.signal import savgol_filter

FRAMES = 150
WINDOW, ORDER = 9, 3  # Savitzky–Golay window (frames) and polynomial order
RAMP = 5  # frames over which smoothing fades in after each end and on both sides of the TS
MAX_SHIFT = 0.03  # Å an atom may move
MAX_CLOSER = 0.05  # Å two atoms may come closer than before
MAX_ENERGY = 0.3  # kcal/mol a frame's energy may change
EV_KCAL = 23.060548


@dataclass(frozen=True)
class Smoothed:
    frames: np.ndarray
    window: int  # the window that passed every gate, or 0 when the frames are unchanged
    gates: dict[str, tuple[bool, float]]  # gate -> (passed, value), for the last window tried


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


def taper(count: int, anchors: list[int], ramp: int = RAMP) -> np.ndarray:
    """Smoothing weight per frame: 0 on the anchor frames, rising linearly to 1 over `ramp` frames."""
    distance = np.abs(np.arange(count)[:, None] - np.asarray(anchors)[None]).min(axis=1)
    return np.clip(distance / ramp, 0.0, 1.0)


def tapered(frames: np.ndarray, ts_frame: int, window: int = WINDOW) -> np.ndarray:
    """x + τ(SG(x) − x): Savitzky–Golay along the frames, faded out at both ends and at the TS.
    The filter is linear, so a reactive centre pinned at the origin stays there."""
    weight = taper(len(frames), [0, ts_frame, len(frames) - 1])[:, None, None]
    return frames + weight * (savgol_filter(frames, window, ORDER, axis=0) - frames)


def gates(raw: np.ndarray, smoothed: np.ndarray, raw_energies, energies, ts_frame: int) -> dict[str, tuple[bool, float]]:
    """The four smoothing gates, with the value each one measured; energies in eV."""
    shift = float(np.linalg.norm(smoothed - raw, axis=2).max())
    closer = float((_distances(raw) - _distances(smoothed)).max())
    change = float(np.abs(np.asarray(energies) - np.asarray(raw_energies)).max() * EV_KCAL)
    highest = int(np.argmax(energies))
    return {"shift_A": (shift <= MAX_SHIFT, shift), "closer_A": (closer <= MAX_CLOSER, closer),
            "energy_kcal": (change <= MAX_ENERGY, change), "highest_frame": (highest == ts_frame, highest)}


def smooth(frames: np.ndarray, ts_frame: int, raw_energies, energy: Callable[[np.ndarray], float]) -> Smoothed:
    """Tapered smoothing that passes every gate. `energy(positions)` gives a frame's energy in eV."""
    window, checks = WINDOW, {}
    while window > ORDER:
        candidate = tapered(frames, ts_frame, window)
        checks = gates(frames, candidate, raw_energies, [energy(p) for p in candidate], ts_frame)
        if all(passed for passed, _ in checks.values()):
            return Smoothed(candidate, window, checks)
        window = window // 2 | 1  # 9, then 5
    return Smoothed(frames, 0, checks)


def _distances(frames: np.ndarray) -> np.ndarray:
    return np.linalg.norm(frames[:, :, None] - frames[:, None], axis=-1)
