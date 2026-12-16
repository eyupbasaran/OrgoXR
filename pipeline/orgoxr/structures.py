"""RDKit helpers for atom-mapped intermediates.

Every heavy atom in a reaction definition carries an atom-map number. Hydrogens
that move between atoms carry their own number in the SMILES; all other
hydrogens are numbered here, in order of their parent's map number, so the
same hydrogen gets the same number in every intermediate.
"""

from __future__ import annotations

import numpy as np
from rdkit import Chem
from rdkit.Chem import AllChem, rdCIPLabeler
from rdkit.Geometry import Point3D


def parse(smiles: str) -> Chem.Mol:
    """Parse an atom-mapped SMILES, keeping explicitly written (mapped) hydrogens."""
    params = Chem.SmilesParserParams()
    params.removeHs = False
    mol = Chem.MolFromSmiles(smiles, params)
    if mol is None:
        raise ValueError(f"RDKit could not parse SMILES {smiles!r}")
    return mol


def atom_maps(mol: Chem.Mol) -> dict[int, str]:
    """Map number -> element symbol, for every mapped atom."""
    return {a.GetAtomMapNum(): a.GetSymbol() for a in mol.GetAtoms() if a.GetAtomMapNum()}


def unmapped_heavy_atoms(mol: Chem.Mol) -> list[str]:
    return [a.GetSymbol() for a in mol.GetAtoms() if a.GetAtomicNum() > 1 and not a.GetAtomMapNum()]


def duplicate_maps(mol: Chem.Mol) -> list[int]:
    seen: set[int] = set()
    dupes: set[int] = set()
    for atom in mol.GetAtoms():
        number = atom.GetAtomMapNum()
        if number:
            (dupes if number in seen else seen).add(number)
    return sorted(dupes)


def bonds(mol: Chem.Mol) -> set[frozenset[int]]:
    """Bonds between mapped atoms, as pairs of map numbers."""
    pairs = set()
    for bond in mol.GetBonds():
        i, j = bond.GetBeginAtom().GetAtomMapNum(), bond.GetEndAtom().GetAtomMapNum()
        if i and j:
            pairs.add(frozenset((i, j)))
    return pairs


def bond_orders(mol: Chem.Mol) -> dict[frozenset[int], int]:
    """Lewis orders (1, 2 or 3; aromatic rings kekulized) of the bonds between mapped atoms."""
    mol = Chem.Mol(mol)
    Chem.Kekulize(mol, clearAromaticFlags=True)
    orders = {}
    for bond in mol.GetBonds():
        i, j = bond.GetBeginAtom().GetAtomMapNum(), bond.GetEndAtom().GetAtomMapNum()
        if i and j:
            orders[frozenset((i, j))] = int(bond.GetBondTypeAsDouble())
    return orders


def formal_charge(mol: Chem.Mol) -> int:
    return sum(a.GetFormalCharge() for a in mol.GetAtoms())


def formal_charges(mol: Chem.Mol) -> dict[int, int]:
    """Map number -> formal charge, for every mapped atom."""
    return {a.GetAtomMapNum(): a.GetFormalCharge() for a in mol.GetAtoms() if a.GetAtomMapNum()}


def lone_pairs(mol: Chem.Mol) -> dict[int, int]:
    """Map number -> lone pairs: the outer-shell electrons left after bonds, charge and unpaired electrons, in pairs."""
    table = Chem.GetPeriodicTable()
    pairs = {}
    for atom in mol.GetAtoms():
        if atom.GetAtomMapNum():
            free = (table.GetNOuterElecs(atom.GetAtomicNum()) - atom.GetFormalCharge()
                    - atom.GetTotalValence() - atom.GetNumRadicalElectrons())
            pairs[atom.GetAtomMapNum()] = max(free, 0) // 2
    return pairs


def hydrogen_count(mol: Chem.Mol) -> int:
    """All hydrogens: implicit ones, bracket counts and explicit hydrogen atoms."""
    return sum(a.GetTotalNumHs() for a in mol.GetAtoms()) + sum(1 for a in mol.GetAtoms() if a.GetAtomicNum() == 1)


