"""Reactant and product complexes for bimolecular steps (pipeline stage 3).

With a collinear hint, the partner that is not bonded to the reacting centre sits
on the line of the hint: the nucleophile behind the carbon, opposite the leaving
group, or the leaving group behind the carbon, opposite the nucleophile; for E2,
the base beyond the hydrogen it takes, in line with the C–H bond. The partner's
own bonds tilt away from that line, as they would around a lone pair that points
at the centre. `engine.minimize` then relaxes the complex.

An anti-periplanar hint (H, Cβ, Cα, leaving group) first turns the substrate
about its Cβ–Cα bond until the hydrogen and the leaving group are anti. Which of
Cβ's hydrogens ends up anti decides the alkene, E or Z. The definition's hydrogen
is that one only by name: the hydrogens the pipeline numbers on Cβ are
interchangeable with it, so it takes whichever place gives the product's alkene.

When two forming bonds join the same two molecules (a cycloaddition such as
Diels–Alder, or a four-centre addition), no hint is needed: the smaller molecule
is stacked face to face on the larger, each forming pair GAP beyond its covalent
radii apart, with the two planes parallel. Four such poses exist (which face of
each molecule), and they give the product's new stereocentres different labels:
endo or exo, and which enantiomer of the mapped product. The pose is the one whose
labels are the product's in the definition, so the definition's stereochemistry
decides it, as the product's E/Z decides the E2 conformer.

An attack-angle hint (nucleophile, centre, reference, degrees) puts the
nucleophile's molecule GAP beyond the radii from the centre, at that angle to the
centre→reference bond and out of the plane of the centre's neighbours: cyanide
at 107° to the C=O bond, Bürgi–Dunitz. Of the two faces, the one that gives the
next intermediate's CIP labels is kept.

A molecule that takes no part in the step but does in a later one (the water that
protonates R8's alkoxide) is placed first, by that later step's collinear hint, so
it is already where it will react: the water's H on the line to the carbonyl O.
A molecule placed against another moves with it when a later collinear placement
moves that one (R7b: the methanol behind C2, and the one beside it, move with the
epoxide as it goes onto the acid's proton). When placed molecules overlap, each
placement is turned about its placed atom, with what it carries, to where the
molecules lie farthest apart.

A step whose intermediate is one molecule (the Diels–Alder adduct) leaves it as
it embeds.

Dihedrals the definition names for the intermediate are set first, before any
placement, each by turning the far side of its middle bond: butadiene turned
s-cis for a Diels–Alder, where the embedding gives the s-trans conformer.
"""

from __future__ import annotations

import numpy as np
from ase import Atoms
from ase.data import covalent_radii
from scipy.spatial.transform import Rotation

from .. import definitions, structures
from ..definitions import ReactionDefinition, Step

GAP = 1.6  # Å between partner and centre, on top of the sum of their covalent radii
TILT = np.radians(70.0)  # between the partner's own bonds and the line of attack (110° at the partner)


def build(defn: ReactionDefinition, key: str, step: Step, seed: int = 0xC0FFEE) -> Atoms:
    """Intermediate `key` of `step` in its reactive pose, with atoms in map-number order."""
    mol = structures.embed(definitions.numbered(defn, key), seed)
    numbers, positions = structures.coordinates(mol)
    row = {number: i for i, number in enumerate(sorted(structures.atom_maps(mol)))}
    graph = {frozenset(row[n] for n in pair) for pair in structures.bonds(mol)}
    for *quad, value in defn.intermediates[key].dihedrals:
        positions = _turned(positions, graph, [row[n] for n in quad], float(value))
    other = step.target if key == step.source else step.source
    carried: dict[frozenset, list[frozenset]] = {}  # a molecule's map numbers -> the molecules placed against it
    moves: list[tuple[frozenset, int, int, int]] = []  # each placement on a line: molecule, placed atom, line's centre, far end
    positions = _spectators(defn, step, mol, numbers, positions, row, carried, moves)
    if len(step.collinear) == 3:
        positions = _collinear(defn, key, step, mol, numbers, positions, row, graph, carried, moves)
    elif len(step.attack_angle) == 4:
        nucleophile, centre, reference, angle = step.attack_angle
        positions = attack(positions, numbers, graph, row[nucleophile], row[centre], row[reference], float(angle),
                           definitions.numbered(defn, other))
    elif found := structures.bridging(mol, step.forming):
        atom, ends = found
        positions = over(positions, numbers, graph, row[atom], tuple(row[n] for n in ends), definitions.numbered(defn, other))
    elif pairs := structures.cycloaddition(mol, step.forming):
        positions = stacked(positions, numbers, graph, [(row[a], row[b]) for a, b in pairs],
                            definitions.numbered(defn, other))
    elif len(structures.fragments(mol)) > 1 and not _placed(defn, step, mol):
        raise ValueError(f"step {step.id}: nothing says how to place the molecules of {key}: "
                         "give a collinear or attack-angle hint, or two forming bonds between them")
    positions = _untangled(positions, moves, mol, numbers, row, carried)
    return Atoms(numbers=numbers, positions=positions)


