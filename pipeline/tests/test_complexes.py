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


DA = E2.with_name("r6-diels-alder.yaml")
ENDO = {1: "R", 4: "S", 6: "S", 7: "R"}


def _over(positions: np.ndarray, row: dict[int, int]) -> str:
    """Whether the dienophile's anhydride (C8, C11) sits over the diene's C2=C3 (endo) or over its CH2 (exo)."""
    centre = positions[[row[1], row[4]]].mean(axis=0)
    anhydride = positions[[row[8], row[11]]].mean(axis=0) - centre
    return "endo" if anhydride @ (positions[[row[2], row[3]]].mean(axis=0) - centre) > anhydride @ (positions[row[5]] - centre) else "exo"


def test_diels_alder_complex_is_stacked_endo():
    defn = definitions.load(DA)
    row = {n: i for i, (n, _) in enumerate(definitions.atom_order(defn))}
    atoms = complexes.build(defn, "I0", defn.steps[0])
    positions = atoms.positions
    for a, b in ((1, 6), (4, 7)):  # each forming pair GAP beyond its radii, along the diene's normal
        assert atoms.get_distance(row[a], row[b]) == pytest.approx(2 * 0.76 + complexes.GAP, abs=0.1)
    planes = [np.linalg.svd(positions[rows] - positions[rows].mean(axis=0))[2][-1]
              for rows in ([row[n] for n in (1, 2, 3, 4, 5)], [row[n] for n in (6, 7, 8, 10, 11)])]
    assert abs(planes[0] @ planes[1]) == pytest.approx(1.0, abs=1e-3)  # face to face
    assert structures.cip_labels_from_3d(definitions.numbered(defn, "I1"), positions) == ENDO
    assert _over(positions, row) == "endo"


def test_the_exo_labels_give_the_exo_pose(tmp_path):
    exo = tmp_path / "r6-exo.yaml"
    text = DA.read_text(encoding="utf-8").replace("[C@@H:7]1[C@H:6]2", "[C@H:7]1[C@@H:6]2")
    exo.write_text(text.replace('"6": S, "7": R', '"6": R, "7": S'), encoding="utf-8")
    defn = definitions.load(exo)
    assert definitions.check(defn) == []
    row = {n: i for i, (n, _) in enumerate(definitions.atom_order(defn))}
    positions = complexes.build(defn, "I0", defn.steps[0]).positions
    assert structures.cip_labels_from_3d(definitions.numbered(defn, "I1"), positions) == {1: "R", 4: "S", 6: "R", 7: "S"}
    assert _over(positions, row) == "exo"


def test_the_adduct_is_one_molecule_as_it_embeds():
    defn = definitions.load(DA)
    atoms = complexes.build(defn, "I1", defn.steps[0])
    assert len(atoms) == 20
    assert structures.cip_labels_from_3d(definitions.numbered(defn, "I1"), atoms.positions) == ENDO


R8 = E2.with_name("r8-cyanohydrin.yaml")


def test_cyanide_comes_in_at_the_burgi_dunitz_angle_with_the_water_on_the_oxygen():
    defn = definitions.load(R8)
    row = {n: i for i, (n, _) in enumerate(definitions.atom_order(defn))}
    atoms = complexes.build(defn, "I0", defn.steps[0])
    assert atoms.get_distance(row[4], row[2]) == pytest.approx(2 * 0.76 + complexes.GAP, abs=1e-6)
    assert atoms.get_angle(row[4], row[2], row[3]) == pytest.approx(107.0, abs=1e-6)
    # on the face that gives the (R) alkoxide
    assert structures.cip_labels_from_3d(definitions.numbered(defn, "I1"), atoms.positions) == {2: "R"}
    # the water, placed by step 2's collinear hint: O6-H7 pointing at O3, 0.66 + 0.31 + GAP from it
    assert atoms.get_angle(row[6], row[7], row[3]) == pytest.approx(180.0, abs=1e-6)
    assert atoms.get_distance(row[7], row[3]) == pytest.approx(0.66 + 0.31 + complexes.GAP, abs=1e-6)


R5 = E2.with_name("r5-hydroboration.yaml")


