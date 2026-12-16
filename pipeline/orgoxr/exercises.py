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
- **EX-S04** (label, VAL-CIP), for each isomer with two stereocentres: both centres, their priorities, and the
  two labels, as "R,S" in the order of the centres' map numbers.
- **EX-S05** (superimpose, VAL-RMSD), for a lesson with an enantiomer pair: two tasks, the first isomer against a
  copy of itself turned 120° about (1, 1, 1) (it superimposes), and against its enantiomer, turned the same way
  (it cannot: the closest a proper rotation brings them, `closest`, must exceed the tolerance, or the build
  stops).
- **EX-S06** (predict, VAL-CHOICE): identical, enantiomers or diastereomers, for each pair of isomers, and for
  each meso isomer against its own mirror image (identical).
- **EX-S07** (modify, VAL-CIP), for each isomer with one stereocentre whose four groups are apart (no ring
  through the centre): the centre, its priorities, each group's atoms (by priority), and the label the student
  must make by swapping groups: the other one. One swap, made as the client makes it, must give it.
- **EX-S09** (label, VAL-EZ): E or Z, for each double bond of each isomer with a label.
- **EX-S08** (orient, VAL-POSE), for each isomer the lesson's 2D drawing gives wedges: the turn (a quaternion) that
  takes the molecule's frame to the drawing's (x right, y up, z towards the viewer). It is the best fit (Kabsch,
  no mirror) of the stereocentres and the drawn atoms bonded to them to the drawing, each wedged atom lifted towards the viewer and each hashed one
  pushed away. An isomer is left out when a wedge or hash then points the wrong way: its conformer is not the one
  the drawing shows, so no turn alone matches it (2,3-dibromobutane's chiral pair). A lesson with none stops the build.
- **EX-C04** (set a conformation, VAL-DIHEDRAL and VAL-POSE), for a lesson that turns a dihedral a–b–c–d: the
  Newman projection of gauche (+60°) looking down b→c, b in front, d's group straight down; the turn as for
  EX-C01, from anti; the view (a quaternion) that the drawing shows; and the drawing itself, each group's angle on
  the page and its label.
- **EX-R3-ANTI** (set a conformation, VAL-DIHEDRAL), for an E2 step whose definition names the
  anti-periplanar H–Cβ–Cα–LG: the atoms on the Cα side of the Cα–Cβ bond, which the student turns,
  and the turn that starts them gauche (±60°) on the side where they keep farther from the other
  atoms. The step plays once the dihedral is within 20° of 180°.
- **EX-C01 and EX-C02** (set a conformation, VAL-DIHEDRAL), for a lesson that turns a dihedral a–b–c–d:
  the atoms on b's side, turned about b–c from syn (0°) to anti (180° ± 15°), or from anti to gauche
  (60° ± 15°, either way round).
- **EX-R1-PRODUCT** (label, VAL-CIP): the configuration of an SN2 product, at the centre of the step's
  collinear hint, from the product's label (which gate 3 reads back from the frames) and its priorities.
- **EX-R3-PRODUCT** (predict, VAL-EZ): E or Z, the label of the double bond an E2 forms between Cα
  and Cβ of its anti-periplanar hint.
- **EX-R1-ARROWS, EX-R3-ARROWS, EX-R6-ARROWS** (draw arrows, VAL-ARROW), on the first step that has arrows:
  every arrow set its intermediates allow (`analysis.arrows.derive`), the definition's own set first as the
  canonical one, the others (a cyclic step the other way round) as accepted alternatives.
- **EX-D-COMPARE** (draw arrows, VAL-ARROW) is not made here: it shows the density change, so `orgoxr density`
  writes its key, the same arrow sets with what each atom and bond gains or loses (`orgoxr.density.regions`).
- **EX-R5-REGIO and EX-R7-REGIO** (predict, VAL-CHOICE): which atom the reagent bonds to, picked among
  candidates: the two carbons of the alkene that boron adds across, or the two ring carbons of the
  epoxide the nucleophile opens (under acid when the ring oxygen carries a positive charge).
- **EX-R2-ARROWS, EX-R4-ARROWS, EX-R5-ARROWS, EX-R7-ARROWS, EX-R8-ARROWS**: as the other arrow types.
- **EX-C03, EX-C06 and EX-R1-PROFILE** (a point on the energy profile, VAL-PROFILE): the frames, counted through
  the lesson's steps, of the profile's highest point (EX-C03), or of each step's TS (EX-C06: either half-chair;
  EX-R1-PROFILE: the SN2's TS).
- **EX-C05** (set a conformation, VAL-AXEQ): the six-membered ring, the ring atom that carries a substituent and
  the substituent, which must end equatorial on a chair. The student moves along the ring flip; the lesson's
  first frame must fail and its last pass, or the build stops.
- **EX-C07** (rank, VAL-RANK): anti, gauche and syn, by the energy the lesson computed, the most stable first,
  with the frame that shows each: the lowest frame within 30° of 180° and of ±60°, the highest within 30° of 0°.
- **EX-R6-SCIS** (set a conformation, VAL-DIHEDRAL): as EX-C01, from s-trans (180°) to s-cis (0° ± 30°).
- **EX-R1-APPROACH, EX-R4-APPROACH and EX-R8-APPROACH** (choose an approach, VAL-APPROACH): the nucleophile, the carbon it attacks
  and the reference atom of the step's hint, with the window: the leaving group at 150–180° (collinear hint), or
  the carbonyl oxygen at 95–120° and within 30° of the normal to the carbon's other three bonds (attack-angle
  hint); the nucleophile's atoms, which the client holds still while the student turns the substrate; and how
  far from the carbon it is held. (The tests check that each lesson's own path passes where the new bond is 2.5 Å
  long; package tests build this lesson on random frames, so the compiler does not.)
