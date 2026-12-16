from pathlib import Path

import numpy as np
import pytest
from scipy.spatial.transform import Rotation

from orgoxr import definitions, structures
from orgoxr.animation import align, curves, smooth, timing, view

SN2 = Path(__file__).resolve().parents[2] / "content" / "reactions" / "r1-sn2.yaml"
E2 = SN2.with_name("r3-e2.yaml")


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


def test_e2_centre_is_the_new_double_bond():
    defn = definitions.load(E2)
    step, elements = defn.steps[0], dict(definitions.atom_order(defn))
    molecules = tuple(structures.fragments(definitions.numbered(defn, key)) for key in ("I0", "I1"))
    assert align.reactive_centre(step, elements, molecules) == [2, 3]  # not the arriving O7 or the leaving Br5
    assert align.reactive_centre(step, elements) == [2, 3, 5, 7]  # without the molecules: every reacting heavy atom


def test_cycloaddition_centre_keeps_all_four_carbons():
    # diene C1-C4 + dienophile C5=C6 -> one ring: two groups of two, neither larger, so all four count
    step = definitions.Step("s1", "I0", "I1", "irc", frozenset({frozenset({1, 6}), frozenset({4, 5})}), frozenset(),
                            (), (), (), False, False)
    molecules = ([{1, 2, 3, 4}, {5, 6}], [{1, 2, 3, 4, 5, 6}])
    assert align.reactive_centre(step, dict.fromkeys(range(1, 7), "C"), molecules) == [1, 4, 5, 6]


def _noisy_bump(count: int = 61, ts_frame: int = 30, noise: float = 0.002) -> np.ndarray:
    """Two atoms: the first rises to a peak at the TS frame, the second drifts along x; both a little noisy."""
    k = np.arange(count)
    clean = np.zeros((count, 2, 3))
    clean[:, 0, 1] = 1 - ((k - ts_frame) / ts_frame) ** 2
    clean[:, 1, 0] = 0.02 * k
    return clean + np.random.default_rng(5).normal(scale=noise, size=clean.shape)


def test_taper_is_zero_on_the_anchors_and_ramps_up():
    weights = smooth.taper(12, [0, 6, 11], ramp=5)
    assert np.allclose(weights, [0, 0.2, 0.4, 0.6, 0.4, 0.2, 0, 0.2, 0.4, 0.4, 0.2, 0])


def test_tapered_smoothing_removes_noise_and_keeps_the_anchors():
    frames = _noisy_bump()
    out = smooth.tapered(frames, ts_frame=30)
    for k in (0, 30, 60):
        assert np.array_equal(out[k], frames[k])
    clean = _noisy_bump(noise=0.0)
    middle = list(range(8, 23)) + list(range(38, 53))  # away from the anchors, where the filter acts fully
    assert np.abs(out[middle] - clean[middle]).std() < 0.7 * np.abs(frames[middle] - clean[middle]).std()


def test_smoothing_passes_its_gates_or_leaves_the_frames_alone():
    frames = _noisy_bump()
    height = lambda positions: float(positions[0, 1])  # a stand-in energy (eV) that peaks at the TS
    result = smooth.smooth(frames, 30, [height(p) for p in frames], height)
    assert result.window == smooth.WINDOW and all(ok for ok, _ in result.gates.values())

    calls = []
    def changed(positions):  # 1 eV for any frame that smoothing moved: every window fails
        calls.append(1)
        return 0.0 if any(np.array_equal(positions, f) for f in frames) else 1.0
    result = smooth.smooth(frames, 30, np.zeros(len(frames)), changed)
    assert result.window == 0 and np.array_equal(result.frames, frames)
    assert len(calls) == 2 * len(frames)  # windows 9 and 5 were tried
    assert not result.gates["energy_kcal"][0] and not result.gates["highest_frame"][0]


