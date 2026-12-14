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
- **EX-S03** (rank, VAL-RANK), between those two: the same four neighbours, which the student picks
  from the highest priority to the lowest.
- **EX-R3-ANTI** (set a conformation, VAL-DIHEDRAL), for an E2 step whose definition names the
  anti-periplanar H–Cβ–Cα–LG: the atoms on the Cα side of the Cα–Cβ bond, which the student turns,
  and the turn that starts them gauche (±60°) on the side where they keep farther from the other
  atoms. The step plays once the dihedral is within 20° of 180°.
- **EX-C01 and EX-C02** (set a conformation, VAL-DIHEDRAL), for a lesson that turns a dihedral a–b–c–d:
  the atoms on b's side, turned about b–c from syn (0°) to anti (180° ± 15°), or from anti to gauche
  (60° ± 15°, either way round).
- **EX-R1-PRODUCT** (label, VAL-CIP): the configuration of an SN2 product, at the centre of the step's
  collinear hint, from the product's label (which gate 3 reads back from the frames) and its priorities.
- **EX-R3-PRODUCT** (predict, VAL-CHOICE): E or Z, the label of the double bond an E2 forms between Cα
  and Cβ of its anti-periplanar hint.
- **EX-R1-ARROWS, EX-R3-ARROWS, EX-R6-ARROWS** (draw arrows, VAL-ARROW), on the first step that has arrows:
  every arrow set its intermediates allow (`analysis.arrows.derive`), the definition's own set first as the
  canonical one, the others (a cyclic step the other way round) as accepted alternatives.
- **EX-R5-REGIO and EX-R7-REGIO** (predict, VAL-CHOICE): which atom the reagent bonds to, picked among
  candidates: the two carbons of the alkene that boron adds across, or the two ring carbons of the
  epoxide the nucleophile opens (under acid when the ring oxygen carries a positive charge).

The keys of a stereochemistry lesson come isomer by isomer and centre by centre (orient, rank, label); the
others in the order the definition lists them. Keys of a reaction lesson say when the step plays: once
answered (`"then": "play"`).
"""

from __future__ import annotations

import numpy as np
from rdkit import Chem

from . import definitions, structures, validators

BUILT = ("EX-S02", "EX-S03", "EX-S01", "EX-R3-ANTI", "EX-C01", "EX-C02", "EX-R1-PRODUCT", "EX-R3-PRODUCT",
         "EX-R5-REGIO", "EX-R7-REGIO", "EX-R1-ARROWS", "EX-R3-ARROWS", "EX-R6-ARROWS")  # the types with keys so far
ORIENT_TOLERANCE = 25.0  # degrees, the catalog's default for VAL-ORIENT
ANTI, ANTI_TOLERANCE = 180.0, 20.0  # degrees: H–C–C–LG for EX-R3-ANTI
GAUCHE = (60.0, -60.0)  # degrees: where EX-R3-ANTI may start
BUTANE_TOLERANCE = 15.0  # degrees, for EX-C01 and EX-C02 (the catalog's anti 180 ± 15, gauche 45–75)
DEPTH = 8  # spheres that CIP rule 1a reads before it calls two branches equal


class ExerciseError(ValueError):
    pass


def keys(defn: definitions.ReactionDefinition, arrays: dict[str, dict[str, np.ndarray]], maps: list[int]) -> list[dict]:
    """The keys of every exercise type `defn` lists that can be built, given each step's stored arrays
    (step id -> name -> values, as `lesson.assemble` makes them) and the atoms' map numbers by row."""
    wanted = set(defn.exercises)
    row = {number: i for i, number in enumerate(maps)}
    found: list[dict] = []
    if wanted & {"EX-S01", "EX-S02", "EX-S03"}:
        for step in defn.steps:
            if step.kind == "static":
                found += _stereocentres(defn, step, arrays[step.id]["positions"][0], row, wanted)
    makers = {"EX-R3-ANTI": _anti, "EX-C01": _butane, "EX-C02": _butane, "EX-R1-PRODUCT": _sn2_product,
              "EX-R3-PRODUCT": _e2_product, "EX-R5-REGIO": _regio, "EX-R7-REGIO": _regio}
    for name in defn.exercises:
        if name in makers:
            found += makers[name](defn, arrays, row, name)
        elif name.startswith("EX-R") and name.endswith("-ARROWS"):
            found += _arrows(defn, arrays, row, name)
    return found