def unmapped_hydrogens_by_map(mol: Chem.Mol) -> dict[int, int]:
    """For each mapped heavy atom, the hydrogens on it that have no map number of their own."""
    counts = {}
    for atom in mol.GetAtoms():
        number = atom.GetAtomMapNum()
        if atom.GetAtomicNum() > 1 and number:
            explicit = sum(1 for n in atom.GetNeighbors() if n.GetAtomicNum() == 1 and not n.GetAtomMapNum())
            counts[number] = atom.GetTotalNumHs() + explicit
    return counts


def cip_labels(mol: Chem.Mol) -> dict[int, str]:
    """Map number -> R/S for stereocentres, from RDKit's new CIP labeler."""
    mol = Chem.Mol(mol)
    rdCIPLabeler.AssignCIPLabels(mol)
    return {
        a.GetAtomMapNum(): a.GetProp("_CIPCode")
        for a in mol.GetAtoms()
        if a.GetAtomMapNum() and a.HasProp("_CIPCode") and a.GetProp("_CIPCode") in ("R", "S")
    }


def with_numbered_hydrogens(mol: Chem.Mol, first_map: int) -> Chem.Mol:
    """Add every hydrogen as an atom and number the unmapped ones from `first_map`,
    ordered by parent map number, then by the order RDKit adds them."""
    mol = Chem.AddHs(mol)
    number = first_map
    parents = sorted((a for a in mol.GetAtoms() if a.GetAtomicNum() > 1 and a.GetAtomMapNum()), key=Chem.Atom.GetAtomMapNum)
    for parent in parents:
        for neighbour in sorted(parent.GetNeighbors(), key=Chem.Atom.GetIdx):
            if neighbour.GetAtomicNum() == 1 and not neighbour.GetAtomMapNum():
                neighbour.SetAtomMapNum(number)
                number += 1
    return mol


def embed(mol: Chem.Mol, seed: int = 0xC0FFEE) -> Chem.Mol:
    """3D coordinates from ETKDGv3, cleaned with MMFF94s, or UFF where MMFF lacks parameters (e.g. boron)."""
    mol = Chem.Mol(mol)
    params = AllChem.ETKDGv3()
    params.randomSeed = seed
    if AllChem.EmbedMolecule(mol, params) != 0:
        raise RuntimeError("RDKit could not embed the molecule")
    if AllChem.MMFFHasAllMoleculeParams(mol):
        AllChem.MMFFOptimizeMolecule(mol, mmffVariant="MMFF94s", maxIters=2000)
    else:
        AllChem.UFFOptimizeMolecule(mol, maxIters=2000)
    return mol


def fragments(mol: Chem.Mol) -> list[set[int]]:
    """Map numbers of each separate molecule or ion."""
    return [{mol.GetAtomWithIdx(i).GetAtomMapNum() for i in frag} for frag in Chem.GetMolFrags(mol)]


def bridging(mol: Chem.Mol, forming) -> tuple[int, tuple[int, int]] | None:
    """The atom (map number) that bonds to both ends of a bond of another molecule of `mol`, and those two
    ends: Br₂ on an alkene, on its way to the bromonium ion. None when the bonds in `forming` do nothing of
    the kind."""
    if len(forming) != 2:
        return None
    first, second = forming
    if len(first & second) != 1:
        return None
    (atom,), ends = first & second, tuple(sorted(first ^ second))
    apart = not any(atom in m and ends[0] in m for m in fragments(mol))
    return (atom, ends) if apart and frozenset(ends) in bonds(mol) else None