def over(positions: np.ndarray, numbers, graph: set[frozenset[int]], atom: int, ends: tuple[int, int], product) -> np.ndarray:
    """`positions` with the molecule of `atom` end-on over the middle of the bond `ends` (rows), GAP beyond the
    radii along the normal of the bond's plane, the rest of that molecule pointing away: on whichever face
    gives `product` (the other intermediate, every atom numbered) its labels."""
    fragment = sorted(_fragment(graph, atom))
    middle = (positions[ends[0]] + positions[ends[1]]) / 2
    along = _unit(positions[ends[1]] - positions[ends[0]])
    normal = _plane_normal(positions, ends, graph, along)
    distance = covalent_radii[numbers[atom]] + np.mean([covalent_radii[numbers[k]] for k in ends]) + GAP
    own = positions[fragment] - positions[atom]
    expected = structures.cip_labels(product)
    for face in (1.0, -1.0):
        trial = positions.copy()
        turned = own if len(fragment) == 1 else own @ _rotation(_unit(own.sum(axis=0)), face * normal).T
        trial[fragment] = middle + face * distance * normal + turned
        if structures.cip_labels_from_3d(product, trial) == expected:
            return trial
    raise ValueError(f"neither face of the double bond gives the product's stereocentres {expected}")


def attack(positions: np.ndarray, numbers, graph: set[frozenset[int]], nucleophile: int, centre: int, reference: int,
           angle: float, product) -> np.ndarray:
    """`positions` with the nucleophile's molecule moved so that the nucleophile (a row) sits GAP beyond the
    radii from `centre`, at `angle` degrees to the centre→reference bond, out of the plane of the centre and
    its neighbours: on whichever face gives `product` (the next intermediate, every atom numbered) its labels."""
    fragment = sorted(_fragment(graph, nucleophile))
    along = _unit(positions[reference] - positions[centre])
    normal = _plane_normal(positions, (centre,), graph, along)
    distance = covalent_radii[numbers[nucleophile]] + covalent_radii[numbers[centre]] + GAP
    expected = structures.cip_labels(product)
    for face in (1.0, -1.0):
        line = np.cos(np.radians(angle)) * along + face * np.sin(np.radians(angle)) * normal
        trial = positions.copy()
        trial[fragment] = place(positions[fragment], fragment.index(nucleophile), positions[centre],
                                positions[centre] - line, distance)
        if structures.cip_labels_from_3d(product, trial) == expected:
            return trial
    raise ValueError(f"neither face of the attack gives the product's stereocentres {expected}")


def _spectators(defn: ReactionDefinition, step: Step, mol, numbers, positions: np.ndarray,
                row: dict[int, int], carried: dict[frozenset, list[frozenset]], moves: list) -> np.ndarray:
    """Molecules that take no part in `step` but do in a later step with a collinear hint, placed by that
    hint: the water of R8's proton transfer goes onto the carbonyl oxygen before the cyanide arrives. Each
    molecule moved is recorded in `carried` against the molecule it was placed on, and in `moves`."""
    reacting = {n for pair in step.forming | step.breaking for n in pair}
    molecules = structures.fragments(mol)
    for later in defn.steps[defn.steps.index(step) + 1:]:
        if len(later.collinear) != 3:
            continue
        first, centre, last = later.collinear
        holder = next(m for m in molecules if centre in m)
        for partner, opposite in ((first, last), (last, first)):
            fragment = next(m for m in molecules if partner in m)
            if centre in fragment or (fragment & reacting and holder & reacting):
                continue  # both molecules take part in this step: this step's own hint places them
            rows = [row[n] for n in sorted(fragment)]
            distance = covalent_radii[numbers[row[partner]]] + covalent_radii[numbers[row[centre]]] + GAP
            positions = _moved(positions, rows, rows.index(row[partner]), positions[row[centre]],
                               positions[row[opposite]], distance, _riders(carried, fragment, row))
            carried.setdefault(frozenset(holder), []).append(frozenset(fragment))
            moves.append((frozenset(fragment), partner, centre, opposite))
    return positions


