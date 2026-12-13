"""Transition states (pipeline stage 4).

Four ways to a guess: `guess` holds the step's forming and breaking bonds at
TS-like lengths and lets everything else relax; `scan_guess` shortens one
forming bond step by step, relaxing everything else, and takes the energy
maximum; `scan_together` does the same with two forming bonds that join the same
two molecules (Diels–Alder), shortening both at once; `scan_stretch` lengthens a
breaking bond when nothing forms (an electrocyclic ring opening). `search` refines a guess
into a first-order saddle with Sella and exact (finite-difference) Hessians.
When the saddle it finds has a second imaginary mode, such as a methyl caught
eclipsed, `refine` moves it along that mode and searches again.
`check` is the frequency test of correctness gate 2: exactly one imaginary
frequency, below -100 cm⁻¹, whose mode shortens the forming bonds while it
stretches the breaking ones, all the forming bonds together. In an electrocyclic
step, where one bond forms or breaks within one molecule, the mode mostly turns
the ends of that bond (the conrotation of cis-3,4-dimethylcyclobutene, the
disrotation of a hexatriene), so its overlap with the bond's stretch stays low
(0.30, 0.46): there the bond must change along the mode at MIN_RATE or more
instead.

Atoms are addressed by row index here; pairs are (row, row).
"""

from __future__ import annotations

from collections import defaultdict
from dataclasses import dataclass, field

import numpy as np
from ase import Atoms, units
from ase.constraints import FixBondLengths
from ase.data import covalent_radii
from ase.optimize import BFGS
from sella import Sella

from .. import xtb
from . import engine

FORMING_STRETCH = 1.45  # guess: a forming bond at 1.45 × the sum of covalent radii
BREAKING_STRETCH = 1.25  # and a breaking bond at 1.25 ×
SCAN_STEP = 0.1  # Å between the points of a relaxed scan
SCAN_END = 1.05  # a scan stops at 1.05 × the sum of covalent radii
STRETCH_END = 1.9  # a stretch scan stops at 1.9 × the sum of covalent radii
MAX_IMAGINARY = -100.0  # cm⁻¹: the reaction mode must be at least this imaginary
NOISE = 30.0  # cm⁻¹: imaginary values smaller than this count as numerical noise
NUDGE = 0.2  # Å the fastest atom moves along a second imaginary mode before the search is repeated
MIN_OVERLAP = 0.5  # between the imaginary mode and the stretch of the reacting bonds
MIN_RATE = 0.2  # an electrocyclic step's one bond changes at least this fast along the (unit) mode
CM1 = units._hbar * 1e10 / np.sqrt(units._e * units._amu) / units.invcm  # √(eV/Å²/amu) in cm⁻¹

Pair = tuple[int, int]


def guess(atoms: Atoms, forming: list[Pair], breaking: list[Pair], bonds: set[frozenset[int]], level: xtb.Level,
          fmax: float = 0.05, steps: int = 500) -> engine.Result:
    """Set the reacting bonds to TS-like lengths, moving the smaller side of each,
    then relax everything else with those lengths held fixed. `bonds` is the
    bond graph of the step's first intermediate."""
    work = atoms.copy()
    pairs, lengths = [], []
    for group, stretch in ((forming, FORMING_STRETCH), (breaking, BREAKING_STRETCH)):
        for i, j in group:
            length = stretch * (covalent_radii[work.numbers[i]] + covalent_radii[work.numbers[j]])
            _set_distance(work, i, j, length, bonds)
            pairs.append((i, j))
            lengths.append(length)
    return _relax_with_fixed(work, pairs, lengths, level, fmax, steps)


@dataclass
class Scan:
    lengths: np.ndarray  # Å, the scanned distance at each point
    energies: np.ndarray  # eV
    points: list[Atoms]
    peak: int | None  # index of the highest point, None when the highest point is an end of the scan


