from pathlib import Path

import numpy as np
from scipy.spatial.transform import Rotation

from orgoxr import definitions
from orgoxr.animation import align, smooth, timing

SN2 = Path(__file__).resolve().parents[2] / "content" / "reactions" / "r1-sn2.yaml"


def _methyl(angle_deg: float) -> np.ndarray:
    """C at the origin and three H around the z axis, turned by `angle_deg`."""
    angles = np.radians(angle_deg + np.array([0.0, 120.0, 240.0]))
    hydrogens = np.stack([np.cos(angles), np.sin(angles), np.full(3, 0.36)], axis=1)
    return np.vstack([[0.0, 0.0, 0.0], hydrogens])


def test_relabel_undoes_a_rotor_permutation():
    frames = np.array([_methyl(0.0), _methyl(5.0), _methyl(10.0)])
    frames[2, [1, 2, 3]] = frames[2, [2, 3, 1]]  # the same geometry, hydrogens labelled differently
    fixed, perms = align.relabel(frames, [[1, 2, 3]], ts_index=0)
    assert np.allclose(fixed[2], _methyl(10.0))
    assert perms[2].tolist() == [0, 3, 1, 2]
    assert perms[1].tolist() == [0, 1, 2, 3]


def test_align_removes_rigid_motion():
    rng = np.random.default_rng(7)
    molecule = rng.normal(size=(6, 3))
    masses = rng.uniform(1.0, 80.0, size=6)
    frames = np.array([Rotation.from_rotvec(rng.normal(size=3)).apply(molecule) + rng.normal(size=3) for _ in range(5)])
    aligned = align.align(frames, masses, ts_index=2)
    assert np.allclose(aligned, frames[2], atol=1e-9)


def test_pin_keeps_the_centre_at_the_origin():
    frames = np.random.default_rng(1).normal(size=(4, 5, 3))
    pinned = align.pin(frames, [1, 3])
    assert np.allclose(pinned[:, [1, 3]].mean(axis=1), 0.0)
    assert np.allclose(np.diff(pinned, axis=1), np.diff(frames, axis=1))  # shapes unchanged


def test_resample_keeps_the_ts_and_ends_and_spaces_frames_evenly():
    t = np.linspace(0.0, 1.0, 300) ** 2  # computed points bunch up at the start
    frames = np.stack([np.outer(t, [1.0, 0.0, 0.0]), np.outer(t, [0.0, 2.0, 0.0])], axis=1)  # (300, 2, 3)
    weights = timing.visual_weights([6, 1], spectators=[1])
    lengths = timing.visual_arc_length(frames, weights)
    values, ts_frame = smooth.targets(lengths, ts_index=120)
    out = smooth.resample(frames, lengths, values)
    assert len(out) == smooth.FRAMES
    assert np.array_equal(out[ts_frame], frames[120])
    assert np.array_equal(out[0], frames[0]) and np.array_equal(out[-1], frames[-1])
    steps = np.diff(timing.visual_arc_length(out, weights))
    assert np.allclose(steps[:ts_frame], steps[0]) and np.allclose(steps[ts_frame:], steps[-1])


def test_irc_coordinate_is_zero_at_the_ts_and_rising():
    frames = np.cumsum(np.full((10, 2, 3), 0.1), axis=0)
    s = timing.irc_coordinate(frames, np.array([1.0, 16.0]), ts_index=4)
    assert s[4] == 0.0 and np.all(np.diff(s) > 0)


def test_sn2_centre_and_spectator_hydrogens():
    defn = definitions.load(SN2)
    assert align.reactive_centre(defn.steps[0], dict(definitions.atom_order(defn))) == [2]
    assert definitions.spectator_hydrogens(defn) == {1: [7, 8, 9], 2: [10], 4: [11, 12], 5: [13, 14, 15], 6: [16]}
