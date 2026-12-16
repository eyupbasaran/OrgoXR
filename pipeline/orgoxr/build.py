"""`orgoxr build`: a reaction definition in, a checked lesson package out.

Every step of kind `irc` goes through the stages that spikes S02, B1.1 and B2.1 and the stage 7
script worked out for SN2, now in one run:

1. **Path** (pipeline stages 3–5): reactant and product complexes, minimized (a step within one
   molecule starts from the conformer its definition names); a TS guess from a relaxed scan of the
   forming bond, or of the breaking one when nothing forms; the Sella saddle search with exact Hessians and the frequency
   check; the IRC both ways, joined reactant → TS → product; tblite on every point. When the step's
   product is no minimum at this level, the IRC runs on into the next step's product; it then ends
   where it last has the step's product bonds, and the next step starts there.
2. **Frames** (animation steps 2–5): each IRC branch cut where it settles, and bridged to its
   minimized end when that lies clearly lower; spectator hydrogens relabelled; mass-weighted
   Kabsch outward from the TS; the reactive centre pinned; 150 frames by visual arc length.
3. **Smoothing** (step 6), within its four gates.
4. **Approach and departure** (step 7), when the step asks for them: relaxed scans that pull the
   arriving and the leaving molecules straight out to 6.5 Å, 30 frames each. After an E2 two
   molecules leave together, the alcohol and the bromide.
5. **Checks**: correctness gates 1–5 (`gates`), the TS still the highest frame, the segments, and
   the package against the schema. Only a lesson that passes all of them goes to the lessons
   folder; otherwise it stays in the work folder.

A step of kind `summary` has no computed path: only its two structures are relaxed, and the motion
between them is interpolated, with Lewis bond orders and formal charges and no energies; the lesson
says so (`summary_step`, `paths.schematic`).

A step of kind `scan` has no TS: a relaxed scan along one reacting bond stands for its path, and
the lesson labels it qualitative (`scan_step`). In a lesson of several steps each step starts on
the last frame of the one before, so they join without a jump. An irc step after another starts
there too: that frame, minimized, is its reactant complex, and a geodesic bridge, labelled
interpolated, joins the frame to the IRC (`path_frames`).

In a lesson about conformations an irc step turns one dihedral, and no bond changes: a relaxed scan
of that dihedral finds the TS guess, and the rest runs as for a reaction (`conformation_path`).

A stereochemistry lesson has no path: each of its `static` steps is one stereoisomer, minimized, and
the isomers stand in a row, an enantiomer as the mirror image of the one before it (`orgoxr.stereo`).

Each stage hands its arrays on in the precision the spike scripts stored them in, and makes the
same tblite calls in the same order (`xtb.SinglePoints` starts each one from the previous
wavefunction), so a build reproduces the packages those scripts wrote, byte for byte.
"""

from __future__ import annotations

import json
import time
from contextlib import contextmanager
from dataclasses import dataclass, replace
from pathlib import Path

import numpy as np
from ase import Atoms
from ase.calculators.calculator import CalculationFailed
from ase.data import atomic_masses, atomic_numbers, covalent_radii

from . import definitions, gates, lesson, package, stereo, structures, xtb
from .analysis import bonds
from .animation import align, smooth, timing
from .animation import segments as encounter
from .paths import complexes, conformers, engine, irc, schematic, ts
from .paths import segments as scans

EV_KCAL = 23.060548
MAX_OFF_LINE = 0.02  # Å a pulled atom may stray from its line: no homing
SCAN_STEP = 0.05  # Å between the points of a scan step: finer than a TS guess, since its frames come from them
JUMP = 0.4  # Å: an atom that moves further than this between two scan points has snapped to another conformation
SETTLED = 0.02 / EV_KCAL  # eV: in a conformation lesson an IRC branch is kept to within this of its minimized end,
# not 0.3 kcal/mol (`paths.irc.flat`): butane's gauche lies only 0.6 kcal/mol above anti
WORK = Path("~/orgoxr-runs")  # default work folder: WORK/<definition file name>/build


class BuildError(RuntimeError):
    """A step this build cannot compute yet, or a stage that found no answer."""


class Setup:
    """One step of a definition, seen as rows of an ASE Atoms object (map-number order)."""

    def __init__(self, defn: definitions.ReactionDefinition, step: definitions.Step):
        self.defn, self.step = defn, step
        self.level = xtb.Level(defn.charge, defn.multiplicity, defn.solvent)
        order = definitions.atom_order(defn)
        self.maps = [number for number, _ in order]
        self.numbers = np.array([atomic_numbers[symbol] for _, symbol in order])
        self.masses = atomic_masses[self.numbers]
        self.row = {number: i for i, number in enumerate(self.maps)}
        self.topology = {key: definitions.numbered(defn, key) for key in (step.source, step.target)}
        self.graphs = {key: {frozenset(self.row[n] for n in pair) for pair in structures.bonds(mol)}
                       for key, mol in self.topology.items()}
        # The next step's product, when that step starts where this one ends: an IRC can run on into it
        # (`compute_path`), when this step's product is no minimum at the method's level.
        later = defn.steps[defn.steps.index(step) + 1:]
        self.beyond = ({later[0].target: {frozenset(self.row[n] for n in pair)
                                          for pair in structures.bonds(definitions.numbered(defn, later[0].target))}}
                       if later and later[0].source == step.target else {})
        self.forming = [tuple(sorted(self.row[n] for n in pair)) for pair in step.forming]
        self.breaking = [tuple(sorted(self.row[n] for n in pair)) for pair in step.breaking]
        spectators = definitions.spectator_hydrogens(defn)
        self.groups = [[self.row[n] for n in hydrogens] for hydrogens in spectators.values() if len(hydrogens) > 1]
        self.spectators = [self.row[n] for hydrogens in spectators.values() for n in hydrogens]
        molecules = tuple(structures.fragments(self.topology[key]) for key in (step.source, step.target))
        self.centre = [self.row[n] for n in align.reactive_centre(step, dict(order), molecules)]
        self.weights = timing.visual_weights(self.numbers, self.spectators)
        self.off_line: float | None = None  # how far a scan along a forming bond's line strayed from it, Å
        self.arrived: gates.Check | None = None  # a conformation step: whether its IRC joins its two conformers
        self.held = False  # a step within one molecule that starts from a conformation held, since it is no minimum
        if step.dihedral:  # a conformation step: no bond changes, and the middle of b–c, or of its ring, stays still
            self.turning = tuple(self.row[n] for n in step.dihedral)
            self.ring = _ring_of(self, self.turning)
            self.centre = self.ring or [self.turning[1], self.turning[2]]

    def matches(self, sp: xtb.SinglePoints, positions: np.ndarray) -> list[str]:
        """The intermediates whose bond graph this geometry has, by Wiberg order and by distance."""
        result = sp(positions)
        return [key for key, graph in self.graphs.items()
                if not bonds.mismatch(graph, result.bond_orders, self.numbers, positions)]


@dataclass(frozen=True)
class IrcPath:
    """The IRC as one path, reactant end → TS → product end, as spike S02 stored it (path.npz)."""

    positions: np.ndarray  # (points, atoms, 3), Å
    energies: np.ndarray  # eV
    bond_orders: np.ndarray  # (points, atoms, atoms)
    charges: np.ndarray  # (points, atoms)
    s: np.ndarray  # Å·√amu, 0 at the TS
    ts_index: int
    start_minimum: np.ndarray  # the minimized ends of the two branches
    end_minimum: np.ndarray
    mode: ts.ModeCheck


@dataclass(frozen=True)
class Segment:
    """An approach or a departure as built: the lines its molecules were pulled along, and its frames."""

    lines: list[encounter.Line]
    frames: np.ndarray  # without the frame it shares with the path
    joint: np.ndarray  # the path's frame where it joins


@dataclass(frozen=True)
class Result:
    lesson: lesson.Lesson
    checks: dict[str, list[gates.Check]]  # step id, or "package" -> checks
    report: dict
    package: Path | None  # where the lesson was written for the client; None when a check failed
    work: Path

    @property
    def passed(self) -> bool:
        return all(check.passed for checks in self.checks.values() for check in checks)


