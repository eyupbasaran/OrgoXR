"""Reactant complexes (pipeline stage 3). Placing them needs only RDKit and ASE, so these run anywhere."""

from pathlib import Path

import numpy as np
import pytest

from orgoxr import definitions, structures
from orgoxr.paths import complexes

E2 = Path(__file__).resolve().parents[2] / "content" / "reactions" / "r3-e2.yaml"


@pytest.fixture(scope="module")
def e2():
    defn = definitions.load(E2)
    return defn, {n: i for i, (n, _) in enumerate(definitions.atom_order(defn))}


def test_e2_complex_is_anti_periplanar_with_the_base_on_the_c_h_line(e2):
    defn, row = e2
    atoms = complexes.build(defn, "I0", defn.steps[0])
    positions = atoms.positions
    assert abs(complexes.dihedral(positions, row[6], row[3], row[2], row[5])) == pytest.approx(180.0, abs=0.1)
    assert abs(complexes.dihedral(positions, row[1], row[2], row[3], row[4])) > 150  # the methyls anti: E-but-2-ene
    assert atoms.get_angle(row[7], row[6], row[3]) == pytest.approx(180.0, abs=0.5)
    assert atoms.get_distance(row[7], row[6]) == pytest.approx(0.66 + 0.31 + complexes.GAP, abs=0.01)
    assert structures.cip_labels_from_3d(definitions.numbered(defn, "I0"), positions) == {2: "S"}
    assert structures.bond_labels_from_3d(definitions.numbered(defn, "I1"), positions) == {(2, 3): "E"}


def test_the_other_hydrogen_goes_anti_for_the_z_alkene(e2, tmp_path):
    defn, row = e2
    z = tmp_path / "r3-e2-z.yaml"
    # in a double-quoted YAML string the backslash of the Z bond is written twice
    z.write_text(E2.read_text(encoding="utf-8").replace("[CH3:1]/[CH:2]=[CH:3]/[CH3:4]", "[CH3:1]/[CH:2]=[CH:3]\\\\[CH3:4]"),
                 encoding="utf-8")
    defn_z = definitions.load(z)
    positions = complexes.build(defn_z, "I0", defn_z.steps[0]).positions
    assert abs(complexes.dihedral(positions, row[6], row[3], row[2], row[5])) == pytest.approx(180.0, abs=0.1)
    assert abs(complexes.dihedral(positions, row[1], row[2], row[3], row[4])) < 90  # the methyls gauche: Z
    assert structures.bond_labels_from_3d(definitions.numbered(defn_z, "I1"), positions) == {(2, 3): "Z"}
    assert structures.cip_labels_from_3d(definitions.numbered(defn_z, "I0"), positions) == {2: "S"}


def test_dihedral_sign_and_range():
    square = np.array([[1.0, 0, 0], [0, 0, 0], [0, 0, 1.0], [0, 1.0, 1.0]])
    assert complexes.dihedral(square, 0, 1, 2, 3) == pytest.approx(90.0)
    assert complexes.dihedral(square * [1, -1, 1], 0, 1, 2, 3) == pytest.approx(-90.0)


def test_turning_about_a_ring_bond_is_refused():
    ring = {frozenset(pair) for pair in ((0, 1), (1, 2), (2, 3), (3, 0))}
    with pytest.raises(ValueError, match="ring"):
        complexes._side(ring, 1, 2)
