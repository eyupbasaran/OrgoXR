"""Spike S02 (issue #19): the SN2 transition state and IRC with GFN2-xTB in ALPB(water).

(S)-2-bromobutane + HO⁻, run with both engines of ADR-03:

- (b) ASE + tblite + Sella, the primary: complexes, a TS guess from a relaxed scan
  of the forming bond, Sella saddle search with exact Hessians, frequency check,
  Sella IRC both ways, minimized ends, and tblite single points on every IRC
  point (energy, Wiberg bond orders, charges);
- (a) pysisyphus with the xtb binary: RS-P-RFO from the same guess, EulerPC IRC
  and end optimization; then a growing string between the two complexes.

A third, short run records what happens when the guess holds the reacting
bonds at fixed TS-like lengths instead of scanning.

`orgoxr build` now runs this stage with the others, the same way; this script stays as the record of how it was worked out.

Run it in the conda environment from the repository root:

    python pipeline/spikes/s02_sn2.py [--out ~/orgoxr-runs/r1-sn2/s02] [--skip-pysisyphus]

It writes structures, the path (`path.extxyz`, `path.npz`) and `report.json` to
the output folder and prints the spike's pass criteria.
"""

from __future__ import annotations

import argparse
import json
import re
import shutil
import subprocess
import sys
import time
from contextlib import contextmanager
from pathlib import Path

import numpy as np
from ase import Atoms
from ase.data import atomic_numbers
from ase.io import read, write

from orgoxr import definitions, structures, xtb
from orgoxr.analysis import bonds
from orgoxr.animation import timing
from orgoxr.paths import complexes, engine, irc, ts

ROOT = Path(__file__).resolve().parents[2]
DEFINITION = ROOT / "content" / "reactions" / "r1-sn2.yaml"
EV_KCAL = 23.060548
WALL_LIMIT_MIN = 60.0

PYSIS_CALC = """calc:
  type: xtb
  gfn: 2
  charge: {charge}
  mult: {mult}
  alpb: {solvent}
  pal: 1
"""
PYSIS_TS = """geom:
  type: redund
  fn: guess.xyz
{calc}tsopt:
  type: rsprfo
  do_hess: True
  hessian_recalc: 5
  thresh: gau
irc:
  type: eulerpc
  rms_grad_thresh: 0.0005
endopt: {{}}
"""
# Cartesian: in delocalized internals (type: dlc) the string between these loose ion-molecule
# complexes breaks down and pysisyphus stops with a coordinate mismatch (S02).
PYSIS_GSM = """geom:
  type: cart
  fn: [reactant.xyz, product.xyz]
{calc}cos:
  type: gs
  max_nodes: 10
  climb: True
opt:
  type: string
  align: True
  max_cycles: 60
tsopt:
  type: rsprfo
  do_hess: True
  hessian_recalc: 5
  thresh: gau
"""


class Clock:
    def __init__(self):
        self.seconds: dict[str, float] = {}

    @contextmanager
    def __call__(self, name: str):
        start = time.perf_counter()
        yield
        self.seconds[name] = round(time.perf_counter() - start, 2)


