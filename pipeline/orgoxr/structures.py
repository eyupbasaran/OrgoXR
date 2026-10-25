"""RDKit helpers for atom-mapped intermediates.

Every heavy atom in a reaction definition carries an atom-map number. Hydrogens
that move between atoms carry their own number in the SMILES; all other
hydrogens are numbered here, in order of their parent's map number, so the
same hydrogen gets the same number in every intermediate.
"""

from __future__ import annotations

from rdkit import Chem
from rdkit.Chem import AllChem, rdCIPLabeler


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


def formal_charge(mol: Chem.Mol) -> int:
    return sum(a.GetFormalCharge() for a in mol.GetAtoms())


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
