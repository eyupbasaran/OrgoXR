"""The valence density as a sequence of 3D Gaussian splats (objective O4, ADR-05; FR-D01, D02).

A splat is a normalized anisotropic Gaussian with a weight: its weight is the electrons it holds, since the Gaussian's
integral is 1 in closed form. The density of a frame is the sum of its splats, all weights positive.

**Start.** The first keyframe's splats come from the orbitals: each intrinsic bond orbital (IBO) of the valence
orbitals is a bond or a lone pair with two electrons, and its centroid and second moments are known
analytically from the basis functions. Each gives `CHILDREN` splats, one at the centroid and the others one standard
deviation from it along the orbital's longer axes; and each atom gets one narrow splat on its nucleus.
(Proposal §2.1 starts from products of basis functions. Only products of s functions are Gaussians: see
the literature review's density theme.)

**Fit.** Adam on every splat's weight, centre and shape, on the density at the points of a grid around the atoms (`SPACING`),
`BATCH` points at a time. The loss is the generalized Kullback–Leibler divergence Σ f − ρ log f, whose minimum over the
weights conserves the count of electrons by itself.

**In time.** Each later keyframe starts from the one before, every splat moved with the atom nearest it, so splat i is the
same splat all along the step. A splat is stored as an offset from one atom, the one whose motion it follows
best over the step; between keyframes the client moves it with that atom and interpolates its offset, weight and
covariance linearly.

Needs JAX, which the compute environment has for Sella; on the CPU, one thread.
"""

from __future__ import annotations

import os

import numpy as np

CHILDREN = 5  # splats per valence orbital
SHRINK = 0.4  # a child's covariance, as a share of its orbital's
NUCLEUS = (0.2, 0.2)  # the splat on each nucleus, at the start: its standard deviation (Å) and electrons
SPACING = 0.2  # Å between the points fitted
MARGIN = 2.6  # Å of points beyond the outermost atoms
BATCH = 8000  # points per step of the descent
FIRST, NEXT = 1500, 500  # steps of the descent: the first keyframe, and each later one
RATES = {"centre": 0.01, "diagonal": 0.02, "below": 0.03, "weight": 0.02}  # Adam's, at the start
LATER = 0.4  # the rates of the later keyframes, as a share of the first's
WIDEST = 1.2  # Å: no splat spreads farther, or a faint one would wander out past the points fitted, where nothing holds it
FLOOR = 1e-3  # e/Å³, added to both densities, so that the logarithm stays finite far from the atoms


def valence_orbitals(solution) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """The IBOs of `solution`'s valence orbitals: the electrons, the centroid (Å) and the covariance (Å²) of each."""
    from pyscf import lo

    from .density import BOHR

    mol, electrons, centres, covariances = solution.mol, [], [], []
    overlap = mol.intor("int1e_ovlp")
    first, second = mol.intor("int1e_r"), mol.intor("int1e_rr").reshape(3, 3, mol.nao, mol.nao)
    for occupied in solution.coefficients:
        minimal = lo.vec_lowdin(lo.iao.iao(mol, occupied), overlap)
        orbitals = lo.ibo.ibo(mol, occupied[:, solution.core:], iaos=minimal, verbose=0)
        mean = np.einsum("xpq,pi,qi->ix", first, orbitals, orbitals, optimize=True) * BOHR
        square = np.einsum("xypq,pi,qi->ixy", second, orbitals, orbitals, optimize=True) * BOHR ** 2
        electrons += [solution.occupation] * len(mean)
        centres.append(mean)
        covariances.append(square - np.einsum("ix,iy->ixy", mean, mean))
    return np.array(electrons), np.concatenate(centres), np.concatenate(covariances)


def seeds(electrons: np.ndarray, centres: np.ndarray, covariances: np.ndarray, atoms: np.ndarray) -> dict[str, np.ndarray]:
    """The splats the first keyframe starts from: each orbital's children, and one on each nucleus."""
    found = []
    for held, centre, covariance in zip(electrons, centres, covariances):
        spread, axes = np.linalg.eigh(covariance)
        offsets = [np.zeros(3)] + [sign * np.sqrt(spread[k]) * axes[:, k] for k in (2, 1, 0) for sign in (1, -1)]
        found += [(held / CHILDREN, centre + offset, SHRINK * covariance) for offset in offsets[:CHILDREN]]
    found += [(NUCLEUS[1], atom, NUCLEUS[0] ** 2 * np.eye(3)) for atom in atoms]
    weights, places, shapes = zip(*found)
    return {"weight": np.array(weights), "centre": np.array(places), "covariance": np.array(shapes)}