class Setup:
    """The definition seen as rows of an ASE Atoms object (map-number order)."""

    def __init__(self, path: Path):
        self.defn = definitions.load(path)
        self.step = self.defn.steps[0]
        self.level = xtb.Level(self.defn.charge, self.defn.multiplicity, self.defn.solvent)
        order = definitions.atom_order(self.defn)
        self.maps = [number for number, _ in order]
        self.numbers = [atomic_numbers[symbol] for _, symbol in order]
        self.row = {number: i for i, number in enumerate(self.maps)}
        self.topology = {key: definitions.numbered(self.defn, key) for key in (self.step.source, self.step.target)}
        self.graphs = {key: {frozenset(self.row[n] for n in pair) for pair in structures.bonds(mol)}
                       for key, mol in self.topology.items()}
        self.forming = [tuple(sorted(self.row[n] for n in pair)) for pair in self.step.forming]
        self.breaking = [tuple(sorted(self.row[n] for n in pair)) for pair in self.step.breaking]
        self.nucleophile, self.centre, self.leaving = (self.row[n] for n in self.step.collinear)

    def matches(self, atoms: Atoms, sp: xtb.SinglePoints) -> list[str]:
        """The intermediates whose bond graph this geometry has (Wiberg and distance)."""
        result = sp(atoms.positions)
        return [key for key, graph in self.graphs.items()
                if not bonds.mismatch(graph, result.bond_orders, atoms.numbers, atoms.positions)]

    def distances(self, positions: np.ndarray) -> dict[str, float]:
        return {"O-C": round(float(np.linalg.norm(positions[self.nucleophile] - positions[self.centre])), 3),
                "C-Br": round(float(np.linalg.norm(positions[self.leaving] - positions[self.centre])), 3),
                "O-C-Br": round(float(_angle(positions, self.nucleophile, self.centre, self.leaving)), 1)}