def test_borane_stacks_on_the_alkene_for_a_syn_addition():
    defn = definitions.load(R5)
    row = {n: i for i, (n, _) in enumerate(definitions.atom_order(defn))}
    atoms = complexes.build(defn, "I0", defn.steps[0])  # boron: MMFF has no parameters, so UFF cleans up the embedding
    assert atoms.get_distance(row[2], row[7]) == pytest.approx(2.94, abs=0.05)  # B over C2, the less substituted carbon
    assert atoms.get_distance(row[1], row[8]) == pytest.approx(2.94, abs=0.05)  # and its H8 over C1
    assert structures.cip_labels_from_3d(definitions.numbered(defn, "I1"), atoms.positions) == {1: "R", 2: "R"}


def test_an_anti_addition_product_has_no_stacked_pose(tmp_path):
    anti = tmp_path / "r5-anti.yaml"
    text = R5.read_text(encoding="utf-8").replace("[C@H:2]([BH2:7])", "[C@@H:2]([BH2:7])")
    anti.write_text(text.replace('cip: { "1": R, "2": R }', 'cip: { "1": R, "2": S }'), encoding="utf-8")
    defn = definitions.load(anti)
    assert definitions.check(defn) == []
    with pytest.raises(ValueError, match="no stacked pose"):
        complexes.build(defn, "I0", defn.steps[0])


R7B = E2.with_name("r7b-epoxide-acid.yaml")


def test_molecules_placed_for_later_steps_move_with_the_one_they_were_placed_on_and_do_not_overlap():
    defn = definitions.load(R7B)
    row = {n: i for i, (n, _) in enumerate(definitions.atom_order(defn))}
    atoms = complexes.build(defn, "I0", defn.steps[0])
    # step 1's own hint puts the epoxide's O1 on the acid's O6-H8 line, 0.66 + 0.31 + GAP from H8 ...
    assert atoms.get_angle(row[6], row[8], row[1]) == pytest.approx(180.0, abs=1e-6)
    assert atoms.get_distance(row[8], row[1]) == pytest.approx(0.66 + 0.31 + complexes.GAP, abs=1e-6)
    # ... and the methanol placed behind C2 for step 2 moved with the epoxide: still on the O1-C2 line
    assert atoms.get_angle(row[1], row[2], row[9]) == pytest.approx(180.0, abs=1e-6)
    assert atoms.get_distance(row[2], row[9]) == pytest.approx(0.66 + 0.76 + complexes.GAP, abs=1e-6)
    # the methanol for step 3, on that methanol's O-H line, was turned clear of the epoxide
    assert atoms.get_angle(row[12], row[11], row[9]) == pytest.approx(180.0, abs=1e-6)
    mol = definitions.numbered(defn, "I0")
    owner = np.zeros(len(atoms), dtype=int)
    for k, molecule in enumerate(structures.fragments(mol)):
        owner[[row[n] for n in molecule]] = k
    radii = np.array([complexes.covalent_radii[z] for z in atoms.numbers])
    gaps = np.linalg.norm(atoms.positions[:, None] - atoms.positions[None], axis=2) - radii[:, None] - radii[None]
    assert gaps[owner[:, None] != owner[None]].min() > 0


def test_bromine_sits_end_on_over_the_double_bond_on_the_face_the_labels_name():
    defn = definitions.load(E2.with_name("r4-br2-addition.yaml"))
    row = {n: i for i, (n, _) in enumerate(definitions.atom_order(defn))}
    assert structures.bridging(definitions.numbered(defn, "I0"), defn.steps[0].forming) == (6, (1, 2))
    p = complexes.build(defn, "I0", defn.steps[0]).positions
    near, far = p[row[6]], p[row[7]]
    middle = (p[row[1]] + p[row[2]]) / 2
    line = (near - middle) / np.linalg.norm(near - middle)
    assert abs((p[row[2]] - p[row[1]]) @ line) < 1e-6
    assert np.linalg.norm(np.cross(far - near, line)) < 1e-6 and (far - near) @ line > 2.0, "in line, pointing away"
    assert structures.cip_labels_from_3d(definitions.numbered(defn, "I1"), p) == {1: "R", 2: "S"}
