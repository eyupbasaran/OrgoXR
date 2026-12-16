"""Stereoisomers, for the lessons of the stereochemistry module (S): static molecules, no path.

A stereochemistry lesson has one `static` step per stereoisomer, each a step from that isomer to
itself. `isomers` builds them all, in the order of the steps, and lays them out in one row:

- an isomer that is the enantiomer of the one before it is that one's mirror image, reflected in a
  vertical plane between the two, so the pair stands as a textbook draws it, with the mirror between;
- any other isomer is the embedded conformer that the definition names by dihedrals (as in a
  conformation lesson, `paths.conformers.build`), or else the one embedding every structure gets,
  minimized at GFN2-xTB.

Each isomer built that way is turned into the view frame on its own: its heavy atoms' largest axis
across the screen, looked at along the smallest (`animation.view.default_view`), or, with a ring, the
ring edge-on from a little above, as a chair is drawn (`animation.view.chair`). A diastereomer is
then turned half a turn about one of the view's axes, or not at all, whichever puts its heavy atoms
nearest the first isomer's: fitting it onto the first one directly turns a different conformation
(meso-2,3-dibromobutane's) end-on to the viewer. The whole row lies in the view frame, so the
lesson's view is the identity, and its middle sits at the origin.

How the isomers relate (enantiomers or diastereomers) is `lesson`'s to say, from the definition
alone (`structures.canonical`); this module needs the compute environment.
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np
from ase import Atoms
from rdkit import Chem
from scipy.spatial.transform import Rotation

from . import structures, xtb
from .animation import view
from .paths import conformers, engine

GAP = 2.4  # Å between the atoms' surfaces of two neighbouring isomers in the row (the mirror sits halfway)
RADIUS = 0.3 * 1.7  # Å, about the drawn radius of an atom, for the gap


@dataclass(frozen=True)
class Isomer:
    key: str
    positions: np.ndarray  # (atoms, 3), Å, in the row, in the view frame
    mirrored: bool  # the mirror image of the isomer before it
    converged: bool  # its own minimization converged (a mirror image takes its partner's)
    steps: int


def isomers(setups: list, level: xtb.Level) -> list[Isomer]:
    """Every static step's isomer, built and laid out in one row (see above). `setups` are the steps'
    `build.Setup`s, in order."""
    defn = setups[0].defn
    keys = [setup.step.source for setup in setups]
    heavy = [k for k, z in enumerate(setups[0].numbers) if z > 1]
    masses = setups[0].masses
    built: list[Isomer] = []
    right = 0.0
    for setup, key in zip(setups, keys):
        previous = built[-1] if built else None
        if previous and (structures.canonical(defn.intermediates[previous.key].mol, mirror=True)
                         == structures.canonical(defn.intermediates[key].mol)):
            plane = right + GAP / 2
            positions = previous.positions * np.array([-1.0, 1.0, 1.0])
            positions[:, 0] += 2 * plane
            built.append(Isomer(key, positions, True, previous.converged, 0))
        else:
            named = [(tuple(setup.row[n] for n in value[:4]), value[4]) for value in defn.intermediates[key].dihedrals]
            if named:
                found = conformers.build(setup.topology[key], named, level)
                atoms, converged, steps = found.atoms, found.converged, found.steps
            else:
                numbers, positions = structures.coordinates(structures.embed(setup.topology[key]))
                result = engine.minimize(Atoms(numbers=numbers, positions=positions), level)
                atoms, converged, steps = result.atoms, result.converged, result.steps
            positions = atoms.positions - atoms.positions[heavy].mean(axis=0)
            ring, anchor, substituent = _ring(setup.topology[key], setup.row)
            turn = (view.chair(positions[None], ring, anchor, substituent) if ring
                    else view.default_view(positions[None], heavy, []))
            positions = Rotation.from_quat(turn).apply(positions)
            if built:
                first = built[0].positions[heavy] - built[0].positions[heavy].mean(axis=0)
                turns = [Rotation.identity()] + [Rotation.from_rotvec(np.pi * axis) for axis in np.eye(3)]
                best = min(turns, key=lambda r: float(((r.apply(positions[heavy]) - first) ** 2 * masses[heavy, None]).sum()))
                positions = best.apply(positions)
            positions[:, 1:] -= positions[heavy, 1:].mean(axis=0)  # on the row's axis
            positions[:, 0] += (right + GAP + RADIUS - positions[:, 0].min()) if built else -positions[:, 0].min()
            built.append(Isomer(key, positions, False, converged, steps))
        right = float(built[-1].positions[:, 0].max()) + RADIUS
    middle = (built[0].positions[:, 0].min() + built[-1].positions[:, 0].max()) / 2
    return [Isomer(i.key, i.positions - np.array([middle, 0.0, 0.0]), i.mirrored, i.converged, i.steps) for i in built]


def _ring(mol: Chem.Mol, row: dict[int, int]) -> tuple[list[int], int, int | None]:
    """The rows of the molecule's smallest ring; its atom with the most heavy atoms outside the ring
    (1,2-dimethylcyclohexane's C1) and the first of those; or no ring."""
    rings = sorted((sorted(row[mol.GetAtomWithIdx(k).GetAtomMapNum()] for k in ring)
                    for ring in mol.GetRingInfo().AtomRings()), key=len)
    if not rings:
        return [], -1, None
    ring = rings[0]
    outside = {row[atom.GetAtomMapNum()]: sorted(row[other.GetAtomMapNum()] for other in atom.GetNeighbors()
                                                 if other.GetAtomicNum() > 1 and row[other.GetAtomMapNum()] not in ring)
               for atom in mol.GetAtoms() if row[atom.GetAtomMapNum()] in ring}
    anchor = max(ring, key=lambda k: (len(outside[k]), -k))
    return ring, anchor, (outside[anchor] or [None])[0]