def evaluate(splats: dict[str, np.ndarray], points: np.ndarray, size: int = 20000) -> np.ndarray:
    """The splats' density at `points`, e/Å³."""
    whiten = np.linalg.inv(np.linalg.cholesky(splats["covariance"]))
    height = splats["weight"] * np.einsum("iaa->ia", whiten).prod(1) / (2 * np.pi) ** 1.5
    values = np.empty(len(points))
    for start in range(0, len(points), size):
        offset = points[start:start + size, None] - splats["centre"][None]
        squared = (np.einsum("iab,pib->pia", whiten, offset, optimize=True) ** 2).sum(-1)
        values[start:start + size] = np.exp(-0.5 * squared) @ height
    return values


def samples(atoms: np.ndarray) -> np.ndarray:
    """The points fitted: a grid of SPACING around atoms at `atoms` (Å)."""
    axes = [np.arange(low - MARGIN, high + MARGIN, SPACING) for low, high in zip(atoms.min(0), atoms.max(0))]
    return np.stack(np.meshgrid(*axes, indexing="ij"), -1).reshape(-1, 3)


def one_thread():
    """JAX, held to one thread like every calculation here: it makes a worker for each processor it may run on when it
    starts, so it is started on one."""
    import sys

    if "jax" in sys.modules or not hasattr(os, "sched_setaffinity"):
        import jax
        return jax
    allowed = os.sched_getaffinity(0)
    os.sched_setaffinity(0, {min(allowed)})
    try:
        import jax
        jax.devices()
    finally:  # the workers too, or every process that does this would share the one processor
        for thread in os.listdir("/proc/self/task"):
            os.sched_setaffinity(int(thread), allowed)
    return jax


def fit(splats: dict[str, np.ndarray], points: np.ndarray, values: np.ndarray, steps: int, rate: float = 1.0,
        seed: int = 0) -> dict[str, np.ndarray]:
    """`splats` fitted to the density `values` (e/Å³) at `points` (Å) by `steps` of Adam."""
    jax = one_thread()
    import jax.numpy as jnp

    # the precision matrix as L Lᵀ, with L's diagonal and the weight as logarithms: any values are a splat
    lower = np.linalg.cholesky(np.linalg.inv(splats["covariance"]))
    state = {"centre": splats["centre"], "diagonal": np.log(np.einsum("iaa->ia", lower)),
             "below": np.stack([lower[:, 1, 0], lower[:, 2, 0], lower[:, 2, 1]], 1), "weight": np.log(splats["weight"])}
    state = {name: jnp.asarray(value, jnp.float32) for name, value in state.items()}

    def model(p, x):
        offset = x[:, None, :] - p["centre"][None]
        a, b, c = jnp.exp(p["diagonal"]).T
        u = offset[..., 0] * a + offset[..., 1] * p["below"][:, 0] + offset[..., 2] * p["below"][:, 1]
        v = offset[..., 1] * b + offset[..., 2] * p["below"][:, 2]
        w = offset[..., 2] * c
        height = jnp.exp(p["weight"] + p["diagonal"].sum(1)) / (2 * jnp.pi) ** 1.5
        return (jnp.exp(-0.5 * (u * u + v * v + w * w)) * height).sum(1)

    def loss(p, x, y):
        found = model(p, x)
        return (found - (y + FLOOR) * jnp.log(found + FLOOR)).mean()  # least where the two are equal

    @jax.jit
    def step(p, m, v, i, x, y, scale):
        slope = jax.grad(loss)(p, x, y)
        m = {k: 0.9 * m[k] + 0.1 * slope[k] for k in p}
        v = {k: 0.999 * v[k] + 0.001 * slope[k] ** 2 for k in p}
        p = {k: p[k] - scale * RATES[k] * (m[k] / (1 - 0.9 ** i)) / (jnp.sqrt(v[k] / (1 - 0.999 ** i)) + 1e-12) for k in p}
        return {**p, "diagonal": jnp.maximum(p["diagonal"], -np.log(WIDEST))}, m, v

    generator = np.random.default_rng(seed)
    x, y = np.asarray(points, np.float32), np.asarray(values, np.float32)
    batch = min(BATCH, len(x))
    m = v = {name: jnp.zeros_like(value) for name, value in state.items()}
    order, at = generator.permutation(len(x)), 0
    for i in range(1, steps + 1):
        if at + batch > len(x):
            order, at = generator.permutation(len(x)), 0
        chosen = order[at:at + batch]
        at += batch
        scale = rate * (0.5 * (1 + np.cos(np.pi * i / steps)) + 0.01)
        state, m, v = step(state, m, v, float(i), x[chosen], y[chosen], scale)
    found = {name: np.asarray(value, float) for name, value in state.items()}
    lower = np.zeros((len(found["weight"]), 3, 3))
    for k in range(3):
        lower[:, k, k] = np.exp(found["diagonal"][:, k])
    lower[:, 1, 0], lower[:, 2, 0], lower[:, 2, 1] = found["below"].T
    inverse = np.linalg.inv(lower)
    return {"weight": np.exp(found["weight"]), "centre": found["centre"],
            "covariance": np.einsum("iba,ibc->iac", inverse, inverse)}


