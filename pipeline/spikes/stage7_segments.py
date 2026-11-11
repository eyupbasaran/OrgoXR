"""Pipeline stage 7: approach and departure segments around the SN2 path (animation step 7).

Reads the B2.1 frames. From the path's first frame, a relaxed scan pulls the nucleophile
straight back out until it is 6.5 Å from the carbon; from the last frame, another pulls the
leaving group out to 6.5 Å. Each scan point holds the O–C–Br line in place, so the incoming
group neither homes in nor orbits, and relaxes everything else with GFN2-xTB/ALPB.
Each scan is resampled to 30 frames by visual arc length, aligned onto the path on the other
fragment, with the reactive centre pinned, and evaluated again with tblite. The three pieces
then make one step: 30 + 150 + 30 frames.

`orgoxr build` now runs this stage with the others, the same way; this script stays as the record of how it was worked out.

Run it in the conda environment from the repository root, after b21_smooth.py:

    python pipeline/spikes/stage7_segments.py [--frames ~/orgoxr-runs/r1-sn2/b21/frames.npz] [--out ~/orgoxr-runs/r1-sn2/stage7]

It writes frames.npz in the B1.1 layout plus a segment code per frame, the lesson package in
package/, report.json and segments.png, and prints the checks.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import numpy as np
from ase import Atoms
from ase.data import atomic_masses
from scipy.spatial.transform import Rotation

from orgoxr import definitions, lesson, package, structures, xtb
from orgoxr.analysis import bonds
from orgoxr.animation import timing
from orgoxr.paths import segments

ROOT = Path(__file__).resolve().parents[2]
DEFINITION = ROOT / "content" / "reactions" / "r1-sn2.yaml"
EV_KCAL = 23.060548
FRAMES = 30  # per segment (04-animation §2, step 7)
MAX_STEP = 0.15  # Å per atom between frames (gate 4)
MAX_SPEED_RATIO = 1.5  # of the fastest atom's speed across a join
MAX_OFF_LINE = 0.02  # Å the moving atom may leave its line: no homing

# Reference palette of the dataviz skill, light mode: categorical slot 1, ink and surface tokens.
BLUE = "#2a78d6"
INK, INK_2, MUTED, GRID, SURFACE, SHADE = "#0b0b0b", "#52514e", "#a8a7a1", "#e9e8e4", "#fcfcfb", "#f0efec"


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--frames", default="~/orgoxr-runs/r1-sn2/b21/frames.npz")
    parser.add_argument("--out", default="~/orgoxr-runs/r1-sn2/stage7")
    args = parser.parse_args(argv)
    out = Path(args.out).expanduser()
    out.mkdir(parents=True, exist_ok=True)
    source = Path(args.frames).expanduser()
    data, path = np.load(source), lesson.StepFrames.load(source)

    defn = definitions.load(DEFINITION)
    step = defn.steps[0]
    maps = [number for number, _ in definitions.atom_order(defn)]
    row = {number: i for i, number in enumerate(maps)}
    numbers = data["numbers"]
    masses = atomic_masses[numbers]
    level = xtb.Level(defn.charge, defn.multiplicity, defn.solvent)
    incoming, centre, leaving = (row[n] for n in step.collinear)
    spectators = [row[n] for hydrogens in definitions.spectator_hydrogens(defn).values() for n in hydrogens]
    weights = timing.visual_weights(numbers, spectators)

    def fragment_of(key: str, atom: int) -> list[int]:
        frags = structures.fragments(definitions.numbered(defn, key))
        return sorted(row[n] for n in next(f for f in frags if maps[atom] in f))

    # The scans, from the path's two ends outward, in the path's own frame.
    nucleophile = fragment_of(step.source, incoming)
    departing = fragment_of(step.target, leaving)
    first, last = path.positions[0].astype(float), path.positions[-1].astype(float)
    # The atom across the centre holds the other fragment's orientation: the leaving group on the way
    # in, the nucleophile on the way out.
    approach_scan, approach_energies = segments.pull_apart(Atoms(numbers, first), centre, incoming, nucleophile, level,
                                                           hold=(leaving,))
    departure_scan, departure_energies = segments.pull_apart(Atoms(numbers, last), centre, leaving, departing, level,
                                                             hold=(incoming,))
    rest_in = [k for k in range(len(numbers)) if k not in nucleophile]
    rest_out = [k for k in range(len(numbers)) if k not in departing]
    approach = _segment(approach_scan[::-1], weights, masses, rest_in, first, centre)[:-1]  # its last frame is the path's first
    departure = _segment(departure_scan, weights, masses, rest_out, last, centre)[1:]

    sp = xtb.SinglePoints(numbers, level)
    computed = {name: [sp(p) for p in frames.astype(np.float32)] for name, frames in (("approach", approach), ("departure", departure))}
    positions = np.concatenate([approach, path.positions, departure]).astype(np.float32)
    energies = np.concatenate([[r.energy for r in computed["approach"]], path.energies, [r.energy for r in computed["departure"]]])
    orders = np.concatenate([[r.bond_orders for r in computed["approach"]], path.bond_orders,
                             [r.bond_orders for r in computed["departure"]]]).astype(np.float32)
    charges = np.concatenate([[r.charges for r in computed["approach"]], path.charges,
                              [r.charges for r in computed["departure"]]]).astype(np.float32)
    s = np.concatenate([path.s[0] - _arc(np.concatenate([approach, path.positions[:1]]), masses)[::-1][:-1], path.s,
                        path.s[-1] + _arc(np.concatenate([path.positions[-1:], departure]), masses)[1:]])
    codes = np.concatenate([np.full(len(approach), lesson.KINDS.index("approach")), np.full(path.positions.shape[0], 1),
                            np.full(len(departure), lesson.KINDS.index("departure"))])
    ts_frame = len(approach) + path.ts_frame
    np.savez_compressed(out / "frames.npz", numbers=numbers, maps=np.array(maps), positions=positions, energies_eV=energies,
                        bond_orders=orders, charges=charges, s=s, ts_frame=ts_frame,
                        interpolated=np.zeros(len(positions), dtype=bool), segments=codes)

    # The package, written from the saved frames as `orgoxr package` would, and the checks.
    frames = lesson.StepFrames.load(out / "frames.npz")
    folder = package.write(lesson.assemble(DEFINITION, {step.id: frames}), out / "package")
    problems = package.validate(folder)
    stored = package.read(folder)
    t = stored.arrays[step.id]["t"].astype(float)
    largest = np.linalg.norm(np.diff(positions, axis=0), axis=2).max(axis=1)
    speed = largest / np.diff(t)  # Å per second at 1×, of the fastest atom
    joins = [len(approach) - 1, len(approach) + path.positions.shape[0] - 1]  # the step into the path, and out of it
    speed_ratio = max(max(speed[j] / speed[j - 1], speed[j - 1] / speed[j], speed[j + 1] / speed[j], speed[j] / speed[j + 1])
                      for j in joins)
    off_line = max(_off_line(approach, centre, incoming, first), _off_line(departure, centre, leaving, last))
    reach = (np.linalg.norm(positions[0, incoming] - positions[0, centre]), np.linalg.norm(positions[-1, leaving] - positions[-1, centre]))
    graphs = {key: {frozenset(row[n] for n in pair) for pair in structures.bonds(definitions.numbered(defn, key))}
              for key in (step.source, step.target)}
    ends_ok = (not bonds.mismatch(graphs[step.source], orders[0], numbers, positions[0])
               and not bonds.mismatch(graphs[step.target], orders[-1], numbers, positions[-1]))
    cip = {step.source: structures.cip_labels_from_3d(definitions.numbered(defn, step.source), positions[0]),
           step.target: structures.cip_labels_from_3d(definitions.numbered(defn, step.target), positions[-1])}
    contact = min(bonds.closest_contact(numbers, p, graphs[step.source] | graphs[step.target]) for p in positions)
    relative = (energies - energies[0]) * EV_KCAL
    segment_t = {kind: [round(float(t[np.flatnonzero(codes == k)[0]]), 3), round(float(t[np.flatnonzero(codes == k)[-1]]), 3)]
                 for k, kind in enumerate(lesson.KINDS[:3])}

    checks = [
        (f"{FRAMES} + {path.positions.shape[0]} + {FRAMES} frames, TS still exact",
         len(positions) == 2 * FRAMES + path.positions.shape[0] and np.array_equal(positions[ts_frame], path.positions[path.ts_frame]),
         f"TS is frame {ts_frame}"),
        ("the fragments start and end 6.5 A apart", min(reach) >= segments.APART - 1e-6,
         f"O-C {reach[0]:.2f} A at the first frame, C-Br {reach[1]:.2f} A at the last"),
        ("no homing: the moving atoms stay on their lines", off_line <= MAX_OFF_LINE, f"largest step off the line {off_line:.4f} A"),
        (f"no atom moves more than {MAX_STEP} A between frames (gate 4)", float(largest.max()) <= MAX_STEP,
         f"largest step {largest.max():.4f} A"),
        ("the pace carries across the joins", speed_ratio <= MAX_SPEED_RATIO, f"largest speed ratio at a join {speed_ratio:.3f}"),
        ("TS is the highest frame", int(np.argmax(energies)) == ts_frame, f"barrier {relative[ts_frame]:.2f} kcal/mol from 6.5 A"),
        ("ends keep their bond graphs and stereo; no clash (gates 1, 3, 4)",
         ends_ok and cip == {k: defn.intermediates[k].expected_cip for k in cip} and contact >= bonds.CLASH_SCALE,
         f"closest contact {contact:.3f} x radii sum"),
        ("the package validates", not problems, "; ".join(problems) or str(folder)),
    ]
    report = {
        "input": str(source),
        "scan_points": {"approach": len(approach_scan), "departure": len(departure_scan)},
        "start_distance_A": {"O-C": round(float(np.linalg.norm(first[incoming] - first[centre])), 3),
                             "C-Br": round(float(np.linalg.norm(last[leaving] - last[centre])), 3)},
        "end_distance_A": {"O-C": round(float(reach[0]), 3), "C-Br": round(float(reach[1]), 3)},
        "energy_kcal": {"approach_complex": round(float(relative[len(approach)]), 2), "ts": round(float(relative[ts_frame]), 2),
                        "product_complex": round(float(relative[joins[1] + 1 - 1]), 2), "separated_products": round(float(relative[-1]), 2),
                        "scan_approach": [round(float((e - approach_energies[-1]) * EV_KCAL), 2) for e in approach_energies],
                        "scan_departure": [round(float((e - departure_energies[0]) * EV_KCAL), 2) for e in departure_energies]},
        "seconds_at_1x": segment_t, "duration_s": round(float(t[-1]), 3),
        "largest_step_A": round(float(largest.max()), 4), "speed_ratio_at_joins": round(float(speed_ratio), 3),
        "off_line_A": round(float(off_line), 5),
        "checks": [{"name": n, "passed": bool(ok), "detail": d} for n, ok, d in checks],
    }
    (out / "report.json").write_text(json.dumps(report, indent=2))
    plot(out / "segments.png", t, relative, speed, codes, ts_frame)

    for name, ok, detail in checks:
        print(f"{'PASS' if ok else 'FAIL'}  {name}: {detail}")
    print(f"frames, package, plot and report in {out}")
    return 0 if all(ok for _, ok, _ in checks) else 1


def _segment(points: np.ndarray, weights: np.ndarray, masses: np.ndarray, rest: list[int], joint: np.ndarray,
             centre: int) -> np.ndarray:
    """FRAMES + 1 frames evenly spaced in visual arc length along the scan points, the other fragment
    superposed on the joint frame (mass-weighted), the reactive centre at the origin."""
    lengths = timing.visual_arc_length(points, weights)
    values = np.linspace(0.0, lengths[-1], FRAMES + 1)
    lower = np.clip(np.searchsorted(lengths, values, side="right") - 1, 0, len(lengths) - 2)
    fraction = ((values - lengths[lower]) / (lengths[lower + 1] - lengths[lower]))[:, None, None]
    frames = (1 - fraction) * points[lower] + fraction * points[lower + 1]
    w = masses[rest] / masses[rest].sum()
    target = joint[rest] - w @ joint[rest]
    aligned = []
    for frame in frames:
        moving = frame - w @ frame[rest]
        turn, _ = Rotation.align_vectors(target, moving[rest], weights=masses[rest])
        placed = turn.apply(moving) + w @ joint[rest]
        aligned.append(placed - placed[centre])
    return np.array(aligned)


def _arc(frames: np.ndarray, masses: np.ndarray) -> np.ndarray:
    """Cumulative mass-weighted arc length, Å·√amu, 0 at the first frame."""
    squared = (np.diff(frames, axis=0) ** 2).sum(axis=2)
    return np.concatenate([[0.0], np.cumsum(np.sqrt(squared @ masses))])


def _off_line(frames: np.ndarray, centre: int, atom: int, joint: np.ndarray) -> float:
    """How far `atom` strays from the line through the centre and its place in the joint frame."""
    axis = (joint[atom] - joint[centre]) / np.linalg.norm(joint[atom] - joint[centre])
    offset = frames[:, atom] - frames[:, centre]
    return float(np.linalg.norm(offset - (offset @ axis)[:, None] * axis, axis=1).max())


def plot(path: Path, t: np.ndarray, energy: np.ndarray, speed: np.ndarray, codes: np.ndarray, ts_frame: int) -> None:
    """Energy along the whole step, and the speed of the fastest atom, against playback time."""
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    fig, axes = plt.subplots(2, 1, figsize=(8, 5.6), sharex=True, dpi=150, facecolor=SURFACE,
                             gridspec_kw={"height_ratios": [1.2, 1], "hspace": 0.32})
    spans = [(t[np.flatnonzero(codes == k)[0]], t[np.flatnonzero(codes == k)[-1]]) for k in (0, 2)]
    for ax in axes:
        ax.set_facecolor(SURFACE)
        ax.grid(True, color=GRID, linewidth=0.6)
        ax.set_axisbelow(True)
        for side in ("top", "right"):
            ax.spines[side].set_visible(False)
        for side in ("left", "bottom"):
            ax.spines[side].set_color(MUTED)
        ax.tick_params(colors=INK_2, labelsize=8)
        for start, stop in spans:
            ax.axvspan(start, stop, color=SHADE, linewidth=0, zorder=0)
        ax.axvline(t[ts_frame], color=MUTED, linewidth=0.9, linestyle=(0, (4, 3)))
    ax = axes[0]
    ax.plot(t, energy, color=INK_2, linewidth=1.4)
    top = energy.max()
    for (start, stop), label in zip(spans, ("approach", "departure")):
        ax.text((start + stop) / 2, top * 0.92, label, color=INK_2, fontsize=8, ha="center")
    ax.text(t[ts_frame] + 0.05, top * 0.92, "TS", color=INK_2, fontsize=8)
    ax.set_ylabel("kcal/mol", color=INK_2, fontsize=9)
    ax.set_title("Energy from the separated reactants (GFN2-xTB/ALPB, qualitative)", color=INK, fontsize=10, loc="left")
    ax = axes[1]
    ax.plot((t[1:] + t[:-1]) / 2, speed, color=BLUE, linewidth=1.4)
    ax.set_ylim(0, speed.max() * 1.15)
    ax.set_ylabel("Å per second at 1×", color=INK_2, fontsize=9)
    ax.set_xlabel("playback time at 1× (s)", color=INK_2, fontsize=9)
    ax.set_title("Speed of the fastest atom; the segments' lead atoms keep theirs across the joins", color=INK, fontsize=10,
                 loc="left")
    ax.set_xlim(0, t[-1])
    fig.savefig(path, facecolor=SURFACE, bbox_inches="tight")
    plt.close(fig)


if __name__ == "__main__":
    sys.exit(main())