def run_sella(setup: Setup, out: Path, clock: Clock) -> tuple[dict, Atoms, Atoms, Atoms, Atoms]:
    """Engine (b). Returns the report section and the TS, the guess and both complexes."""
    level, step = setup.level, setup.step
    sp = xtb.SinglePoints(setup.numbers, level)
    report: dict = {}

    with clock("complexes"):
        reactant = engine.minimize(complexes.build(setup.defn, step.source, step), level)
        product = engine.minimize(complexes.build(setup.defn, step.target, step), level)
    write(out / "reactant-complex.xyz", reactant.atoms)
    write(out / "product-complex.xyz", product.atoms)
    e_ref = reactant.atoms.get_potential_energy()
    report["complexes"] = {
        name: {"converged": r.converged, "steps": r.steps, "matches": setup.matches(r.atoms, sp),
               "distances": setup.distances(r.atoms.positions),
               "cip_from_3d": structures.cip_labels_from_3d(setup.topology[key], r.atoms.positions),
               "energy_kcal": round((r.atoms.get_potential_energy() - e_ref) * EV_KCAL, 2)}
        for name, key, r in (("reactant", step.source, reactant), ("product", step.target, product))}

    with clock("ts_guess_scan"):
        scan = ts.scan_guess(reactant.atoms, setup.forming[0], setup.graphs[step.source], level)
    write(out / "scan.extxyz", scan.points)
    report["scan"] = {"points": len(scan.lengths), "peak": scan.peak,
                      "profile": [{"O-C": round(float(length), 2), **setup.distances(p.positions),
                                   "energy_kcal": round((e - e_ref) * EV_KCAL, 2)}
                                  for length, e, p in zip(scan.lengths, scan.energies, scan.points)]}
    if scan.peak is None:
        raise RuntimeError("the relaxed scan has no energy maximum inside its range")
    guess = scan.points[scan.peak]
    write(out / "ts-guess.xyz", guess)

    with clock("ts_search"):
        saddle = ts.search(guess, level, logfile=str(out / "sella-ts.log"))
    with clock("ts_frequencies"):
        freqs = ts.frequencies(saddle.atoms, engine.hessian(saddle.atoms, level))
        mode = ts.check(saddle.atoms, freqs, setup.forming, setup.breaking)
    write(out / "ts.xyz", saddle.atoms)
    e_ts = saddle.atoms.get_potential_energy()
    report["ts"] = {"converged": saddle.converged, "steps": saddle.steps, "distances": setup.distances(saddle.atoms.positions),
                    "barrier_kcal": round((e_ts - e_ref) * EV_KCAL, 2),
                    "lowest_frequencies_cm1": [round(float(v), 1) for v in freqs.values[:4]],
                    "imaginary_cm1": [round(v, 1) for v in mode.imaginary], "mode_overlap": round(mode.overlap, 3),
                    "forming_shortens_as_breaking_stretches": mode.opposite, "passed": mode.passed}

    with clock("irc"):
        branches = irc.follow(saddle.atoms, level, logfile=str(out / "sella-irc.log"))
    ends = {name: setup.matches(b.end.atoms, sp) for name, b in branches.items()}
    first = next((n for n, m in ends.items() if m == [step.source]), "reverse")
    last = next((n for n, m in ends.items() if m == [step.target]), "forward")
    if first == last:
        first, last = "reverse", "forward"
    report["irc"] = {name: {"points": len(b.positions), "converged": b.converged, "stalled": b.stalled,
                            "end_minimization_steps": b.end.steps, "end_matches": ends[name],
                            "last_point": setup.distances(b.positions[-1]), "end": setup.distances(b.end.atoms.positions)}
                     for name, b in branches.items()}
    report["irc"]["reactant_branch"], report["irc"]["product_branch"] = first, last

    positions, ts_index = irc.join(branches, saddle.atoms, first)
    with clock("single_points"):
        frames = [sp(p) for p in positions]
    energies = np.array([f.energy for f in frames])
    orders = np.array([f.bond_orders for f in frames])
    charges = np.array([f.charges for f in frames])
    s = timing.irc_coordinate(positions, saddle.atoms.get_masses(), ts_index)

    c, o, br = setup.centre, setup.nucleophile, setup.leaving
    bonded = setup.graphs[step.source] | setup.graphs[step.target]
    expected_cip = {key: setup.defn.intermediates[key].expected_cip for key in (step.source, step.target)}
    found_cip = {step.source: structures.cip_labels_from_3d(setup.topology[step.source], positions[0]),
                 step.target: structures.cip_labels_from_3d(setup.topology[step.target], positions[-1])}
    report["path"] = {
        "frames": len(positions), "ts_frame": ts_index, "s_range": [round(float(s[0]), 2), round(float(s[-1]), 2)],
        "reaction_energy_kcal": round((energies[-1] - energies[0]) * EV_KCAL, 2),
        "barrier_from_first_frame_kcal": round((energies[ts_index] - energies[0]) * EV_KCAL, 2),
        "wiberg_C-O": [round(float(orders[0, c, o]), 3), round(float(orders[ts_index, c, o]), 3), round(float(orders[-1, c, o]), 3)],
        "wiberg_C-Br": [round(float(orders[0, c, br]), 3), round(float(orders[ts_index, c, br]), 3), round(float(orders[-1, c, br]), 3)],
        "wiberg_C-O_monotonic": bonds.is_monotonic(orders[:, c, o]),
        "wiberg_C-Br_monotonic": bonds.is_monotonic(orders[:, c, br]),
        "charge_O": [round(float(charges[i, o]), 3) for i in (0, ts_index, -1)],
        "charge_Br": [round(float(charges[i, br]), 3) for i in (0, ts_index, -1)],
        "cip": {key: {"expected": {str(k): v for k, v in expected_cip[key].items()}, "found": {str(k): v for k, v in found_cip[key].items()}}
                for key in expected_cip},
        "closest_contact": round(min(bonds.closest_contact(saddle.atoms.numbers, p, bonded) for p in positions), 3),
        "largest_step_A": round(float(np.linalg.norm(np.diff(positions, axis=0), axis=2).max()), 3),
    }

    path_atoms = []
    for p, f, si in zip(positions, frames, s):
        a = Atoms(numbers=saddle.atoms.numbers, positions=p)
        a.info.update(energy_eV=f.energy, s=float(si))
        path_atoms.append(a)
    write(out / "path.extxyz", path_atoms)
    np.savez_compressed(out / "path.npz", numbers=saddle.atoms.numbers, maps=np.array(setup.maps), positions=positions,
                        energies_eV=energies, bond_orders=orders.astype(np.float32), charges=charges.astype(np.float32),
                        s=s, ts_frame=ts_index, start_minimum=branches[first].end.atoms.positions,
                        end_minimum=branches[last].end.atoms.positions)
    return report, saddle.atoms, guess, reactant.atoms, product.atoms