def scan_guess(atoms: Atoms, pair: Pair, bonds: set[frozenset[int]], level: xtb.Level,
               step: float = SCAN_STEP, fmax: float = 0.05, steps: int = 500) -> Scan:
    """Shorten the forming bond `pair` from its current length down to a bonded length,
    relaxing everything else at each point. `bonds` is the bond graph of the step's first
    intermediate."""
    i, j = pair
    work = atoms.copy()
    end = SCAN_END * (covalent_radii[work.numbers[i]] + covalent_radii[work.numbers[j]])
    lengths = np.arange(work.get_distance(i, j), end, -step)
    energies, points = [], []
    for length in lengths:
        _set_distance(work, i, j, length, bonds)
        work = _relax_with_fixed(work, [pair], [length], level, fmax, steps).atoms
        energies.append(work.get_potential_energy())
        points.append(work.copy())
    if len(lengths) < 3:  # the bond had already formed as the complex relaxed: no barrier to find
        return Scan(lengths, np.array(energies), points, None)
    peak = int(np.argmax(energies))
    return Scan(lengths, np.array(energies), points, peak if 0 < peak < len(lengths) - 1 else None)


def scan_stretch(atoms: Atoms, pair: Pair, bonds: set[frozenset[int]], level: xtb.Level,
                 step: float = SCAN_STEP, fmax: float = 0.05, steps: int = 500) -> Scan:
    """Lengthen the breaking bond `pair` from its current length up to STRETCH_END × the sum of covalent
    radii, relaxing everything else at each point: the guess for a step in which nothing forms, such as
    a ring opening. `bonds` is the bond graph of the step's first intermediate."""
    i, j = pair
    work = atoms.copy()
    end = STRETCH_END * (covalent_radii[work.numbers[i]] + covalent_radii[work.numbers[j]])
    lengths = np.arange(work.get_distance(i, j) + step, end, step)
    energies, points = [], []
    for length in lengths:
        _set_distance(work, i, j, length, bonds)
        work = _relax_with_fixed(work, [pair], [length], level, fmax, steps).atoms
        energies.append(work.get_potential_energy())
        points.append(work.copy())
    peak = int(np.argmax(energies))
    return Scan(lengths, np.array(energies), points, peak if 0 < peak < len(lengths) - 1 else None)


def scan_together(atoms: Atoms, pairs: list[Pair], moving: list[int], level: xtb.Level, step: float = SCAN_STEP,
                  fmax: float = 0.05, steps: int = 500) -> Scan:
    """Shorten several forming bonds at once, each from its current length down to a bonded length, in
    proportion: the one with the farthest to go shortens by `step` Å per point and the others keep pace,
    so all of them arrive together. Each pair is (row, row) with its second atom in `moving`, the
    molecule that closes in: it moves straight in, rigidly, to each point's mean length, and then
    everything relaxes with each pair held at its own length. `lengths` records the leading bond."""
    work = atoms.copy()
    starts = np.array([work.get_distance(i, j) for i, j in pairs])
    ends = np.array([SCAN_END * (covalent_radii[work.numbers[i]] + covalent_radii[work.numbers[j]]) for i, j in pairs])
    lead = int(np.argmax(starts - ends))
    lengths = np.arange(starts[lead], ends[lead], -step)
    energies, points = [], []
    for length in lengths:
        targets = starts - (starts[lead] - length) * (starts - ends) / (starts[lead] - ends[lead])
        _translate_onto(work, pairs, targets, moving)
        work = _relax_with_fixed(work, pairs, [float(v) for v in targets], level, fmax, steps).atoms
        energies.append(work.get_potential_energy())
        points.append(work.copy())
    peak = int(np.argmax(energies))
    return Scan(lengths, np.array(energies), points, peak if 0 < peak < len(lengths) - 1 else None)


def search(atoms: Atoms, level: xtb.Level, fmax: float = 0.01, steps: int = 300, logfile: str | None = None) -> engine.Result:
    """Sella saddle search (order 1) in internal coordinates, starting from an exact Hessian."""
    work = engine.attach(atoms, level)
    opt = Sella(work, order=1, internal=True, hessian_function=lambda a: engine.hessian(a, level), logfile=logfile)
    converged = opt.run(fmax=fmax, steps=steps)
    return engine.Result(work, bool(converged), opt.nsteps)