def _stereocentres(defn, step, positions: np.ndarray, row: dict[int, int], wanted: set[str]) -> list[dict]:
    """EX-S02, EX-S03 and EX-S01 for each stereocentre of the isomer of the static step `step`."""
    labels = structures.cip_labels(defn.intermediates[step.source].mol)
    found = []
    for centre, label in sorted(labels.items()):
        rows = priorities(defn, step.source, centre, positions, row, label, step.id)
        if "EX-S02" in wanted:
            found.append({"id": "EX-S02", "template": "ORI", "validator": "VAL-ORIENT", "step": step.id,
                          "centre": row[centre], "away": rows[3], "tolerance": ORIENT_TOLERANCE})
        if "EX-S03" in wanted:
            found.append({"id": "EX-S03", "template": "RNK", "validator": "VAL-RANK", "step": step.id,
                          "centre": row[centre], "answer": rows})
        if "EX-S01" in wanted:
            found.append({"id": "EX-S01", "template": "LAB", "validator": "VAL-CIP", "step": step.id,
                          "centre": row[centre], "priorities": rows, "answer": label})
    return found


def priorities(defn, key: str, centre: int, positions: np.ndarray | None, row: dict[int, int], label: str,
               where: str) -> list[int]:
    """The rows of stereocentre `centre`'s four neighbours in intermediate `key`, highest CIP priority first
    (rule 1a), checked to give `label` with the atoms at `positions` (unless None)."""
    mol = Chem.Mol(definitions.numbered(defn, key))
    Chem.Kekulize(mol, clearAromaticFlags=True)
    index = {atom.GetAtomMapNum(): atom.GetIdx() for atom in mol.GetAtoms()}
    neighbours = [n.GetIdx() for n in mol.GetAtomWithIdx(index[centre]).GetNeighbors()]
    spheres = {n: _spheres(mol, index[centre], n) for n in neighbours}
    ranked = sorted(neighbours, key=lambda n: spheres[n], reverse=True)
    if len(ranked) != 4 or any(spheres[a] == spheres[b] for a, b in zip(ranked, ranked[1:])):
        raise ExerciseError(f"{where}: atom {centre} needs four neighbours that rule 1a ranks apart")
    rows = [row[mol.GetAtomWithIdx(n).GetAtomMapNum()] for n in ranked]
    if positions is not None and handedness(np.asarray(positions, float), row[centre], rows) != label:
        raise ExerciseError(f"{where}: the priorities around atom {centre} do not give its label {label}")
    return rows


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


def _anti(defn, arrays, row: dict[int, int], name: str = "EX-R3-ANTI") -> list[dict]:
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
             "turn": {"axis": axis, "atoms": atoms, "start": best[1]}, "then": "play"}]


def _turn_to(p: np.ndarray, quad: list[int], axis: list[int], atoms: list[int], target: float) -> float:
    """The turn about `axis` that takes the dihedral `quad` to `target` degrees."""
    now = validators.dihedral_angle(p, *quad)
    sense = np.sign(_short(validators.dihedral_angle(validators.turn(p, axis, atoms, 1.0), *quad) - now))
    return round(_short((target - now) * sense), 1) + 0.0


def _butane(defn, arrays, row: dict[int, int], name: str) -> list[dict]:
    """EX-C01 (syn to anti) or EX-C02 (anti to gauche) on the first step's dihedral a–b–c–d."""
    step = defn.steps[0]
    if len(step.dihedral) != 4:
        raise ExerciseError(f"{defn.id}: {name} needs a first step that turns a dihedral")
    a, b, c, d = step.dihedral
    side = _side(structures.bonds(definitions.numbered(defn, step.source)), b, c)
    if c in side:
        raise ExerciseError(f"{defn.id}: the b–c bond is in a ring, so its sides cannot turn rigidly")
    p = np.asarray(arrays[step.id]["positions"][0], float)
    quad, axis = [row[a], row[b], row[c], row[d]], [row[b], row[c]]
    atoms = sorted(row[n] for n in side if n != b)
    start = _turn_to(p, quad, axis, atoms, 0.0 if name == "EX-C01" else 180.0)
    key = {"id": name, "template": "CON", "validator": "VAL-DIHEDRAL", "step": step.id, "dihedral": quad,
           "target": 180.0 if name == "EX-C01" else 60.0, "tolerance": BUTANE_TOLERANCE,
           "turn": {"axis": axis, "atoms": atoms, "start": start}}
    if name == "EX-C02":
        key["absolute"] = True  # gauche either way round
    return [key]


