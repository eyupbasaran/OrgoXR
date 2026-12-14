"""Conformers and dihedral scans, for the lessons about conformations (C1 butane, C2 the chair flip).

`build` gives an intermediate the conformation its definition names by dihedrals: of CONFORMERS
ETKDG embeddings, each cleaned with MMFF94s, the one closest to those values, then minimized at
GFN2-xTB. The minimum must keep every value within TOLERANCE: otherwise the named conformation is
no minimum at this level, and the build stops.

`turn` is a relaxed scan of one dihedral, from where it is to where it should end, the short way
round, in steps of at most STEP degrees; its highest point is the TS guess for a conformation step,
and `mode_check` the frequency test of that TS. At each point everything else relaxes with the dihedral
held (ASE FixInternals). Across a bond outside a ring the far side first turns rigidly to the new
value (butane's C3 end with its hydrogens); inside a ring the constraint pulls the four atoms onto
it, and the relaxation does the rest (the chair flip).

Atoms are rows in map-number order here, as in the rest of the pipeline.
"""

from __future__ import annotations

from dataclasses import dataclass, field

import numpy as np
from ase import Atoms
from ase.constraints import FixInternals
from ase.optimize import BFGS
from rdkit import Chem
from rdkit.Chem import AllChem

from .. import xtb
from . import engine, ts

CONFORMERS = 30  # ETKDG embeddings to choose a named conformation from
SEED = 0xC0FFEE  # the embedding's seed, as for every other structure
TOLERANCE = 30.0  # degrees a minimized conformer may stray from a value its definition names
STEP = 5.0  # degrees between the points of a dihedral scan
SADDLE_FMAX = 0.001  # eV/Å for a conformation's saddle: the scan's highest point already passes the usual 0.01,
# and butane's eclipsed TS left there lies 0.001 kcal/mol below its IRC's first point
FMAX = 0.01  # eV/Å at each point of a dihedral scan: as tight as a minimization, since butane's gauche lies
# only 0.6 kcal/mol above anti, and at the bond scans' 0.05 the points scatter by 0.2

Quad = tuple[int, int, int, int]


@dataclass(frozen=True)
class Conformer:
    atoms: Atoms  # minimized, with its calculator
    picked: int  # which embedding was closest to the named values
    embedded: list[float]  # its dihedrals as embedded, degrees
    minimized: list[float]  # and after the minimization
    converged: bool
    steps: int


@dataclass(frozen=True)
class Turn:
    angles: np.ndarray  # degrees, the dihedral held at each point (the first is where the scan starts)
    energies: np.ndarray  # eV
    points: np.ndarray  # (points, atoms, 3), Å
    converged: bool  # every point's relaxation converged


@dataclass(frozen=True)
class ModeCheck:
    """Gate 2 for a conformation's TS. No bond changes, so the reacting-bond test of `paths.ts.check`
    does not apply: the TS must have exactly one imaginary mode, and the IRC from it must join the two
    conformers (checked on its ends). The overlap of that mode with the turning dihedral is only
    recorded: in a ring the whole ring moves, and the overlap stays near 0.2 (the half-chair)."""

    imaginary: list[float]  # cm⁻¹, beyond the noise level
    overlap: float  # |cos| between the mode and the gradient of the turning dihedral
    rates: dict = field(default_factory=dict)  # no reacting bonds

    @property
    def passed(self) -> bool:
        return len(self.imaginary) == 1


def mode_check(positions: np.ndarray, freqs: ts.Frequencies, quad: Quad) -> ModeCheck:
    gradient = np.zeros_like(positions)
    for k in quad:
        for x in range(3):
            shift = np.zeros_like(positions)
            shift[k, x] = 1e-4
            gradient[k, x] = difference(dihedral(positions + shift, *quad), dihedral(positions - shift, *quad)) / 2e-4
    overlap = abs(float((gradient * freqs.modes[0]).sum())) / float(np.linalg.norm(gradient))
    return ModeCheck([float(v) for v in freqs.values if v < -ts.NOISE], overlap)


def dihedral(positions: np.ndarray, a: int, b: int, c: int, d: int) -> float:
    """The a–b–c–d dihedral in degrees, in (−180, 180]."""
    axis = (positions[c] - positions[b]) / np.linalg.norm(positions[c] - positions[b])
    v = positions[a] - positions[b]
    w = positions[d] - positions[c]
    v, w = v - (v @ axis) * axis, w - (w @ axis) * axis
    return float(np.degrees(np.arctan2(np.cross(axis, v) @ w, v @ w)))


def difference(target: float, value: float) -> float:
    """target − value, in (−180, 180]: how far to turn, the short way round."""
    return float((target - value + 180.0) % 360.0 - 180.0) or 0.0


