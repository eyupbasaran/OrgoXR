"""Answer keys for a lesson's exercises (docs/plan/07-exercise-catalog.md §3; ADR-12).

A definition lists the exercise types its lesson should offer. The compiler writes a key for each
type it can build into the manifest's `exercises`, in the order a student meets them; the types not
built yet stay out. A key holds what its validator (`orgoxr.validators`) needs, worked out from the
definition and the lesson's frames as the package stores them, so a key never disagrees with what
the client shows.

- **EX-S02** (orient, VAL-ORIENT) and **EX-S01** (label, VAL-CIP), for each stereocentre of each
  isomer of a stereochemistry lesson: the centre, its four neighbours from the highest CIP priority
  to the lowest, and its label. The priorities come from CIP rule 1a (atomic numbers, sphere by
  sphere, with duplicate atoms for multiple bonds), worked out here: RDKit's legacy ranks are global
  and put C4 above C2 around C3 of 2,3-dibromobutane, and its new labeler gives labels but no ranks.
  They are kept only if, with the isomer's 3D structure, they give the label the new labeler gives
  (the label gate 3 checked); a centre that needs the later rules, or where the two disagree, stops
  the build instead of reaching a student.
- **EX-R3-ANTI** (set a conformation, VAL-DIHEDRAL), for an E2 step whose definition names the
  anti-periplanar H–Cβ–Cα–LG: the atoms on the Cα side of the Cα–Cβ bond, which the student turns,
  and the turn that starts them gauche (±60°) on the side where they keep farther from the other
  atoms. The step plays once the dihedral is within 20° of 180°.
"""

from __future__ import annotations

import numpy as np
from rdkit import Chem

from . import definitions, structures, validators

BUILT = ("EX-S02", "EX-S01", "EX-R3-ANTI")  # the types with keys so far
ORIENT_TOLERANCE = 25.0  # degrees, the catalog's default for VAL-ORIENT
ANTI, ANTI_TOLERANCE = 180.0, 20.0  # degrees: H–C–C–LG for EX-R3-ANTI
GAUCHE = (60.0, -60.0)  # degrees: where EX-R3-ANTI may start
DEPTH = 8  # spheres that CIP rule 1a reads before it calls two branches equal


class ExerciseError(ValueError):
    pass


def keys(defn: definitions.ReactionDefinition, arrays: dict[str, dict[str, np.ndarray]], maps: list[int]) -> list[dict]:
    """The keys of every exercise type `defn` lists that can be built, given each step's stored arrays
    (step id -> name -> values, as `lesson.assemble` makes them) and the atoms' map numbers by row."""
    wanted = set(defn.exercises)
    row = {number: i for i, number in enumerate(maps)}
    found: list[dict] = []
    if wanted & {"EX-S01", "EX-S02"}:
        for step in defn.steps:
            if step.kind == "static":
                found += _stereocentres(defn, step, arrays[step.id]["positions"][0], row, wanted)
    if "EX-R3-ANTI" in wanted:
        found += _anti(defn, arrays, row)
    return found


def _stereocentres(defn, step, positions: np.ndarray, row: dict[int, int], wanted: set[str]) -> list[dict]:
    """EX-S02 and EX-S01 for each stereocentre of the isomer of the static step `step`."""
    labels = structures.cip_labels(defn.intermediates[step.source].mol)
    mol = Chem.Mol(definitions.numbered(defn, step.source))
    Chem.Kekulize(mol, clearAromaticFlags=True)
    index = {atom.GetAtomMapNum(): atom.GetIdx() for atom in mol.GetAtoms()}
    p = np.asarray(positions, float)
    found = []
    for centre, label in sorted(labels.items()):
        neighbours = [n.GetIdx() for n in mol.GetAtomWithIdx(index[centre]).GetNeighbors()]
        spheres = {n: _spheres(mol, index[centre], n) for n in neighbours}
        ranked = sorted(neighbours, key=lambda n: spheres[n], reverse=True)
        if len(ranked) != 4 or any(spheres[a] == spheres[b] for a, b in zip(ranked, ranked[1:])):
            raise ExerciseError(f"{step.id}: atom {centre} needs four neighbours that rule 1a ranks apart")
        rows = [row[mol.GetAtomWithIdx(n).GetAtomMapNum()] for n in ranked]
        if handedness(p, row[centre], rows) != label:
            raise ExerciseError(f"{step.id}: the priorities around atom {centre} do not give its label {label}")
        if "EX-S02" in wanted:
            found.append({"id": "EX-S02", "template": "ORI", "validator": "VAL-ORIENT", "step": step.id,
                          "centre": row[centre], "away": rows[3], "tolerance": ORIENT_TOLERANCE})
        if "EX-S01" in wanted:
            found.append({"id": "EX-S01", "template": "LAB", "validator": "VAL-CIP", "step": step.id,
                          "centre": row[centre], "priorities": rows, "answer": label})
    return found


