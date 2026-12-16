"""Path stages with GFN2-xTB. They need the WSL2 compute environment; CI skips them."""

from pathlib import Path

import numpy as np
import pytest

pytest.importorskip("tblite")
pytest.importorskip("sella")

from ase import Atoms  # noqa: E402

from orgoxr import definitions, structures, xtb  # noqa: E402
from orgoxr.analysis import bonds  # noqa: E402
from orgoxr.paths import complexes, conformers, engine, irc, segments, ts  # noqa: E402

SN2 = Path(__file__).resolve().parents[2] / "content" / "reactions" / "r1-sn2.yaml"


@pytest.fixture(scope="module")
def sn2():
    defn = definitions.load(SN2)
    row = {n: i for i, (n, _) in enumerate(definitions.atom_order(defn))}
    graphs = {key: {frozenset(row[n] for n in p) for p in structures.bonds(definitions.numbered(defn, key))} for key in ("I0", "I1")}
    return defn, row, graphs, xtb.Level(defn.charge, defn.multiplicity, defn.solvent)


def test_partner_sits_behind_the_carbon(sn2):
    defn, row, _, _ = sn2
    atoms = complexes.build(defn, "I0", defn.steps[0])
    o, c, br = row[6], row[2], row[3]
    assert atoms.get_angle(o, c, br) == pytest.approx(180.0, abs=0.5)
    assert atoms.get_distance(o, c) == pytest.approx(0.66 + 0.76 + complexes.GAP, abs=0.01)


def test_water_has_three_real_vibrations():
    water = Atoms("OH2", positions=[[0, 0, 0.1173], [0, 0.7572, -0.4692], [0, -0.7572, -0.4692]])
    level = xtb.Level(0, 1, None)
    relaxed = engine.minimize(water, level, fmax=1e-3).atoms
    values = ts.frequencies(relaxed, engine.hessian(relaxed, level)).values
    assert len(values) == 3
    assert values.min() > 1000  # bend and two O-H stretches


def test_settled_cuts_where_the_branch_zigzags_or_flattens():
    masses = np.array([12.0, 1.0])
    ts_xyz = np.array([[0.0, 0.0, 0.0], [0.0, 1.0, 0.0]])
    straight = np.array([[[0.1 * k, 0, 0], [0.1 * k, 1, 0]] for k in range(1, 11)])
    zigzag = straight[-1] + np.array([[[0, 0.05 * (-1) ** k, 0]] * 2 for k in range(6)])
    points = np.concatenate([straight, zigzag])
    falling = -np.linspace(0.1, 2.0, len(points))  # eV, never flat
    assert irc.settled(points, ts_xyz, masses, falling, falling.min()) == 10  # the straight part only
    flat = np.concatenate([-np.linspace(0.1, 1.0, 5), np.full(len(points) - 5, -1.0)])
    assert irc.settled(points, ts_xyz, masses, flat, -1.0) == 5  # up to where the energy reaches the bottom


def test_flat_is_a_tenth_of_a_small_drop():
    kcal = 1 / 23.060548  # eV
    assert irc.flat(10 * kcal, 0.0) == irc.FLAT  # SN2, E2: 0.3 kcal/mol
    assert irc.flat(1.05 * kcal, 0.0) == pytest.approx(0.105 * kcal)  # Diels–Alder's 1 kcal/mol climb


def _ethylenes(gap_left: float, gap_right: float) -> Atoms:
    """Two ethylenes stacked face to face along z, their carbons gap_left and gap_right Å apart."""
    lower = [[-0.667, 0, 0], [0.667, 0, 0], [-1.23, 0.92, 0], [-1.23, -0.92, 0], [1.23, 0.92, 0], [1.23, -0.92, 0]]
    upper = [[-0.667, 0, gap_left], [0.667, 0, gap_right], [-1.23, 0.92, gap_left], [-1.23, -0.92, gap_left],
             [1.23, 0.92, gap_right], [1.23, -0.92, gap_right]]
    return Atoms("C2H4C2H4", positions=lower + upper)