def build(path: str | Path, out: str | Path, work: str | Path | None = None) -> Result:
    """Compute the lesson of the definition at `path` from scratch. Writes the package to `out`
    when every check passes, and the intermediate frames, the package and report.json to `work`."""
    path = Path(path)
    defn = definitions.load(path)
    if problems := definitions.check(defn):
        raise BuildError(f"{path}: " + "; ".join(problems))
    for index, step in enumerate(defn.steps):
        if step.kind == "summary" and not step.complete:
            raise BuildError(f"step {step.id} is a summary step that lists no bonds: a sketch with reagents left out "
                             "cannot be built, since a lesson has one atom list")
        if step.kind == "irc" and index and step.approach:
            raise BuildError(f"step {step.id}: an irc step after another step starts where that one ends: "
                             "it has no approach")
    work = Path(work or WORK / path.stem / "build").expanduser()
    work.mkdir(parents=True, exist_ok=True)
    report: dict = {"definition": str(path), "threads": xtb.THREADS, "steps": {}}
    frames, checks = {}, {}
    pending = []
    previous = None  # the last frame of the step before, where the next one starts
    still = all(step.kind == "static" for step in defn.steps)
    if still:  # a stereochemistry lesson: every isomer at once, in one row
        setups = [Setup(defn, step) for step in defn.steps]
        start = time.perf_counter()
        placed = stereo.isomers(setups, setups[0].level)
        report["seconds"] = round(time.perf_counter() - start, 2)
        for setup, isomer in zip(setups, placed):
            report["steps"][setup.step.id] = {"isomer": isomer.key, "mirror_image": isomer.mirrored,
                                              "converged": isomer.converged, "steps": isomer.steps}
            frames[setup.step.id] = _still(setup, isomer)
            _save_frames(work / f"{setup.step.id}-frames.npz", setup, frames[setup.step.id])
            setup.arrived = gates.Check(
                f"{isomer.key} is a minimum" + (", as the mirror image of the isomer before it" if isomer.mirrored else ""),
                isomer.converged, "its minimization converged" if isomer.converged else "its minimization did not converge")
            pending.append((setup, None, None, {}))
    for step in [] if still else defn.steps:
        setup = Setup(defn, step)
        section = report["steps"][step.id] = {"seconds": {}}
        if step.kind == "scan":
            with _timed(section["seconds"], "scan"):
                frames[step.id] = scan_step(setup, previous, work, section)
            mode, window, segments = None, None, {}
        elif step.kind == "summary":
            with _timed(section["seconds"], "summary"):
                frames[step.id] = summary_step(setup, previous, section)
            mode, window, segments = None, None, {}
        else:
            with _timed(section["seconds"], "path"):
                computed = (conformation_path if step.dihedral else compute_path)(setup, work, section, previous)
            _save(work / f"{step.id}-path.npz", setup, computed.positions, computed.energies, computed.bond_orders,
                  computed.charges, computed.s, computed.ts_index, start_minimum=computed.start_minimum,
                  end_minimum=computed.end_minimum)
            with _timed(section["seconds"], "frames"):
                raw = path_frames(setup, computed, section, previous)
            with _timed(section["seconds"], "smoothing"):
                smoothed, window = smooth_frames(setup, raw, section)
                if step.dihedral:
                    smoothed = _newman(setup, smoothed)
            with _timed(section["seconds"], "segments"):
                frames[step.id], segments = add_segments(setup, smoothed, section)
            mode = computed.mode
        _save_frames(work / f"{step.id}-frames.npz", setup, frames[step.id])
        pending.append((setup, mode, window, segments))
        previous = frames[step.id].positions[-1]

    built = lesson.assemble(path, frames)
    entries = {entry["id"]: entry for entry in built.manifest["steps"]}
    for setup, mode, window, segments in pending:
        checks[setup.step.id] = step_checks(setup, frames[setup.step.id], entries[setup.step.id],
                                            built.arrays[setup.step.id], mode, window, segments)
    folder = package.write(built, work / "package")
    problems = package.validate(folder)
    checks["package"] = [gates.Check("the package validates against schema v1", not problems,
                                     "; ".join(problems) or "valid")]
    if still:
        checks["package"].append(_apart(defn, frames))
    elif len(defn.steps) > 1:
        gaps = [float(np.abs(frames[b.id].positions[0] - frames[a.id].positions[-1]).max())
                for a, b in zip(defn.steps, defn.steps[1:])]
        checks["package"].append(gates.Check("each step starts on the last frame of the one before", max(gaps) <= 1e-4,
                                             ", ".join(f"{a.id}->{b.id} {gap:.1e} A" for (a, b), gap
                                                       in zip(zip(defn.steps, defn.steps[1:]), gaps))))
    passed = all(check.passed for found in checks.values() for check in found)
    written = package.write(built, out) if passed else None
    report["checks"] = {key: [vars(check) for check in found] for key, found in checks.items()}
    report["package"] = str(written) if written else None
    (work / "report.json").write_text(json.dumps(report, indent=2, ensure_ascii=False, default=_plain), encoding="utf-8")
    return Result(built, checks, report, written, work)


def _still(setup: Setup, isomer: stereo.Isomer) -> lesson.StepFrames:
    """One stereoisomer as a step of one frame, held."""
    positions = isomer.positions.astype(np.float32)  # as the package stores it
    result = xtb.SinglePoints(setup.numbers, setup.level)(positions)
    return lesson.StepFrames(maps=np.array(setup.maps), positions=positions[None],
                             energies=np.array([result.energy]), bond_orders=result.bond_orders[None].astype(np.float32),
                             charges=result.charges[None].astype(np.float32), s=np.zeros(1), ts_frame=None,
                             interpolated=np.zeros(1, dtype=bool), segments=np.array([lesson.KINDS.index("hold")]))


def _apart(defn: definitions.ReactionDefinition, frames: dict) -> gates.Check:
    """The isomers of a stereochemistry lesson stand apart in their row."""
    closest = min(float(np.linalg.norm(frames[a.id].positions[0][:, None] - frames[b.id].positions[0][None], axis=2).min())
                  for k, a in enumerate(defn.steps) for b in defn.steps[k + 1:])
    return gates.Check("the isomers stand apart in their row", closest >= 2.0, f"closest atoms of two isomers {closest:.2f} A")


def _plain(value):
    """NumPy scalars and arrays as plain JSON values."""
    if isinstance(value, (np.generic, np.ndarray)):
        return value.tolist()
    raise TypeError(f"{type(value).__name__} is not JSON serializable")