- **EX-R4-PRODUCT** (predict, VAL-CHOICE): cis or trans, the two new C–Br bonds of a bromine addition, read from
  the product's 3D structure: on one side of the ring's mean plane, or on both.
- **EX-R6-ENDO** (predict, VAL-CHOICE): endo or exo, read from the step's TS. Endo when the dienophile's
  substituents lie on the side of its C=C towards the diene's middle C–C bond, exo when on the other side.
- **EX-R2-FACES** (predict, VAL-CHOICE): what water's attack on each face of a planar carbocation gives: the same
  product, when the carbon is no stereocentre in the product, or two enantiomers.

The keys of a stereochemistry lesson come isomer by isomer and centre by centre (orient, rank, label); the
others in the order the definition lists them. Keys of a reaction lesson say when the step plays: once
answered (`"then": "play"`).
"""

from __future__ import annotations

import numpy as np
from rdkit import Chem

from . import definitions, structures, validators

BUILT = ("EX-S02", "EX-S03", "EX-S01", "EX-R3-ANTI", "EX-C01", "EX-C02", "EX-R1-PRODUCT", "EX-R3-PRODUCT",
         "EX-R5-REGIO", "EX-R7-REGIO", "EX-R1-ARROWS", "EX-R3-ARROWS", "EX-R6-ARROWS", "EX-R2-ARROWS", "EX-R5-ARROWS",
         "EX-R7-ARROWS", "EX-R8-ARROWS", "EX-C03", "EX-C05", "EX-C06", "EX-C07", "EX-R1-PROFILE", "EX-R6-SCIS",
         "EX-R1-APPROACH", "EX-R8-APPROACH", "EX-R6-ENDO", "EX-R2-FACES", "EX-S04", "EX-S05", "EX-S06", "EX-S07",
         "EX-S09", "EX-S08", "EX-C04", "EX-R4-ARROWS", "EX-R4-APPROACH", "EX-R4-PRODUCT")  # the types with keys so far
ORIENT_TOLERANCE = 25.0  # degrees, the catalog's default for VAL-ORIENT
ANTI, ANTI_TOLERANCE = 180.0, 20.0  # degrees: H–C–C–LG for EX-R3-ANTI
GAUCHE = (60.0, -60.0)  # degrees: where EX-R3-ANTI may start
BUTANE_TOLERANCE = 15.0  # degrees, for EX-C01 and EX-C02 (the catalog's anti 180 ± 15, gauche 45–75)
# EX-C01, EX-C02 and EX-R6-SCIS: the dihedral they start at and the one they ask for, the tolerance, either way round
CONFORMATIONS = {"EX-C01": (0.0, 180.0, BUTANE_TOLERANCE, False), "EX-C02": (180.0, 60.0, BUTANE_TOLERANCE, True),
                 "EX-R6-SCIS": (180.0, 0.0, 30.0, False)}
PROFILE_FRAMES = 3  # k of VAL-PROFILE: frames either side of the target
AXIAL = 30.0  # degrees from the ring normal within which a bond is axial (VAL-AXEQ)
# degrees, Nu–C–LG (VAL-APPROACH). The catalog starts at 160°, but SN2's computed TS (GFN2-xTB/ALPB(water)) has O–C–Br
# at 160° and its path dips to 156° just before, so a backside attack is anything within 30° of the C–LG axis.
SN2_WINDOW = (150.0, 180.0)
BURGI_DUNITZ = (95.0, 120.0, 30.0)  # degrees, Nu–C=O, and the most the attack may lean off the carbonyl's normal
HELD = (3.5, 6.5)  # Å: the nearest and farthest the client holds the nucleophile from the carbon
FACE_MARGIN = 0.3  # Å: how far off the ring's mean plane a new bond must reach for its face to be called
ENDO_MARGIN = 0.3  # Å: how far to one side the substituents must lie for endo or exo to be called
RMSD_TOLERANCE = 0.5  # Å, the catalog's VAL-RMSD default
SUPERPOSE_TURN = [0.5, 0.5, 0.5, 0.5]  # the quaternion (x, y, z, w) of 120° about (1, 1, 1): how EX-S05 turns its target
RELATIONS = ["identical", "enantiomers", "diastereomers"]  # EX-S06's options
POSE_TOLERANCE = 20.0  # degrees, the catalog's VAL-POSE default
LIFT = 0.8  # of a wedged bond's length: how far its far atom stands out of the page in the fitted drawing
NEWMAN = 60.0  # degrees: the gauche conformation EX-C04 draws
DEPTH = 8  # spheres that CIP rule 1a reads before it calls two branches equal


class ExerciseError(ValueError):
    pass


def keys(defn: definitions.ReactionDefinition, arrays: dict[str, dict[str, np.ndarray]], maps: list[int],
         steps: list[dict]) -> list[dict]:
    """The keys of every exercise type `defn` lists that can be built, given each step's stored arrays
    (step id -> name -> values, as `lesson.assemble` makes them), the atoms' map numbers by row, and the
    steps' manifest entries (for their TS frames)."""
    wanted = set(defn.exercises)
    row = {number: i for i, number in enumerate(maps)}
    found: list[dict] = []
    if wanted & {"EX-S01", "EX-S02", "EX-S03"}:
        for step in defn.steps:
            if step.kind == "static":
                found += _stereocentres(defn, step, arrays[step.id]["positions"][0], row, wanted)
    makers = {"EX-R3-ANTI": _anti, "EX-C01": _conformation, "EX-C02": _conformation, "EX-R6-SCIS": _conformation,
              "EX-R1-PRODUCT": _sn2_product, "EX-R3-PRODUCT": _e2_product, "EX-R5-REGIO": _regio,
              "EX-R7-REGIO": _regio, "EX-C05": _chair, "EX-C07": _energy_order, "EX-R1-APPROACH": _approach,
              "EX-R8-APPROACH": _approach, "EX-R4-APPROACH": _approach, "EX-R4-PRODUCT": _faces_of_addition,
              "EX-R6-ENDO": _endo, "EX-R2-FACES": _faces, "EX-S04": _both_centres,
              "EX-S05": _superimpose, "EX-S06": _relations, "EX-S07": _swaps, "EX-S09": _alkenes, "EX-S08": _drawn_views,
              "EX-C04": _newman}
    for name in defn.exercises:
        if name in makers:
            found += makers[name](defn, arrays, row, name)
        elif name in ("EX-C03", "EX-C06", "EX-R1-PROFILE"):
            found += _profile(defn, arrays, row, name, steps)
        elif name.startswith("EX-R") and name.endswith("-ARROWS"):
            found += [arrow_key(defn, row, name)]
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
    """R or S, from the 3D positions and the centre's neighbours in priority order (`validators.configuration`)."""
    return validators.configuration(positions, centre, priorities)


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