def test_scan_together_closes_both_bonds_in_proportion(monkeypatch):
    # The farther pair (3.2 Å) leads in 0.4 Å steps and the nearer (3.0 Å) keeps pace, so both would reach the
    # end together. Two ethylenes make a forbidden [2+2], whose energy runs away near bonding distances, so this
    # scan stops at 1.4 × the radii sum, 2.128 Å, instead of 1.05 ×.
    monkeypatch.setattr(ts, "SCAN_END", 1.4)
    end = 1.4 * 2 * 0.76
    scan = ts.scan_together(_ethylenes(3.0, 3.2), [(0, 6), (1, 7)], [6, 7, 8, 9, 10, 11], xtb.Level(0, 1, None), step=0.4)
    assert np.allclose(scan.lengths, [3.2, 2.8, 2.4])
    for length, point in zip(scan.lengths, scan.points):
        assert point.get_distance(1, 7) == pytest.approx(length, abs=1e-4)
        assert point.get_distance(0, 6) == pytest.approx(3.0 - (3.2 - length) * (3.0 - end) / (3.2 - end), abs=1e-4)


def test_pull_apart_along_a_two_bond_line():
    atoms = _ethylenes(3.0, 3.0)
    pulls = [segments.Pull((0, 1), (6, 7), [6, 7, 8, 9, 10, 11])]
    points, _ = segments.pull_apart_all(atoms, pulls, xtb.Level(0, 1, None), end=4.0, step=0.5)
    line = points[:, [6, 7]].mean(axis=1) - points[:, [0, 1]].mean(axis=1)
    assert len(points) == 3 and np.linalg.norm(line[-1]) == pytest.approx(4.0, abs=1e-6)
    assert np.allclose(line[:, :2], 0.0, atol=1e-9)  # the midpoint goes straight up its line
    assert np.allclose(points[:, [0, 1]], points[0, [0, 1]])  # the pairs are held


def test_bridge_keeps_the_bond_while_a_hydroxyl_turns():
    mol = structures.embed(structures.with_numbered_hydrogens(structures.parse("[CH3:1][OH:2]"), 3))
    numbers, start = structures.coordinates(mol)
    o, h = 1, len(numbers) - 1  # map 2 is O; the hydroxyl H has the highest map number
    axis = (start[o] - start[0]) / np.linalg.norm(start[o] - start[0])
    turn = np.cos(np.radians(120)) * np.eye(3) + np.sin(np.radians(120)) * np.cross(np.eye(3), axis) + (1 - np.cos(np.radians(120))) * np.outer(axis, axis)
    end = start.copy()
    end[h] = start[o] + (start[h] - start[o]) @ turn.T
    images = segments.bridge(numbers, start, end)
    assert np.array_equal(images[0], start)
    bond = np.linalg.norm(images[:, h] - images[:, o], axis=1)
    assert np.allclose(bond, bond[0], atol=0.02)  # a straight line would shrink O-H to about 0.6 Å halfway


def test_monotonic_ignores_small_dips():
    assert bonds.is_monotonic([0.0, 0.5, 0.49, 1.0])
    assert bonds.is_monotonic([1.0, 0.4, 0.41, 0.0])
    assert not bonds.is_monotonic([0.0, 1.0, 0.0])


def test_sn2_transition_state_and_irc(sn2):
    """The S02 chain end to end: about 15 s on the laptop."""
    defn, row, graphs, level = sn2
    step = defn.steps[0]
    forming, breaking = [(row[6], row[2])], [(row[2], row[3])]
    reactant = engine.minimize(complexes.build(defn, "I0", step), level)
    scan = ts.scan_guess(reactant.atoms, forming[0], graphs["I0"], level)
    assert scan.peak is not None
    saddle = ts.search(scan.points[scan.peak], level)
    assert saddle.converged
    mode = ts.check(saddle.atoms, ts.frequencies(saddle.atoms, engine.hessian(saddle.atoms, level)), forming, breaking)
    assert mode.passed, mode

    sp = xtb.SinglePoints(saddle.atoms.numbers, level)
    branches = irc.follow(saddle.atoms, level)
    ends = {}
    for branch in branches.values():
        end = branch.end.atoms
        result = sp(end.positions)
        ends[branch.direction] = [k for k, g in graphs.items() if not bonds.mismatch(g, result.bond_orders, end.numbers, end.positions)]
    assert sorted(ends.values()) == [["I0"], ["I1"]]

    reactant_branch = next(b for b in branches.values() if ends[b.direction] == ["I0"])
    product_branch = next(b for b in branches.values() if ends[b.direction] == ["I1"])
    path = np.concatenate([reactant_branch.positions[::-1], saddle.atoms.positions[None], product_branch.positions])
    orders = np.array([sp(p).bond_orders for p in path])
    assert bonds.is_monotonic(orders[:, row[2], row[6]]) and bonds.is_monotonic(orders[:, row[2], row[3]])
    assert structures.cip_labels_from_3d(definitions.numbered(defn, "I0"), path[0]) == {2: "S"}
    assert structures.cip_labels_from_3d(definitions.numbered(defn, "I1"), path[-1]) == {2: "R"}