def compute_path(setup: Setup, work: Path, report: dict, previous: np.ndarray | None = None) -> IrcPath:
    """Pipeline stages 3–5, as spike S02 ran them with ASE, tblite and Sella. A step after another starts
    from `previous`, that step's last frame: minimized, it is the reactant complex."""
    level, step = setup.level, setup.step
    cyclo = structures.cycloaddition(setup.topology[step.source], step.forming)
    # A step within one molecule (a sigmatropic rearrangement, a ring opening) places nothing: the molecule,
    # in the conformation its definition names by dihedrals, is its own reactant complex.
    within = all(len(structures.fragments(setup.topology[key])) == 1 for key in (step.source, step.target))
    if len(step.collinear) != 3 and not cyclo and not within:
        raise BuildError(f"step {step.id}: the complexes need a collinear hint, or two forming bonds between "
                         "the same two molecules (a cycloaddition)")
    sp = xtb.SinglePoints(setup.numbers, level)
    try:
        if previous is not None:
            placed = Atoms(numbers=setup.numbers, positions=np.asarray(previous, dtype=float))
        elif within and setup.defn.intermediates[step.source].dihedrals:
            try:
                placed = conformers.build(setup.topology[step.source], _named(setup, step.source), level).atoms
            except ValueError:
                placed = None  # the named conformation is no minimum: it is held below instead
        else:
            placed = complexes.build(setup.defn, step.source, step)
        if placed is None:
            # A triene can only close s-cis,s-cis, which is no minimum: it unfolds when relaxed freely. The
            # embedding is turned to the named dihedrals and relaxed with them held; the IRC's own end is the
            # step's first frame, as for every irc step.
            built = {"reactant": conformers.held(complexes.build(setup.defn, step.source, step), _named(setup, step.source),
                                                 level)}
            report["held_conformation"] = True
            setup.held = True
        else:
            built = {"reactant": engine.minimize(placed, level)}
    except ValueError as exc:
        raise BuildError(f"step {step.id}: {exc}") from exc
    # The collinear hint places one partner. With three molecules (E2: alkene, alcohol, bromide) the product
    # complex is left out: the IRC's product end stands for it. A cycloaddition's product is one molecule, as
    # it embeds. The product complex goes into the report, and, for a ring closure, into the TS guess; when it
    # cannot be built (in the ring SN2 the placed bromide's SCF does not converge) it is left out.
    if len(structures.fragments(setup.topology[step.target])) <= 2:
        try:
            built["product"] = engine.minimize(complexes.build(setup.defn, step.target, step), level)
        except (ValueError, CalculationFailed):
            report["product_complex"] = "not built"
    reactant = built["reactant"]
    e_ref = reactant.atoms.get_potential_energy()
    report["complexes"] = {
        name: {"converged": result.converged, "steps": result.steps, "matches": setup.matches(sp, result.atoms.positions),
               "energy_kcal": round((result.atoms.get_potential_energy() - e_ref) * EV_KCAL, 2)}
        for name, result in built.items()}

    if cyclo:  # both new bonds close at once, the smaller molecule moving in
        pairs = [(setup.row[a], setup.row[b]) for a, b in cyclo]
        moving = [setup.row[n] for n in next(m for m in structures.fragments(setup.topology[step.source]) if cyclo[0][1] in m)]
        scan = ts.scan_together(reactant.atoms, pairs, sorted(moving), level)
    elif setup.forming:
        scan = ts.scan_guess(reactant.atoms, setup.forming[0], setup.graphs[step.source], level)
    else:  # nothing forms (an electrocyclic ring opening): the breaking bond is stretched
        scan = ts.scan_stretch(reactant.atoms, setup.breaking[0], setup.graphs[step.source], level)
    if scan.peak is None and within and setup.forming and "product" in built:
        # Closing a ring by its new bond alone can climb without a maximum (a triene's disrotatory closure:
        # the held scan does not turn the ends). The same TS lies on the way back: the new bond is stretched
        # from the minimized product, opening the ring.
        report["ts_guess_from_product"] = True
        scan = ts.scan_stretch(built["product"].atoms, setup.forming[0], setup.graphs[step.target], level)
    if scan.peak is None:
        raise BuildError(f"step {step.id}: the relaxed scan of the reacting bond has no energy maximum")
    saddle, freqs, refined = _saddle(setup, scan.points[scan.peak], work / f"{step.id}-ts")
    electrocyclic = within and len(setup.forming) + len(setup.breaking) == 1  # one bond, within one molecule
    mode = ts.check(saddle.atoms, freqs, setup.forming, setup.breaking, electrocyclic)
    across = None
    if not mode.passed and scan.peak + 1 < len(scan.points):
        # The scan snapped across the ridge between its peak and the next point (R7b: the ring opens there),
        # so the peak lies to one side of it, and the search found another saddle: search again from the
        # highest image of a geodesic bridge across that step.
        guess, ridge = _across(setup, scan.points[scan.peak].positions, scan.points[scan.peak + 1].positions)
        second, second_freqs, second_refined = _saddle(setup, guess, work / f"{step.id}-ts-across")
        second_mode = ts.check(second.atoms, second_freqs, setup.forming, setup.breaking, electrocyclic)
        across = {"first_imaginary_cm1": [round(v, 1) for v in mode.imaginary], "first_overlap": round(mode.overlap, 3),
                  "bridge_top_kcal_above_peak": round(ridge, 2), "passed": second_mode.passed}
        if second_mode.passed:
            saddle, freqs, refined, mode = second, second_freqs, second_refined, second_mode
    distances = {f"{setup.maps[i]}-{setup.maps[j]}": round(float(saddle.atoms.get_distance(i, j)), 3)
                 for i, j in setup.forming + setup.breaking}
    report["ts"] = {"scan_points": len(scan.lengths), "scan_peak_A": round(float(scan.lengths[scan.peak]), 3),
                    "converged": saddle.converged, "steps": saddle.steps,
                    "imaginary_cm1": [round(v, 1) for v in mode.imaginary], "mode_overlap": round(mode.overlap, 3),
                    "bond_rates": {f"{setup.maps[i]}-{setup.maps[j]}": round(rate, 4) for (i, j), rate in mode.rates.items()},
                    "distances_A": distances,
                    "barrier_from_complex_kcal": round((saddle.atoms.get_potential_energy() - e_ref) * EV_KCAL, 2)}
    if refined:
        report["ts"]["refined"] = refined
    if across:
        report["ts"]["across_the_snap"] = across

    branches = irc.follow(saddle.atoms, level, logfile=str(work / f"{step.id}-irc.log"))
    ends = {name: setup.matches(sp, branch.end.atoms.positions) for name, branch in branches.items()}
    first = next((name for name, found in ends.items() if found == [step.source]), "reverse")
    last = next((name for name, found in ends.items() if found == [step.target]), "forward")
    onward = None  # the next step's product, when the IRC runs on into it
    if setup.beyond and not any(step.target in found for found in ends.values()):
        other = "forward" if first == "reverse" else "reverse"
        end = branches[other].end.atoms.positions
        result = sp(end)
        onward = next((key for key, graph in setup.beyond.items()
                       if not bonds.mismatch(graph, result.bond_orders, setup.numbers, end)), None)
        last = other if onward else last
    if first == last:
        first, last = "reverse", "forward"
    report["irc"] = {name: {"points": len(branch.positions), "converged": branch.converged, "stalled": branch.stalled,
                            "end_matches": ends[name]} for name, branch in branches.items()}
    positions, ts_index = irc.join(branches, saddle.atoms, first)
    points = [sp(p) for p in positions]
    end_minimum = branches[last].end.atoms.positions
    if onward:
        cut = _runs_on(setup, positions, points, ts_index)
        positions, points, end_minimum = positions[:cut + 1], points[:cut + 1], positions[cut]
        report["irc"]["runs_on"] = {
            "into": onward, "cut_after_points": cut - ts_index, "of": len(branches[last].positions),
            "kcal_below_ts": round(float((points[ts_index].energy - points[cut].energy) * EV_KCAL), 2),
            "next_bonds_A": {f"{setup.maps[i]}-{setup.maps[j]}": round(float(np.linalg.norm(positions[cut][i] - positions[cut][j])), 3)
                             for i, j in _next_pairs(setup)}}
    return IrcPath(positions=positions, energies=np.array([p.energy for p in points]),
                   bond_orders=np.array([p.bond_orders for p in points]).astype(np.float32),
                   charges=np.array([p.charges for p in points]).astype(np.float32),
                   s=timing.irc_coordinate(positions, saddle.atoms.get_masses(), ts_index), ts_index=ts_index,
                   start_minimum=branches[first].end.atoms.positions, end_minimum=end_minimum, mode=mode)


def _saddle(setup: Setup, guess: Atoms, log: Path, fmax: float = 0.01) -> tuple[engine.Result, ts.Frequencies, dict | None]:
    """The Sella saddle from `guess`, its frequencies, and, when a second mode was imaginary too (a soft
    group at its own maximum), the record of nudging it off (`paths.ts.refine`)."""
    saddle = ts.search(guess, setup.level, fmax=fmax, logfile=f"{log}.log")
    freqs = ts.frequencies(saddle.atoms, engine.hessian(saddle.atoms, setup.level))
    if freqs.imaginary <= 1:
        return saddle, freqs, None
    second = round(float(freqs.values[1]), 1)
    saddle, freqs, tried = ts.refine(saddle, freqs, setup.level, logfile=f"{log}-refine.log")
    return saddle, freqs, {"second_mode_cm1": second, "after_nudges_cm1": tried}