def _spheres(mol: Chem.Mol, centre: int, start: int, depth: int = DEPTH) -> list[list[tuple[int, ...]]]:
    """The branch from `centre` through its neighbour `start`, as CIP rule 1a reads it: sphere by
    sphere, the atomic numbers of each node's substituents (highest first), with the nodes of a sphere
    taken in order of precedence: those of a higher-ranked parent first, and among siblings the higher
    atomic number first. A multiple bond adds a duplicate of the atom at its other end, which carries
    phantom substituents (atomic number 0). Two branches compare as these lists do."""
    # A node: (atomic number, atom index or None for a duplicate or phantom, parent index)
    def substituents(node):
        number, atom, parent = node
        if atom is None:  # a duplicate carries three phantoms; a phantom carries nothing
            return [(0, None, None)] * 3 if number else []
        found = []
        for bond in mol.GetAtomWithIdx(atom).GetBonds():
            other = bond.GetOtherAtom(mol.GetAtomWithIdx(atom))
            copies = int(round(bond.GetBondTypeAsDouble()))
            if other.GetIdx() != parent:
                found.append((other.GetAtomicNum(), other.GetIdx(), atom))
                copies -= 1
            found += [(other.GetAtomicNum(), None, atom)] * max(copies, 0)
        return found

    def children(node):  # in order of precedence: atomic number, then the substituents' atomic numbers
        return sorted(substituents(node), reverse=True,
                      key=lambda kid: (kid[0], sorted((k[0] for k in substituents(kid)), reverse=True)))

    frontier = [(mol.GetAtomWithIdx(start).GetAtomicNum(), start, centre)]
    found = [[(frontier[0][0],)]]
    for _ in range(depth):
        sets, following = [], []
        for node in frontier:
            kids = children(node)
            sets.append(tuple(kid[0] for kid in kids))
            following += kids
        if not following:
            break
        found.append(sets)
        frontier = following
    return found


def handedness(positions: np.ndarray, centre: int, priorities: list[int]) -> str:
    """R or S, from the 3D positions and the centre's neighbours in priority order: with the lowest
    priority pointing away, 1 → 2 → 3 runs clockwise for R. That is when the triple product of the
    bonds to 1, 2 and 3 is negative."""
    v1, v2, v3 = (positions[i] - positions[centre] for i in priorities[:3])
    return "R" if float(np.cross(v1, v2) @ v3) < 0 else "S"


def _anti(defn, arrays, row: dict[int, int]) -> list[dict]:
    """EX-R3-ANTI for the first step, if it names an anti-periplanar H–Cβ–Cα–LG."""
    step = defn.steps[0]
    if step.kind != "irc" or len(step.anti_periplanar) != 4:
        raise ExerciseError(f"{defn.id}: EX-R3-ANTI needs an irc first step with an anti_periplanar hint")
    h, beta, alpha, leaving = step.anti_periplanar
    side = _side(structures.bonds(definitions.numbered(defn, step.source)), alpha, beta)
    if beta in side:
        raise ExerciseError(f"{defn.id}: the Cα–Cβ bond is in a ring, so its sides cannot turn rigidly")
    p = np.asarray(arrays[step.id]["positions"][0], float)
    quad = [row[h], row[beta], row[alpha], row[leaving]]
    axis = [row[alpha], row[beta]]
    atoms = sorted(row[n] for n in side if n != alpha)
    fixed = [i for i in range(len(p)) if i not in atoms and i != row[alpha]]
    now = validators.dihedral_angle(p, *quad)
    sense = np.sign(_short(validators.dihedral_angle(validators.turn(p, axis, atoms, 1.0), *quad) - now))
    best = None
    for target in GAUCHE:
        start = round(_short((target - now) * sense), 1) + 0.0
        q = validators.turn(p, axis, atoms, start)
        clearance = float(np.linalg.norm(q[atoms][:, None] - q[fixed][None], axis=-1).min())
        if best is None or clearance > best[0] + 1e-9:
            best = (clearance, start)
    return [{"id": "EX-R3-ANTI", "template": "CON", "validator": "VAL-DIHEDRAL", "step": step.id,
             "dihedral": quad, "target": ANTI, "tolerance": ANTI_TOLERANCE,
             "turn": {"axis": axis, "atoms": atoms, "start": best[1]}}]


def _side(graph: set[frozenset[int]], start: int, cut: int) -> set[int]:
    """The atoms reachable from `start` without passing from it straight to `cut`."""
    seen, todo = {start}, [start]
    while todo:
        atom = todo.pop()
        for pair in graph:
            if atom in pair:
                (other,) = pair - {atom}
                if other not in seen and not (atom == start and other == cut):
                    seen.add(other)
                    todo.append(other)
    return seen


def _short(degrees: float) -> float:
    """An angle in [−180, 180)."""
    return float((degrees + 180.0) % 360.0 - 180.0) or 0.0
