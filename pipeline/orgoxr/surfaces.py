"""Isosurfaces of a density field as triangle meshes, for the client to draw as they are (orgoxr.density).

`surface` makes the mesh f = level of a field it can evaluate anywhere, in three stages:

1. **Surface nets** on the field's values on a cubic grid: one vertex in each cell that the surface crosses, at the mean
   of the crossings on the cell's edges, and a quadrilateral across each grid edge that the surface crosses, joining the
   four cells around it. The mesh is closed unless it runs off the grid, and has none of marching cubes' slivers.
2. **Projection**: each vertex moves along the field's gradient onto the surface itself (Newton's method, twice), by at most
   half a cell. What the grid's coarseness bent is straightened.
3. **Normals** from the field's gradient there, rather than from the triangles, so the shading is smooth.

Doing this here rather than in the client (which ran marching cubes on the grids until 16 Dec) makes the surfaces smoother
and leaves the headset nothing to compute.
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np

STEP = 0.01  # Å, for the gradient
ROUNDS = 2  # Newton steps


@dataclass(frozen=True)
class Mesh:
    vertices: np.ndarray  # [V, 3], Å
    normals: np.ndarray  # [V, 3], unit vectors out of the region where the field is above the level
    triangles: np.ndarray  # [T, 3], vertex indices, anticlockwise seen from outside


EMPTY = Mesh(np.empty((0, 3)), np.empty((0, 3)), np.empty((0, 3), int))


def nets(values: np.ndarray, level: float) -> tuple[np.ndarray, np.ndarray]:
    """The surface net of `values` [x, y, z] at `level`: vertices in grid units, and triangles, anticlockwise seen from
    where the values are below the level."""
    f = values - level
    inside = f > 0
    total, crossed = np.zeros((*np.array(f.shape) - 1, 3)), np.zeros(np.array(f.shape) - 1, int)
    edges = []  # per axis, the lower ends of the grid edges that the surface crosses, and whether that end is inside
    for axis in range(3):
        low = tuple(slice(None, -1) if k == axis else slice(None) for k in range(3))
        high = tuple(slice(1, None) if k == axis else slice(None) for k in range(3))
        at = np.argwhere(inside[low] != inside[high])
        a, b = f[low][tuple(at.T)], f[high][tuple(at.T)]
        points = at.astype(float)
        points[:, axis] += a / (a - b)
        edges.append((at, a > 0))
        across = [k for k in range(3) if k != axis]
        for i in (0, 1):  # the four cells around the edge
            for j in (0, 1):
                cell = at.copy()
                cell[:, across[0]] -= i
                cell[:, across[1]] -= j
                here = ((cell >= 0) & (cell < np.array(crossed.shape))).all(1)
                np.add.at(total, tuple(cell[here].T), points[here])
                np.add.at(crossed, tuple(cell[here].T), 1)
    cells = crossed > 0
    number = np.full(crossed.shape, -1)
    number[cells] = np.arange(cells.sum())
    vertices = total[cells] / crossed[cells][:, None]
    triangles = []
    for axis, (at, upward) in enumerate(edges):
        u, v = (axis + 1) % 3, (axis + 2) % 3  # a right-handed pair across the edge
        ring = []
        for du, dv in ((1, 1), (0, 1), (0, 0), (1, 0)):  # anticlockwise about +axis
            cell = at.copy()
            cell[:, u] -= du
            cell[:, v] -= dv
            here = ((cell >= 0) & (cell < np.array(crossed.shape))).all(1)
            found = np.full(len(at), -1)
            found[here] = number[tuple(cell[here].T)]
            ring.append(found)
        quads = np.stack(ring, 1)
        quads[~upward] = quads[~upward][:, ::-1]  # outside is along +axis where the lower end is inside
        quads = quads[(quads >= 0).all(1)]
        # each split along its shorter diagonal
        corner = vertices[quads]
        first = np.linalg.norm(corner[:, 0] - corner[:, 2], axis=1) <= np.linalg.norm(corner[:, 1] - corner[:, 3], axis=1)
        triangles += [quads[first][:, [0, 1, 2]], quads[first][:, [0, 2, 3]], quads[~first][:, [1, 2, 3]], quads[~first][:, [1, 3, 0]]]
    return vertices, np.concatenate(triangles)


def gradient(field, points: np.ndarray) -> np.ndarray:
    """The field's gradient at `points`, by central differences."""
    around = np.concatenate([points + sign * STEP * axis for axis in np.eye(3) for sign in (1, -1)])
    values = field(around).reshape(6, -1)
    return np.stack([values[0] - values[1], values[2] - values[3], values[4] - values[5]], 1) / (2 * STEP)


def surface(field, values: np.ndarray, corner: np.ndarray, spacing: float, level: float) -> Mesh:
    """The mesh on which `field` (a function of points, Å) is `level`, from its `values` [x, y, z] on the cubic grid at
    `corner` with `spacing` (Å)."""
    if not (values > level).any():
        return EMPTY
    vertices, triangles = nets(values, level)
    if not len(triangles):
        return EMPTY
    vertices = vertices * spacing + corner
    for _ in range(ROUNDS):
        slope = gradient(field, vertices)
        move = -(field(vertices) - level)[:, None] * slope / np.maximum((slope ** 2).sum(1), 1e-6)[:, None]
        far = np.linalg.norm(move, axis=1, keepdims=True)
        vertices = vertices + move * np.minimum(1, spacing / 2 / np.maximum(far, 1e-9))
    slope = gradient(field, vertices)
    normals = -slope / np.maximum(np.linalg.norm(slope, axis=1), 1e-9)[:, None]
    return Mesh(vertices, normals, triangles)


def without(mesh: Mesh, hidden: np.ndarray) -> Mesh:
    """The mesh without its separate pieces whose vertices are all `hidden`."""
    from scipy.sparse import coo_matrix
    from scipy.sparse.csgraph import connected_components

    if not len(mesh.triangles):
        return mesh
    count = len(mesh.vertices)
    links = np.concatenate([mesh.triangles[:, [0, 1]], mesh.triangles[:, [1, 2]]])
    _, piece = connected_components(coo_matrix((np.ones(len(links)), links.T), (count, count)), directed=False)
    shown = np.zeros(piece.max() + 1, bool)
    shown[piece[~hidden]] = True
    used = np.zeros(count, bool)
    used[mesh.triangles[shown[piece[mesh.triangles[:, 0]]]]] = True  # and without vertices that no triangle uses
    if not used.any():
        return EMPTY
    number = np.cumsum(used) - 1
    return Mesh(mesh.vertices[used], mesh.normals[used], number[mesh.triangles[used[mesh.triangles].all(1)]])


def distance(field, mesh: Mesh, level: float) -> tuple[float, float]:
    """How far the mesh lies from the field's own surface (Å), at the middles of its triangles, where it is farthest: the
    mean, and the 95th percentile. To first order, |f − level| / |∇f|."""
    if not len(mesh.triangles):
        return 0.0, 0.0
    middles = mesh.vertices[mesh.triangles].mean(1)
    slope = np.maximum(np.linalg.norm(gradient(field, middles), axis=1), 1e-3)
    off = np.abs(field(middles) - level) / slope
    return float(off.mean()), float(np.percentile(off, 95))