def test_time_map_slows_where_bonds_change_and_eases_the_ends():
    k = np.arange(150)
    forming = 1 / (1 + np.exp(-(k - 90) / 6))  # a bond that forms around frame 90
    t = timing.time_map(forming[:, None])
    dt = np.diff(t)
    assert t[0] == 0 and np.isclose(t[-1], timing.PATH_SECONDS) and np.all(dt > 0)
    cruising = (t[:-1] >= timing.EASE_SECONDS) & (t[1:] <= t[-1] - timing.EASE_SECONDS)
    assert 80 <= np.argmax(np.where(cruising, dt, 0)) <= 100
    assert 2.5 < dt[cruising].max() / dt[cruising].min() <= 1 + timing.WARP + 1e-9
    assert dt[0] > dt[cruising].max() and dt[-1] > dt[cruising].min()  # slow at the very start and end


def test_time_map_without_changing_bonds_only_eases():
    dt = np.diff(timing.time_map(np.zeros((40, 0))))
    assert np.allclose(dt, dt[::-1]) and np.allclose(dt[15:25], dt[20])


def test_easing_with_half_ramps_is_the_documented_ease_in_out():
    played = np.array([0.1, 0.25, 0.5, 0.75, 0.9])
    reached = np.where(played <= 0.5, 2 * played ** 2, 1 - 2 * (1 - played) ** 2)  # 04-animation §3
    assert np.allclose(timing._eased(reached, 0.5), played)


def test_default_view_puts_the_incoming_group_left_and_the_motion_in_the_image_plane():
    axis, side = np.array([1.0, 2.0, 2.0]) / 3, np.array([2.0, 1.0, -2.0]) / 3  # orthonormal
    k = np.linspace(0.0, 1.0, 20)[:, None]
    frames = np.stack([(-3 + k) * axis, 0 * k * axis, (2 + 2 * k) * axis,  # nucleophile, centre, leaving group
                       side + (0.5 - k) * axis, -side + (0.5 - k) * axis, 0.3 * side + 2 * np.cross(axis, side) + 0 * k], axis=1)
    quaternion = view.default_view(frames, core=[0, 1, 2, 3, 4], left=[0])
    turn = Rotation.from_quat(quaternion)
    assert np.isclose(np.linalg.norm(quaternion), 1.0)
    assert np.allclose(turn.apply(axis), [1, 0, 0], atol=1e-6)  # horizontal, the nucleophile on the left
    assert np.isclose(abs(turn.apply(side)[1]), 1.0, atol=1e-6)  # the substituents stay in the image plane
    assert turn.apply(frames[0, 5])[1] > 0  # the rest of the molecule (atom 5) above


def test_arrow_frame_axes_are_orthonormal_and_turn_with_the_atoms():
    positions = np.random.default_rng(2).normal(size=(4, 3))
    basis = curves.axes(positions, [0, 1, 2])
    assert np.allclose(basis @ basis.T, np.eye(3)) and np.isclose(np.linalg.det(basis), 1.0)
    turn = Rotation.from_rotvec([0.3, -1.1, 0.5])
    direction = np.array([0.2, 0.6, -0.77]) / np.linalg.norm([0.2, 0.6, -0.77])
    moved = curves.axes(turn.apply(positions) + 5.0, [0, 1, 2])
    assert np.allclose(direction @ moved, turn.apply(direction @ basis))  # stored directions move with the atoms


def test_frame_atoms_prefer_a_heavy_neighbour_off_the_axis():
    frames = np.array([[[0, 0, 0], [2, 0, 0], [0, 1.0, 0], [2.5, 1.4, 0], [3.5, 0.1, 0]]] * 3, dtype=float)
    numbers = [8, 6, 1, 6, 35]
    neighbours = {0: {1, 2}, 1: {0, 3, 4}, 2: {0}, 3: {1}, 4: {1}}
    assert curves.frame_atoms(frames, (0, 1), neighbours, numbers) == [0, 1, 3]


