"""Spike S06: can a fixed set of isotropic splats carry the deformation density? Not well enough.

Fits the deformation density of three SN2 frames (the first, the TS and the last) with fixed isotropic
Gaussians tied to the atoms (one on each nucleus, twelve lobes around it, three along each bond), weights
by non-negative least squares, separately for Δρ+ and Δρ−, and prints the relative L1 errors. The field is
`orgoxr.density`'s. The results are in docs/build/spikes/s06-density.md.

    python pipeline/spikes/s06_splats.py [lesson]   (in the WSL environment, from the repository root)
"""

import sys
import time

import numpy as np
from scipy.optimize import nnls

from orgoxr import definitions, density, package

ICOSAHEDRON = None
COVALENT = {"H": 0.31, "C": 0.76, "N": 0.71, "O": 0.66, "B": 0.84, "Cl": 1.02, "Br": 1.20, "S": 1.05}
LOBE = {"H": 0.35}
SIGMA_NUCLEUS, SIGMA_LOBE, SIGMA_BOND = 0.25, 0.3, 0.3  # Å
ALONG = (0.3, 0.5, 0.7)


def icosahedron():
    phi = (1 + 5 ** 0.5) / 2
    points = [(0, a, b * phi) for a in (-1, 1) for b in (-1, 1)]
    points += [(a, b * phi, 0) for a in (-1, 1) for b in (-1, 1)]
    points += [(b * phi, 0, a) for a in (-1, 1) for b in (-1, 1)]
    vertices = np.array(points, float)
    return vertices / np.linalg.norm(vertices, axis=1, keepdims=True)


def splats(elements, frames):
    centres, sigma = [], []
    for i, element in enumerate(elements):
        centres.append((i, i, 0.0, np.zeros(3)))
        sigma.append(SIGMA_NUCLEUS)
        for direction in icosahedron() * LOBE.get(element, 0.55):
            centres.append((i, i, 0.0, direction))
            sigma.append(SIGMA_LOBE)
    pairs = {(i, j) for positions in frames for i in range(len(elements)) for j in range(i + 1, len(elements))
             if np.linalg.norm(positions[i] - positions[j]) < 1.3 * (COVALENT[elements[i]] + COVALENT[elements[j]])}
    for i, j in sorted(pairs):
        for t in ALONG:
            centres.append((i, j, t, np.zeros(3)))
            sigma.append(SIGMA_BOND)
    return centres, np.array(sigma)


def placed(centres, positions):
    return np.array([positions[i] * (1 - t) + positions[j] * t + offset for i, j, t, offset in centres])


def gaussians(points, centres, sigma):
    squared = (points ** 2).sum(1)[:, None] + (centres ** 2).sum(1)[None, :] - 2 * points @ centres.T
    return np.exp(-np.maximum(squared, 0) / (2 * sigma ** 2)) / (2 * np.pi * sigma ** 2) ** 1.5


def main(name="r1-sn2"):
    defn = definitions.load(f"content/reactions/{name}.yaml")
    stored = package.read(f"client/tests/fixtures/{name}")
    elements = [atom["element"] for atom in stored.manifest["atoms"]]
    step = stored.manifest["steps"][0]
    positions = stored.arrays[step["id"]]["positions"].astype(float)
    frames = [0, step["ts_frame"], len(positions) - 1]
    centres, sigma = splats(elements, [positions[k] for k in frames])
    print(f"{len(sigma)} splats")
    for k in frames:
        start = time.perf_counter()
        radii = np.array([density.BALL * density.VAN_DER_WAALS[e] for e in elements])
        low, high = positions[k].min(0) - 2.5, positions[k].max(0) + 2.5
        axes = [np.arange(a, b + 1e-9, 0.3) for a, b in zip(low, high)]
        points = np.stack(np.meshgrid(*axes, indexing="ij"), -1).reshape(-1, 3)
        points = points[~(np.linalg.norm(points[:, None] - positions[k][None], axis=-1) < radii).any(1)]
        values = density.solve(elements, positions[k], defn.charge, defn.multiplicity - 1, defn.solvent).deformation(points)
        design = gaussians(points, placed(centres, positions[k]), sigma)
        errors = []
        for part in (np.maximum(values, 0), np.maximum(-values, 0)):
            weights, _ = nnls(design, part, maxiter=50 * design.shape[1])
            errors.append(np.abs(design @ weights - part).sum() / part.sum())
        print(f"frame {k}: {len(points)} points, relative L1 + {errors[0]:.3f}, - {errors[1]:.3f}, "
              f"{time.perf_counter() - start:.0f} s", flush=True)


if __name__ == "__main__":
    main(*sys.argv[1:])
