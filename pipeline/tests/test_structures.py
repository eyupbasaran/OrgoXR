from pathlib import Path

import numpy as np

from orgoxr import definitions, structures

SN2 = Path(__file__).resolve().parents[2] / "content" / "reactions" / "r1-sn2.yaml"


def test_coordinates_round_trip_in_map_order():
    mol = structures.embed(definitions.numbered(definitions.load(SN2), "I0"))
    numbers, positions = structures.coordinates(mol)
    assert numbers[:6] == [6, 6, 35, 6, 6, 8]  # maps 1-6: C1 C2 Br3 C4 C5 O6
    again_numbers, again_positions = structures.coordinates(structures.with_coordinates(mol, positions))
    assert again_numbers == numbers
    assert np.allclose(again_positions, positions)


def test_cip_labels_follow_the_3d_geometry():
    mol = definitions.numbered(definitions.load(SN2), "I1")
    _, positions = structures.coordinates(structures.embed(mol))
    assert structures.cip_labels_from_3d(mol, positions) == {2: "R"}
    assert structures.cip_labels_from_3d(mol, positions * [-1.0, 1.0, 1.0]) == {2: "S"}  # the mirror image


def test_e_and_z_labels_from_smiles_and_from_3d():
    e, z = structures.parse("[CH3:1]/[CH:2]=[CH:3]/[CH3:4]"), structures.parse("[CH3:1]/[CH:2]=[CH:3]\\[CH3:4]")
    assert structures.bond_labels(e) == {(2, 3): "E"} and structures.bond_labels(z) == {(2, 3): "Z"}
    mol = structures.with_numbered_hydrogens(e, 5)
    _, positions = structures.coordinates(structures.embed(mol))
    assert structures.bond_labels_from_3d(mol, positions) == {(2, 3): "E"}


def test_fragments_split_the_ion_pair():
    mol = definitions.numbered(definitions.load(SN2), "I0")
    assert sorted(map(sorted, structures.fragments(mol))) == [[1, 2, 3, 4, 5, *range(7, 16)], [6, 16]]


def test_lone_pairs_follow_valence_and_charge():
    cases = {"[NH3:1]": 1, "[OH2:1]": 2, "[CH3+:1]": 0, "[CH3-:1]": 1, "[BH3:1]": 0, "[Cl-:1]": 4, "[OH-:1]": 3}
    for smiles, pairs in cases.items():
        assert structures.lone_pairs(structures.parse(smiles)) == {1: pairs}, smiles
    assert structures.lone_pairs(structures.parse("[O:1]=[C:2]=[O:3]")) == {1: 2, 2: 0, 3: 2}


def test_bond_orders_are_kekulized():
    benzene = structures.bond_orders(structures.parse("[cH:1]1[cH:2][cH:3][cH:4][cH:5][cH:6]1"))
    assert sorted(benzene.values()) == [1, 1, 1, 2, 2, 2]
    assert structures.bond_orders(structures.parse("[CH2:1]=[CH:2][C:3]#[N:4]")) == {
        frozenset((1, 2)): 2, frozenset((2, 3)): 1, frozenset((3, 4)): 3}


def test_cycloaddition_pairs_the_diene_with_the_dienophile():
    defn = definitions.load(SN2.with_name("r6-diels-alder.yaml"))
    step = defn.steps[0]
    # (atom of the diene, the larger molecule; atom of the dienophile)
    assert structures.cycloaddition(definitions.numbered(defn, "I0"), step.forming) == [(1, 6), (4, 7)]
    assert structures.cycloaddition(definitions.numbered(defn, "I1"), step.forming) == []  # one molecule by then
    sn2 = definitions.load(SN2)
    assert structures.cycloaddition(definitions.numbered(sn2, "I0"), sn2.steps[0].forming) == []  # one bond
