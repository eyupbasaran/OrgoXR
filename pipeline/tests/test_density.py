"""The density step's fields, grid, keyframes and encoding (orgoxr.density) and its splats (orgoxr.splats). The single
points need PySCF and the fit needs JAX, and their tests run only where those are installed."""

import json
from pathlib import Path

import numpy as np
import pytest

from orgoxr import density, package, splats, surfaces

ROOT = Path(__file__).resolve().parents[2]
FIXTURES = ROOT / "client" / "tests" / "fixtures"
WATER = ("O", "H", "H"), np.array([[0.0, 0.0, 0.117], [0.0, 0.757, -0.470], [0.0, -0.757, -0.470]])


def test_the_grid_is_a_cube_around_the_atoms():
    positions = np.array([[0.0, 0.0, 0.0], [3.0, 1.0, 0.5]])
    corner, spacing = density.cube(positions)
    edge = spacing * (density.POINTS - 1)
    assert edge == pytest.approx(3.0 + 2 * density.MARGIN)
    assert np.all(corner <= positions.min(0) - density.MARGIN + 1e-9)
    assert np.all(corner + edge >= positions.max(0) + density.MARGIN - 1e-9)
    points = density.points_of(corner, spacing)
    assert len(points) == density.POINTS ** 3
    assert np.allclose(points[0], corner) and np.allclose(points[-1], corner + edge)
    assert np.allclose(points.reshape(*[density.POINTS] * 3, 3)[1, 2, 3], corner + spacing * np.array([1, 2, 3]))


def test_keyframes_cover_the_path_the_ts_and_both_ends():
    step = package.read(FIXTURES / "r1-sn2").manifest["steps"][0]
    frames = density.keyframes(step)
    path = next(s for s in step["segments"] if s["kind"] == "path")
    assert frames[0] == 0 and frames[-1] == step["frames"]["count"] - 1
    assert path["start"] in frames and path["end"] in frames and step["ts_frame"] in frames
    assert frames == sorted(set(frames))
    assert len([f for f in frames if path["start"] <= f <= path["end"]]) >= density.KEYFRAMES - 1


def blob(points: np.ndarray, centre, height: float) -> np.ndarray:
    return height * np.exp(-((points - np.array(centre)) ** 2).sum(1) / 0.5)


def test_a_surface_is_closed_on_the_field_and_faces_out():
    """The 0.1 surface of a Gaussian blob: a sphere whose radius is known."""
    field = lambda at: blob(at, (0.1, 0, 0), 0.8)  # noqa: E731
    axis = np.linspace(-2, 2, 24)
    points = np.stack(np.meshgrid(axis, axis, axis, indexing="ij"), -1)
    mesh = surfaces.surface(field, field(points.reshape(-1, 3)).reshape(24, 24, 24), points[0, 0, 0], axis[1] - axis[0], 0.1)
    out = mesh.vertices - np.array([0.1, 0, 0])
    radius = np.sqrt(0.5 * np.log(8))
    assert np.allclose(np.linalg.norm(out, axis=1), radius, atol=2e-3)
    assert np.allclose(mesh.normals, out / radius, atol=0.01)
    a, b, c = (mesh.vertices[mesh.triangles[:, k]] for k in range(3))
    assert (np.einsum("ta,ta->t", np.cross(b - a, c - a), a + b + c - 3 * np.array([0.1, 0, 0])) > 0).all()
    edges = np.sort(np.concatenate([mesh.triangles[:, [0, 1]], mesh.triangles[:, [1, 2]], mesh.triangles[:, [2, 0]]]), axis=1)
    assert (np.unique(edges, axis=0, return_counts=True)[1] == 2).all()  # every edge joins two triangles: no holes
    mean, most = surfaces.distance(field, mesh, 0.1)
    assert mean < 0.01 and most < 0.015
    assert not len(surfaces.surface(field, np.zeros((24, 24, 24)), points[0, 0, 0], 0.1, 0.1).vertices)


