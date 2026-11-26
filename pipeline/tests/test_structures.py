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


def test_fragments_split_the_ion_pair():
    mol = definitions.numbered(definitions.load(SN2), "I0")
    assert sorted(map(sorted, structures.fragments(mol))) == [[1, 2, 3, 4, 5, *range(7, 16)], [6, 16]]