def _across(setup: Setup, start: np.ndarray, end: np.ndarray) -> tuple[Atoms, float]:
    """The highest image of a geodesic bridge from `start` to `end`, two neighbouring scan points with the
    ridge between them, as a TS guess; and how far it lies above `start`, kcal/mol."""
    images = scans.bridge(setup.numbers, start, end)
    along = xtb.SinglePoints(setup.numbers, setup.level)
    energies = [along(image).energy for image in images]
    top = int(np.argmax(energies))
    return Atoms(numbers=setup.numbers, positions=images[top]), float((energies[top] - energies[0]) * EV_KCAL)


def _runs_on(setup: Setup, positions: np.ndarray, points: list, ts_index: int) -> int:
    """Where to end an IRC that runs on past the step's product into the next step's: the last point of the
    first stretch after the TS that has the product's bond graph, just before the next step's bonds change.
    The product is no minimum here, so the step ends where the path last has its bonds. R7a: the ring has
    opened, and the alkoxide is taking the methanol's proton, with no barrier at GFN2-xTB."""
    graph = setup.graphs[setup.step.target]
    has = [not bonds.mismatch(graph, point.bond_orders, setup.numbers, place)
           for place, point in zip(positions[ts_index + 1:], points[ts_index + 1:])]
    if not any(has):
        raise BuildError(f"step {setup.step.id}: the IRC runs on into the next step's product without passing "
                         f"through {setup.step.target}")
    start = has.index(True)
    stop = has.index(False, start) if False in has[start:] else len(has)
    return ts_index + stop  # the last point of that stretch, as an index into the whole path


def _next_pairs(setup: Setup) -> list[tuple[int, int]]:
    """The bonds the next step forms and breaks, as rows."""
    later = setup.defn.steps[setup.defn.steps.index(setup.step) + 1]
    return [tuple(sorted(setup.row[n] for n in pair)) for pair in later.forming | later.breaking]


def path_frames(setup: Setup, path: IrcPath, report: dict, previous: np.ndarray | None = None) -> lesson.StepFrames:
    """Animation steps 2–5, as B1.1 ran them: cut, bridge, relabel, align, pin, 150 frames.

    A step after another (`previous`, that step's last frame) starts exactly there. That frame ends a scan,
    so it is no minimum: a geodesic bridge, labelled interpolated, joins it to the IRC in place of the
    bridge to the reactant minimum. The IRC's hydrogens are labelled as in that frame, and the frames are
    aligned outward from it, unpinned, so that it stays where the last step left it."""
    step, numbers, masses = setup.step, setup.numbers, setup.masses
    positions, ts_index = path.positions, path.ts_index
    if (bonds.mismatch(setup.graphs[step.source], path.bond_orders[0], numbers, positions[0])
            or bonds.mismatch(setup.graphs[step.target], path.bond_orders[-1], numbers, positions[-1])
            or int(np.argmax(path.energies)) != ts_index):
        raise BuildError(f"step {step.id}: the IRC does not run from {step.source} through the TS to {step.target}")

    ts_xyz = positions[ts_index]
    outward = {"reactant": (positions[:ts_index][::-1], path.energies[:ts_index][::-1]),
               "product": (positions[ts_index + 1:], path.energies[ts_index + 1:])}
    minima = {"reactant": path.start_minimum, "product": path.end_minimum}
    sp = xtb.SinglePoints(numbers, setup.level)
    kept, bridges = {}, {}
    for side, (points, energies) in outward.items():
        lowest = sp(minima[side]).energy
        bottom = min(lowest, energies.min())
        tolerance = irc.flat(path.energies[ts_index], bottom)
        if step.dihedral:
            tolerance = min(tolerance, SETTLED)
        kept[side] = points[:irc.settled(points, ts_xyz, masses, energies, bottom, tolerance)]
        bridges[side] = np.empty((0, len(numbers), 3))
        # No bridge to the reactant's minimized end after another step (that step's last frame stands for
        # it), nor from a conformation held because it is no minimum: minimized, it unfolds elsewhere.
        if energies[len(kept[side]) - 1] - lowest > tolerance and not (side == "reactant" and (previous is not None
                                                                                               or setup.held)):
            minimum = _matched(kept[side][-1], minima[side], setup.groups, masses)
            bridges[side] = scans.bridge(numbers, kept[side][-1], minimum)[1:]  # its first image is the cut point
    if previous is None:
        whole = np.concatenate([bridges["reactant"][::-1], kept["reactant"][::-1], ts_xyz[None], kept["product"],
                                bridges["product"]])
        whole_ts = len(bridges["reactant"]) + len(kept["reactant"])
        first_irc, last_irc = len(bridges["reactant"]), whole_ts + len(kept["product"])
        relabelled, _ = align.relabel(whole, setup.groups, whole_ts)
        aligned = align.align(relabelled, masses, whole_ts)
        pinned = align.pin(aligned, setup.centre)
    else:
        start = np.asarray(previous, dtype=float)
        irc_part = align.onto(np.concatenate([kept["reactant"][::-1], ts_xyz[None], kept["product"], bridges["product"]]),
                              start, masses)
        relabelled, _ = align.relabel(np.concatenate([start[None], irc_part]), setup.groups, 0)
        link = scans.bridge(numbers, start, relabelled[1])[:-1]  # from the last step's end; the IRC's first point follows
        bridges["reactant"] = link[1:]
        whole = np.concatenate([link, relabelled[1:]])
        whole_ts = len(link) + len(kept["reactant"])
        first_irc, last_irc = len(link), whole_ts + len(kept["product"])
        aligned = align.align(whole, masses, 0)
        pinned = aligned
    lengths = timing.visual_arc_length(pinned, setup.weights)
    values, ts_frame = smooth.targets(lengths, whole_ts)
    frames = smooth.resample(pinned, lengths, values)
    s = np.interp(values, lengths, timing.irc_coordinate(aligned, masses, whole_ts))
    interpolated = (values < lengths[first_irc]) | (values > lengths[last_irc])
    results = [sp(p) for p in frames]
    report["frames"] = {"irc_points": len(positions), "kept_irc_points": {side: len(k) for side, k in kept.items()},
                        "bridge_images": {side: len(b) for side, b in bridges.items()}, "frames": len(frames),
                        "ts_frame": int(ts_frame), "interpolated_frames": int(interpolated.sum())}
    return lesson.StepFrames(maps=np.array(setup.maps), positions=frames.astype(np.float32),
                             energies=np.array([r.energy for r in results]),
                             bond_orders=np.array([r.bond_orders for r in results]).astype(np.float32),
                             charges=np.array([r.charges for r in results]).astype(np.float32),
                             s=s, ts_frame=int(ts_frame), interpolated=interpolated)


def smooth_frames(setup: Setup, frames: lesson.StepFrames, report: dict) -> tuple[lesson.StepFrames, int]:
    """Animation step 6, as B2.1 ran it, and the smoothing window that passed its gates (0: none did)."""
    sp = xtb.SinglePoints(setup.numbers, setup.level)
    result = smooth.smooth(frames.positions.astype(float), frames.ts_frame, frames.energies, lambda p: sp(p).energy)
    positions = result.frames.astype(np.float32)
    results = [sp(p) for p in positions]
    report["smoothing"] = {"window": result.window,
                           "gates": {name: {"passed": bool(ok), "value": round(float(value), 5)}
                                     for name, (ok, value) in result.gates.items()}}
    smoothed = replace(frames, positions=positions, energies=np.array([r.energy for r in results]),
                       bond_orders=np.array([r.bond_orders for r in results], dtype=np.float32),
                       charges=np.array([r.charges for r in results], dtype=np.float32))
    return smoothed, result.window


