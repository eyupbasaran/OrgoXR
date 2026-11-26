"""`orgoxr build`: a reaction definition in, a checked lesson package out.

Every step of kind `irc` goes through the stages that spikes S02, B1.1 and B2.1 and the stage 7
script worked out for SN2, now in one run:

1. **Path** (pipeline stages 3–5): reactant and product complexes, minimized; a TS guess from a
   relaxed scan of the forming bond; the Sella saddle search with exact Hessians and the frequency
   check; the IRC both ways, joined reactant → TS → product; tblite on every point.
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
from ase.data import atomic_masses, atomic_numbers

from . import definitions, gates, lesson, package, structures, xtb
from .analysis import bonds
from .animation import align, smooth, timing
from .animation import segments as encounter
from .paths import complexes, engine, irc, ts
from .paths import segments as scans

EV_KCAL = 23.060548
MAX_OFF_LINE = 0.02  # Å a pulled atom may stray from its line: no homing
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
        self.forming = [tuple(sorted(self.row[n] for n in pair)) for pair in step.forming]
        self.breaking = [tuple(sorted(self.row[n] for n in pair)) for pair in step.breaking]
        spectators = definitions.spectator_hydrogens(defn)
        self.groups = [[self.row[n] for n in hydrogens] for hydrogens in spectators.values() if len(hydrogens) > 1]
        self.spectators = [self.row[n] for hydrogens in spectators.values() for n in hydrogens]
        molecules = tuple(structures.fragments(self.topology[key]) for key in (step.source, step.target))
        self.centre = [self.row[n] for n in align.reactive_centre(step, dict(order), molecules)]
        self.weights = timing.visual_weights(self.numbers, self.spectators)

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
    for step in defn.steps:
        if step.kind != "irc":
            raise BuildError(f"step {step.id} is a {step.kind} step: only irc steps can be built so far")
    work = Path(work or WORK / path.stem / "build").expanduser()
    work.mkdir(parents=True, exist_ok=True)
    report: dict = {"definition": str(path), "threads": xtb.THREADS, "steps": {}}
    frames, checks = {}, {}
    pending = []
    for step in defn.steps:
        setup = Setup(defn, step)
        section = report["steps"][step.id] = {"seconds": {}}
        with _timed(section["seconds"], "path"):
            computed = compute_path(setup, work, section)
        _save(work / f"{step.id}-path.npz", setup, computed.positions, computed.energies, computed.bond_orders,
              computed.charges, computed.s, computed.ts_index, start_minimum=computed.start_minimum,
              end_minimum=computed.end_minimum)
        with _timed(section["seconds"], "frames"):
            raw = path_frames(setup, computed, section)
        with _timed(section["seconds"], "smoothing"):
            smoothed, window = smooth_frames(setup, raw, section)
        with _timed(section["seconds"], "segments"):
            frames[step.id], segments = add_segments(setup, smoothed, section)
        _save_frames(work / f"{step.id}-frames.npz", setup, frames[step.id])
        pending.append((setup, computed.mode, window, segments))

    built = lesson.assemble(path, frames)
    entries = {entry["id"]: entry for entry in built.manifest["steps"]}
    for setup, mode, window, segments in pending:
        checks[setup.step.id] = step_checks(setup, frames[setup.step.id], entries[setup.step.id],
                                            built.arrays[setup.step.id], mode, window, segments)
    folder = package.write(built, work / "package")
    problems = package.validate(folder)
    checks["package"] = [gates.Check("the package validates against schema v1", not problems,
                                     "; ".join(problems) or "valid")]
    passed = all(check.passed for found in checks.values() for check in found)
    written = package.write(built, out) if passed else None
    report["checks"] = {key: [vars(check) for check in found] for key, found in checks.items()}
    report["package"] = str(written) if written else None
    (work / "report.json").write_text(json.dumps(report, indent=2, ensure_ascii=False, default=_plain), encoding="utf-8")
    return Result(built, checks, report, written, work)


def _plain(value):
    """NumPy scalars and arrays as plain JSON values."""
    if isinstance(value, (np.generic, np.ndarray)):
        return value.tolist()
    raise TypeError(f"{type(value).__name__} is not JSON serializable")


def compute_path(setup: Setup, work: Path, report: dict) -> IrcPath:
    """Pipeline stages 3–5, as spike S02 ran them with ASE, tblite and Sella."""
    level, step = setup.level, setup.step
    cyclo = structures.cycloaddition(setup.topology[step.source], step.forming)
    if len(step.collinear) != 3 and not cyclo:
        raise BuildError(f"step {step.id}: the complexes need a collinear hint, or two forming bonds between "
                         "the same two molecules (a cycloaddition)")
    sp = xtb.SinglePoints(setup.numbers, level)
    try:
        built = {"reactant": engine.minimize(complexes.build(setup.defn, step.source, step), level)}
        # The collinear hint places one partner. With three molecules (E2: alkene, alcohol, bromide) the
        # product complex is left out: the IRC's product end stands for it. A cycloaddition's product is
        # one molecule, as it embeds.
        if len(structures.fragments(setup.topology[step.target])) <= 2:
            built["product"] = engine.minimize(complexes.build(setup.defn, step.target, step), level)
    except ValueError as exc:
        raise BuildError(f"step {step.id}: {exc}") from exc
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
    else:
        scan = ts.scan_guess(reactant.atoms, setup.forming[0], setup.graphs[step.source], level)
    if scan.peak is None:
        raise BuildError(f"step {step.id}: the relaxed scan of the forming bonds has no energy maximum")
    saddle = ts.search(scan.points[scan.peak], level, logfile=str(work / f"{step.id}-ts.log"))
    freqs = ts.frequencies(saddle.atoms, engine.hessian(saddle.atoms, level))
    mode = ts.check(saddle.atoms, freqs, setup.forming, setup.breaking)
    distances = {f"{setup.maps[i]}-{setup.maps[j]}": round(float(saddle.atoms.get_distance(i, j)), 3)
                 for i, j in setup.forming + setup.breaking}
    report["ts"] = {"scan_points": len(scan.lengths), "scan_peak_A": round(float(scan.lengths[scan.peak]), 3),
                    "converged": saddle.converged, "steps": saddle.steps,
                    "imaginary_cm1": [round(v, 1) for v in mode.imaginary], "mode_overlap": round(mode.overlap, 3),
                    "bond_rates": {f"{setup.maps[i]}-{setup.maps[j]}": round(rate, 4) for (i, j), rate in mode.rates.items()},
                    "distances_A": distances,
                    "barrier_from_complex_kcal": round((saddle.atoms.get_potential_energy() - e_ref) * EV_KCAL, 2)}

    branches = irc.follow(saddle.atoms, level, logfile=str(work / f"{step.id}-irc.log"))
    ends = {name: setup.matches(sp, branch.end.atoms.positions) for name, branch in branches.items()}
    first = next((name for name, found in ends.items() if found == [step.source]), "reverse")
    last = next((name for name, found in ends.items() if found == [step.target]), "forward")
    if first == last:
        first, last = "reverse", "forward"
    report["irc"] = {name: {"points": len(branch.positions), "converged": branch.converged, "stalled": branch.stalled,
                            "end_matches": ends[name]} for name, branch in branches.items()}
    positions, ts_index = irc.join(branches, saddle.atoms, first)
    points = [sp(p) for p in positions]
    return IrcPath(positions=positions, energies=np.array([p.energy for p in points]),
                   bond_orders=np.array([p.bond_orders for p in points]).astype(np.float32),
                   charges=np.array([p.charges for p in points]).astype(np.float32),
                   s=timing.irc_coordinate(positions, saddle.atoms.get_masses(), ts_index), ts_index=ts_index,
                   start_minimum=branches[first].end.atoms.positions, end_minimum=branches[last].end.atoms.positions,
                   mode=mode)


def path_frames(setup: Setup, path: IrcPath, report: dict) -> lesson.StepFrames:
    """Animation steps 2–5, as B1.1 ran them: cut, bridge, relabel, align, pin, 150 frames."""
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
        kept[side] = points[:irc.settled(points, ts_xyz, masses, energies, bottom, tolerance)]
        bridges[side] = np.empty((0, len(numbers), 3))
        if energies[len(kept[side]) - 1] - lowest > tolerance:
            minimum = _matched(kept[side][-1], minima[side], setup.groups, masses)
            bridges[side] = scans.bridge(numbers, kept[side][-1], minimum)[1:]  # its first image is the cut point
    whole = np.concatenate([bridges["reactant"][::-1], kept["reactant"][::-1], ts_xyz[None], kept["product"],
                            bridges["product"]])
    whole_ts = len(bridges["reactant"]) + len(kept["reactant"])
    first_irc, last_irc = len(bridges["reactant"]), whole_ts + len(kept["product"])

    relabelled, _ = align.relabel(whole, setup.groups, whole_ts)
    aligned = align.align(relabelled, masses, whole_ts)
    pinned = align.pin(aligned, setup.centre)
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


def step_checks(setup: Setup, frames: lesson.StepFrames, entry: dict, arrays: dict[str, np.ndarray],
                mode: ts.ModeCheck, window: int, segments: dict[str, Segment]) -> list[gates.Check]:
    """Gates 1–5 and the other checks a built step must pass. `entry` and `arrays` are the step as the
    package has it: its manifest entry and its frame arrays."""
    step, numbers, positions, t = setup.step, setup.numbers, frames.positions, arrays["t"]
    found = {key: {**structures.cip_labels_from_3d(setup.topology[key], frame),
                   **structures.bond_labels_from_3d(setup.topology[key], frame)}
             for key, frame in ((step.source, positions[0]), (step.target, positions[-1]))}
    expected = {key: {**setup.defn.intermediates[key].expected_cip,
                      **structures.bond_labels(setup.defn.intermediates[key].mol)} for key in found}
    arrow_problems = [p for p in definitions.check(setup.defn) if p.startswith(f"step {step.id}, arrow")]
    barrier = (frames.energies[frames.ts_frame] - frames.energies[0]) * EV_KCAL
    checks = [
        gates.topology(setup.graphs[step.source], setup.graphs[step.target], frames.bond_orders, numbers, positions),
        gates.transition_state(mode.imaginary, mode.overlap, mode.passed,
                               {f"{setup.maps[i]}-{setup.maps[j]}": rate for (i, j), rate in mode.rates.items()}),
        gates.stereo(expected, found),
        gates.contact(numbers, positions, setup.graphs[step.source] | setup.graphs[step.target]),
        gates.steps(positions),
        gates.arrows(arrow_problems),
        gates.windows(arrays["bond_orders"], [arrow["anchor_bond"] for arrow in entry["arrows"]], arrays["energy"],
                      entry["ts_frame"]),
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
    np.savez_compressed(file, numbers=setup.numbers, maps=frames.maps, positions=frames.positions,
                        energies_eV=frames.energies, bond_orders=frames.bond_orders, charges=frames.charges, s=frames.s,
                        ts_frame=frames.ts_frame, interpolated=frames.interpolated, **extra)


@contextmanager
def _timed(seconds: dict[str, float], name: str):
    start = time.perf_counter()
    yield
    seconds[name] = round(time.perf_counter() - start, 2)