def _conformation(defn, arrays, row: dict[int, int], name: str) -> list[dict]:
    """EX-C01 (syn to anti), EX-C02 (anti to gauche) or EX-R6-SCIS (s-trans to s-cis) on the first step's
    dihedral a–b–c–d."""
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
    begin, target, tolerance, absolute = CONFORMATIONS[name]
    key = {"id": name, "template": "CON", "validator": "VAL-DIHEDRAL", "step": step.id, "dihedral": quad,
           "target": target, "tolerance": tolerance,
           "turn": {"axis": axis, "atoms": atoms, "start": _turn_to(p, quad, axis, atoms, begin)}}
    if absolute:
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
    return [{"id": name, "template": "PRD", "validator": "VAL-EZ", "step": step.id, "atoms": [row[beta], row[alpha]],
             "answer": label, "then": "play"}]


def arrow_key(defn, row: dict[int, int], name: str) -> dict:
    """EX-…-ARROWS and EX-D-COMPARE: the arrow sets of the first step with arrows, as moves between sites by row, the
    definition's own set first."""
    from .analysis import arrows

    step = next((step for step in defn.steps if step.arrows and step.complete), None)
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
    return {"id": name, "template": "ARR", "validator": "VAL-ARROW", "step": step.id,
            "sets": [moves(found_set) for found_set in ordered], "then": "play"}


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