def test_pieces_inside_the_balls_are_left_out():
    elements, positions = ("C", "C"), np.array([[0.0, 0.0, 0.0], [3.0, 0.0, 0.0]])
    corner, spacing = density.cube(positions)
    # a gain that reaches out of the first ball, a loss hidden inside the second
    field = lambda at: blob(at, (0, 0, 0), 0.8) - 2.0 * (((at - positions[1]) ** 2).sum(1) < 0.3 ** 2)  # noqa: E731
    (gain, loss), _ = density.meshes(field, field(density.points_of(corner, spacing)), corner, spacing, 0.1, elements, positions)
    assert len(gain.triangles) > 100 and not len(loss.triangles)
    kept = density.quantized(gain, corner, spacing * (density.POINTS - 1), positions)
    back = kept["places"][:, :3] / 65535 * spacing * (density.POINTS - 1) + corner
    assert np.abs(back - gain.vertices).max() < 1e-4
    assert (kept["atoms"][:, 0] == 0).all() and (kept["places"][:, 3] >= 32767).all()  # the first atom is the nearer


def test_meshes_are_joined_and_told_apart_by_their_parts():
    def part(count: int) -> dict:
        return {"places": np.full((count, 4), count, np.uint16), "normals": np.zeros((count, 4), np.int8),
                "atoms": np.zeros((count, 4), np.uint8), "indices": np.zeros((2 * count, 3), np.uint16)}
    written = []
    joined = density.joined([part(0), part(3), part(5)], lambda array, kind: written.append((array, kind)) or len(written))
    assert joined["parts"] == [[0, 0, 0, 0], [0, 3, 0, 18], [3, 5, 18, 30]]
    places, kind = written[0]
    assert kind == "u16" and places[:3].max() == 3 and (places[3:] == 5).all()


def test_a_turned_group_is_seen_as_turned_and_a_lone_atom_as_still():
    start = np.array([[0.0, 0, 0], [1, 0, 0], [0, 1, 0], [0, 0, 1], [5, 5, 5]])
    quarter = np.array([[0.0, -1, 0], [1, 0, 0], [0, 0, 1]])
    now = start @ quarter.T + np.array([1.0, 2, 3])
    found = density.turns(start, now, [(0, 1), (0, 2), (0, 3)])
    assert np.allclose(found[0], quarter, atol=2e-3)
    assert np.allclose(found[4], np.eye(3))
    assert np.allclose(np.linalg.det(found), 1)


def test_a_centre_that_inverts_is_not_turned_over():
    """SN2's carbon: its three groups pass through one plane, as an umbrella does, and it must not seem to flip."""
    angles = np.radians([0, 120, 240])
    groups = lambda z: np.column_stack([np.cos(angles), np.sin(angles), np.full(3, z)])  # noqa: E731
    start, now = np.vstack([[0, 0, 0], groups(0.35)]), np.vstack([[0, 0, 0], groups(-0.35)])
    turn = density.turns(start, now, [(0, 1), (0, 2), (0, 3)])[0]
    assert np.allclose(turn, np.eye(3), atol=1e-6)


def test_splats_are_normalized_and_packed_without_loss():
    centre, covariance = np.array([[0.3, -0.2, 0.1]]), np.array([[[0.30, 0.10, 0.00], [0.10, 0.20, 0.05], [0.00, 0.05, 0.25]]])
    splat = {"weight": np.array([1.7]), "centre": centre, "covariance": covariance}
    axis = np.arange(-4, 4, 0.1)
    points = np.stack(np.meshgrid(axis, axis, axis, indexing="ij"), -1).reshape(-1, 3)
    values = splats.evaluate(splat, points)
    assert values.sum() * 0.1 ** 3 == pytest.approx(1.7, abs=1e-3)
    offset = points - centre
    second = np.einsum("p,pa,pb->ab", values, offset, offset) * 0.1 ** 3 / 1.7
    assert np.allclose(second, covariance[0], atol=1e-3)
    owner = np.array([[1.0, 1, 1]])
    back = splats.unpacked(splats.packed(splat, owner), owner)
    for name in splat:
        assert np.allclose(back[name], splat[name])


def test_a_splat_belongs_to_the_atom_it_moves_with():
    atoms = [np.array([[0.0, 0, 0], [3.0 - k, 0, 0]]) for k in range(3)]  # the second atom comes in
    frames = [{"centre": np.array([[0.5, 0, 0], [2.5 - k, 0.2, 0]])} for k in range(3)]
    assert splats.anchors(frames, atoms).tolist() == [0, 1]


