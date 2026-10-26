"""Interpolated segments (animation steps 2 and 8, pipeline stage 7): geodesic bridges
between nearby geometries, such as the last clean IRC point and the minimized end.

Geodesic interpolation (Zhu et al., J. Chem. Phys. 2019) keeps bond lengths and avoids
clashes along the way. Linear interpolation would shorten a rotating O–H halfway through.
Frames made this way are labelled "interpolated" in the lesson.
"""

from __future__ import annotations

import logging

import numpy as np
from ase.data import chemical_symbols
from geodesic_interpolate.geodesic import Geodesic
from geodesic_interpolate.interpolation import redistribute

SPACING = 0.05  # Å: roughly how far the farthest-moving atom travels between images
QUIET = logging.DEBUG  # geodesic-interpolate logs its progress at the level it is given


def bridge(numbers, start: np.ndarray, end: np.ndarray, spacing: float = SPACING) -> np.ndarray:
    """Images from `start` to `end`, both included, placed in the frame of `start`."""
    symbols = [chemical_symbols[n] for n in numbers]
    distance = np.linalg.norm(_superpose(end, start) - start, axis=1).max()
    images = max(3, int(np.ceil(distance / spacing)) + 1)
    raw = redistribute(symbols, np.array([start, end]), images, tol=1e-2)
    path = Geodesic(symbols, raw, 1.7, threshold=3.0, friction=1e-2, log_level=QUIET).smooth(tol=2e-3, max_iter=15, log_level=QUIET)
    placed = np.array([_superpose(image, start, like=path[0]) for image in path])
    placed[0] = start
    return placed


def _superpose(moving: np.ndarray, target: np.ndarray, like: np.ndarray | None = None) -> np.ndarray:
    """Apply to `moving` the rigid motion (Kabsch, unweighted) that best maps `like`, by default
    `moving` itself, onto `target`."""
    like = moving if like is None else like
    a, b = like - like.mean(axis=0), target - target.mean(axis=0)
    u, _, vt = np.linalg.svd(a.T @ b)
    d = np.sign(np.linalg.det(u @ vt))
    rotation = u @ np.diag([1.0, 1.0, d]) @ vt
    return (moving - like.mean(axis=0)) @ rotation + target.mean(axis=0)