def _isomers(defn, arrays) -> list[tuple]:
    """Each static step of a stereochemistry lesson, with its intermediate's key and its positions."""
    return [(step, step.source, np.asarray(arrays[step.id]["positions"][0], float))
            for step in defn.steps if step.kind == "static"]


def _both_centres(defn, arrays, row: dict[int, int], name: str) -> list[dict]:
    """EX-S04: both stereocentres of each isomer that has two."""
    found = []
    for step, key, positions in _isomers(defn, arrays):
        labels = structures.cip_labels(defn.intermediates[key].mol)
        if len(labels) != 2:
            continue
        centres = sorted(labels)
        found.append({"id": name, "template": "LAB", "validator": "VAL-CIP", "step": step.id,
                      "centres": [row[c] for c in centres],
                      "priorities": [priorities(defn, key, c, positions, row, labels[c], step.id) for c in centres],
                      "answer": ",".join(labels[c] for c in centres)})
    return found


def _kabsch(a: np.ndarray, b: np.ndarray) -> float:
    """The least RMSD (Å) between corresponding atoms of `a` and `b` that a proper rotation (no mirror) reaches."""
    a, b = a - a.mean(axis=0), b - b.mean(axis=0)
    u, _, vt = np.linalg.svd(a.T @ b)
    d = np.sign(np.linalg.det(vt.T @ u.T)) or 1.0
    turn = vt.T @ np.diag([1.0, 1.0, d]) @ u.T
    return float(np.sqrt((((a @ turn.T) - b) ** 2).sum(axis=1).mean()))


def _superimpose(defn, arrays, row: dict[int, int], name: str) -> list[dict]:
    """EX-S05: the first isomer of an enantiomer pair against a turned copy of itself, then against its enantiomer."""
    isomers = _isomers(defn, arrays)
    own = {key: structures.canonical(defn.intermediates[key].mol) for _, key, _ in isomers}
    mirror = {key: structures.canonical(defn.intermediates[key].mol, mirror=True) for _, key, _ in isomers}
    pair = next(((a, b) for i, a in enumerate(isomers) for b in isomers[i + 1:] if mirror[a[1]] == own[b[1]]), None)
    if pair is None:
        raise ExerciseError(f"{defn.id}: {name} needs an enantiomer pair")
    (first, _, p), (other, _, q) = pair
    closest = _kabsch(p, q)
    if closest <= RMSD_TOLERANCE:
        raise ExerciseError(f"{defn.id}: the enantiomers come within {closest:.2f} Å of each other")
    common = {"id": name, "template": "SUP", "validator": "VAL-RMSD", "step": first.id, "turn": SUPERPOSE_TURN,
              "tolerance": RMSD_TOLERANCE}
    return [{**common, "other": first.id, "answer": "superimposable"},
            {**common, "other": other.id, "answer": "impossible", "closest": round(closest, 2)}]


def _relations(defn, arrays, row: dict[int, int], name: str) -> list[dict]:
    """EX-S06: how each pair of isomers relate, then each meso isomer against its own mirror image."""
    isomers = _isomers(defn, arrays)
    own = {key: structures.canonical(defn.intermediates[key].mol) for _, key, _ in isomers}
    mirror = {key: structures.canonical(defn.intermediates[key].mol, mirror=True) for _, key, _ in isomers}
    found = []
    for i, (a, key_a, _) in enumerate(isomers):
        for b, key_b, _ in isomers[i + 1:]:
            kind = ("identical" if own[key_a] == own[key_b] else "enantiomers" if mirror[key_a] == own[key_b]
                    else "diastereomers")
            found.append({"id": name, "template": "PRD", "validator": "VAL-CHOICE", "step": a.id, "other": b.id,
                          "options": RELATIONS, "answer": kind})
    for step, key, _ in isomers:
        if own[key] == mirror[key] and structures.cip_labels(defn.intermediates[key].mol):
            found.append({"id": name, "template": "PRD", "validator": "VAL-CHOICE", "step": step.id, "other": step.id,
                          "mirror": True, "options": RELATIONS, "answer": "identical"})
    return found


def _swap(positions: np.ndarray, centre: int, a: list[int], b: list[int], degrees: float = 180.0) -> np.ndarray:
    """`positions` with groups `a` and `b` (their first atoms bonded to `centre`) turned `degrees` about the
    line through the centre that bisects their bonds: at 180° each takes the other's place. How the client swaps
    them."""
    p = np.asarray(positions, float)
    u, v = (p[g[0]] - p[centre] for g in (a, b))
    axis = u / np.linalg.norm(u) + v / np.linalg.norm(v)
    end = p[centre] + axis
    q = np.vstack([p, end])
    return validators.turn(q, [centre, len(p)], list(a) + list(b), degrees)[:-1]