def _placed(defn: ReactionDefinition, step: Step, mol) -> bool:
    """Whether later steps' collinear hints place the molecules of `mol` that take no part in `step`."""
    reacting = {n for pair in step.forming | step.breaking for n in pair}
    spectators = [m for m in structures.fragments(mol) if not m & reacting]
    hinted = {n for later in defn.steps[defn.steps.index(step) + 1:] if len(later.collinear) == 3 for n in later.collinear}
    return bool(spectators) and all(m & hinted for m in spectators)


def stacked(positions: np.ndarray, numbers, graph: set[frozenset[int]], pairs: list[tuple[int, int]],
            product) -> np.ndarray:
    """`positions` with the smaller molecule moved face to face onto the larger. `pairs` are the two
    forming bonds as rows (a, b), a in the larger molecule. b₁→b₂ lies parallel to a₁→a₂, both planes
    (the forming atoms and their neighbours) are parallel, and the smaller molecule sits GAP beyond
    the covalent radii along the larger one's normal. Of the four poses (either face of each), the
    first whose stereocentres, read with the bonds of `product` (the other intermediate, every atom
    numbered), carry the product's labels."""
    (a1, b1), (a2, b2) = pairs
    moving = sorted(_fragment(graph, b1))
    expected = (structures.cip_labels(product), structures.bond_labels(product))
    x_a, x_b = _unit(positions[a2] - positions[a1]), _unit(positions[b2] - positions[b1])
    normal_a, normal_b = (_plane_normal(positions, atoms, graph, x) for atoms, x in (((a1, a2), x_a), ((b1, b2), x_b)))
    centre_a, centre_b = (positions[a1] + positions[a2]) / 2, (positions[b1] + positions[b2]) / 2
    distance = np.mean([covalent_radii[numbers[a]] + covalent_radii[numbers[b]] for a, b in pairs]) + GAP
    own = np.stack([x_b, normal_b, np.cross(x_b, normal_b)])
    for face in (1.0, -1.0):
        for flip in (1.0, -1.0):
            target = np.stack([x_a, flip * normal_a, np.cross(x_a, flip * normal_a)])
            trial = positions.copy()
            trial[moving] = (positions[moving] - centre_b) @ (target.T @ own).T + centre_a + face * distance * normal_a
            found = (structures.cip_labels_from_3d(product, trial), structures.bond_labels_from_3d(product, trial))
            if found == expected:
                return trial
    raise ValueError(f"no stacked pose gives the product's stereocentres {expected[0]}")


def _collinear(defn: ReactionDefinition, key: str, step: Step, mol, numbers, positions: np.ndarray,
               row: dict[int, int], graph: set[frozenset[int]],
               carried: dict[frozenset, list[frozenset]] | None = None, moves: list | None = None) -> np.ndarray:
    """The partner placed on the line of the step's collinear hint, after the anti-periplanar turn. The
    molecules in `carried` against the partner move with it; the placement is recorded in `moves`."""
    first, centre, last = step.collinear
    chain = [row[n] for n in step.anti_periplanar]
    if chain and all(frozenset(pair) in graph for pair in zip(chain, chain[1:])):
        other = step.target if key == step.source else step.source
        hydrogens = definitions.spectator_hydrogens(defn).get(step.anti_periplanar[1], [])
        siblings = [row[n] for n in hydrogens] if numbers[chain[0]] == 1 else []
        positions = anti_periplanar(positions, chain, graph, siblings, definitions.numbered(defn, other))
    for partner, opposite in ((first, last), (last, first)):
        fragment = next(f for f in structures.fragments(mol) if partner in f)
        if centre in fragment:
            continue
        rows = [row[n] for n in sorted(fragment)]
        distance = covalent_radii[numbers[row[partner]]] + covalent_radii[numbers[row[centre]]] + GAP
        positions = _moved(positions, rows, rows.index(row[partner]), positions[row[centre]], positions[row[opposite]],
                           distance, _riders(carried or {}, fragment, row))
        if moves is not None:
            moves.append((frozenset(fragment), partner, centre, opposite))
    return positions


