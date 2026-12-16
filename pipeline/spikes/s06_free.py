"""Spike S06, continued (16 Dec): what free splats can carry, and how the client's splats hold between keyframes.

`signed` fits the deformation density of a lesson's TS with splats whose places and shapes are free (`orgoxr.splats`), as many
for its positive part as for its negative one, from random places, and prints the relative L1 errors. The points inside the atoms'
balls are left out, as in s06_splats.py.

`between` takes frames half way between the committed splats' keyframes, interpolates the splats as the client does
(client/src/render/cloud.ts) and compares them with the frame's own valence density.

The results are in docs/build/spikes/s06-density.md and docs/build/density-fidelity.md.

    python pipeline/spikes/s06_free.py signed [lesson] [splats]   (in the WSL environment, from the repository root)
    python pipeline/spikes/s06_free.py between [lesson]
"""

import sys
import time

import numpy as np

from orgoxr import definitions, density, package, splats


def lesson(name):
    defn = definitions.load(f"content/reactions/{name}.yaml")
    stored = package.read(f"client/tests/fixtures/{name}")
    step = stored.manifest["steps"][0]
    positions = stored.arrays[step["id"]]["positions"].astype(float)
    elements = [atom["element"] for atom in stored.manifest["atoms"]]
    return step, positions, lambda k: density.solve(elements, positions[k], defn.charge, defn.multiplicity - 1, defn.solvent)


def signed(name="r1-sn2", count=150):
    step, positions, solve = lesson(name)
    solution = solve(step["ts_frame"])
    points = splats.samples(solution.positions)
    points = points[~density.balls(solution.elements, solution.positions, points)]
    values, generator = solution.deformation(points), np.random.default_rng(0)
    for sign in (1, -1):
        part, start = np.maximum(sign * values, 0), time.perf_counter()
        chosen = generator.choice(len(points), int(count), replace=False, p=part / part.sum())
        first = {"weight": np.full(int(count), part.sum() * splats.SPACING ** 3 / int(count)), "centre": points[chosen],
                 "covariance": np.array([0.25 ** 2 * np.eye(3)] * int(count))}
        found = splats.evaluate(splats.fit(first, points, part, 3000), points)
        print(f"{'+-'[sign < 0]}: {count} splats, relative L1 {np.abs(found - part).sum() / part.sum():.3f}, "
              f"{time.perf_counter() - start:.0f} s", flush=True)


def between(name="r1-sn2"):
    step, positions, solve = lesson(name)
    data, arrays = density.read(f"client/tests/fixtures/{name}")
    frames, stored = data["steps"][0]["keyframes"], arrays[step["id"]]["splats"].astype(float)
    owners = np.array(data["steps"][0]["splats"]["atoms"])
    gaps = np.diff(frames)
    ts = frames.index(step["ts_frame"])
    for i in sorted({int(gaps.argmax()), ts, len(gaps) // 2 + 3, len(gaps) - 1}):  # the widest gap, after the TS, and later
        k = (frames[i] + frames[i + 1]) // 2
        u = (k - frames[i]) / gaps[i]
        mixed = splats.unpacked((1 - u) * stored[i] + u * stored[i + 1], positions[k][owners])
        print(f"frame {k}, between {frames[i]} and {frames[i + 1]}: {splats.check(mixed, solve(k))}", flush=True)


if __name__ == "__main__":
    {"signed": signed, "between": between}[sys.argv[1]](*sys.argv[2:])