def _swaps(defn, arrays, row: dict[int, int], name: str) -> list[dict]:
    """EX-S07: for each isomer with one stereocentre, the groups to swap and the label to make."""
    found = []
    number = {r: n for n, r in row.items()}
    for step, key, positions in _isomers(defn, arrays):
        labels = structures.cip_labels(defn.intermediates[key].mol)
        if len(labels) != 1:
            continue
        (centre, label), = labels.items()
        ranked = priorities(defn, key, centre, positions, row, label, step.id)
        graph = structures.bonds(definitions.numbered(defn, key))
        groups = []
        for first in ranked:
            side = _side(graph, number[first], centre)
            if centre in side:
                raise ExerciseError(f"{defn.id}: a ring runs through atom {centre}, so {name}'s groups cannot swap")
            groups.append([first] + sorted(row[n] for n in side if n != number[first]))
        target = "S" if label == "R" else "R"
        swapped = _swap(positions, row[centre], groups[0], groups[1])
        if validators.configuration(swapped, row[centre], ranked) != target:
            raise ExerciseError(f"{defn.id}: one swap at atom {centre} does not give {target}")
        found.append({"id": name, "template": "MOD", "validator": "VAL-CIP", "step": step.id, "centre": row[centre],
                      "priorities": ranked, "groups": groups, "answer": target})
    return found


def _alkenes(defn, arrays, row: dict[int, int], name: str) -> list[dict]:
    """EX-S09: E or Z, each labelled double bond of each isomer."""
    return [{"id": name, "template": "LAB", "validator": "VAL-EZ", "step": step.id, "atoms": [row[a], row[b]],
             "answer": label}
            for step, key, _ in _isomers(defn, arrays)
            for (a, b), label in sorted(structures.bond_labels(defn.intermediates[key].mol).items())]


def _quaternion(turn: np.ndarray) -> list[float]:
    """A rotation matrix as a quaternion (x, y, z, w), w ≥ 0, rounded to 6 places."""
    from scipy.spatial.transform import Rotation

    q = Rotation.from_matrix(turn).as_quat()
    return [round(float(v), 6) + 0.0 for v in (q if q[3] >= 0 else -q)]


def _drawn_views(defn, arrays, row: dict[int, int], name: str) -> list[dict]:
    """EX-S08: for each isomer with wedges in the lesson's drawing, the turn from the molecule to the drawing."""
    from . import depiction

    drawing = depiction.depict(defn)
    every = [i for i, c in enumerate(drawing.coords) if c is not None]
    whole = np.array([[drawing.coords[i][0], -drawing.coords[i][1]] for i in every])
    near = np.linalg.norm(whole[:, None] - whole[None], axis=-1) + np.eye(len(every)) * 1e9
    bond = float(np.median(near.min(axis=1)))  # the drawing's bond length, in its units
    number = {r: n for n, r in row.items()}
    found = []
    for step, key, positions in _isomers(defn, arrays):
        wedges = drawing.stereo.get(key, [])
        if not wedges:
            continue
        # the stereocentres and the drawn atoms bonded to them: what a wedge-dash drawing is about
        graph = structures.bonds(definitions.numbered(defn, key))
        centres = {w["atoms"][0] for w in wedges}
        drawn = sorted(centres | {row[n] for pair in graph for n in pair if any(row[m] in centres for m in pair)
                                  and drawing.coords[row[n]] is not None})
        flat = np.array([[drawing.coords[i][0], -drawing.coords[i][1], 0.0] for i in drawn])  # y up
        p = positions[drawn]
        page = flat * (1.5 / bond)  # Å
        for wedge in wedges:
            a, b = (drawn.index(i) for i in wedge["atoms"])
            page[b, 2] = page[a, 2] + (1 if wedge["style"] == "wedge" else -1) * LIFT * float(np.linalg.norm(p[b] - p[a]))
        centred = p - p.mean(axis=0)
        u, _, vt = np.linalg.svd(centred.T @ (page - page.mean(axis=0)))
        turn = vt.T @ np.diag([1.0, 1.0, np.sign(np.linalg.det(vt.T @ u.T)) or 1.0]) @ u.T
        seen = centred @ turn.T
        signs = [(seen[b, 2] - seen[a, 2]) * (1 if w["style"] == "wedge" else -1)
                 for w in wedges for a, b in [tuple(drawn.index(i) for i in w["atoms"])]]
        if min(signs) <= 0:  # the conformer is not the one the drawing shows: no turn alone matches it
            continue
        found.append({"id": name, "template": "ORI", "validator": "VAL-POSE", "step": step.id, "pose": _quaternion(turn),
                      "tolerance": POSE_TOLERANCE})
    if not found:
        raise ExerciseError(f"{defn.id}: no isomer can be turned to match its drawing")
    return found