def add_segments(setup: Setup, path: lesson.StepFrames, report: dict) -> tuple[lesson.StepFrames, dict[str, Segment]]:
    """Animation step 7, as the stage 7 script ran it: the approach and the departure the step asks for."""
    step, numbers, masses = setup.step, setup.numbers, setup.masses
    first, last = path.positions[0].astype(float), path.positions[-1].astype(float)
    ends = {"approach": (step.approach, step.source, setup.forming, first),
            "departure": (step.departure, step.target, setup.breaking, last)}
    lines = {}
    for name, (wanted, key, pairs, joint) in ends.items():
        if not wanted:
            continue
        try:
            found = encounter.lines(setup.topology[key], setup.row, setup.graphs[key], pairs, joint)
        except ValueError as exc:
            raise BuildError(f"step {step.id}, {name}: {exc}") from exc
        if found:
            lines[name] = found
    if not lines:
        return path, {}

    built = {}
    for name, pulled in lines.items():
        joint = first if name == "approach" else last
        points, energies = scans.pull_apart_all(Atoms(numbers, joint), pulled, setup.level)
        moved = {k for line in pulled for k in line.fragment}
        # The frames are superposed on what stays. A two-bond line holds three of its atoms, which do not
        # move in the scan while the rest of that molecule relaxes: a fit to all of it would tilt the line.
        held = [k for line in pulled if not isinstance(line.fixed, int) for k in line.held if k not in moved]
        rest = held or [k for k in range(len(numbers)) if k not in moved]
        if name == "approach":  # the scan runs outward: play it backwards, and drop the frame the path starts with
            made = encounter.frames(points[::-1], setup.weights, masses, rest, joint, setup.centre)[:-1]
        else:
            made = encounter.frames(points, setup.weights, masses, rest, joint, setup.centre)[1:]
        built[name] = Segment(pulled, made, joint)
        report.setdefault("segments", {})[name] = {
            "lines": [{"fixed": _numbers(setup, line.fixed), "moving": _numbers(setup, line.moving),
                       "hold": [setup.maps[k] for k in line.hold]} for line in pulled],
            "scan_points": len(points), "scan_kcal": [round(float((e - energies[0]) * EV_KCAL), 2) for e in energies],
            "off_line_A": round(max(encounter.off_line(made, line, joint) for line in pulled), 5)}

    count = len(numbers)
    approach = built["approach"].frames if "approach" in built else np.empty((0, count, 3))
    departure = built["departure"].frames if "departure" in built else np.empty((0, count, 3))
    sp = xtb.SinglePoints(numbers, setup.level)
    computed = {name: [sp(p) for p in frames.astype(np.float32)] for name, frames in (("approach", approach),
                                                                                       ("departure", departure))}

    def stacked(name: str, field: str, shape: tuple[int, ...]) -> np.ndarray:
        values = [getattr(r, field) for r in computed[name]]
        return np.array(values) if values else np.empty((0, *shape))

    positions = np.concatenate([approach, path.positions, departure]).astype(np.float32)
    energies = np.concatenate([stacked("approach", "energy", ()), path.energies, stacked("departure", "energy", ())])
    orders = np.concatenate([stacked("approach", "bond_orders", (count, count)), path.bond_orders,
                             stacked("departure", "bond_orders", (count, count))]).astype(np.float32)
    charges = np.concatenate([stacked("approach", "charges", (count,)), path.charges,
                              stacked("departure", "charges", (count,))]).astype(np.float32)
    s = np.concatenate([path.s[0] - encounter.arc(np.concatenate([approach, path.positions[:1]]), masses)[::-1][:-1], path.s,
                        path.s[-1] + encounter.arc(np.concatenate([path.positions[-1:], departure]), masses)[1:]])
    codes = np.concatenate([np.full(len(approach), lesson.KINDS.index("approach")),
                            np.full(path.positions.shape[0], lesson.KINDS.index("path")),
                            np.full(len(departure), lesson.KINDS.index("departure"))])
    interpolated = np.concatenate([np.zeros(len(approach), dtype=bool), path.interpolated,
                                   np.zeros(len(departure), dtype=bool)])
    joined = lesson.StepFrames(maps=path.maps, positions=positions, energies=energies, bond_orders=orders,
                               charges=charges, s=s, ts_frame=len(approach) + path.ts_frame,
                               interpolated=interpolated, segments=codes)
    return joined, built


def scan_step(setup: Setup, previous: np.ndarray | None, work: Path, report: dict) -> lesson.StepFrames:
    """A step of kind `scan`: a relaxed scan along one reacting bond, labelled qualitative (FR-P04).

    A step that starts the lesson begins from its molecules as the hints place them (an attack angle,
    later steps' collinear hints), minimized:

    - an addition, a forming bond between two molecules: when the placed molecules fall straight into the
      next intermediate, the addition has no barrier at this level, and the scan runs the other way: out
      from that minimum along the new bond's line to 6.5 Å, held as in an approach
      (`paths.segments.pull_apart_all`), and played inwards. The step is its own approach;
    - a dissociation, one breaking bond and nothing forming (SN1's ionization): the minimized molecules
      must still be the first intermediate, and the leaving molecule is pulled out along the bond's line
      to 6.5 Å, held as in a departure;
    - a proton transfer, a hydrogen in both a forming and a breaking bond, whose placed molecules stay the
      first intermediate (R7b: the epoxide takes the acid's proton): scanned forward from that complex,
      as a step after another is. Any other step whose placed molecules do not react has a barrier, and
      is refused: it should be an irc step.

    A step after another starts on that step's last frame, and its one forming bond is scanned down to a
    bonded length, everything else relaxed at each point (`paths.ts.scan_guess`). Its last point is where
    the scan stops: when released it may fall back or go on, which the report records.

    150 frames by visual arc length; s is the mass-weighted arc length from the first frame."""
    step, numbers, masses, level = setup.step, setup.numbers, setup.masses, setup.level
    sp = xtb.SinglePoints(numbers, level)
    source_molecules = structures.fragments(setup.topology[step.source])
    joining = [pair for pair in setup.forming
               if len({next(k for k, m in enumerate(source_molecules) if setup.maps[i] in m) for i in pair}) == 2]
    inwards = False  # whether the frames run against the order the scan computed them
    climbs = False  # a transfer that starts the lesson, its placed molecules staying the first intermediate
    if previous is None:
        try:
            placed = complexes.build(setup.defn, step.source, step)
        except ValueError as exc:
            raise BuildError(f"step {step.id}: {exc}") from exc
        dissociation = not setup.forming and len(setup.breaking) == 1
        if not joining and not dissociation:
            raise BuildError(f"step {step.id}: a scan that starts the lesson forms a bond between two molecules, "
                             "or breaks one bond")
        relaxed = engine.minimize(placed, level)
        found = setup.matches(sp, relaxed.atoms.positions)
        report["placed"] = {"converged": relaxed.converged, "steps": relaxed.steps, "matches": found}
        wanted = step.source if dissociation else step.target
        proton = any(numbers[k] == 1 for a in setup.forming for b in setup.breaking for k in set(a) & set(b))
        if found == [step.source] and proton:
            previous = relaxed.atoms.positions  # a proton transfer that climbs: scanned forward from the complex
            climbs = True
        elif found != [wanted]:
            raise BuildError(f"step {step.id}: the placed molecules relax to {found or 'neither intermediate'}, not to "
                             f"{wanted}" + ("" if dissociation else ": with a barrier, make it an irc step"))
    if previous is None:
        joint = relaxed.atoms.positions
        key, pairs = (step.target, setup.breaking) if dissociation else (step.source, setup.forming)
        lines = encounter.lines(setup.topology[key], setup.row, setup.graphs[key], pairs, joint)
        points, energies = scans.pull_apart_all(relaxed.atoms, lines, level)
        moved = {k for line in lines for k in line.fragment}
        # The scan holds the line and the atom across it, so its own coordinates already keep everything
        # in place: no superposition, which would tilt the line as the rest relaxes (an aldehyde flattening).
        inwards = not dissociation
        ordered = _bridged(setup, points[::-1] if inwards else points, report)
        lengths = timing.visual_arc_length(ordered, setup.weights)
        made = smooth.resample(ordered, lengths, np.linspace(0.0, lengths[-1], smooth.FRAMES))
        staying = [k for k in setup.centre if k not in moved] or [k for k in range(len(numbers)) if k not in moved]
        made = made - joint[staying].mean(axis=0)  # the part of the centre that stays sits at the origin
        kept = energies[::-1] if inwards else energies
        report["scan"] = {"kind": "addition along its own line, out from the product and played inwards" if inwards
                          else "dissociation along the breaking bond's line, out to 6.5 A",
                          "lines": [{"fixed": _numbers(setup, line.fixed), "moving": _numbers(setup, line.moving),
                                     "hold": [setup.maps[k] for k in line.hold]} for line in lines],
                          "points": len(points), "kcal": [round(float((e - kept[0]) * EV_KCAL), 2) for e in kept]}
        joined = made[-1] if inwards else made[0]
        setup.off_line = max(encounter.off_line(made, line, joined) for line in lines)
        report["scan"]["off_line_A"] = round(setup.off_line, 5)
        _save(work / f"{step.id}-scan.npz", setup, points[::-1] if inwards else points, kept, np.zeros(0), np.zeros(0),
              np.zeros(0), 0)  # the scan's own points, one per energy
    else:
        pairs = setup.forming
        if len(pairs) != 1:
            raise BuildError(f"step {step.id}: a scan after another step follows one forming bond; this step has "
                             f"{len(pairs)}")
        start = Atoms(numbers=numbers, positions=np.asarray(previous, dtype=float))
        scan = ts.scan_guess(start, pairs[0], setup.graphs[step.source], level, step=SCAN_STEP)
        points = np.array([start.positions] + [p.positions for p in scan.points[1:]])  # it starts exactly where the last step ended
        dense = _bridged(setup, points, report)
        lengths = timing.visual_arc_length(dense, setup.weights)
        made = smooth.resample(dense, lengths, np.linspace(0.0, lengths[-1], smooth.FRAMES))
        made, _ = align.relabel(made, setup.groups, 0)
        made = align.align(made, masses, 0)
        released = engine.minimize(Atoms(numbers=numbers, positions=points[-1]), level)
        report["scan"] = {"kind": "relaxed scan of the forming bond from the "
                                  + ("placed complex: the transfer climbs" if climbs else "previous step's end"),
                          "bond": "-".join(str(setup.maps[k]) for k in pairs[0]), "points": len(points),
                          "lengths_A": [round(float(v), 3) for v in scan.lengths],
                          "kcal": [round(float((e - scan.energies[0]) * EV_KCAL), 2) for e in scan.energies],
                          "released_end_matches": setup.matches(sp, released.atoms.positions)}
        _save(work / f"{step.id}-scan.npz", setup, points, scan.energies, np.zeros(0), np.zeros(0), np.zeros(0), 0)
    positions = made.astype(np.float32)
    # Each frame's SCF starts from its neighbour's wavefunction, in the order the scan computed them: an
    # addition from its product outwards. From scratch, the separated cyanide and aldehyde do not converge.
    along = xtb.SinglePoints(numbers, level)
    order = range(len(positions) - 1, -1, -1) if inwards else range(len(positions))
    computed = {k: along(positions[k]) for k in order}
    results = [computed[k] for k in range(len(positions))]
    report["frames"] = {"frames": len(positions)}
    return lesson.StepFrames(maps=np.array(setup.maps), positions=positions, energies=np.array([r.energy for r in results]),
                             bond_orders=np.array([r.bond_orders for r in results]).astype(np.float32),
                             charges=np.array([r.charges for r in results]).astype(np.float32),
                             s=encounter.arc(positions.astype(float), masses), ts_frame=None,
                             interpolated=np.zeros(len(positions), dtype=bool))