def test_arrow_ends_follow_the_anchor_rules():
    positions = np.array([[0.0, 0, 0], [2.0, 0, 0], [4.0, 0, 0]])  # O, C, Br
    up = np.array([0.0, 1.0, 0.0])
    start, end = curves.ends(positions, {"from": {"lone_pair": 0}, "to": {"atom": 1}}, (0, 1), up)
    assert np.allclose(start, [0, 0.6, 0]) and np.allclose(end, [0.9, 0, 0])  # 0.6 out beside O; 45% of O→C
    start, end = curves.ends(positions, {"from": {"bond": [1, 2]}, "to": {"atom": 2}}, (1, 2), up)
    assert np.allclose(start, [3, 0.2, 0]) and np.allclose(end, [4.5, 0, 0])  # bond midpoint + 0.2; 0.5 past Br


def test_bulge_keeps_clear_of_atoms_and_faces_the_viewer():
    positions = np.array([[0.0, 0, 0], [2.0, 0, 0], [0.5, 1.1, 0]])  # O, C, and a bromine where an upward arc would go
    numbers = [8, 6, 35]
    arrow = {"from": {"lone_pair": 0}, "to": {"atom": 1}}
    direction = curves.bulge(positions, numbers, arrow, (0, 1), core=[0, 1], viewer=np.array([0.0, 0.0, 1.0]))
    assert direction[1] < -0.9  # downwards, in the image plane


def test_segments_keep_the_lead_atoms_pace_across_the_joins():
    # an atom that comes in, goes on along the path, and another atom that leaves, all at 0.1 Å a frame;
    # the path's time map sets the pace (well inside the segments' time limits)
    approach = [[[-4.0 + 0.1 * k, 0, 0], [3, 0, 0]] for k in range(10)]
    middle = [[[-3.0 + 0.1 * k, 0, 0], [3 + 0.1 * k, 0, 0]] for k in range(21)]
    departure = [[[-1.0, 0, 0], [5.0 + 0.1 * k, 0, 0]] for k in range(1, 11)]
    frames = np.array(approach + middle + departure, dtype=float)
    orders = np.zeros((len(frames), 1))
    orders[10:31, 0] = np.linspace(0, 1, 21)  # a bond forms along the path only
    t = timing.time_map(orders, frames=frames, path=(10, 30))
    dt = np.diff(t)
    speed = np.linalg.norm(np.diff(frames, axis=0), axis=2) / dt[:, None]
    assert np.all(dt > 0) and t[0] == 0
    assert speed[9, 0] == pytest.approx(speed[10, 0], rel=0.05)  # atom 0 into the path
    assert speed[29, 1] == pytest.approx(speed[30, 1], rel=0.05)  # atom 1 out of it


def test_a_segment_keeps_up_with_a_faster_atom_where_it_joins_the_path():
    # the lead atom moves 0.5 Å a step in the segment and 0.04 Å over the path's join step (0.05 s long);
    # another atom, a methyl hydrogen turning, moves 0.08 Å over that step: twice the lead's speed
    segment = np.zeros((4, 2, 3))
    segment[:, 0, 0] = [1.5, 1.0, 0.5, 0.0]
    join = np.zeros((2, 2, 3))
    join[1, 0, 0], join[1, 1, 1] = 0.04, 0.08
    steps = timing._paced(segment, join, 0.05)
    assert 0.08 / 0.05 / (0.5 / steps[-1]) == pytest.approx(timing.MAX_LAG)  # the lead speeds up to within MAX_LAG
    join[1, 1, 1] = 0.05  # 1.25 times the lead: within MAX_LAG, so the lead keeps its own pace
    assert np.allclose(timing._paced(segment, join, 0.05), 0.5 / (0.04 / 0.05))


FIXTURES = SN2.parents[2] / "client" / "tests" / "fixtures"


def _diels_alder_ts():
    """The committed Diels–Alder package: its TS frame in the default view, rows by map number, and the step."""
    from orgoxr import package

    stored = package.read(FIXTURES / "r6-diels-alder")
    step = stored.manifest["steps"][0]
    row = {atom["map"]: i for i, atom in enumerate(stored.manifest["atoms"])}
    here = stored.arrays["s1"]["positions"][step["ts_frame"]].astype(float)
    return here, row, step