@dataclass(frozen=True)
class Frequencies:
    values: np.ndarray  # cm⁻¹, ascending; imaginary ones are negative
    modes: np.ndarray  # (modes, atoms, 3) Cartesian displacements, each of unit norm

    @property
    def imaginary(self) -> int:
        """How many frequencies are imaginary beyond the noise level."""
        return int((self.values < -NOISE).sum())


def refine(saddle: engine.Result, freqs: Frequencies, level: xtb.Level, nudge: float = NUDGE,
           logfile: str | None = None) -> tuple[engine.Result, Frequencies, list[float]]:
    """A saddle whose second mode is imaginary too: a soft group stuck at its own maximum, such as the
    methoxide's methyl caught eclipsed in R7a's TS. It is moved along that mode, `nudge` Å for the atom
    that moves most, one way and then the other, and searched again. Returns the first saddle with one
    imaginary mode and its frequencies, or the given ones when neither way finds it, and the second
    frequency of each saddle found on the way (cm⁻¹)."""
    second = freqs.modes[1]
    tried = []
    for sign in (1.0, -1.0):
        start = Atoms(numbers=saddle.atoms.numbers,
                      positions=saddle.atoms.positions + sign * nudge * second / np.linalg.norm(second, axis=1).max())
        found = search(start, level, logfile=logfile)
        found_freqs = frequencies(found.atoms, engine.hessian(found.atoms, level))
        tried.append(round(float(found_freqs.values[1]), 1))
        if found.converged and found_freqs.imaginary == 1:
            return found, found_freqs, tried
    return saddle, freqs, tried


def frequencies(atoms: Atoms, hessian: np.ndarray) -> Frequencies:
    """Harmonic frequencies with translations and rotations projected out."""
    masses = atoms.get_masses()
    m = np.repeat(masses, 3)
    basis = _vibrational_basis(atoms.get_positions(), masses)
    values, vectors = np.linalg.eigh(basis.T @ (hessian / np.sqrt(np.outer(m, m))) @ basis)
    cartesian = (basis @ vectors) / np.sqrt(m)[:, None]
    cartesian /= np.linalg.norm(cartesian, axis=0)
    return Frequencies(CM1 * np.sign(values) * np.sqrt(np.abs(values)), cartesian.T.reshape(len(values), -1, 3))


@dataclass(frozen=True)
class ModeCheck:
    imaginary: list[float]  # cm⁻¹, beyond the noise level
    overlap: float  # |cos| between the lowest mode and the stretch of the reacting bonds
    opposite: bool  # along the mode, forming bonds shorten while breaking bonds lengthen (or the reverse)
    together: bool = True  # every forming bond changes the same way along the mode, and every breaking bond
    rates: dict = field(default_factory=dict)  # (row, row) -> how fast that bond's length changes along the mode
    electrocyclic: bool = False  # one bond forms or breaks within one molecule: judged by how fast it changes

    @property
    def passed(self) -> bool:
        along = (min(abs(rate) for rate in self.rates.values()) >= MIN_RATE if self.electrocyclic and self.rates
                 else self.overlap >= MIN_OVERLAP)
        return (len(self.imaginary) == 1 and self.imaginary[0] < MAX_IMAGINARY and along
                and self.opposite and self.together)


def check(atoms: Atoms, freqs: Frequencies, forming: list[Pair], breaking: list[Pair],
          electrocyclic: bool = False) -> ModeCheck:
    positions, mode = atoms.get_positions(), freqs.modes[0]
    stretch = np.zeros_like(positions)
    rates = {}
    for pairs, sign in ((breaking, 1.0), (forming, -1.0)):
        for i, j in pairs:
            u = positions[j] - positions[i]
            u /= np.linalg.norm(u)
            stretch[j] += sign * u
            stretch[i] -= sign * u
            rates[(i, j)] = float(u @ (mode[j] - mode[i]))  # how fast the distance changes along the mode
    overlap = abs(float((stretch * mode).sum())) / float(np.linalg.norm(stretch))
    opposite = all(rates[f] * rates[b] < 0 for f in forming for b in breaking)
    together = all(rates[p] * rates[q] > 0 for group in (forming, breaking) for p in group for q in group)
    imaginary = [float(v) for v in freqs.values if v < -NOISE]
    return ModeCheck(imaginary, overlap, opposite, together, rates, electrocyclic=electrocyclic)


