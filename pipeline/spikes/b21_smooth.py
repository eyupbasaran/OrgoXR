"""B2.1 (issue #33): smoothing within the gates, the time map and the default view.

Reads the B1.1 frames and applies animation step 6: a Savitzky–Golay filter,
faded out at both ends and at the TS, whose four gates (atom shift, pair
distances, energy, TS still the highest frame) halve the window when one fails.
tblite then evaluates the smoothed frames again (energy, Wiberg bond orders,
charges). Steps 10 and 11, the time map and the default view, are worked out
when the package is written (`orgoxr.lesson`); this script checks them too.

`orgoxr build` now runs this stage with the others, the same way; this script stays as the record of how it was worked out.

Run it in the conda environment from the repository root, after b11_frames.py:

    python pipeline/spikes/b21_smooth.py [--frames ~/orgoxr-runs/r1-sn2/b11/frames.npz] [--out ~/orgoxr-runs/r1-sn2/b21]

It writes frames.npz in the B1.1 layout, the lesson package in package/,
report.json, frames.png (what smoothing changed, and the time map) and view.png
(the first frame, the TS and the last frame in the default view), and prints the
checks. The package can be written again with
`orgoxr package content/reactions/r1-sn2.yaml --frames ~/orgoxr-runs/r1-sn2/b21/frames.npz`.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import numpy as np
from scipy.spatial.transform import Rotation

from orgoxr import definitions, lesson, package, structures, xtb
from orgoxr.analysis import bonds
from orgoxr.animation import smooth, timing

ROOT = Path(__file__).resolve().parents[2]
DEFINITION = ROOT / "content" / "reactions" / "r1-sn2.yaml"
EV_KCAL = 23.060548
MAX_STEP, MAX_STEP_RATIO = 0.15, 1.5  # as in B1.1: Å per atom between frames (gate 4), and the jump ratio
MAX_TURN = 45.0  # degrees between consecutive displacements; more flags oscillation (04-animation §2, step 6)

# Reference palette of the dataviz skill, light mode: categorical slots 1 and 2 (validated), ink and surface tokens.
BLUE, ORANGE = "#2a78d6", "#eb6834"
INK, INK_2, MUTED, GRID, SURFACE, SHADE = "#0b0b0b", "#52514e", "#a8a7a1", "#e9e8e4", "#fcfcfb", "#f0efec"
# Molecule palette of docs/build/03-visual-design.md; partial bonds dashed in gold.
ATOM_COLOUR = {"H": "#F2F2F2", "C": "#4A4F57", "O": "#E8303A", "Br": "#A62929"}
ATOM_RADIUS = {"H": 0.24, "C": 0.36, "O": 0.36, "Br": 0.50}
OUTLINE, STICK, PARTIAL = "#1A1D22", "#6b6f76", "#C9A227"


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--frames", default="~/orgoxr-runs/r1-sn2/b11/frames.npz")
    parser.add_argument("--out", default="~/orgoxr-runs/r1-sn2/b21")
    args = parser.parse_args(argv)
    out = Path(args.out).expanduser()
    out.mkdir(parents=True, exist_ok=True)
    source = Path(args.frames).expanduser()
    data, raw = np.load(source), lesson.StepFrames.load(source)

    defn = definitions.load(DEFINITION)
    step = defn.steps[0]
    order = definitions.atom_order(defn)
    row = {number: i for i, (number, _) in enumerate(order)}
    numbers = data["numbers"]
    topology = {key: definitions.numbered(defn, key) for key in (step.source, step.target)}
    graphs = {key: {frozenset(row[n] for n in pair) for pair in structures.bonds(mol)} for key, mol in topology.items()}
    spectators = [row[n] for hydrogens in definitions.spectator_hydrogens(defn).values() for n in hydrogens]
    weights = timing.visual_weights(numbers, spectators)
    ts_frame = raw.ts_frame

    # Step 6, then the per-frame analysis again on the smoothed frames.
    sp = xtb.SinglePoints(numbers, xtb.Level(defn.charge, defn.multiplicity, defn.solvent))
    result = smooth.smooth(raw.positions.astype(float), ts_frame, raw.energies, lambda p: sp(p).energy)
    frames = result.frames.astype(np.float32)
    results = [sp(p) for p in frames]
    np.savez_compressed(out / "frames.npz", **{**{k: data[k] for k in data.files}, "positions": frames,
                                              "energies_eV": np.array([r.energy for r in results]),
                                              "bond_orders": np.array([r.bond_orders for r in results], dtype=np.float32),
                                              "charges": np.array([r.charges for r in results], dtype=np.float32)})

    # Steps 10 and 11 come with the package, written from the saved frames exactly as `orgoxr package` would.
    smoothed = lesson.StepFrames.load(out / "frames.npz")
    folder = package.write(lesson.assemble(DEFINITION, {step.id: smoothed}), out / "package")
    problems = package.validate(folder)
    stored = package.read(folder)
    t, quaternion = stored.arrays[step.id]["t"].astype(float), stored.manifest["steps"][0]["view"]["quaternion"]
    dt = np.diff(t)
    cruising = (t[:-1] >= timing.EASE_SECONDS) & (t[1:] <= t[-1] - timing.EASE_SECONDS)
    warp = float(dt[cruising].max() / dt[cruising].min())
    slowest = int(np.argmax(np.where(cruising, dt, 0.0)))
    screen = Rotation.from_quat(quaternion).apply
    o, c, br = row[step.collinear[0]], row[step.collinear[1]], row[step.collinear[2]]

    largest = np.linalg.norm(np.diff(frames, axis=0), axis=2).max(axis=1)
    ratio = float(np.max(np.maximum(largest[1:] / largest[:-1], largest[:-1] / largest[1:])))
    energies = smoothed.energies
    cip = {step.source: structures.cip_labels_from_3d(topology[step.source], frames[0]),
           step.target: structures.cip_labels_from_3d(topology[step.target], frames[-1])}
    ends_ok = (not bonds.mismatch(graphs[step.source], smoothed.bond_orders[0], numbers, frames[0])
               and not bonds.mismatch(graphs[step.target], smoothed.bond_orders[-1], numbers, frames[-1]))
    contact = min(bonds.closest_contact(numbers, p, graphs[step.source] | graphs[step.target]) for p in frames)
    exact = all(np.array_equal(frames[k], raw.positions[k]) for k in (0, ts_frame, -1))
    gate = ", ".join(f"{name} {value:.4g}" for name, (_, value) in result.gates.items())

    checks = [
        ("smoothing passes its four gates", result.window > 0, f"window {result.window}; {gate}"),
        ("TS and both ends unchanged", exact, f"TS is frame {ts_frame}"),
        ("reactive centre stays at the origin", float(np.abs(frames[:, c]).max()) < 1e-6, f"atom {step.collinear[1]}"),
        (f"no atom moves more than {MAX_STEP} A between frames (gate 4)", float(largest.max()) <= MAX_STEP,
         f"largest step {largest.max():.4f} A"),
        ("no jumps between neighbouring frames", ratio <= MAX_STEP_RATIO, f"largest step ratio {ratio:.3f}"),
        (f"no oscillation (turns of at most {MAX_TURN:.0f} deg)", _turns(frames, weights).max() <= MAX_TURN,
         f"largest turn {_turns(frames, weights).max():.1f} deg, {_turns(raw.positions, weights).max():.1f} before"),
        ("TS is the highest frame", int(np.argmax(energies)) == ts_frame,
         f"barrier {(energies[ts_frame] - energies[0]) * EV_KCAL:.2f} kcal/mol"),
        ("ends keep their bond graphs and stereo; no clash (gates 1, 3, 4)",
         ends_ok and cip == {k: defn.intermediates[k].expected_cip for k in cip} and contact >= bonds.CLASH_SCALE,
         f"closest contact {contact:.3f} x radii sum"),
        (f"time map: 0 to {timing.PATH_SECONDS} s, warp at most {1 + timing.WARP:.0f}x",
         t[0] == 0 and np.isclose(t[-1], timing.PATH_SECONDS) and warp <= 1 + timing.WARP + 1e-3,
         f"warp {warp:.2f}x; slowest at frame {slowest}"),
        ("default view: hydroxide on the left, bromide on the right", screen(frames[0, o])[0] < 0 < screen(frames[-1, br])[0],
         f"quaternion {quaternion}"),
        ("the package validates", not problems, "; ".join(problems) or str(folder)),
    ]
    report = {
        "input": str(source),
        "window": result.window,
        "gates": {name: {"passed": bool(ok), "value": round(float(value), 5)} for name, (ok, value) in result.gates.items()},
        "largest_shift_A": round(float(np.linalg.norm(frames - raw.positions, axis=2).max()), 5),
        "largest_kink_A": {"before": round(float(_kinks(raw.positions).max()), 5), "after": round(float(_kinks(frames).max()), 5)},
        "largest_turn_deg": {"before": round(float(_turns(raw.positions, weights).max()), 2),
                             "after": round(float(_turns(frames, weights).max()), 2)},
        "largest_step_A": round(float(largest.max()), 4), "largest_step_ratio": round(ratio, 3),
        "barrier_kcal": round(float((energies[ts_frame] - energies[0]) * EV_KCAL), 2),
        "time_map": {"seconds": round(float(t[-1]), 3), "ease_seconds": timing.EASE_SECONDS, "warp": round(warp, 3),
                     "slowest_frame": slowest, "ts_frame": ts_frame, "ts_reached_s": round(float(t[ts_frame]), 3),
                     "frames_per_second": {"slowest": round(float(1 / dt[cruising].max()), 1),
                                           "fastest": round(float(1 / dt[cruising].min()), 1)}},
        "view": {"quaternion": quaternion, "screen_x_A": {"O first frame": round(float(screen(frames[0, o])[0]), 3),
                                                         "Br last frame": round(float(screen(frames[-1, br])[0]), 3)}},
        "checks": [{"name": n, "passed": bool(ok), "detail": d} for n, ok, d in checks],
    }
    (out / "report.json").write_text(json.dumps(report, indent=2))
    plot(out / "frames.png", raw.positions, frames, t, ts_frame)
    draw_view(out / "view.png", stored)

    for name, ok, detail in checks:
        print(f"{'PASS' if ok else 'FAIL'}  {name}: {detail}")
    print(f"frames, package, plots and report in {out}")
    return 0 if all(ok for _, ok, _ in checks) else 1


def plot(path: Path, before: np.ndarray, after: np.ndarray, t: np.ndarray, ts_frame: int) -> None:
    """What smoothing moved, the kinks it removed, and the playback speed, one panel each."""
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    frame = np.arange(len(t))
    count = len(t)
    faded = [(0, smooth.RAMP - 1), (ts_frame - smooth.RAMP + 1, ts_frame + smooth.RAMP - 1), (count - smooth.RAMP, count - 1)]
    fig, axes = plt.subplots(3, 1, figsize=(8, 8.4), sharex=True, dpi=150, facecolor=SURFACE,
                             gridspec_kw={"height_ratios": [1, 1.2, 1], "hspace": 0.38})
    for ax in axes:
        ax.set_facecolor(SURFACE)
        ax.grid(True, color=GRID, linewidth=0.6)
        ax.set_axisbelow(True)
        for side in ("top", "right"):
            ax.spines[side].set_visible(False)
        for side in ("left", "bottom"):
            ax.spines[side].set_color(MUTED)
        ax.tick_params(colors=INK_2, labelsize=8)
        ax.axvline(ts_frame, color=MUTED, linewidth=0.9, linestyle=(0, (4, 3)))

    ax = axes[0]
    for start, stop in faded:
        ax.axvspan(start - 0.5, stop + 0.5, color=SHADE, linewidth=0, zorder=0)
    shift = np.linalg.norm(after - before, axis=2).max(axis=1)
    ax.plot(frame, shift, color=INK_2, linewidth=1.4)
    ax.axhline(smooth.MAX_SHIFT, color=MUTED, linewidth=0.9, linestyle=(0, (2, 2)))
    top = smooth.MAX_SHIFT * 1.25
    ax.set_ylim(0, top)
    ax.text(count - 1, smooth.MAX_SHIFT, f"gate {smooth.MAX_SHIFT} Å", color=INK_2, fontsize=7, ha="right", va="bottom")
    ax.text((faded[1][0] + faded[1][1]) / 2, top * 0.88, "TS kept", color=INK_2, fontsize=7, ha="center")
    ax.set_ylabel("Å", color=INK_2, fontsize=9)
    ax.set_title(f"How far smoothing moved any atom (largest {shift.max():.4f} Å)", color=INK, fontsize=10, loc="left")

    ax = axes[1]
    middle = frame[1:-1]  # a kink sits on a frame between two steps
    for positions, colour, label in ((before, ORANGE, "before (B1.1)"), (after, BLUE, "after smoothing")):
        kinks = _kinks(positions)
        ax.plot(middle, kinks, color=colour, linewidth=1.4, label=label)
        peak = int(np.argmax(kinks))
        ax.annotate(label.split(" (")[0], (middle[peak], kinks[peak]), xytext=(6, 0), textcoords="offset points",
                    color=INK_2, fontsize=8, va="center")
    ax.legend(frameon=False, fontsize=8, labelcolor=INK_2, ncol=2, loc="lower center", bbox_to_anchor=(0.5, 1.0))
    ax.set_ylim(0, None)
    ax.set_ylabel("Å", color=INK_2, fontsize=9)
    ax.set_title("Kinks: the largest change in any atom's step from one frame to the next", color=INK, fontsize=10,
                 loc="left", pad=22)

    ax = axes[2]
    speed = 1 / np.diff(t)
    ax.plot(frame[1:] - 0.5, speed, color=INK_2, linewidth=1.4)
    ax.set_ylim(0, speed.max() * 1.15)
    ax.text(ts_frame + 1.5, speed.max() * 1.02, "TS", color=INK_2, fontsize=8)
    ax.set_ylabel("frames per second", color=INK_2, fontsize=9)
    ax.set_xlabel("frame", color=INK_2, fontsize=9)
    ax.set_title(f"Playback speed at 1× ({t[-1]:.1f} s in all): slower where bonds change, eased at both ends",
                 color=INK, fontsize=10, loc="left")
    ax.set_xlim(0, count - 1)
    fig.savefig(path, facecolor=SURFACE, bbox_inches="tight")
    plt.close(fig)


def draw_view(path: Path, stored: package.Package) -> None:
    """The first frame, the TS and the last frame as the client first shows them: the view
    quaternion applied, looking down -z, atoms drawn back to front."""
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.patches import Circle

    step = stored.manifest["steps"][0]
    arrays = stored.arrays[step["id"]]
    turn = Rotation.from_quat(step["view"]["quaternion"])
    positions = turn.apply(arrays["positions"].astype(float).reshape(-1, 3)).reshape(arrays["positions"].shape)
    orders = arrays["bond_orders"].astype(float)
    elements = [atom["element"] for atom in stored.manifest["atoms"]]
    count, ts_frame = step["frames"]["count"], step["ts_frame"]
    shown = [(0, "first frame"), (ts_frame, f"TS, frame {ts_frame}"), (count - 1, f"last frame, {count - 1}")]
    points = np.concatenate([positions[k] for k, _ in shown])
    low, high = points[:, :2].min(axis=0) - 0.8, points[:, :2].max(axis=0) + 0.8
    width = 4.6
    fig, axes = plt.subplots(1, 3, figsize=(3 * width, width * (high[1] - low[1]) / (high[0] - low[0]) + 0.5),
                             dpi=150, facecolor=SURFACE)
    for ax, (k, title) in zip(axes, shown):
        p = positions[k]
        for b, bond in enumerate(step["bonds"]):
            ends = list(zip(p[bond["atoms"][0], :2], p[bond["atoms"][1], :2]))
            if bond["role"] == "spectator" or orders[k, b] >= 0.9:
                ax.plot(*ends, color=STICK, linewidth=3.0, solid_capstyle="round", zorder=1)
            elif orders[k, b] >= 0.1:
                ax.plot(*ends, color=PARTIAL, linewidth=3.0, linestyle=(0, (1.5, 1.2)), zorder=1)
        for rank, i in enumerate(np.argsort(p[:, 2])):
            ax.add_patch(Circle(p[i, :2], ATOM_RADIUS[elements[i]], facecolor=ATOM_COLOUR[elements[i]],
                                edgecolor=OUTLINE, linewidth=1.1, zorder=2 + rank))
        ax.set_xlim(low[0], high[0])
        ax.set_ylim(low[1], high[1])
        ax.set_aspect("equal")
        ax.axis("off")
        ax.set_title(title, color=INK_2, fontsize=9)
    fig.suptitle("Default view: +x right, +y up, the viewer on +z", color=INK, fontsize=10, x=0.01, ha="left")
    fig.savefig(path, facecolor=SURFACE, bbox_inches="tight")
    plt.close(fig)


def _kinks(frames: np.ndarray) -> np.ndarray:
    """Per frame, the largest change in any atom's displacement (second difference), Å."""
    return np.linalg.norm(frames[2:] - 2 * frames[1:-1] + frames[:-2], axis=2).max(axis=1)


def _turns(frames: np.ndarray, weights: np.ndarray) -> np.ndarray:
    """Angle in degrees between consecutive whole-molecule displacements, atoms weighted as for spacing."""
    steps = (np.diff(frames.astype(float), axis=0) * np.sqrt(weights)[None, :, None]).reshape(len(frames) - 1, -1)
    cosine = (steps[1:] * steps[:-1]).sum(axis=1) / (np.linalg.norm(steps[1:], axis=1) * np.linalg.norm(steps[:-1], axis=1))
    return np.degrees(np.arccos(np.clip(cosine, -1.0, 1.0)))


if __name__ == "__main__":
    sys.exit(main())