def nearest(splats: dict[str, np.ndarray], atoms: np.ndarray) -> np.ndarray:
    return ((splats["centre"][:, None] - atoms[None]) ** 2).sum(-1).argmin(1)


def sequence(solutions, log=lambda line: None) -> list[dict[str, np.ndarray]]:
    """The splats of each of a step's keyframes, fitted one after the other."""
    found = []
    for solution in solutions:
        points = samples(solution.positions)
        values = solution.valence(points)
        if not found:
            splats = fit(seeds(*valence_orbitals(solution), solution.positions), points, values, FIRST)
        else:
            owner = nearest(found[-1], before)
            moved = {**found[-1], "centre": found[-1]["centre"] + (solution.positions - before)[owner]}
            splats = fit(moved, points, values, NEXT, LATER)
        before = solution.positions
        found.append(splats)
        log(check(splats, solution))
    return found


def anchors(found: list[dict[str, np.ndarray]], atoms: list[np.ndarray]) -> np.ndarray:
    """For each splat, the atom whose motion over the keyframes it follows best."""
    offsets = np.array([splats["centre"][:, None] - positions[None] for splats, positions in zip(found, atoms)])
    return (np.diff(offsets, axis=0) ** 2).sum((0, -1)).argmin(1)


def check(splats: dict[str, np.ndarray], solution) -> dict[str, float]:
    """The fit against the density it was fitted to, on points half a step off the ones fitted:

    - `count`: the splats' electrons, Σ weights, with nothing renormalized;
    - `l1`: ∫ |f − ρ| over the valence electrons; `seen`: the same outside the atoms' balls, over the electrons there;
    - `column`: the same for the density summed along a line of sight, which is what the cloud's opacity shows, the mean of
      three views along the axes;
    - `surface`: how far the 0.2 e/Å³ surfaces of the two lie apart (Å), the mean distance to first order.
    """
    from . import density

    points = samples(solution.positions) + SPACING / 2
    values, found = solution.valence(points), evaluate(splats, points)
    volume = SPACING ** 3
    seen = ~density.balls(solution.elements, solution.positions, points)
    sides = [len(np.unique(np.round(points[:, k], 6))) for k in range(3)]
    columns = [(np.abs((found - values).reshape(sides).sum(k)).sum() / values.sum()) for k in range(3)]
    edge = np.abs(values - 0.2) < 0.1
    slope = np.stack([(solution.valence(points[edge] + 0.02 * e) - solution.valence(points[edge] - 0.02 * e)) / 0.04
                      for e in np.eye(3)], 1)
    apart = np.abs(found[edge] - values[edge]) / np.maximum(np.linalg.norm(slope, axis=1), 1e-3)
    return {"count": round(float(splats["weight"].sum()), 3),
            "l1": round(float(np.abs(found - values).sum() * volume / solution.valence_electrons), 4),
            "seen": round(float(np.abs(found - values)[seen].sum() / values[seen].sum()), 4),
            "column": round(float(np.mean(columns)), 4), "surface": round(float(apart.mean()), 4)}


def packed(splats: dict[str, np.ndarray], owners: np.ndarray) -> np.ndarray:
    """One keyframe's splats as density.bin stores them, ten numbers each: the weight (e), the centre's offset from the
    splat's atom at `owners` (Å), and the covariance's xx, yy, zz, xy, xz and yz (Å²)."""
    c = splats["covariance"]
    return np.column_stack([splats["weight"], splats["centre"] - owners, c[:, 0, 0], c[:, 1, 1], c[:, 2, 2],
                            c[:, 0, 1], c[:, 0, 2], c[:, 1, 2]])


def unpacked(numbers: np.ndarray, owners: np.ndarray) -> dict[str, np.ndarray]:
    """The inverse of `packed`."""
    xx, yy, zz, xy, xz, yz = numbers[:, 4:].T.astype(float)
    covariance = np.stack([np.stack([xx, xy, xz], -1), np.stack([xy, yy, yz], -1), np.stack([xz, yz, zz], -1)], -2)
    return {"weight": numbers[:, 0].astype(float), "centre": numbers[:, 1:4] + owners, "covariance": covariance}