def cycloaddition(mol: Chem.Mol, forming) -> list[tuple[int, int]]:
    """The `forming` bonds (map-number pairs) as (atom in the larger molecule, atom in the smaller), sorted,
    when exactly two of them join the same two molecules of `mol`, as in a Diels–Alder reaction or a
    four-centre addition; otherwise an empty list. Of two molecules of one size, the first is the larger."""
    molecules = fragments(mol)

    def which(number: int) -> int:
        return next(k for k, molecule in enumerate(molecules) if number in molecule)

    joined = sorted(tuple(sorted(pair)) for pair in forming if len({which(n) for n in pair}) == 2)
    if len(joined) != 2 or len({frozenset(map(which, pair)) for pair in joined}) != 1:
        return []
    larger = max(sorted({which(n) for n in joined[0]}), key=lambda k: len(molecules[k]))
    return sorted(tuple(sorted(pair, key=lambda n: which(n) != larger)) for pair in joined)


# The helpers below need every atom to carry a map number (see definitions.numbered).

def coordinates(mol: Chem.Mol) -> tuple[list[int], np.ndarray]:
    """Atomic numbers and 3D positions (Å), in map-number order."""
    atoms = sorted(mol.GetAtoms(), key=Chem.Atom.GetAtomMapNum)
    conf = mol.GetConformer()
    return [a.GetAtomicNum() for a in atoms], np.array([list(conf.GetAtomPosition(a.GetIdx())) for a in atoms])


def with_coordinates(mol: Chem.Mol, positions) -> Chem.Mol:
    """A copy of `mol` whose only conformer has `positions` (Å, map-number order)."""
    mol = Chem.Mol(mol)
    mol.RemoveAllConformers()
    conf = Chem.Conformer(mol.GetNumAtoms())
    for atom, xyz in zip(sorted(mol.GetAtoms(), key=Chem.Atom.GetAtomMapNum), positions):
        conf.SetAtomPosition(atom.GetIdx(), Point3D(*map(float, xyz)))
    conf.Set3D(True)
    mol.AddConformer(conf, assignId=True)
    return mol


def canonical(mol: Chem.Mol, mirror: bool = False) -> str:
    """Canonical isomeric SMILES without atom maps, of the molecule or of its mirror image (every
    tetrahedral centre inverted; double bonds keep their E/Z): two stereoisomers are enantiomers when
    one's mirror image is the other."""
    mol = Chem.Mol(mol)
    for atom in mol.GetAtoms():
        atom.SetAtomMapNum(0)
        if mirror and atom.GetChiralTag() in (Chem.ChiralType.CHI_TETRAHEDRAL_CW, Chem.ChiralType.CHI_TETRAHEDRAL_CCW):
            atom.InvertChirality()
    return Chem.MolToSmiles(mol)


def cip_labels_from_3d(mol: Chem.Mol, positions) -> dict[int, str]:
    """CIP labels of `mol`'s stereocentres as they sit at `positions` (map-number order)."""
    mol = with_coordinates(mol, positions)
    Chem.AssignStereochemistryFrom3D(mol)
    return cip_labels(mol)


def bond_labels(mol: Chem.Mol) -> dict[tuple[int, int], str]:
    """(map number, map number) -> E/Z for stereo double bonds, from RDKit's new CIP labeler."""
    mol = Chem.Mol(mol)
    rdCIPLabeler.AssignCIPLabels(mol)
    labels = {}
    for bond in mol.GetBonds():
        i, j = bond.GetBeginAtom().GetAtomMapNum(), bond.GetEndAtom().GetAtomMapNum()
        if i and j and bond.HasProp("_CIPCode") and bond.GetProp("_CIPCode") in ("E", "Z"):
            labels[(min(i, j), max(i, j))] = bond.GetProp("_CIPCode")
    return labels


def bond_labels_from_3d(mol: Chem.Mol, positions) -> dict[tuple[int, int], str]:
    """E/Z labels of `mol`'s double bonds as they sit at `positions` (map-number order). The two
    carbons may still be sp3, as in an E2 substrate: its conformer then shows the alkene it gives."""
    mol = with_coordinates(mol, positions)
    Chem.AssignStereochemistryFrom3D(mol)
    return bond_labels(mol)