def run_length_guess(setup: Setup, reactant: Atoms, clock: Clock) -> dict:
    """The other guess of stage 4: reacting bonds held at fixed TS-like lengths."""
    with clock("control_length_guess"):
        try:
            guess = ts.guess(reactant, setup.forming, setup.breaking, setup.graphs[setup.step.source], setup.level)
            saddle = ts.search(guess.atoms, setup.level)
            freqs = ts.frequencies(saddle.atoms, engine.hessian(saddle.atoms, setup.level))
            mode = ts.check(saddle.atoms, freqs, setup.forming, setup.breaking)
        except Exception as exc:  # a control run: record the failure, keep going
            return {"error": f"{type(exc).__name__}: {exc}"}
    return {"guess": setup.distances(guess.atoms.positions), "saddle": setup.distances(saddle.atoms.positions),
            "converged": saddle.converged, "steps": saddle.steps, "imaginary_cm1": [round(v, 1) for v in mode.imaginary],
            "mode_overlap": round(mode.overlap, 3), "passed": mode.passed}


def run_pysisyphus(setup: Setup, name: str, template: str, inputs: dict[str, Atoms], sella_ts: Atoms, out: Path, clock: Clock) -> dict:
    work = out / name
    shutil.rmtree(work, ignore_errors=True)
    work.mkdir(parents=True)
    for filename, atoms in inputs.items():
        write(work / filename, atoms)
    calc = PYSIS_CALC.format(charge=setup.defn.charge, mult=setup.defn.multiplicity, solvent=setup.defn.solvent)
    (work / "run.yaml").write_text(template.format(calc=calc))
    with clock(name):
        proc = subprocess.run(["pysis", "run.yaml"], cwd=work, capture_output=True, text=True)
    log = proc.stdout + proc.stderr
    (work / "pysis.out").write_text(log)
    report: dict = {"exit_code": proc.returncode}
    imaginary = re.findall(r"Imaginary frequencies: \[([^\]]*)\]", log)
    report["imaginary_cm1_reported"] = [float(v) for v in re.findall(r"-?\d+\.\d+", imaginary[-1])] if imaginary else []
    if not (work / "ts_opt.xyz").exists():
        report["ts_found"] = False
        return report
    found = read(work / "ts_opt.xyz")
    freqs = ts.frequencies(found, engine.hessian(found, setup.level))
    mode = ts.check(found, freqs, setup.forming, setup.breaking)
    sp = xtb.SinglePoints(sella_ts.numbers, setup.level)
    report.update(
        ts_found=True, distances=setup.distances(found.positions),
        tblite_check={"imaginary_cm1": [round(v, 1) for v in mode.imaginary], "mode_overlap": round(mode.overlap, 3), "passed": mode.passed},
        rmsd_to_sella_ts_A=round(_kabsch_rmsd(found.positions, sella_ts.positions), 3),
        energy_vs_sella_ts_kcal=round((sp(found.positions).energy - sp(sella_ts.positions).energy) * EV_KCAL, 3),
    )
    if (work / "finished_irc.trj").exists():
        report["irc_points"] = len(read(work / "finished_irc.trj", index=":", format="xyz"))
    for end in ("forward", "backward"):
        path = work / f"{end}_end_opt.xyz"
        if path.exists():
            atoms = read(path)
            report[f"{end}_end_matches"] = setup.matches(atoms, sp)
    return report