def _newman(defn, arrays, row: dict[int, int], name: str) -> list[dict]:
    """EX-C04: gauche as a Newman projection down b→c of the first step's dihedral a–b–c–d."""
    key = _conformation(defn, arrays, row, "EX-C01")[0]  # for its dihedral, axis and turning atoms
    quad, axis, atoms = key["dihedral"], key["turn"]["axis"], key["turn"]["atoms"]
    p = np.asarray(arrays[defn.steps[0].id]["positions"][0], float)
    front, back = axis
    towards = (p[front] - p[back]) / np.linalg.norm(p[front] - p[back])
    down = p[quad[3]] - p[back]
    down -= (down @ towards) * towards
    up = -down / np.linalg.norm(down)
    turn = np.array([np.cross(up, towards), up, towards])  # rows: the viewer's x, y, z in the molecule's frame
    gauche = validators.turn(p, axis, atoms, _turn_to(p, quad, axis, atoms, NEWMAN))
    mol = definitions.numbered(defn, defn.steps[0].source)
    number = {r: n for n, r in row.items()}
    index = {atom.GetAtomMapNum(): atom for atom in mol.GetAtoms()}

    def groups(centre: int, other: int) -> list[list]:
        found = []
        for neighbour in index[number[centre]].GetNeighbors():
            if row[neighbour.GetAtomMapNum()] == other:
                continue
            seen = turn @ (gauche[row[neighbour.GetAtomMapNum()]] - gauche[centre])
            hydrogens = sum(other.GetSymbol() == "H" for other in neighbour.GetNeighbors())
            label = "H" if neighbour.GetSymbol() == "H" else neighbour.GetSymbol() + ("H" + "  ₂₃"[hydrogens].strip()
                                                                                       if hydrogens else "")
            found.append([round(float(np.degrees(np.arctan2(seen[1], seen[0]))), 1) + 0.0, label])
        return sorted(found)

    return [{"id": name, "template": "CON", "validator": "VAL-POSE", "step": defn.steps[0].id, "pose": _quaternion(turn),
             "tolerance": POSE_TOLERANCE,
             "conformation": {"dihedral": quad, "target": NEWMAN, "tolerance": BUTANE_TOLERANCE,
                              "turn": {"axis": axis, "atoms": atoms, "start": _turn_to(p, quad, axis, atoms, 180.0)}},
             "newman": {"front": groups(front, back), "back": groups(back, front)}}]


def _through(defn, arrays) -> tuple[list[int], np.ndarray, np.ndarray]:
    """Each step's first frame counted through the lesson's steps in order, and every frame's energy and
    positions in that order."""
    offsets, energies, positions = [], [], []
    for step in defn.steps:
        offsets.append(sum(len(e) for e in energies))
        energies.append(np.asarray(arrays[step.id]["energy"], float))
        positions.append(np.asarray(arrays[step.id]["positions"], float))
    return offsets, np.concatenate(energies), np.concatenate(positions)


def _profile(defn, arrays, row: dict[int, int], name: str, steps: list[dict]) -> list[dict]:
    """EX-C03 (the profile's highest point), EX-C06 or EX-R1-PROFILE (each step's TS), as frames counted through
    the lesson."""
    offsets, energy, _ = _through(defn, arrays)
    if name == "EX-C03":
        targets = [int(np.argmax(energy))]
    else:
        targets = [offset + entry["ts_frame"] for offset, entry in zip(offsets, steps) if entry["ts_frame"] is not None]
    if not targets:
        raise ExerciseError(f"{defn.id}: {name} needs a step with a TS")
    return [{"id": name, "template": "PRO", "validator": "VAL-PROFILE", "step": defn.steps[0].id, "targets": targets,
             "k": PROFILE_FRAMES}]


def _chair(defn, arrays, row: dict[int, int], name: str) -> list[dict]:
    """EX-C05: the six-membered ring, its atom with a substituent, and the substituent, which must end equatorial."""
    mol = definitions.numbered(defn, defn.steps[0].source)
    number = {atom.GetIdx(): atom.GetAtomMapNum() for atom in mol.GetAtoms()}
    for ring in mol.GetRingInfo().AtomRings():
        if len(ring) != 6:
            continue
        for k in ring:
            out = [n for n in mol.GetAtomWithIdx(k).GetNeighbors() if n.GetIdx() not in ring and n.GetAtomicNum() > 1]
            if len(out) == 1:
                key = {"id": name, "template": "CON", "validator": "VAL-AXEQ", "step": defn.steps[0].id,
                       "ring": [row[number[i]] for i in ring], "atom": row[number[k]],
                       "substituent": row[number[out[0].GetIdx()]], "answer": "equatorial", "tolerance": AXIAL}
                _, _, positions = _through(defn, arrays)
                ends = [validators.axeq(positions[i], key["ring"], key["atom"], key["substituent"], "equatorial",
                                        AXIAL).passed for i in (0, -1)]
                if ends != [False, True]:
                    raise ExerciseError(f"{defn.id}: {name} needs a lesson that starts axial and ends equatorial")
                return [key]
    raise ExerciseError(f"{defn.id}: {name} needs a six-membered ring with one substituent")