def _untangled(positions: np.ndarray, moves: list[tuple[frozenset, int, int, int]], mol, numbers,
               row: dict[int, int], carried: dict[frozenset, list[frozenset]]) -> np.ndarray:
    """`positions`, or, when two placed molecules overlap (atoms of different molecules closer than their
    covalent radii sum), each placement in turn turned about its placed atom, with the molecules it
    carries, to where the molecules lie farthest apart: about its line, or across it. In R7b the methanol
    for step 3 sits on the line of the O–H of the methanol behind C2, and lands in the epoxide when that
    O–H points back along the line. Placements stay as they are when nothing overlaps."""
    owner = np.zeros(len(numbers), dtype=int)
    for k, molecule in enumerate(structures.fragments(mol)):
        owner[[row[n] for n in molecule]] = k
    radii = covalent_radii[np.asarray(numbers)]
    other = owner[:, None] != owner[None, :]

    def clearance(trial: np.ndarray) -> float:
        gaps = np.linalg.norm(trial[:, None] - trial[None, :], axis=2) - radii[:, None] - radii[None, :]
        return float(gaps[other].min(initial=np.inf))

    if clearance(positions) >= 0:
        return positions
    for fragment, partner, centre, opposite in moves:
        rows = [row[n] for n in sorted(fragment)] + _riders(carried, fragment, row)
        pivot = positions[row[partner]]
        line = _unit(positions[row[centre]] - positions[row[opposite]])
        across = _unit(np.cross(line, np.eye(3)[np.argmin(np.abs(line))]))
        trials = [positions]
        for axis in (line, across, np.cross(line, across)):
            for angle in range(30, 360, 30):
                trial = positions.copy()
                trial[rows] = Rotation.from_rotvec(np.radians(angle) * axis).apply(positions[rows] - pivot) + pivot
                trials.append(trial)
        positions = max(trials, key=clearance)  # the first of equals: unturned, or turned least
    return positions


def _moved(positions: np.ndarray, rows: list[int], k: int, centre: np.ndarray, opposite: np.ndarray, distance: float,
           riders: list[int]) -> np.ndarray:
    """`positions` with the molecule at `rows` `place`d, and the rows in `riders` moved rigidly with it."""
    positions = positions.copy()
    before = positions[rows].copy()
    positions[rows] = place(before, k, centre, opposite, distance)
    if riders:
        axis = _unit(centre - opposite)
        moved = positions[riders] - before[k]
        if len(before) > 1:
            moved = moved @ _turn(before - before[k], k, axis).T
        positions[riders] = moved + centre + distance * axis
    return positions


def _riders(carried: dict[frozenset, list[frozenset]], molecule, row: dict[int, int]) -> list[int]:
    """Rows of the molecules placed against `molecule`, and of those placed against them in turn."""
    found, todo = [], list(carried.get(frozenset(molecule), []))
    while todo:
        other = todo.pop(0)
        if other in found or other == frozenset(molecule):
            continue
        found.append(other)
        todo.extend(carried.get(other, []))
    return [row[n] for other in found for n in sorted(other)]


def anti_periplanar(positions: np.ndarray, chain: list[int], graph: set[frozenset[int]], siblings: list[int],
                    product) -> np.ndarray:
    """`positions` turned about the middle bond of `chain` (rows a, b, c, d) until a and d are anti
    (dihedral 180°), with a on whichever of its own place and its `siblings`' places gives the double
    bonds of `product` (the other intermediate, every atom numbered) their E/Z labels."""
    a, b, c, d = chain
    side = sorted(_side(graph, b, c))
    expected = structures.bond_labels(product)
    for other in (a, *siblings):
        trial = positions.copy()
        trial[[a, other]] = trial[[other, a]]
        axis = (trial[c] - trial[b]) / np.linalg.norm(trial[c] - trial[b])
        turn = Rotation.from_rotvec(np.radians(dihedral(trial, a, b, c, d) - 180.0) * axis)
        trial[side] = turn.apply(trial[side] - trial[b]) + trial[b]
        if structures.bond_labels_from_3d(product, trial) == expected:
            return trial
    raise ValueError(f"no anti-periplanar conformer gives the double bonds {expected}")