def _vibrational_basis(positions: np.ndarray, masses: np.ndarray) -> np.ndarray:
    """Orthonormal basis of the mass-weighted displacements that neither translate nor rotate the molecule."""
    sqrt_m = np.sqrt(masses)[:, None]
    centred = positions - masses @ positions / masses.sum()
    rigid = []
    for axis in np.eye(3):
        rigid.append((sqrt_m * axis).ravel())
        rigid.append((sqrt_m * np.cross(axis, centred)).ravel())
    u, s, _ = np.linalg.svd(np.array(rigid).T, full_matrices=True)
    rank = int((s > 1e-6 * s[0]).sum())
    return u[:, rank:]


def _relax_with_fixed(atoms: Atoms, pairs: list[Pair], lengths: list[float], level: xtb.Level,
                      fmax: float, steps: int) -> engine.Result:
    """Relax everything except the distances of `pairs`, which stay at `lengths`."""
    work = atoms.copy()
    work.set_constraint()
    work.calc = xtb.calculator(level)
    work.set_constraint(FixBondLengths(pairs, bondlengths=lengths))
    opt = BFGS(work, logfile=None)
    converged = opt.run(fmax=fmax, steps=steps)
    work.set_constraint()
    return engine.Result(work, bool(converged), opt.nsteps)


def _translate_onto(atoms: Atoms, pairs: list[Pair], lengths, moving: list[int]) -> None:
    """Translate the rows in `moving` rigidly along the line from the midpoint of the pairs' first atoms to
    the midpoint of their second, until the pairs' mean length is the mean of `lengths`: the molecule moves
    straight in. A difference between the pairs is left to the held lengths, which close it as everything
    relaxes. (Solving for a shift that fits every pair at once throws the molecule sideways when the pairs
    point almost the same way, as stacked pairs do, and their changes differ.)"""
    positions = atoms.get_positions()
    first, second = (positions[[pair[k] for pair in pairs]].mean(axis=0) for k in (0, 1))
    axis = (second - first) / np.linalg.norm(second - first)
    target, shift = float(np.mean(lengths)), 0.0
    for _ in range(20):  # Newton along the axis; the mean length changes at the mean cosine of the pairs to it
        vectors = np.array([positions[j] + shift * axis - positions[i] for i, j in pairs])
        current = np.linalg.norm(vectors, axis=1)
        error = float(current.mean()) - target
        if abs(error) < 1e-10:
            break
        shift -= error / float((vectors / current[:, None] @ axis).mean())
    positions[moving] += shift * axis
    atoms.set_positions(positions)


def _set_distance(atoms: Atoms, i: int, j: int, length: float, bonds: set[frozenset[int]]) -> None:
    side_i, side_j = _side(bonds, j, i), _side(bonds, i, j)
    moving, fixed, group = (i, j, side_i) if len(side_i) <= len(side_j) else (j, i, side_j)
    positions = atoms.get_positions()
    vector = positions[moving] - positions[fixed]
    distance = np.linalg.norm(vector)
    positions[sorted(group)] += (length - distance) * vector / distance
    atoms.set_positions(positions)


def _side(bonds: set[frozenset[int]], fixed: int, moving: int) -> set[int]:
    """Atoms that move with `moving` when its distance to `fixed` changes: its side of
    the bond between them, or its whole fragment if they are not bonded. In a ring only
    `moving` itself moves."""
    neighbours = defaultdict(set)
    for pair in bonds:
        a, b = tuple(pair)
        neighbours[a].add(b)
        neighbours[b].add(a)
    seen, todo = {moving}, [moving]
    while todo:
        atom = todo.pop()
        for other in neighbours[atom] - seen:
            if {atom, other} != {fixed, moving}:
                seen.add(other)
                todo.append(other)
    return {moving} if fixed in seen else seen