def _energy_order(defn, arrays, row: dict[int, int], name: str) -> list[dict]:
    """EX-C07: anti, gauche and syn in order of the energy the lesson computed, each with the frame that shows it."""
    a, b, c, d = defn.steps[0].dihedral
    _, energy, positions = _through(defn, arrays)
    turns = np.array([abs(validators.dihedral_angle(p, row[a], row[b], row[c], row[d])) for p in positions])
    items = {}
    for item, target, pick in (("anti", 180.0, np.argmin), ("gauche", 60.0, np.argmin), ("syn", 0.0, np.argmax)):
        near = np.flatnonzero(np.abs(turns - target) <= 30.0)
        if not len(near):
            raise ExerciseError(f"{defn.id}: {name} finds no {item} frame")
        items[item] = int(near[pick(energy[near])])
    order = sorted(items, key=lambda item: energy[items[item]])
    return [{"id": name, "template": "RNK", "validator": "VAL-RANK", "step": defn.steps[0].id, "answer": order,
             "items": items, "energies": {item: round(float(energy[frame]), 2) + 0.0 for item, frame in items.items()}}]


def _approach(defn, arrays, row: dict[int, int], name: str) -> list[dict]:
    """EX-R1-APPROACH, EX-R4-APPROACH or EX-R8-APPROACH, on the first step with a collinear hint (SN2, the bromide
    that opens a bromonium ion) or an attack-angle hint (carbonyl)."""
    step = next((s for s in defn.steps if len(s.collinear) == 3 or len(s.attack_angle) == 4), defn.steps[0])
    source = definitions.numbered(defn, step.source)
    index = {atom.GetAtomMapNum(): atom.GetIdx() for atom in source.GetAtoms()}
    plane, normal = None, None
    if len(step.collinear) == 3:
        nucleophile, centre, reference = step.collinear
        low, high = SN2_WINDOW
    elif len(step.attack_angle) == 4:
        nucleophile, centre, reference, _ = step.attack_angle
        low, high, normal = BURGI_DUNITZ
        others = [n.GetAtomMapNum() for n in source.GetAtomWithIdx(index[centre]).GetNeighbors()]
        if len(others) != 3:
            raise ExerciseError(f"{defn.id}: {name} needs a trigonal carbon")
        plane = [row[n] for n in others]
    else:
        raise ExerciseError(f"{defn.id}: {name} needs a collinear or an attack-angle hint")
    fragment = next(part for part in Chem.GetMolFrags(source) if index[nucleophile] in part)
    if index[centre] in fragment:
        raise ExerciseError(f"{defn.id}: {name} needs a nucleophile apart from the substrate")
    p = np.asarray(arrays[step.id]["positions"], float)
    reach = np.linalg.norm(p[:, row[nucleophile]] - p[:, row[centre]], axis=1)
    return [{"id": name, "template": "APP", "validator": "VAL-APPROACH", "step": step.id, "nucleophile": row[nucleophile],
           "centre": row[centre], "reference": row[reference], "low": low, "high": high,
           **({"plane": plane, "normal": normal} if plane else {}),
           "fragment": sorted(row[source.GetAtomWithIdx(i).GetAtomMapNum()] for i in fragment),
           "distance": round(float(np.clip(reach[0], *HELD)), 2), "then": "play"}]