def test_the_fit_finds_a_density_made_of_splats():
    pytest.importorskip("jax")
    truth = {"weight": np.array([2.0, 1.0]), "centre": np.array([[0.0, 0, 0], [1.2, 0, 0]]),
             "covariance": np.array([np.diag([0.2, 0.1, 0.1]), np.diag([0.1, 0.2, 0.2])])}
    points = splats.samples(truth["centre"])
    values = splats.evaluate(truth, points)
    start = {"weight": np.array([1.5, 1.5]), "centre": truth["centre"] + 0.1,
             "covariance": np.array([0.15 * np.eye(3)] * 2)}
    found = splats.fit(start, points, values, 800)
    assert found["weight"].sum() == pytest.approx(3.0, abs=0.01)
    assert np.abs(splats.evaluate(found, points) - values).sum() / values.sum() < 0.02


def test_the_fields_of_water_add_up():
    pytest.importorskip("pyscf")
    elements, positions = WATER
    solution = density.solve(elements, positions, 0, 0)
    assert solution.valence_electrons == 8
    corner, spacing = density.cube(positions)
    points = density.points_of(corner, spacing)
    deformation = solution.deformation(points)
    assert abs(deformation.sum() * spacing ** 3) < 0.05  # bonding moves electrons, it makes none
    shares = sum(solution.share(i, points) for i in range(3))
    assert np.allclose(shares, deformation, atol=1e-6)
    # carried along with atoms that only move and turn together, the density has not changed
    quarter = np.array([[0.0, -1, 0], [1, 0, 0], [0, 0, 1]])
    now = positions @ quarter.T + np.array([0.4, 0.0, 0.0])
    moved = density.carried(solution, now, [(0, 1), (0, 2)], points @ quarter.T + np.array([0.4, 0.0, 0.0]))
    assert np.abs(moved - deformation).max() < 0.01
    electrons, centres, covariances = splats.valence_orbitals(solution)
    assert electrons.tolist() == [2.0] * 4  # two bonds and two lone pairs
    assert all(np.linalg.eigvalsh(c).min() > 0 for c in covariances)


@pytest.mark.parametrize("name", ["r1-sn2", "r6-diels-alder"])
def test_the_committed_density_is_sound(name):
    folder = FIXTURES / name
    assert density.validate(folder) == []
    data, arrays = density.read(folder)
    for step in data["steps"]:
        checks, found = step["checks"], arrays[step["id"]]
        (_, first, _, _), (_, after, _, _), *_, last = step["change"]["parts"]
        assert first == after == 0 and last[1] > 100  # nothing has changed at the start
        for field in density.ISOVALUES:
            normals = found[field]["normals"][:, :3] / 127
            assert np.allclose(np.linalg.norm(normals, axis=1), 1, atol=0.02)
        assert all(0.5 < moved < 20 for moved in checks["deformation"]["moved"])  # electrons that bonding moves
        assert all(abs(net) < 0.02 for net in checks["change"]["integral"])  # a step moves electrons, it makes none
        for field in density.ISOVALUES:
            assert max(mean for mean, _ in checks[field]["surface"]) < 0.05  # Å
        total = checks["total"]
        assert all(abs(count / total["electrons"] - 1) < 0.01 for count in total["count"])  # O4
        assert np.allclose(found["splats"][:, :, 0].sum(1), total["count"], atol=2e-3)
        assert max(total["l1"]) < 0.05  # docs/build/density-fidelity.md


def test_a_damaged_density_is_found(tmp_path):
    source = FIXTURES / "r1-sn2"
    for name in (package.MANIFEST, package.BINARY, density.DATA, density.BINARY):
        (tmp_path / name).write_bytes((source / name).read_bytes())
    assert density.validate(tmp_path) == []
    raw = (tmp_path / density.BINARY).read_bytes()
    (tmp_path / density.BINARY).write_bytes(raw[:-1] + bytes([raw[-1] ^ 1]))
    assert density.validate(tmp_path)
    (tmp_path / density.BINARY).write_bytes(raw)
    data = json.loads((tmp_path / density.DATA).read_text(encoding="utf-8"))
    data["steps"][0]["keyframes"][1] += 1
    (tmp_path / density.DATA).write_text(json.dumps(data), encoding="utf-8")
    assert any("keyframes" in problem for problem in density.validate(tmp_path))
