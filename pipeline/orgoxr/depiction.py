"""2D depiction of a lesson (pipeline stage 11, ADR-14).

One layout serves the whole lesson, so every atom keeps its place in 2D while
the bonds change. It is drawn from the union of the intermediates' bonds, with
the reaction centre placed first. For a step with a collinear hint, the
nucleophile sits on the left, the centre in the middle and the leaving group on
the right; the centre's other substituents go one up and two down, the largest
up, as in a textbook SN2 transition state. RDKit lays out the rest. Without a
hint, RDKit lays out everything, mirrored if needed so that the first arrow
starts on the left.

The drawing shows the heavy atoms, the hydrogens the definition maps itself
(they move), and the hydrogen on each stereocentre (it carries the wedge). The
other hydrogens stay implicit. Each step's base SVG holds every drawn atom and
the bonds that stay the same through the step, without charges or wedges. The
client draws the rest over it at the same coordinates: the bonds that change,
the wedges and hashes, the charges and the arrows.
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np
from rdkit import Chem
from rdkit.Chem import rdDepictor
from rdkit.Geometry import Point2D

from . import definitions, structures

BOND = 1.5  # RDKit's bond length, in its own units
SCALE = 30.0  # SVG units per RDKit unit, so a bond is 45 units long
PADDING = 0.1  # fraction of the drawing left free around it
UP_AND_DOWN = {1: [90.0], 2: [90.0, 270.0], 3: [90.0, 240.0, 300.0]}  # degrees for the centre's other substituents


@dataclass(frozen=True)
class Depiction:
    size: list[float]  # width and height of every base SVG
    coords: list[list[float] | None]  # per lesson atom, in SVG units with y down; None when not drawn
    stereo: dict[str, list[dict]]  # intermediate id -> {"atoms": [centre, other], "style": "wedge" | "hash"}
    base_svg: dict[str, str]  # step id -> SVG


def depict(defn: definitions.ReactionDefinition) -> Depiction:
    maps = [number for number, _ in definitions.atom_order(defn)]
    numbered = {key: definitions.numbered(defn, key) for key in defn.intermediates}
    drawn = _drawn_atoms(defn, numbered)
    orders = {key: {pair: order for pair, order in structures.bond_orders(mol).items() if pair <= drawn}
              for key, mol in numbered.items()}
    layout = _layout(defn, drawn, orders)
    stereo = {key: _stereo(defn, key, numbered[key], layout, maps) for key in defn.intermediates}
    labels = _labels(drawn, numbered[next(iter(numbered))], orders, layout)

    size, coords, base_svg = None, None, {}
    for step in defn.steps:
        first, last = orders[step.source], orders[step.target]
        wedged = {frozenset(maps[i] for i in hint["atoms"]) for key in (step.source, step.target) for hint in stereo[key]}
        kept = {pair: order for pair, order in first.items() if last.get(pair) == order and pair not in wedged}
        svg, step_size, step_coords = _draw(drawn, numbered[step.source], kept, layout, labels)
        if size is not None and (step_size != size or step_coords != coords):
            raise RuntimeError(f"step {step.id}: the base drawing moved; every step must share one layout")
        size, coords, base_svg[step.id] = step_size, step_coords, svg
    return Depiction(size=size, coords=[coords.get(n) for n in maps], stereo=stereo, base_svg=base_svg)


def _drawn_atoms(defn: definitions.ReactionDefinition, numbered: dict[str, Chem.Mol]) -> frozenset[int]:
    """Map numbers of the atoms the 2D drawing shows."""
    hidden = {h for hydrogens in definitions.spectator_hydrogens(defn).values() for h in hydrogens}
    centres = {n for inter in defn.intermediates.values() for n in structures.cip_labels(inter.mol)}
    on_centres = {neighbour.GetAtomMapNum() for mol in numbered.values() for atom in mol.GetAtoms()
                  if atom.GetAtomMapNum() in centres for neighbour in atom.GetNeighbors() if neighbour.GetAtomicNum() == 1}
    everything = structures.atom_maps(next(iter(numbered.values())))
    return frozenset(n for n in everything if n not in hidden or n in on_centres)


def _layout(defn: definitions.ReactionDefinition, drawn: frozenset[int], orders: dict) -> dict[int, tuple[float, float]]:
    """2D positions (RDKit units, y up) of the drawn atoms, by map number."""
    union = {}
    for bonds in orders.values():
        for pair, order in bonds.items():
            union.setdefault(pair, order)
    elements = structures.atom_maps(definitions.numbered(defn, next(iter(defn.intermediates))))
    mol = Chem.RWMol()
    index = {}
    for number in sorted(drawn):
        atom = Chem.Atom(elements[number])
        atom.SetAtomMapNum(number)
        index[number] = mol.AddAtom(atom)
    kinds = {1: Chem.BondType.SINGLE, 2: Chem.BondType.DOUBLE, 3: Chem.BondType.TRIPLE}
    for pair, order in sorted(union.items(), key=lambda item: sorted(item[0])):
        i, j = sorted(pair)
        mol.AddBond(index[i], index[j], kinds[order])
    mol.UpdatePropertyCache(strict=False)

    fixed = {}
    hinted = next((step for step in defn.steps if step.collinear), None)
    if hinted:
        incoming, centre, leaving = hinted.collinear
        fixed = {incoming: (-BOND, 0.0), centre: (0.0, 0.0), leaving: (BOND, 0.0)}
        others = [n for pair in union if centre in pair for n in pair if n not in (centre, incoming, leaving)]
        others.sort(key=lambda n: (-_branch(n, centre, union), elements[n] == "H", n))
        for number, angle in zip(others, UP_AND_DOWN.get(len(others), [])):
            fixed[number] = (BOND * np.cos(np.radians(angle)), BOND * np.sin(np.radians(angle)))
    rdDepictor.Compute2DCoords(mol, coordMap={index[n]: Point2D(*xy) for n, xy in fixed.items()})
    conf = mol.GetConformer()
    layout = {n: (conf.GetAtomPosition(index[n]).x, conf.GetAtomPosition(index[n]).y) for n in drawn}
    first_arrow = defn.steps[0].arrows[0]["from"] if defn.steps[0].arrows else None
    if not hinted and first_arrow:
        (kind, value), = first_arrow.items()
        start = np.mean([layout[n][0] for n in (value if kind == "bond" else [value])])
        if start > np.mean([x for x, _ in layout.values()]):
            layout = {n: (-x, y) for n, (x, y) in layout.items()}
    return layout


def _branch(start: int, centre: int, union: dict) -> int:
    """How many drawn atoms hang on `start`, seen from `centre`."""
    seen, todo = {centre, start}, [start]
    while todo:
        atom = todo.pop()
        for pair in union:
            if atom in pair:
                (other,) = pair - {atom}
                if other not in seen:
                    seen.add(other)
                    todo.append(other)
    return len(seen) - 1


def _labels(drawn: frozenset[int], mol: Chem.Mol, orders: dict, layout: dict) -> dict[int, str]:
    """Labels for heteroatoms that carry implicit hydrogens, written towards the free side: "HO" or "OH"."""
    labels = {}
    union = {pair for bonds in orders.values() for pair in bonds}
    for atom in mol.GetAtoms():
        number = atom.GetAtomMapNum()
        if number not in drawn or atom.GetSymbol() in ("C", "H"):
            continue
        hydrogens = sum(1 for n in atom.GetNeighbors() if n.GetAtomicNum() == 1 and n.GetAtomMapNum() not in drawn)
        if hydrogens:
            count = "" if hydrogens == 1 else f"<sub>{hydrogens}</sub>"
            partners = [layout[n][0] for pair in union if number in pair for n in pair - {number}]
            on_left = bool(partners) and np.mean(partners) > layout[number][0]
            labels[number] = f"H{count}{atom.GetSymbol()}" if on_left else f"{atom.GetSymbol()}H{count}"
    return labels


def _draw(drawn: frozenset[int], mol: Chem.Mol, bonds: dict, layout: dict, labels: dict):
    """A base SVG: every drawn atom, the given bonds, no charges; and where each atom landed in it."""
    # Imported here: Smart App Control on our Windows laptops blocks RDKit's drawing library, and
    # `orgoxr validate` should still run there.
    from rdkit.Chem.Draw import rdMolDraw2D

    elements = structures.atom_maps(mol)
    base = Chem.RWMol()
    index = {}
    for number in sorted(drawn):
        atom = Chem.Atom(elements[number])
        atom.SetNoImplicit(True)
        index[number] = base.AddAtom(atom)
    kinds = {1: Chem.BondType.SINGLE, 2: Chem.BondType.DOUBLE, 3: Chem.BondType.TRIPLE}
    for pair, order in sorted(bonds.items(), key=lambda item: sorted(item[0])):
        i, j = sorted(pair)
        base.AddBond(index[i], index[j], kinds[order])
    base.UpdatePropertyCache(strict=False)
    conf = Chem.Conformer(base.GetNumAtoms())
    for number, (x, y) in layout.items():
        conf.SetAtomPosition(index[number], (x, y, 0.0))
    conf.Set3D(False)
    base.AddConformer(conf, assignId=True)

    drawer = rdMolDraw2D.MolDraw2DSVG(-1, -1)  # sized to the molecule at SCALE
    options = drawer.drawOptions()
    options.scalingFactor = SCALE
    options.padding = PADDING
    options.useBWAtomPalette()
    options.clearBackground = False
    options.bondLineWidth = 2
    for number, label in labels.items():
        options.atomLabels[index[number]] = label
    rdMolDraw2D.PrepareAndDrawMolecule(drawer, base.GetMol(), kekulize=False)
    drawer.FinishDrawing()
    coords = {n: [round(drawer.GetDrawCoords(i).x, 2), round(drawer.GetDrawCoords(i).y, 2)] for n, i in index.items()}
    return drawer.GetDrawingText(), [float(drawer.Width()), float(drawer.Height())], coords


def _stereo(defn: definitions.ReactionDefinition, key: str, numbered: Chem.Mol, layout: dict, maps: list[int]) -> list[dict]:
    """The wedge or hash on each stereocentre of an intermediate, on the bond to its hydrogen where it has one."""
    inter = defn.intermediates[key]
    centres = structures.cip_labels(inter.mol)
    if not centres:
        return []
    index = {a.GetAtomMapNum(): a.GetIdx() for a in inter.mol.GetAtoms()}
    mol = Chem.AddHs(inter.mol, onlyOnAtoms=tuple(index[n] for n in centres))
    h_maps = {a.GetAtomMapNum(): [n.GetAtomMapNum() for n in a.GetNeighbors() if n.GetAtomicNum() == 1]
              for a in numbered.GetAtoms() if a.GetAtomMapNum() in centres}
    for atom in mol.GetAtoms():
        if atom.GetAtomicNum() == 1 and not atom.GetAtomMapNum():
            parent = atom.GetNeighbors()[0].GetAtomMapNum()
            atom.SetAtomMapNum(h_maps[parent].pop(0))
    conf = Chem.Conformer(mol.GetNumAtoms())
    for atom in mol.GetAtoms():
        x, y = layout[atom.GetAtomMapNum()]
        conf.SetAtomPosition(atom.GetIdx(), (x, y, 0.0))
    conf.Set3D(False)
    mol.AddConformer(conf, assignId=True)
    conf = mol.GetConformer()  # the molecule's own copy: RDKit's wedging needs its owner
    row = {number: i for i, number in enumerate(maps)}
    styles = {Chem.BondDir.BEGINWEDGE: "wedge", Chem.BondDir.BEGINDASH: "hash"}
    hints = []
    for number in sorted(centres):
        atom = next(a for a in mol.GetAtoms() if a.GetAtomMapNum() == number)
        hydrogen = next((n for n in atom.GetNeighbors() if n.GetAtomicNum() == 1), None)
        if hydrogen is None:
            Chem.WedgeMolBonds(mol, conf)
            bonds = [b for b in atom.GetBonds() if b.GetBeginAtomIdx() == atom.GetIdx() and b.GetBondDir() in styles]
        else:
            bonds = [mol.GetBondBetweenAtoms(atom.GetIdx(), hydrogen.GetIdx())]
            Chem.WedgeBond(bonds[0], atom.GetIdx(), conf)
        for bond in bonds:
            if bond.GetBondDir() in styles:
                other = bond.GetOtherAtom(atom).GetAtomMapNum()
                hints.append({"atoms": [row[number], row[other]], "style": styles[bond.GetBondDir()]})
    return hints