def build(mol: Chem.Mol, named: list[tuple[Quad, float]], level: xtb.Level, turn_far: bool = False) -> Conformer:
    """The conformer of `mol` (every atom mapped) that `named` describes: (rows a, b, c, d) -> degrees.
    With `turn_far` (conformation lessons), an embedding that misses a named value by more than TOLERANCE is
    first turned to it; a reaction step instead takes a conformer that is no minimum as held (build.py)."""
    mol = Chem.Mol(mol)
    params = AllChem.ETKDGv3()
    params.randomSeed = SEED
    ids = list(AllChem.EmbedMultipleConfs(mol, CONFORMERS, params))
    if not ids:
        raise ValueError("RDKit could not embed the molecule")
    AllChem.MMFFOptimizeMoleculeConfs(mol, mmffVariant="MMFF94s", maxIters=2000)
    order = sorted(mol.GetAtoms(), key=Chem.Atom.GetAtomMapNum)
    numbers = [atom.GetAtomicNum() for atom in order]
    embedded = [mol.GetConformer(k).GetPositions()[[atom.GetIdx() for atom in order]] for k in ids]

    def miss(positions: np.ndarray) -> float:
        return sum(difference(value, dihedral(positions, *quad)) ** 2 for quad, value in named)

    picked = min(range(len(embedded)), key=lambda k: miss(embedded[k]))
    start = embedded[picked]
    if turn_far and any(abs(difference(value, dihedral(start, *quad))) > TOLERANCE for quad, value in named):
        # No embedding comes near: ETKDG embeds every amide trans, so a cis amide is turned to its named
        # value, rigidly about b–c (not in a ring), before it is minimized.
        row = {atom.GetIdx(): k for k, atom in enumerate(order)}
        graph = {frozenset((row[b.GetBeginAtomIdx()], row[b.GetEndAtomIdx()])) for b in mol.GetBonds()}
        start = start.copy()
        for quad, value in named:
            start = _turned(start, graph, quad, value)
    result = engine.minimize(Atoms(numbers=numbers, positions=start), level)
    found = [dihedral(result.atoms.positions, *quad) for quad, _ in named]
    if strayed := [(quad, value, got) for (quad, value), got in zip(named, found) if abs(difference(value, got)) > TOLERANCE]:
        raise ValueError("the conformation is no minimum at this level: minimized, it has "
                         + ", ".join(f"{got:.0f} deg where {value:.0f} was named" for _, value, got in strayed))
    return Conformer(result.atoms, picked, [round(dihedral(embedded[picked], *quad), 1) for quad, _ in named],
                     [round(value, 1) for value in found], result.converged, result.steps)


def _turned(positions: np.ndarray, graph: set[frozenset[int]], quad: Quad, target: float) -> np.ndarray:
    """`positions` with the dihedral `quad` set to `target` degrees by turning c's side rigidly about b–c;
    unchanged when b–c lies in a ring."""
    a, b, c, d = quad
    moving = side(graph, c, b)
    if moving is None:
        return positions
    axis = positions[c] - positions[b]
    axis = axis / np.linalg.norm(axis)
    angle = np.radians(difference(target, dihedral(positions, *quad)))
    k = np.array([[0, -axis[2], axis[1]], [axis[2], 0, -axis[0]], [-axis[1], axis[0], 0]])
    rotation = np.eye(3) + np.sin(angle) * k + (1 - np.cos(angle)) * k @ k
    turned = positions.copy()
    rows = sorted(moving)
    turned[rows] = (positions[rows] - positions[c]) @ rotation.T + positions[c]
    return turned


def turn(atoms: Atoms, quad: Quad, target: float, graph: set[frozenset[int]], level: xtb.Level,
         step: float = STEP, fmax: float = FMAX, steps: int = 1000) -> Turn:
    """Turn the dihedral `quad` of `atoms` to `target` degrees the short way, relaxing everything else
    at each point. `graph` is the molecule's bond graph (rows); it tells whether b–c lies in a ring."""
    work = atoms.copy()
    start = dihedral(work.positions, *quad)
    total = difference(target, start)
    count = max(1, int(np.ceil(abs(total) / step - 1e-9)))
    angles = [difference(start + total * k / count, 0.0) for k in range(count + 1)]  # in (−180, 180]
    rigid = side(graph, quad[2], quad[1])
    energies, points, converged = [], [work.positions.copy()], True
    sp = engine.attach(work, level)
    energies.append(sp.get_potential_energy())
    for angle in angles[1:]:
        work.set_constraint()
        if rigid is not None:
            work.set_dihedral(*quad, float(angle), indices=sorted(rigid))
        work.calc = xtb.calculator(level)
        work.set_constraint(FixInternals(dihedrals_deg=[[float(angle), list(quad)]]))
        work.set_positions(work.get_positions())  # inside a ring the constraint pulls the dihedral onto its new value
        opt = BFGS(work, logfile=None)
        converged &= bool(opt.run(fmax=fmax, steps=steps))
        energies.append(work.get_potential_energy())
        work.set_constraint()
        points.append(work.positions.copy())
    return Turn(np.array(angles), np.array(energies), np.array(points), converged)


def held(atoms: Atoms, named: list[tuple[Quad, float]], level: xtb.Level, fmax: float = FMAX,
         steps: int = 1000) -> engine.Result:
    """`atoms` relaxed with the `named` dihedrals held where they are (already turned to their values):
    a conformation that is no minimum, such as a triene s-cis,s-cis, ready to react."""
    work = atoms.copy()
    work.calc = xtb.calculator(level)
    work.set_constraint(FixInternals(dihedrals_deg=[[dihedral(work.positions, *quad), list(quad)] for quad, _ in named]))
    opt = BFGS(work, logfile=None)
    converged = bool(opt.run(fmax=fmax, steps=steps))
    work.set_constraint()
    return engine.Result(work, converged, opt.nsteps)


def side(graph: set[frozenset[int]], near: int, far: int) -> set[int] | None:
    """The rows on `near`'s side of the bond near–far, `near` included; None when that bond lies in a
    ring, so that both sides are one."""
    neighbours: dict[int, list[int]] = {}
    for pair in graph:
        i, j = sorted(pair)
        neighbours.setdefault(i, []).append(j)
        neighbours.setdefault(j, []).append(i)
    seen, todo = {near}, [near]
    while todo:
        atom = todo.pop()
        for other in neighbours.get(atom, []):
            if atom == near and other == far:
                continue
            if other == far:
                return None
            if other not in seen:
                seen.add(other)
                todo.append(other)
    return seen