def summary_step(setup: Setup, previous: np.ndarray | None, report: dict) -> lesson.StepFrames:
    """A step of kind `summary`: structures and arrows, with no computed path (FR-P04, `paths.schematic`).

    It starts from its molecules as the hints place them, minimized, or on the last frame of the step
    before. It goes to its second intermediate: the structure with the definition's `held` distances kept,
    everything else relaxed; or, when that intermediate is one molecule and names no held distances,
    the embedded conformer closest to its dihedrals, minimized. Geodesic interpolation joins the two, 150
    frames by visual arc length, superposed on the carbon skeleton. With `approach`, a single atom that
    the collinear hint brings in (the bromide) first swings round to GAP beyond bonding distance on the
    hint's line. Every frame is marked interpolated; there are no energies."""
    step, numbers, masses, level = setup.step, setup.numbers, setup.masses, setup.level
    target = setup.defn.intermediates[step.target]
    if previous is None:
        try:
            placed = complexes.build(setup.defn, step.source, step)
        except ValueError as exc:
            raise BuildError(f"step {step.id}: {exc}") from exc
        relaxed = engine.minimize(placed, level)
        found = setup.matches(xtb.SinglePoints(numbers, level), relaxed.atoms.positions)
        report["placed"] = {"converged": relaxed.converged, "steps": relaxed.steps, "matches": found}
        if found != [step.source]:
            raise BuildError(f"step {step.id}: the placed molecules relax to {found or 'neither intermediate'}, not to "
                             f"{step.source}")
        start = relaxed.atoms.positions
        reacting = {k for pair in setup.forming + setup.breaking for k in pair}
        middle = [k for k in sorted(reacting) if numbers[k] == 6] or setup.centre  # the carbons that react sit at the origin
        start = start - start[middle].mean(axis=0)
    else:
        start = np.asarray(previous, dtype=float)

    swung = start[None]
    if step.approach:
        swung = _swung(setup, start, report)
    begin = swung[-1]
    if target.held:
        held = {tuple(setup.row[n] for n in (a, b)): length for a, b, length in target.held}
        try:
            reached = schematic.settle(Atoms(numbers=numbers, positions=begin), held, level)
        except ValueError as exc:
            raise BuildError(f"step {step.id}, {step.target}: {exc}") from exc
        how = "held at " + ", ".join(f"{a}-{b} {length} A" for a, b, length in target.held)
    elif len(structures.fragments(setup.topology[step.target])) == 1:
        try:
            reached = conformers.build(setup.topology[step.target], _named(setup, step.target), level)
        except ValueError as exc:
            raise BuildError(f"step {step.id}, {step.target}: {exc}") from exc
        how = "a minimum"
    else:
        raise BuildError(f"step {step.id}: {step.target} is several molecules: name the distances to hold (`held`)")
    report["target"] = {"structure": how, "converged": reached.converged, "steps": reached.steps}
    setup.arrived = gates.Check(f"{step.target} is relaxed, {how}", reached.converged,
                                "converged" if reached.converged else "did not converge")

    carbons = [k for k, number in enumerate(numbers) if number == 6]
    frame = carbons if len(carbons) > 2 else list(range(len(numbers)))  # what the motion is superposed on
    end = reached.atoms.positions
    for _ in range(2):  # equivalent hydrogens first take the nearest places, then the fit to the skeleton is final
        end = align.held(np.array([begin, end]), masses, frame)[1]
        end = align.relabel(np.array([begin, end]), setup.groups, 0)[0][1]
    dense = align.held(scans.bridge(numbers, begin, end), masses, frame)
    lengths = timing.visual_arc_length(dense, setup.weights)
    made = smooth.resample(dense, lengths, np.linspace(0.0, lengths[-1], smooth.FRAMES))
    made[0] = begin
    positions = np.concatenate([swung[:-1], made]).astype(np.float32)

    ends = [structures.bond_orders(setup.topology[key]) for key in (step.source, step.target)]
    orders = {tuple(sorted(setup.row[n] for n in pair)): tuple(int(end.get(pair, 0)) for end in ends)
              for pair in ends[0].keys() | ends[1].keys()}
    formal = [structures.formal_charges(setup.topology[key]) for key in (step.source, step.target)]
    path_orders, path_charges = schematic.blend(made, orders, tuple(np.array([f[n] for n in setup.maps], float) for f in formal))
    before = len(swung) - 1
    count = len(positions)
    report["frames"] = {"frames": count, "approach": before, "bridge_images": len(dense)}
    return lesson.StepFrames(
        maps=np.array(setup.maps), positions=positions, energies=None,
        bond_orders=np.concatenate([np.repeat(path_orders[:1], before, axis=0), path_orders]).astype(np.float32),
        charges=np.concatenate([np.repeat(path_charges[:1], before, axis=0), path_charges]).astype(np.float32),
        s=np.linspace(0.0, 1.0, count), ts_frame=None, interpolated=np.ones(count, dtype=bool),
        segments=np.array([lesson.KINDS.index("approach")] * before + [lesson.KINDS.index("path")] * (count - before)))