def test_cycloaddition_view_puts_the_dienophile_above_with_its_anhydride_in_front():
    here, row, step = _diels_alder_ts()
    seen = Rotation.from_quat(step["view"]["quaternion"]).apply(here)
    ends, dienophile = seen[[row[1], row[4]]], seen[[row[6], row[7]]]
    assert dienophile[:, 1].mean() > ends[:, 1].mean() + 1.5  # the dienophile above the diene
    assert abs(ends[1, 1] - ends[0, 1]) < 0.05 and abs(ends[1, 0] - ends[0, 0]) > 2.0  # C1···C4 across the screen
    anhydride = seen[[row[n] for n in (8, 9, 10, 11, 12)]]
    assert anhydride[:, 2].mean() > dienophile[:, 2].mean()  # the anhydride faces the viewer...
    assert seen[[row[2], row[3]], 2].mean() > seen[row[5], 2]  # ...over the diene's C2=C3, the CH2 behind: endo


def test_stacked_view_turns_the_substituents_to_the_viewer():
    # a "diene" end pair on the x axis, a "dienophile" pair 2 Å above it with a substituent towards -z
    frames = np.array([[[-1.2, 0, 0], [1.2, 0, 0], [-0.7, 2.0, 0], [0.7, 2.0, 0], [0, 2.2, -1.3]]], dtype=float)
    turn = Rotation.from_quat(view.default_view(frames, core=[0, 1, 2, 3], left=[0], stack=([0, 1], [2, 3], [2, 3, 4])))
    seen = turn.apply(frames[0])
    assert seen[2:4, 1].mean() > seen[0:2, 1].mean()  # above
    assert seen[4, 2] > seen[2:4, 2].mean()  # the substituent towards the viewer, whatever `left` says
    tilt = np.degrees(np.arcsin(turn.apply([0.0, 1.0, 0.0])[2]))  # "up" here is +y, diene to dienophile
    assert tilt == pytest.approx(view.TILT, abs=1e-6) and tilt < 0  # up leans away: the view looks up from below


def test_cyclic_arrows_bulge_out_of_the_ring():
    here, row, step = _diels_alder_ts()
    pairs = [tuple(bond["atoms"]) for bond in step["bonds"]]
    centre = here[[row[n] for n in (1, 2, 3, 4, 7, 6)]].mean(axis=0)
    for arrow in step["arrows"]:
        bulge = curves.axes(here, arrow["bulge"]["frame_atoms"]).T @ np.array(arrow["bulge"]["direction"])
        start, end = curves.ends(here, {"from": arrow["from"], "to": arrow["to"]}, pairs[arrow["anchor_bond"]], bulge)
        outward = (start + end) / 2 - centre
        assert bulge @ outward / np.linalg.norm(outward) > 0.5, arrow


def test_a_gliding_ion_slows_to_the_pace_of_its_attack():
    # 80 frames round the molecule at 0.12 Å each, then 40 in which it closes in at 0.02 Å while a bond changes
    way = np.concatenate([np.arange(81) * 0.12, 80 * 0.12 + np.arange(1, 41) * 0.02])
    frames = np.zeros((121, 2, 3))
    frames[:, 1, 0] = way
    orders = np.concatenate([np.zeros(81), np.linspace(0.0, 1.0, 41)[1:]])[:, None]
    t = timing.time_map(orders, frames=frames, path=(80, 120), glide=True, ease=0.0)
    assert t[80] == pytest.approx(timing.GLIDE_SECONDS, rel=1e-3) and np.all(np.diff(t) > 0)
    speed = np.diff(way) / np.diff(t)
    ratio = np.maximum(speed[1:], speed[:-1]) / np.minimum(speed[1:], speed[:-1])
    assert ratio.max() < 1.5, "no jump, at the join or before it"
    assert speed[0] > 5 * speed[80]
