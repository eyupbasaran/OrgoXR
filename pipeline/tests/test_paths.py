"""Path stages with GFN2-xTB. They need the WSL2 compute environment; CI skips them."""

from pathlib import Path

import numpy as np
import pytest

pytest.importorskip("tblite")
pytest.importorskip("sella")

from ase import Atoms  # noqa: E402

from orgoxr import definitions, structures, xtb  # noqa: E402
from orgoxr.analysis import bonds  # noqa: E402
from orgoxr.paths import complexes, engine, irc, ts  # noqa: E402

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
