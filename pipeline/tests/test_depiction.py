from pathlib import Path

import numpy as np
import pytest
from rdkit import Chem

from orgoxr import definitions, depiction, structures

pytest.importorskip("rdkit.Chem.Draw.rdMolDraw2D", exc_type=ImportError,
                    reason="RDKit's drawing library does not load here (Smart App Control on Windows)")

SN2 = Path(__file__).resolve().parents[2] / "content" / "reactions" / "r1-sn2.yaml"
C1, C2, BR3, C4, O6, H10 = 0, 1, 2, 3, 5, 9  # rows of map numbers 1, 2, 3, 4, 6 and 10


def test_sn2_layout_reads_like_a_textbook_transition_state():
    drawing = depiction.depict(definitions.load(SN2))
    xy = drawing.coords
    assert xy[O6][0] < xy[C2][0] < xy[BR3][0] and xy[O6][1] == xy[C2][1] == xy[BR3][1]  # HO left, Br right, one line
    assert xy[C4][1] < xy[C2][1] < xy[C1][1] and xy[H10][1] > xy[C2][1]  # the ethyl up; methyl and H down (y runs down)
    assert sum(point is None for point in xy) == 9  # every hydrogen implicit except the one on the stereocentre
    assert all(0 <= point[0] <= drawing.size[0] and 0 <= point[1] <= drawing.size[1] for point in xy if point)


def test_sn2_wedges_encode_the_configuration_of_each_intermediate():
    defn = definitions.load(SN2)
    drawing = depiction.depict(defn)
    maps = [number for number, _ in definitions.atom_order(defn)]
    for key, expected in (("I0", "S"), ("I1", "R")):
        assert drawing.stereo[key] == [{"atoms": [C2, H10], "style": "hash"}]
        mol = Chem.AddHs(defn.intermediates[key].mol, onlyOnAtoms=(1,))  # atom 1 of the SMILES is C2
        index = {a.GetAtomMapNum() or 10: a.GetIdx() for a in mol.GetAtoms()}
        for atom in mol.GetAtoms():
            atom.SetChiralTag(Chem.ChiralType.CHI_UNSPECIFIED)  # forget the SMILES stereo: read it from the drawing
        conf = Chem.Conformer(mol.GetNumAtoms())
        for row, number in enumerate(maps):
            if number in index:
                x, y = drawing.coords[row]
                conf.SetAtomPosition(index[number], (x, -y, 0.0))  # the SVG runs y down
        conf.Set3D(False)
        mol.AddConformer(conf, assignId=True)
        bond = mol.GetBondBetweenAtoms(index[2], index[10])
        assert bond.GetBeginAtomIdx() == index[2]
        bond.SetBondDir(Chem.BondDir.BEGINDASH)
        Chem.AssignChiralTypesFromBondDirs(mol)
        Chem.AssignStereochemistry(mol, cleanIt=True, force=True)
        assert structures.cip_labels(mol)[2] == expected


def test_sn2_base_drawing_leaves_the_changing_and_wedged_bonds_to_the_client():
    drawing = depiction.depict(definitions.load(SN2))
    svg = drawing.base_svg["s1"]
    bonds = {part.split()[0] for part in svg.split("class='")[1:] if part.startswith("bond-")}
    assert len(bonds) == 3  # C1–C2, C2–C4 and C4–C5; C–O, C–Br and the wedged C–H are overlays
    assert svg.startswith("<?xml") and "<rect" not in svg  # transparent: no background rectangle


def test_every_step_shares_one_layout_when_a_label_moves_a_drawing():
    # R8: during the proton transfer the water's O has no unchanged bond, so RDKit fits that step's drawing a
    # little differently; the base SVGs are moved into one frame that holds both
    defn = definitions.load(SN2.with_name("r8-cyanohydrin.yaml"))
    drawing = depiction.depict(defn)
    assert set(drawing.base_svg) == {"s1", "s2"}
    width, height = (f"{v:g}" for v in drawing.size)
    for svg in drawing.base_svg.values():
        assert f"width='{width}px'" in svg and f"viewBox='0 0 {width} {height}'" in svg
    assert all(0 <= point[0] <= drawing.size[0] and 0 <= point[1] <= drawing.size[1] for point in drawing.coords if point)


def test_a_bridged_addition_has_the_bromonium_beside_an_upright_double_bond():
    defn = definitions.load(SN2.with_name("r4-br2-addition.yaml"))
    drawing = depiction.depict(defn)
    row = {n: i for i, (n, _) in enumerate(definitions.atom_order(defn))}
    c1, c2, bridge, bromide = (np.array(drawing.coords[row[n]]) for n in (1, 2, 6, 7))
    assert abs(c1[0] - c2[0]) < 0.5
    ring = [drawing.coords[row[n]][0] for n in (3, 4, 5)]
    assert max(ring) < c1[0] < bridge[0] < bromide[0]
    # each bromine where both its bonds can be drawn: neither much longer than a ring bond
    bond = np.linalg.norm(c1 - c2)
    for a, b in ((c1, bridge), (c2, bridge), (bridge, bromide), (c1, bromide)):
        assert 0.9 * bond < np.linalg.norm(a - b) < 1.4 * bond
    # trans: the two C-H bonds point to opposite faces in the product, to one face in the bromonium ion
    styles = {key: [hint["style"] for hint in hints] for key, hints in drawing.stereo.items()}
    assert styles["I0"] == [] and len(set(styles["I1"])) == 1 and len(set(styles["I2"])) == 2