def _swung(setup: Setup, start: np.ndarray, report: dict) -> np.ndarray:
    """The approach of a summary step: the collinear hint's single atom taken round the molecule, from where it
    is to the far side of the centre, GAP beyond bonding distance."""
    step = setup.step
    if len(step.collinear) != 3:
        raise BuildError(f"step {step.id}: a summary step's approach needs a collinear hint")
    ion, centre, opposite = (setup.row[n] for n in step.collinear)
    if any(ion in pair for pair in setup.graphs[step.source]):
        raise BuildError(f"step {step.id}: a summary step's approach brings in a single atom, and "
                         f"{step.collinear[0]} is part of a molecule")
    line = start[centre] - start[opposite]
    distance = covalent_radii[setup.numbers[ion]] + covalent_radii[setup.numbers[centre]] + complexes.GAP
    goal = start[centre] + distance * line / np.linalg.norm(line)
    try:
        frames = schematic.swing(start, ion, goal, start[setup.centre].mean(axis=0))
    except ValueError as exc:
        raise BuildError(f"step {step.id}: {exc}") from exc
    report["approach"] = {"atom": step.collinear[0], "frames": len(frames),
                          "far_A": round(float(np.linalg.norm(goal - start[centre])), 3)}
    return frames


def conformation_path(setup: Setup, work: Path, report: dict, previous: np.ndarray | None = None) -> IrcPath:
    """Pipeline stages 3–5 for a step that turns a dihedral, in a lesson about conformations: no bond
    forms or breaks.

    The conformers are those the definition names by dihedrals, each the embedded one closest to its
    values, minimized (`paths.conformers.build`). The lesson's first step starts on its first conformer;
    a later one on the last frame of the step before, minimized. A relaxed scan turns the step's
    dihedral from there to its value in the next conformer, the short way round
    (`paths.conformers.turn`), and its highest point is the TS guess: an eclipsed conformation, or the
    half-chair. Then the saddle search and the IRC both ways, as for a reaction. A relaxed scan alone
    would not do as the path: in the chair flip it climbs to the half-chair and then drops 5 kcal/mol
    between two points, into the twist-boat. The IRC branch whose end turns the dihedral closest to the
    next conformer's value leads there, and both ends, minimized, must keep the dihedrals their
    conformers name: the step's check."""
    step, numbers, level = setup.step, setup.numbers, setup.level
    quad = setup.turning
    found: dict[str, conformers.Conformer] = {}
    for key in ([step.source] if previous is None else []) + [step.target]:
        try:
            found[key] = conformers.build(setup.topology[key], _named(setup, key), level, turn_far=True)
        except ValueError as exc:
            raise BuildError(f"step {step.id}, {key}: {exc}") from exc
    start = (found[step.source].atoms if previous is None
             else engine.minimize(Atoms(numbers=numbers, positions=np.asarray(previous, dtype=float)), level).atoms)
    e_ref = start.get_potential_energy()
    report["conformers"] = {key: {"embedding": c.picked, "embedded_deg": c.embedded, "minimized_deg": c.minimized,
                                  "converged": c.converged, "steps": c.steps,
                                  "energy_kcal": round(float((c.atoms.get_potential_energy() - e_ref) * EV_KCAL), 2)}
                            for key, c in found.items()}
    goal = conformers.dihedral(found[step.target].atoms.positions, *quad)
    scan = conformers.turn(start, quad, goal, setup.graphs[step.source], level)
    peak = int(np.argmax(scan.energies))
    if not 0 < peak < len(scan.energies) - 1:
        raise BuildError(f"step {step.id}: turning the dihedral from {step.source} to {step.target} meets no barrier")
    saddle, freqs, refined = _saddle(setup, Atoms(numbers=numbers, positions=scan.points[peak]), work / f"{step.id}-ts",
                                     conformers.SADDLE_FMAX)
    mode = conformers.mode_check(saddle.atoms.positions, freqs, quad)
    report["ts"] = {"scan_points": len(scan.angles), "scan_peak_deg": round(float(scan.angles[peak]), 2),
                    "scan_kcal": [round(float((e - e_ref) * EV_KCAL), 2) for e in scan.energies],
                    "converged": saddle.converged, "steps": saddle.steps,
                    "imaginary_cm1": [round(v, 1) for v in mode.imaginary], "dihedral_overlap": round(mode.overlap, 3),
                    "dihedral_deg": round(conformers.dihedral(saddle.atoms.positions, *quad), 1),
                    "barrier_from_start_kcal": round((saddle.atoms.get_potential_energy() - e_ref) * EV_KCAL, 2)}
    if refined:
        report["ts"]["refined"] = refined

    branches = irc.follow(saddle.atoms, level, logfile=str(work / f"{step.id}-irc.log"))
    turned = {name: conformers.dihedral(branch.end.atoms.positions, *quad) for name, branch in branches.items()}
    last = min(turned, key=lambda name: (abs(conformers.difference(goal, turned[name])), name))
    first = "reverse" if last == "forward" else "forward"
    report["irc"] = {name: {"points": len(branch.positions), "converged": branch.converged, "stalled": branch.stalled,
                            "end_deg": round(turned[name], 1),
                            "end_kcal": round(float((branch.end.atoms.get_potential_energy() - e_ref) * EV_KCAL), 2)}
                     for name, branch in branches.items()}
    reached = {key: [(value[:4], value[4], conformers.dihedral(branches[name].end.atoms.positions,
                                                                *(setup.row[n] for n in value[:4])))
                     for value in setup.defn.intermediates[key].dihedrals]
               for name, key in ((first, step.source), (last, step.target))}
    setup.arrived = gates.Check(
        f"the IRC runs from {step.source} to {step.target}: its ends, minimized, keep the named dihedrals",
        all(abs(conformers.difference(value, got)) <= conformers.TOLERANCE for values in reached.values()
            for _, value, got in values),
        "; ".join(f"{key}: " + ", ".join(f"{'-'.join(map(str, q))} {got:.1f} deg (named {value:.0f})" for q, value, got in values)
                  for key, values in reached.items()))
    positions, ts_index = irc.join(branches, saddle.atoms, first)
    sp = xtb.SinglePoints(numbers, level)
    points = [sp(p) for p in positions]
    return IrcPath(positions=positions, energies=np.array([p.energy for p in points]),
                   bond_orders=np.array([p.bond_orders for p in points]).astype(np.float32),
                   charges=np.array([p.charges for p in points]).astype(np.float32),
                   s=timing.irc_coordinate(positions, saddle.atoms.get_masses(), ts_index), ts_index=ts_index,
                   start_minimum=branches[first].end.atoms.positions, end_minimum=branches[last].end.atoms.positions,
                   mode=mode)


def _named(setup: Setup, key: str) -> list[tuple[tuple[int, ...], float]]:
    """The dihedrals an intermediate's conformation is named by, as (rows, degrees)."""
    return [(tuple(setup.row[n] for n in value[:4]), value[4]) for value in setup.defn.intermediates[key].dihedrals]


def _newman(setup: Setup, frames: lesson.StepFrames) -> lesson.StepFrames:
    """A step that turns a dihedral about an open chain (butane's C2–C3), its frames moved rigidly so
    that b's side stays still and only the far side turns, as in a Newman projection; the middle of
    b–c stays at the origin. Rigid motions change no energy, so only the positions change; the first
    frame keeps its place, where the step before ended. A ring keeps the alignment it has."""
    if setup.ring:
        return frames
    near = conformers.side(setup.graphs[setup.step.source], setup.turning[1], setup.turning[2])
    held = align.pin(align.held(frames.positions.astype(float), setup.masses, sorted(near)), setup.centre)
    held[0] = frames.positions[0]
    return replace(frames, positions=held.astype(np.float32))