def _turned(positions: np.ndarray, graph: set[frozenset[int]], quad: list[int], value: float) -> np.ndarray:
    """`positions` with the dihedral a–b–c–d set to `value` degrees by turning c's side of the bond b–c
    about it; unchanged when b–c lies in a ring, which cannot turn rigidly."""
    a, b, c, d = quad
    try:
        side = sorted(_side(graph, c, b))
    except ValueError:  # b–c lies in a ring
        return positions
    axis = (positions[c] - positions[b]) / np.linalg.norm(positions[c] - positions[b])
    turn = Rotation.from_rotvec(np.radians(value - dihedral(positions, a, b, c, d)) * axis)
    moved = positions.copy()
    moved[side] = turn.apply(positions[side] - positions[b]) + positions[b]
    return moved


def dihedral(positions: np.ndarray, a: int, b: int, c: int, d: int) -> float:
    """The a–b–c–d dihedral in degrees, in (−180, 180]."""
    axis = (positions[c] - positions[b]) / np.linalg.norm(positions[c] - positions[b])
    v = positions[a] - positions[b]
    w = positions[d] - positions[c]
    v, w = v - (v @ axis) * axis, w - (w @ axis) * axis
    return float(np.degrees(np.arctan2(np.cross(axis, v) @ w, v @ w)))


def place(fragment: np.ndarray, k: int, centre: np.ndarray, opposite: np.ndarray, distance: float) -> np.ndarray:
    """Move a rigid fragment so that its atom `k` sits `distance` behind `centre`,
    on the line from `opposite` through `centre`."""
    axis = _unit(centre - opposite)
    moved = fragment - fragment[k]
    if len(fragment) > 1:
        moved = moved @ _turn(moved, k, axis).T
    return moved + centre + distance * axis


def _turn(moved: np.ndarray, k: int, axis: np.ndarray) -> np.ndarray:
    """The rotation `place` gives a fragment of several atoms (`moved`, atom `k` at the origin): its own
    bonds turned to TILT from the line."""
    own = _unit(np.delete(moved, k, axis=0).mean(axis=0))
    side = _unit(np.cross(axis, np.eye(3)[np.argmin(np.abs(axis))]))
    return _rotation(own, np.cos(TILT) * axis + np.sin(TILT) * side)


def _side(graph: set[frozenset[int]], b: int, c: int) -> set[int]:
    """Rows on b's side of the bond b–c."""
    seen, todo = {b}, [b]
    while todo:
        atom = todo.pop()
        for pair in graph:
            if atom in pair:
                (other,) = pair - {atom}
                if other not in seen and {atom, other} != {b, c}:
                    seen.add(other)
                    todo.append(other)
    if c in seen:
        raise ValueError("the anti-periplanar bond is in a ring: rings cannot turn about it")
    return seen


def _fragment(graph: set[frozenset[int]], start: int) -> set[int]:
    """Rows of the molecule that holds row `start`."""
    seen, todo = {start}, [start]
    while todo:
        atom = todo.pop()
        for pair in graph:
            if atom in pair:
                (other,) = pair - {atom}
                if other not in seen:
                    seen.add(other)
                    todo.append(other)
    return seen


def _plane_normal(positions: np.ndarray, atoms, graph: set[frozenset[int]], along: np.ndarray) -> np.ndarray:
    """The unit normal of the plane through `atoms` and their neighbours, made perpendicular to `along`."""
    rows = sorted({k for a in atoms for pair in graph if a in pair for k in pair} | set(atoms))
    points = positions[rows] - positions[rows].mean(axis=0)
    normal = np.linalg.svd(points)[2][-1]
    return _unit(normal - (normal @ along) * along)


def _unit(v: np.ndarray) -> np.ndarray:
    return v / np.linalg.norm(v)


def _rotation(a: np.ndarray, b: np.ndarray) -> np.ndarray:
    """The rotation matrix that turns unit vector `a` into unit vector `b`."""
    v, c = np.cross(a, b), float(a @ b)
    if np.linalg.norm(v) < 1e-9:
        if c > 0:
            return np.eye(3)
        p = _unit(np.cross(a, np.eye(3)[np.argmin(np.abs(a))]))
        return 2 * np.outer(p, p) - np.eye(3)
    vx = np.array([[0, -v[2], v[1]], [v[2], 0, -v[0]], [-v[1], v[0], 0]])
    return np.eye(3) + vx + vx @ vx / (1 + c)