def test_pull_apart_moves_the_fragment_straight_out():
    # water and a hydroxide 2.6 Å apart, pulled to 3.6 Å along the O···O line
    atoms = Atoms("OH2OH", positions=[[0, 0, 0], [0.76, 0.59, 0], [-0.76, 0.59, 0], [0, -2.6, 0], [0.5, -2.9, 0.5]])
    level = xtb.Level(-1, 1, "water")
    points, energies = segments.pull_apart(atoms, 0, 3, [3, 4], level, hold=(1,), end=3.6, step=0.5)
    assert len(points) == len(energies) == 3  # the start, 3.1 Å and 3.6 Å
    assert np.linalg.norm(points[-1, 3] - points[-1, 0]) == pytest.approx(3.6, abs=1e-6)
    assert np.allclose(points[:, 3, [0, 2]], 0.0, atol=1e-9)  # the hydroxide O stays on its line
    assert np.allclose(points[:, [0, 1]], points[0, [0, 1]])  # the held atoms do not move


def test_pull_apart_all_brings_two_molecules_out_together():
    # two waters on either side of a third, 2.8 and 3.4 Å away, both pulled out to 4.4 Å
    atoms = Atoms("OH2OH2OH2", positions=[[0, 0, 0], [0.76, 0.59, 0], [-0.76, 0.59, 0],
                                          [0, 2.8, 0], [0.76, 3.39, 0], [-0.76, 3.39, 0],
                                          [0, -3.4, 0], [0.76, -3.99, 0], [-0.76, -3.99, 0]])
    pulls = [segments.Pull(0, 3, [3, 4, 5], (1,)), segments.Pull(0, 6, [6, 7, 8])]
    points, _ = segments.pull_apart_all(atoms, pulls, xtb.Level(0, 1, None), end=4.4, step=0.4)
    near = np.linalg.norm(points[:, 3] - points[:, 0], axis=1)
    far = np.linalg.norm(points[:, 6] - points[:, 0], axis=1)
    assert len(points) == 5  # the start, then 3.2, 3.6, 4.0 and 4.4 Å for the nearer one, which has farther to go
    assert near[-1] == pytest.approx(4.4, abs=1e-6) and far[-1] == pytest.approx(4.4, abs=1e-6)
    assert np.allclose(np.diff(far), np.diff(near) * (4.4 - 3.4) / (4.4 - 2.8))  # in step, in proportion


def test_a_dihedral_turns_the_short_way_round():
    assert conformers.difference(65.0, 180.0) == -115.0  # anti to gauche, through the eclipsed 120
    assert conformers.difference(-65.0, 65.0) == -130.0  # gauche to gauche, through syn
    assert conformers.difference(180.0, -65.0) == -115.0
    assert conformers.difference(180.0, -180.0) == 0.0


def test_the_near_side_of_a_bond_and_none_in_a_ring():
    chain = {frozenset(pair) for pair in ((0, 1), (1, 2), (2, 3), (0, 4), (3, 5))}  # C1-C2-C3-C4 with an H at each end
    assert conformers.side(chain, 1, 2) == {0, 1, 4}
    assert conformers.side(chain, 2, 1) == {2, 3, 5}
    ring = {frozenset((k, (k + 1) % 6)) for k in range(6)}
    assert conformers.side(ring, 0, 1) is None
