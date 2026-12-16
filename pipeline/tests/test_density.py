"""The density step's grid, keyframes and encoding (orgoxr.density). The single points need PySCF and run
only where it is installed."""

import base64
import json
from pathlib import Path

import numpy as np
import pytest

from orgoxr import density, package

ROOT = Path(__file__).resolve().parents[2]
FIXTURES = ROOT / "client" / "tests" / "fixtures"


def test_the_grid_is_a_cube_around_the_atoms_read_x_fastest():
    positions = np.array([[0.0, 0.0, 0.0], [3.0, 1.0, 0.5]])
    corner, spacing = density.cube(positions)
    edge = spacing * (density.POINTS - 1)
    assert edge == pytest.approx(3.0 + 2 * density.MARGIN)
    assert np.all(corner <= positions.min(0) - density.MARGIN + 1e-9)
    assert np.all(corner + edge >= positions.max(0) + density.MARGIN - 1e-9)
    points = density.points_of(corner, spacing)
    assert len(points) == density.POINTS ** 3
    assert np.allclose(points[1] - points[0], [spacing, 0, 0])  # x fastest
    assert np.allclose(points[density.POINTS] - points[0], [0, spacing, 0])
    assert np.allclose(points[density.POINTS ** 2] - points[0], [0, 0, spacing])


def test_keyframes_cover_the_path_and_both_ends():
    step = package.read(FIXTURES / "r1-sn2").manifest["steps"][0]
    frames = density.keyframes(step)
    path = next(s for s in step["segments"] if s["kind"] == "path")
    assert frames[0] == 0 and frames[-1] == step["frames"]["count"] - 1
    assert path["start"] in frames and path["end"] in frames
    assert frames == sorted(set(frames))
    assert len([f for f in frames if path["start"] <= f <= path["end"]]) >= density.KEYFRAMES - 1


def test_encoding_keeps_values_to_half_a_unit_and_clips_the_core():
    values = np.array([0.0, 0.0512, -0.0498, 3.0, -3.0, density.ISOVALUE])
    data, error = density.encode(values)
    stored = np.frombuffer(base64.b64decode(data), dtype=np.int8)
    assert stored.tolist() == [0, 13, -12, 127, -127, round(density.ISOVALUE / density.SCALE)]
    assert error <= density.SCALE / 2 + 1e-12


@pytest.mark.parametrize("name", ["r1-sn2", "r6-diels-alder"])
def test_the_committed_density_matches_its_lesson(name):
    path = FIXTURES / name / "density.json"
    if not path.exists():
        pytest.skip("no density committed")
    data = json.loads(path.read_text(encoding="utf-8"))
    stored = package.read(FIXTURES / name)
    assert data["schema"] == density.SCHEMA and data["field"] == "deformation"
    for entry, step in zip(data["steps"], stored.manifest["steps"]):
        assert entry["id"] == step["id"]
        assert entry["keyframes"] == density.keyframes(step)
        positions = stored.arrays[step["id"]]["positions"].astype(float)
        for k, grid in zip(entry["keyframes"], entry["grids"]):
            corner, spacing = density.cube(positions[k])
            assert np.allclose(grid["corner"], corner, atol=1e-4) and grid["spacing"] == pytest.approx(spacing, abs=1e-6)
            assert len(base64.b64decode(grid["data"])) == data["points"] ** 3
        checks = entry["checks"]
        assert all(0.5 < moved < 20 for moved in checks["moved"])  # electrons that bonding moves
        assert all(error <= data["scale"] / 2 + 1e-9 for error in checks["quantization"])