def _faces_of_addition(defn, arrays, row: dict[int, int], name: str) -> list[dict]:
    """EX-R4-PRODUCT: whether the two atoms that add to a ring's double bond end on one face of the ring (cis) or
    on both (trans), read from the last frame, against the mean plane of the ring."""
    first, last = defn.steps[0], defn.steps[-1]
    bridge = structures.bridging(definitions.numbered(defn, first.source), first.forming)
    if not bridge:
        raise ExerciseError(f"{defn.id}: {name} needs an addition through a bridge")
    _, ends = bridge
    product = definitions.numbered(defn, last.target)
    ring = min((r for r in product.GetRingInfo().AtomRings()
                if set(ends) <= {product.GetAtomWithIdx(i).GetAtomMapNum() for i in r}), key=len, default=None)
    if ring is None:
        raise ExerciseError(f"{defn.id}: {name} needs a double bond in a ring")
    inside = [product.GetAtomWithIdx(i).GetAtomMapNum() for i in ring]
    added = {n for step in defn.steps for pair in step.forming for n in pair} - set(ends)
    bonded = structures.bonds(product)
    p = np.asarray(arrays[last.id]["positions"][-1], float)
    points = p[[row[n] for n in inside]]
    normal = np.linalg.svd(points - points.mean(axis=0))[2][-1]
    sides = [float((p[row[n]] - p[row[end]]) @ normal) for end in ends for n in added if frozenset((n, end)) in bonded]
    if len(sides) != 2 or min(map(abs, sides)) < FACE_MARGIN:
        raise ExerciseError(f"{defn.id}: {name} cannot tell which face each new bond is on ({sides})")
    return [{"id": name, "template": "PRD", "validator": "VAL-CHOICE", "step": last.id, "options": ["cis", "trans"],
             "answer": "cis" if sides[0] * sides[1] > 0 else "trans", "atoms": [row[n] for n in ends], "then": "play"}]


def _endo(defn, arrays, row: dict[int, int], name: str) -> list[dict]:
    """EX-R6-ENDO: endo or exo, read from the TS (the highest frame) of the first step that forms two bonds."""
    step = next((s for s in defn.steps if len(s.forming) == 2), None)
    if step is None:
        raise ExerciseError(f"{defn.id}: {name} needs a step that forms two bonds")
    graph = structures.bonds(definitions.numbered(defn, step.source))
    (p1, q1), (p2, q2) = step.forming
    if frozenset((q1, q2)) in graph:
        termini, ends = (p1, p2), (q1, q2)
    elif frozenset((p1, p2)) in graph:
        termini, ends = (q1, q2), (p1, p2)
    else:
        raise ExerciseError(f"{defn.id}: {name} needs a dienophile whose two carbons are bonded")
    near = {n: {m for pair in graph if n in pair for m in pair if m != n} for n in (*termini, *ends)}
    middle = [(x, y) for x in near[termini[0]] for y in near[termini[1]] if frozenset((x, y)) in graph]
    if len(middle) != 1:
        raise ExerciseError(f"{defn.id}: {name} finds no diene between atoms {termini}")
    mol = definitions.numbered(defn, step.source)
    heavy = {atom.GetAtomMapNum() for atom in mol.GetAtoms() if atom.GetAtomicNum() > 1}
    groups = sorted(n for end in ends for n in near[end] if n not in ends and n in heavy)
    if not groups:
        raise ExerciseError(f"{defn.id}: {name} needs a dienophile with substituents")
    energy = np.asarray(arrays[step.id]["energy"], float)
    p = np.asarray(arrays[step.id]["positions"][int(np.argmax(energy))], float)
    centre = (p[row[ends[0]]] + p[row[ends[1]]]) / 2
    towards = (p[row[middle[0][0]]] + p[row[middle[0][1]]]) / 2 - (p[row[termini[0]]] + p[row[termini[1]]]) / 2
    side = float(np.mean([(p[row[n]] - centre) @ towards for n in groups]) / np.linalg.norm(towards))
    if abs(side) < ENDO_MARGIN:
        raise ExerciseError(f"{defn.id}: the substituents lie too near the middle to call endo or exo ({side:.2f} Å)")
    return [{"id": name, "template": "PRD", "validator": "VAL-CHOICE", "step": step.id, "options": ["endo", "exo"],
             "answer": "endo" if side > 0 else "exo", "atoms": [row[n] for n in groups], "then": "play"}]


def _faces(defn, arrays, row: dict[int, int], name: str) -> list[dict]:
    """EX-R2-FACES: the step where a nucleophile bonds to a carbocation, and what its two faces give."""
    for step in defn.steps:
        source = definitions.numbered(defn, step.source)
        cations = {atom.GetAtomMapNum() for atom in source.GetAtoms()
                   if atom.GetSymbol() == "C" and atom.GetFormalCharge() == 1}
        hit = [n for pair in step.forming for n in pair if n in cations]
        if len(hit) == 1:
            stereo = hit[0] in structures.cip_labels(defn.intermediates[step.target].mol)
            return [{"id": name, "template": "PRD", "validator": "VAL-CHOICE", "step": step.id,
                     "options": ["The same product", "Two enantiomers"],
                     "answer": "Two enantiomers" if stereo else "The same product", "atoms": [row[hit[0]]],
                     "then": "play"}]
    raise ExerciseError(f"{defn.id}: {name} needs a step where a nucleophile bonds to a carbocation")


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