def _sn2_product(defn, arrays, row: dict[int, int], name: str) -> list[dict]:
    """EX-R1-PRODUCT: R or S at the centre of the first step's collinear hint, in its product."""
    step = defn.steps[0]
    if len(step.collinear) != 3:
        raise ExerciseError(f"{defn.id}: {name} needs a collinear hint")
    centre = step.collinear[1]
    label = structures.cip_labels(defn.intermediates[step.target].mol).get(centre)
    if label is None:
        raise ExerciseError(f"{defn.id}: the product has no stereocentre at atom {centre}")
    # the label is the definition's, which gate 3 reads back from the 3D frames; the priorities only number
    # the product's groups, so they are not checked against a frame here
    rows = priorities(defn, step.target, centre, None, row, label, step.id)
    return [{"id": name, "template": "LAB", "validator": "VAL-CIP", "step": step.id, "centre": row[centre],
             "priorities": rows, "answer": label, "then": "play"}]


def _e2_product(defn, arrays, row: dict[int, int], name: str) -> list[dict]:
    """EX-R3-PRODUCT: E or Z, the double bond Cα=Cβ of the first step's anti-periplanar hint."""
    step = defn.steps[0]
    if len(step.anti_periplanar) != 4:
        raise ExerciseError(f"{defn.id}: {name} needs an anti_periplanar hint")
    _, beta, alpha, _ = step.anti_periplanar
    label = structures.bond_labels(defn.intermediates[step.target].mol).get((min(alpha, beta), max(alpha, beta)))
    if label is None:
        raise ExerciseError(f"{defn.id}: the product's Cα=Cβ bond has no E/Z label")
    return [{"id": name, "template": "PRD", "validator": "VAL-CHOICE", "step": step.id, "options": ["E", "Z"],
             "answer": label, "atoms": [row[beta], row[alpha]], "then": "play"}]


def _arrows(defn, arrays, row: dict[int, int], name: str) -> list[dict]:
    """EX-…-ARROWS: the arrow sets of the first step with arrows, as moves between sites by row, the
    definition's own set first."""
    from .analysis import arrows

    step = next((step for step in defn.steps if step.arrows and step.kind in ("irc", "scan")), None)
    if step is None:
        raise ExerciseError(f"{defn.id}: {name} needs a step with arrows")
    found, orders = definitions._derived(defn, step)
    written = arrows.moves_of(step.arrows, orders, structures.bond_orders(definitions.numbered(defn, step.target)))
    if written not in found:
        raise ExerciseError(f"{defn.id}: the written arrows are not among the derived sets")

    def site(site):
        return ["lp", row[site[1]]] if site[0] == "lp" else ["bond", *sorted((row[site[1]], row[site[2]]))]

    def moves(found_set):
        return sorted(([site(source), site(sink)] for source, sink, n in found_set for _ in range(n)), key=str)

    ordered = [written] + [other for other in found if other != written]
    return [{"id": name, "template": "ARR", "validator": "VAL-ARROW", "step": step.id,
             "sets": [moves(found_set) for found_set in ordered], "then": "play"}]


def _regio(defn, arrays, row: dict[int, int], name: str) -> list[dict]:
    """EX-R5-REGIO or EX-R7-REGIO: the candidate atom that a forming bond reaches, in the first step
    where one does. Hydroboration: the two carbons of the alkene boron adds across. Epoxide opening:
    the two carbons of the ring whose oxygen loses one of them."""
    for step in defn.steps:
        before = definitions.numbered(defn, step.source)
        atoms = {atom.GetAtomMapNum(): atom for atom in before.GetAtoms()}
        orders = structures.bond_orders(before)
        if name == "EX-R5-REGIO":
            boron = [n for pair in step.forming for n in pair if atoms[n].GetSymbol() == "B"]
            alkene = [sorted(pair) for pair, order in orders.items() if order == 2
                      and all(atoms[n].GetSymbol() == "C" for n in pair)]
            if not boron or len(alkene) != 1:
                continue
            candidates = alkene[0]
            answer = next(n for pair in step.forming if boron[0] in pair for n in pair if n != boron[0])
            extra = {}
        else:
            ring = [atom for atom in before.GetAtoms() if atom.GetSymbol() == "O" and atom.IsInRingSize(3)]
            if not ring:
                continue
            candidates = sorted(n.GetAtomMapNum() for n in ring[0].GetNeighbors() if n.GetSymbol() == "C")
            hit = [n for pair in step.forming for n in pair if n in candidates]
            if len(hit) != 1:
                continue
            answer = hit[0]
            extra = {"condition": "acid" if ring[0].GetFormalCharge() > 0 else "base"}
        if answer not in candidates:
            continue
        return [{"id": name, "template": "PRD", "validator": "VAL-CHOICE", "step": step.id,
                 "options": [row[n] for n in candidates], "answer": row[answer], **extra, "then": "play"}]
    raise ExerciseError(f"{defn.id}: no step where {name}'s reagent bonds to one of two candidates")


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