def criteria(setup: Setup, report: dict, wall_minutes: float) -> list[tuple[str, bool, str]]:
    t, p, i = report["ts"], report["path"], report["irc"]
    reactant_ok = i[i["reactant_branch"]]["end_matches"] == [setup.step.source]
    product_ok = i[i["product_branch"]]["end_matches"] == [setup.step.target]
    cip_ok = all(v["expected"] == v["found"] for v in p["cip"].values())
    return [
        ("one imaginary frequency along O-C-Br", t["passed"], f"{t['imaginary_cm1']} cm-1, overlap {t['mode_overlap']}"),
        ("IRC ends have the expected bond graphs", reactant_ok and product_ok, f"reactant end {i[i['reactant_branch']]['end_matches']}, product end {i[i['product_branch']]['end_matches']}"),
        ("C-O and C-Br bond orders monotonic", p["wiberg_C-O_monotonic"] and p["wiberg_C-Br_monotonic"], f"C-O {p['wiberg_C-O']}, C-Br {p['wiberg_C-Br']}"),
        ("total wall time <= 60 min", wall_minutes <= WALL_LIMIT_MIN, f"{wall_minutes:.2f} min"),
        ("stereo inverts S -> R (gate 3)", cip_ok, json.dumps(p["cip"])),
        ("no clash on the path (gate 4)", p["closest_contact"] >= bonds.CLASH_SCALE, f"closest contact {p['closest_contact']} x radii sum"),
    ]


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--out", default="~/orgoxr-runs/r1-sn2/s02")
    parser.add_argument("--skip-pysisyphus", action="store_true")
    args = parser.parse_args(argv)
    out = Path(args.out).expanduser()
    out.mkdir(parents=True, exist_ok=True)

    setup, clock = Setup(DEFINITION), Clock()
    start = time.perf_counter()
    report, sella_ts, guess, reactant, product = run_sella(setup, out, clock)
    sella_seconds = sum(clock.seconds.values())
    report["control_length_guess"] = run_length_guess(setup, reactant, clock)
    if not args.skip_pysisyphus:
        report["pysisyphus_from_guess"] = run_pysisyphus(setup, "pysisyphus", PYSIS_TS, {"guess.xyz": guess}, sella_ts, out, clock)
        report["pysisyphus_growing_string"] = run_pysisyphus(setup, "pysisyphus-gsm", PYSIS_GSM, {"reactant.xyz": reactant, "product.xyz": product}, sella_ts, out, clock)
    report["seconds"] = clock.seconds
    report["sella_engine_minutes"] = round(sella_seconds / 60, 2)
    report["wall_minutes"] = round((time.perf_counter() - start) / 60, 2)
    report["versions"] = {"threads": xtb.THREADS, "python": sys.version.split()[0]}
    report["criteria"] = [{"name": n, "passed": ok, "detail": d} for n, ok, d in criteria(setup, report, report["wall_minutes"])]
    (out / "report.json").write_text(json.dumps(report, indent=2))

    for item in report["criteria"]:
        print(f"{'PASS' if item['passed'] else 'FAIL'}  {item['name']}: {item['detail']}")
    print(f"Sella engine {report['sella_engine_minutes']} min; whole spike {report['wall_minutes']} min; report in {out / 'report.json'}")
    return 0 if all(item["passed"] for item in report["criteria"]) else 1


def _angle(positions: np.ndarray, i: int, j: int, k: int) -> float:
    a, b = positions[i] - positions[j], positions[k] - positions[j]
    return np.degrees(np.arccos(np.clip(a @ b / np.linalg.norm(a) / np.linalg.norm(b), -1, 1)))


def _kabsch_rmsd(p: np.ndarray, q: np.ndarray) -> float:
    p, q = p - p.mean(axis=0), q - q.mean(axis=0)
    u, _, vt = np.linalg.svd(p.T @ q)
    d = np.sign(np.linalg.det(u @ vt))
    rotation = u @ np.diag([1.0, 1.0, d]) @ vt
    return float(np.sqrt(((p @ rotation - q) ** 2).sum(axis=1).mean()))


if __name__ == "__main__":
    sys.exit(main())