def _ring_of(setup: Setup, quad: tuple[int, ...]) -> list[int]:
    """The rows of the smallest ring that holds the bond b–c, or none when b–c lies in no ring."""
    mol = setup.topology[setup.step.source]
    rings = [sorted(setup.row[mol.GetAtomWithIdx(k).GetAtomMapNum()] for k in ring)
             for ring in mol.GetRingInfo().AtomRings()]
    holding = [ring for ring in rings if {quad[1], quad[2]} <= set(ring)]
    return min(holding, key=len) if holding else []


def _bridged(setup: Setup, points: np.ndarray, report: dict) -> np.ndarray:
    """A scan's points, with geodesic images between any two where an atom jumps further than JUMP: a
    methyl snapping round by 60° as the scan relaxes. A straight line between the two would squeeze its
    C–H bonds, to 0.94 Å and 30 kcal/mol up in SN1's capture. Equivalent hydrogens are relabelled first,
    so a methyl that turned a whole third does not spin. Points without a jump come back unchanged."""
    def jumps(path: np.ndarray) -> np.ndarray:
        return np.flatnonzero(np.linalg.norm(np.diff(path, axis=0), axis=2).max(axis=1) > JUMP)

    if not len(jumps(points)):
        return points
    points, _ = align.relabel(points, setup.groups, 0)
    found = set(jumps(points).tolist())
    dense = [points[0]]
    for k in range(len(points) - 1):
        dense.extend(scans.bridge(setup.numbers, points[k], points[k + 1])[1:] if k in found else [points[k + 1]])
    report.setdefault("scan_jumps", []).extend(int(k) + 1 for k in sorted(found))
    return np.array(dense)


def step_checks(setup: Setup, frames: lesson.StepFrames, entry: dict, arrays: dict[str, np.ndarray],
                mode: ts.ModeCheck | None, window: int | None, segments: dict[str, Segment]) -> list[gates.Check]:
    """Gates 1–5 and the other checks a built step must pass. `entry` and `arrays` are the step as the
    package has it: its manifest entry and its frame arrays. A scan step (`mode` None) has no TS and
    no smoothing to check."""
    step, numbers, positions, t = setup.step, setup.numbers, frames.positions, arrays["t"]
    found = {key: {**structures.cip_labels_from_3d(setup.topology[key], frame),
                   **structures.bond_labels_from_3d(setup.topology[key], frame)}
             for key, frame in ((step.source, positions[0]), (step.target, positions[-1]))}
    expected = {key: {**setup.defn.intermediates[key].expected_cip,
                      **structures.bond_labels(setup.defn.intermediates[key].mol)} for key in found}
    arrow_problems = [p for p in definitions.check(setup.defn) if p.startswith(f"step {step.id}, arrow")]
    if step.kind == "static":
        saddle = gates.Check("gate 2, transition state: none for a static molecule", True, "one stereoisomer, minimized")
    elif step.kind == "summary":
        saddle = gates.Check("gate 2, transition state: none in a summary step", True,
                             "no path was computed: structures and arrows only, and the lesson says so")
    elif mode is None:
        saddle = gates.Check("gate 2, transition state: none in a scan step", True,
                             "a relaxed scan stands for the path, and the lesson labels the step qualitative")
    elif step.dihedral:  # no bond changes: the mode turns the molecule, and the IRC's ends are checked below
        saddle = gates.Check("gate 2, transition state: one imaginary mode", mode.passed,
                             f"imaginary {', '.join(f'{v:.1f}' for v in mode.imaginary) or 'none'} cm-1; "
                             f"overlap with the turning dihedral {mode.overlap:.3f}")
    else:
        saddle = gates.transition_state(mode.imaginary, mode.overlap, mode.passed,
                                        {f"{setup.maps[i]}-{setup.maps[j]}": rate for (i, j), rate in mode.rates.items()})
    checks = [
        gates.topology(setup.graphs[step.source], setup.graphs[step.target], frames.bond_orders, numbers, positions),
        saddle,
        gates.stereo(expected, found),
        gates.contact(numbers, positions, setup.graphs[step.source] | setup.graphs[step.target]),
        gates.steps(positions),
        gates.arrows(arrow_problems),
        gates.windows(arrays["bond_orders"], [arrow["anchor_bond"] for arrow in entry["arrows"]], arrays.get("energy"),
                      entry["ts_frame"]),
    ]
    if setup.arrived is not None:  # a conformation step: its IRC joins its two conformers; an isomer: a minimum
        checks.append(setup.arrived)
    if step.kind == "summary" and step.approach:
        checks.append(gates.pace(positions, t, frames.segments))
    if (off := setup.off_line) is not None:  # a scan along the line of a forming bond: no homing, as in an approach
        checks.append(gates.Check("no homing: the scanned molecule stays on its line", off <= MAX_OFF_LINE,
                                  f"largest step off the line {off:.4f} A"))
    if mode:
        barrier = (frames.energies[frames.ts_frame] - frames.energies[0]) * EV_KCAL
        checks += [
            gates.Check("the TS is the highest frame", int(np.argmax(frames.energies)) == frames.ts_frame,
                        f"TS at frame {frames.ts_frame}, {barrier:.2f} kcal/mol above the first frame"),
            gates.Check("smoothing passes its four gates", window > 0, f"window {window}"),
        ]
    if segments:
        reach = {}
        for name, seg in segments.items():
            end = 0 if name == "approach" else -1  # where the segment starts or finishes, far apart
            for line in seg.lines:
                ends = "-".join(",".join(map(str, encounter.rows_of(_numbers(setup, rows)))) for rows in (line.fixed, line.moving))
                reach[f"{name} {ends}"] = float(np.linalg.norm(encounter.point(positions[end], line.moving)
                                                               - encounter.point(positions[end], line.fixed)))
        off = max(encounter.off_line(seg.frames, line, seg.joint) for seg in segments.values() for line in seg.lines)
        checks += [
            gates.Check(f"the fragments start and end {scans.APART} A apart", min(reach.values()) >= scans.APART - 1e-6,
                        ", ".join(f"{name} {value:.2f} A" for name, value in reach.items())),
            gates.Check("no homing: the pulled atoms stay on their lines", off <= MAX_OFF_LINE,
                        f"largest step off the line {off:.4f} A"),
            gates.pace(positions, t, frames.segments),
        ]
    return checks


def _numbers(setup: Setup, rows: encounter.Rows) -> int | list[int]:
    """The map number of a row, or of each of several rows (the ends of a two-bond line)."""
    found = [setup.maps[k] for k in encounter.rows_of(rows)]
    return found[0] if isinstance(rows, (int, np.integer)) else found


def _matched(reference: np.ndarray, other: np.ndarray, groups: list[list[int]], masses: np.ndarray) -> np.ndarray:
    """`other` superposed on `reference`, with its spectator hydrogens relabelled to match."""
    pair = align.align(np.array([reference, other]), masses, 0)
    pair, _ = align.relabel(pair, groups, 0)
    return align.align(pair, masses, 0)[1]


def _save(file: Path, setup: Setup, positions, energies, orders, charges, s, ts_index: int, **extra) -> None:
    """A path in the layout of spike S02's path.npz."""
    np.savez_compressed(file, numbers=setup.numbers, maps=np.array(setup.maps), positions=positions,
                        energies_eV=energies, bond_orders=orders, charges=charges, s=s, ts_frame=ts_index, **extra)


def _save_frames(file: Path, setup: Setup, frames: lesson.StepFrames) -> None:
    """A step's frames in the layout `lesson.StepFrames.load` reads, so `orgoxr package` can rewrite the lesson."""
    extra = {"segments": frames.segments} if frames.segments is not None else {}
    if frames.energies is not None:
        extra["energies_eV"] = frames.energies
    np.savez_compressed(file, numbers=setup.numbers, maps=frames.maps, positions=frames.positions, bond_orders=frames.bond_orders, charges=frames.charges, s=frames.s,
                        ts_frame=frames.ts_frame, interpolated=frames.interpolated, **extra)


@contextmanager
def _timed(seconds: dict[str, float], name: str):
    start = time.perf_counter()
    yield
    seconds[name] = round(time.perf_counter() - start, 2)
