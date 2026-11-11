"""B1.1 (issue #28): the S02 path as 150 animation frames.

Reads the SN2 IRC written by spike S02 (`path.npz`) and applies animation steps
2-5 of docs/build/04-animation.md §2:

2. order the path reactant → TS → product; cut each IRC branch where it starts to
   wander on the flat stretch, and attach the minimized end with a geodesic bridge;
3. relabel equivalent spectator hydrogens (Hungarian assignment);
4. sequential mass-weighted Kabsch outward from the TS, then pin the reactive centre;
5. resample to 150 frames by visual arc length, keeping the TS frame exact.

tblite then evaluates the 150 frames (energy, Wiberg bond orders, charges).

`orgoxr build` now runs this stage with the others, the same way; this script stays as the record of how it was worked out.

Run it in the conda environment from the repository root, after s02_sn2.py:

    python pipeline/spikes/b11_frames.py [--path ~/orgoxr-runs/r1-sn2/s02/path.npz] [--out ~/orgoxr-runs/r1-sn2/b11]

It writes frames.npz, frames.extxyz, report.json and frames.png (per-frame
displacement, energy and bond orders), and prints the checks.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import numpy as np
from ase import Atoms
from ase.data import atomic_masses
from ase.io import write
from scipy.spatial.transform import Rotation

from orgoxr import definitions, structures, xtb
from orgoxr.analysis import bonds
from orgoxr.animation import align, smooth, timing
from orgoxr.paths import irc, segments

ROOT = Path(__file__).resolve().parents[2]
DEFINITION = ROOT / "content" / "reactions" / "r1-sn2.yaml"
EV_KCAL = 23.060548
MAX_STEP = 0.15  # Å per atom between consecutive frames (gate 4)
MAX_STEP_RATIO = 1.5  # largest atom step of a frame against its neighbour's; more is a jump

# Reference palette of the dataviz skill, light mode: the first three categorical slots
# (validated all-pairs), ink and surface tokens.
BLUE, ORANGE, AQUA = "#2a78d6", "#eb6834", "#1baf7a"
INK, INK_2, MUTED, GRID, SURFACE, SHADE = "#0b0b0b", "#52514e", "#a8a7a1", "#e9e8e4", "#fcfcfb", "#f0efec"


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--path", default="~/orgoxr-runs/r1-sn2/s02/path.npz")
    parser.add_argument("--out", default="~/orgoxr-runs/r1-sn2/b11")
    args = parser.parse_args(argv)
    out = Path(args.out).expanduser()
    out.mkdir(parents=True, exist_ok=True)
    raw = np.load(Path(args.path).expanduser())

    defn = definitions.load(DEFINITION)
    step = defn.steps[0]
    order = definitions.atom_order(defn)
    maps = [number for number, _ in order]
    if list(raw["maps"]) != maps:
        raise SystemExit("path.npz was written for another atom order")
    row = {number: i for i, number in enumerate(maps)}
    numbers = raw["numbers"]
    masses = atomic_masses[numbers]
    level = xtb.Level(defn.charge, defn.multiplicity, defn.solvent)
    topology = {key: definitions.numbered(defn, key) for key in (step.source, step.target)}
    graphs = {key: {frozenset(row[n] for n in pair) for pair in structures.bonds(mol)} for key, mol in topology.items()}
    spectators = definitions.spectator_hydrogens(defn)
    groups = [[row[n] for n in hydrogens] for hydrogens in spectators.values() if len(hydrogens) > 1]
    spectator_rows = [row[n] for hydrogens in spectators.values() for n in hydrogens]
    centre = [row[n] for n in align.reactive_centre(step, dict(order))]
    positions, ts_index = raw["positions"], int(raw["ts_frame"])

    # Step 2. S02 joined the branches reactant → TS → product; check that. Then end each
    # branch where its energy has flattened or it starts to wander, and bridge to the
    # minimized end only if that lies clearly lower (else the bridge would just wander too).
    ordered = (not bonds.mismatch(graphs[step.source], raw["bond_orders"][0], numbers, positions[0])
               and not bonds.mismatch(graphs[step.target], raw["bond_orders"][-1], numbers, positions[-1])
               and int(np.argmax(raw["energies_eV"])) == ts_index)
    ts_xyz, irc_energies = positions[ts_index], raw["energies_eV"]
    outward = {"reactant": (positions[:ts_index][::-1], irc_energies[:ts_index][::-1]),
               "product": (positions[ts_index + 1:], irc_energies[ts_index + 1:])}
    minima = {"reactant": raw["start_minimum"], "product": raw["end_minimum"]}
    sp = xtb.SinglePoints(numbers, level)
    kept, bridges, gaps = {}, {}, {}
    for side, (points, energies) in outward.items():
        lowest = sp(minima[side]).energy
        kept[side] = points[:irc.settled(points, ts_xyz, masses, energies, min(lowest, energies.min()))]
        gaps[side] = energies[len(kept[side]) - 1] - lowest
        bridges[side] = np.empty((0, len(numbers), 3))
        if gaps[side] > irc.FLAT:
            minimum = _matched(kept[side][-1], minima[side], groups, masses)
            bridges[side] = segments.bridge(numbers, kept[side][-1], minimum)[1:]  # its first image is the cut point
    path = np.concatenate([bridges["reactant"][::-1], kept["reactant"][::-1], ts_xyz[None], kept["product"], bridges["product"]])
    path_ts = len(bridges["reactant"]) + len(kept["reactant"])
    first_irc, last_irc = len(bridges["reactant"]), path_ts + len(kept["product"])

    # Steps 3 and 4.
    relabelled, perms = align.relabel(path, groups, path_ts)
    aligned = align.align(relabelled, masses, path_ts)
    pinned = align.pin(aligned, centre)
    weights = masses / masses.sum()
    drift = float(max(np.linalg.norm(weights @ relabelled[k] - weights @ relabelled[path_ts]) for k in range(len(path))))
    turned = float(max(_rotation_degrees(relabelled[k], aligned[k], masses) for k in range(len(path))))

    # Step 5.
    lengths = timing.visual_arc_length(pinned, timing.visual_weights(numbers, spectator_rows))
    values, ts_frame = smooth.targets(lengths, path_ts)
    frames = smooth.resample(pinned, lengths, values)
    s = np.interp(values, lengths, timing.irc_coordinate(aligned, masses, path_ts))
    interpolated = (values < lengths[first_irc]) | (values > lengths[last_irc])

    results = [sp(p) for p in frames]
    energies = np.array([r.energy for r in results])
    orders = np.array([r.bond_orders for r in results])
    charges = np.array([r.charges for r in results])

    atom_steps = np.linalg.norm(np.diff(frames, axis=0), axis=2)  # (frames - 1, atoms)
    largest = atom_steps.max(axis=1)
    ratio = float(np.max(np.maximum(largest[1:] / largest[:-1], largest[:-1] / largest[1:])))
    cip = {step.source: structures.cip_labels_from_3d(topology[step.source], frames[0]),
           step.target: structures.cip_labels_from_3d(topology[step.target], frames[-1])}
    expected_cip = {key: defn.intermediates[key].expected_cip for key in cip}
    ends_ok = (not bonds.mismatch(graphs[step.source], orders[0], numbers, frames[0])
               and not bonds.mismatch(graphs[step.target], orders[-1], numbers, frames[-1]))
    contact = min(bonds.closest_contact(numbers, p, graphs[step.source] | graphs[step.target]) for p in frames)
    exact = (np.array_equal(frames[ts_frame], pinned[path_ts]) and np.array_equal(frames[0], pinned[0])
             and np.array_equal(frames[-1], pinned[-1]))

    checks = [
        ("path runs reactant -> TS -> product", ordered, f"{len(positions)} IRC points, TS at point {ts_index}"),
        ("150 frames; TS and both ends exact", len(frames) == smooth.FRAMES and exact, f"TS is frame {ts_frame}"),
        ("reactive centre stays at the origin", float(np.abs(frames[:, centre].mean(axis=1)).max()) < 1e-9,
         f"centre atoms {[maps[r] for r in centre]}"),
        (f"no atom moves more than {MAX_STEP} A between frames (gate 4)", float(largest.max()) <= MAX_STEP,
         f"largest step {largest.max():.4f} A"),
        ("no jumps between neighbouring frames", ratio <= MAX_STEP_RATIO, f"largest step ratio {ratio:.3f}"),
        ("TS is the highest frame", int(np.argmax(energies)) == ts_frame,
         f"barrier {(energies[ts_frame] - energies[0]) * EV_KCAL:.2f} kcal/mol"),
        ("ends keep their bond graphs and stereo (gates 1 and 3)", ends_ok and cip == expected_cip,
         json.dumps({k: {str(n): v for n, v in c.items()} for k, c in cip.items()})),
        ("no clash (gate 4)", contact >= bonds.CLASH_SCALE, f"closest contact {contact:.3f} x radii sum"),
    ]
    c, o, br = row[step.collinear[1]], row[step.collinear[0]], row[step.collinear[2]]
    report = {
        "input": str(Path(args.path).expanduser()),
        "irc_points": len(positions),
        "kept_irc_points": {side: len(points) for side, points in kept.items()},
        "cut_irc_points": {side: len(outward[side][0]) - len(kept[side]) for side in kept},
        "cut_point_above_minimum_kcal": {side: round(float(gap * EV_KCAL), 3) for side, gap in gaps.items()},
        "bridge_images": {side: len(b) for side, b in bridges.items()},
        "frames": len(frames), "ts_frame": ts_frame, "interpolated_frames": int(interpolated.sum()),
        "relabelled_frames": int((perms != np.arange(len(numbers))).any(axis=1).sum()),
        "removed_drift_A": round(drift, 5), "removed_rotation_deg": round(turned, 3),
        "visual_length_A": [round(float(lengths[path_ts]), 3), round(float(lengths[-1] - lengths[path_ts]), 3)],
        "frame_spacing_A": [round(float(values[1] - values[0]), 4), round(float(values[-1] - values[-2]), 4)],
        "s_range": [round(float(s[0]), 2), round(float(s[-1]), 2)],
        "largest_step_A": round(float(largest.max()), 4), "largest_step_ratio": round(ratio, 3),
        "barrier_kcal": round(float((energies[ts_frame] - energies[0]) * EV_KCAL), 2),
        "reaction_energy_kcal": round(float((energies[-1] - energies[0]) * EV_KCAL), 2),
        "checks": [{"name": n, "passed": bool(ok), "detail": d} for n, ok, d in checks],
    }
    (out / "report.json").write_text(json.dumps(report, indent=2))
    np.savez_compressed(out / "frames.npz", numbers=numbers, maps=np.array(maps), positions=frames.astype(np.float32),
                        energies_eV=energies, bond_orders=orders.astype(np.float32), charges=charges.astype(np.float32),
                        s=s, visual_length=values, ts_frame=ts_frame, interpolated=interpolated)
    snapshots = []
    for p, e, si, flag in zip(frames, energies, s, interpolated):
        atoms = Atoms(numbers=numbers, positions=p)
        atoms.info.update(energy_eV=float(e), s=float(si), interpolated=bool(flag))
        snapshots.append(atoms)
    write(out / "frames.extxyz", snapshots)
    plot(out / "frames.png", atom_steps, energies, orders, ts_frame, interpolated, numbers, spectator_rows, (o, c, br))

    for name, ok, detail in checks:
        print(f"{'PASS' if ok else 'FAIL'}  {name}: {detail}")
    print(f"frames, plot and report in {out}")
    return 0 if all(ok for _, ok, _ in checks) else 1


def plot(path: Path, atom_steps, energies, orders, ts_frame, interpolated, numbers, spectator_rows, reacting) -> None:
    """Per-atom step per frame, energy and the two changing bond orders, one panel each."""
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    o, c, br = reacting
    frame = np.arange(len(energies))
    spans = _runs(interpolated)
    fig, axes = plt.subplots(3, 1, figsize=(8, 8.4), sharex=True, dpi=150, facecolor=SURFACE,
                             gridspec_kw={"height_ratios": [1.3, 1, 1], "hspace": 0.32})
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
            ax.axvspan(start - 0.5, stop + 0.5, color=SHADE, linewidth=0, zorder=0)
        ax.axvline(ts_frame, color=MUTED, linewidth=0.9, linestyle=(0, (4, 3)))

    ax = axes[0]
    middle = frame[1:] - 0.5  # a step sits between two frames
    carbons = [r for r in range(len(numbers)) if numbers[r] == 6 and r != c]
    for r in spectator_rows:
        ax.plot(middle, atom_steps[:, r], color=MUTED, linewidth=0.7, alpha=0.6)
    for r in carbons:
        ax.plot(middle, atom_steps[:, r], color=AQUA, linewidth=1.0)
    ax.plot(middle, atom_steps[:, o], color=BLUE, linewidth=1.4)
    ax.plot(middle, atom_steps[:, br], color=ORANGE, linewidth=1.4)
    handles = [plt.Line2D([], [], color=BLUE, linewidth=1.4), plt.Line2D([], [], color=ORANGE, linewidth=1.4),
               plt.Line2D([], [], color=AQUA, linewidth=1.0), plt.Line2D([], [], color=MUTED, linewidth=0.7)]
    ax.legend(handles, ["O (nucleophile)", "Br (leaving group)", "other carbons", "hydrogens"], frameon=False,
              fontsize=8, labelcolor=INK_2, ncol=4, loc="lower center", bbox_to_anchor=(0.5, 1.0))
    top = max(atom_steps.max() * 1.2, MAX_STEP * 0.5)
    ax.set_ylim(0, top)
    for start, stop in spans:
        ax.text((start + stop) / 2, top * 0.93, "interpolated", color=INK_2, fontsize=7, ha="center")
    ax.text(ts_frame + 1.5, top * 0.93, "TS", color=INK_2, fontsize=8)
    ax.set_ylabel("step per frame (Å)", color=INK_2, fontsize=9)
    ax.set_title(f"How far each atom moves between frames (largest {atom_steps.max():.3f} Å; gate {MAX_STEP} Å)",
                 color=INK, fontsize=10, loc="left", pad=22)

    ax = axes[1]
    relative = (energies - energies[0]) * EV_KCAL
    ax.plot(frame, relative, color=INK_2, linewidth=1.4)
    ax.plot([ts_frame], [relative[ts_frame]], "o", color=INK_2, markersize=4)
    ax.annotate(f"TS  +{relative[ts_frame]:.1f}", (ts_frame, relative[ts_frame]), xytext=(6, -2),
                textcoords="offset points", color=INK_2, fontsize=8)
    ax.set_ylabel("kcal/mol", color=INK_2, fontsize=9)
    ax.set_title("Energy relative to the first frame (GFN2-xTB/ALPB, qualitative)", color=INK, fontsize=10, loc="left")

    ax = axes[2]
    for (i, j), colour, label in (((c, o), BLUE, "C–O"), ((c, br), ORANGE, "C–Br")):
        ax.plot(frame, orders[:, i, j], color=colour, linewidth=1.4, label=label)
        ax.annotate(label, (frame[-1], orders[-1, i, j]), xytext=(4, 0), textcoords="offset points",
                    color=INK_2, fontsize=8, va="center")
    ax.legend(frameon=False, fontsize=8, labelcolor=INK_2, loc="center left")
    ax.set_ylim(-0.05, 1.1)
    ax.set_ylabel("Wiberg bond order", color=INK_2, fontsize=9)
    ax.set_xlabel("frame", color=INK_2, fontsize=9)
    ax.set_title("The bond that forms and the bond that breaks", color=INK, fontsize=10, loc="left")
    ax.set_xlim(0, len(energies) - 1)
    fig.savefig(path, facecolor=SURFACE, bbox_inches="tight")
    plt.close(fig)


def _matched(reference: np.ndarray, other: np.ndarray, groups: list[list[int]], masses: np.ndarray) -> np.ndarray:
    """`other` superposed on `reference`, with its spectator hydrogens relabelled to match."""
    pair = align.align(np.array([reference, other]), masses, 0)
    pair, _ = align.relabel(pair, groups, 0)
    return align.align(pair, masses, 0)[1]


def _runs(flags: np.ndarray) -> list[tuple[int, int]]:
    """(first, last) index of each run of True."""
    edges = np.diff(np.concatenate([[0], flags.astype(int), [0]]))
    return list(zip(np.nonzero(edges == 1)[0], np.nonzero(edges == -1)[0] - 1))


def _rotation_degrees(before: np.ndarray, after: np.ndarray, masses: np.ndarray) -> float:
    """The rotation (degrees) that alignment applied to a frame."""
    w = masses / masses.sum()
    rotation, _ = Rotation.align_vectors(after - w @ after, before - w @ before, weights=masses)
    return float(np.degrees(rotation.magnitude()))


if __name__ == "__main__":
    sys.exit(main())
