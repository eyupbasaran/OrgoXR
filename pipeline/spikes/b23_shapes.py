"""B2.3 (issue #35): check the arrows and the 2D depiction of a lesson package, using only what
the client gets.

- The arrows are rebuilt from each arrow's frame atoms and stored bulge direction with the
  anchor rules of 04-animation §5 (`orgoxr.animation.curves`), then drawn in the default view
  on the first frame, the TS and the frame where the forming bond is 60% formed.
- The 2D panel is composed from `depiction_2d` and the step's bonds, as the client overlays
  them on the base SVG: the first intermediate, the TS and the last intermediate.

Run it from the repository root (it needs no quantum chemistry):

    python pipeline/spikes/b23_shapes.py [--package client/tests/fixtures/r1-sn2] [--out ~/orgoxr-runs/r1-sn2/b23]

It writes arrows.png, depiction.png and the base SVGs to the output folder, and prints how
long each arrow is along the step.
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.patches import Circle
from scipy.spatial.transform import Rotation

from orgoxr import package
from orgoxr.animation import curves

ROOT = Path(__file__).resolve().parents[2]
# Molecule palette of docs/build/03-visual-design.md; arrows in Okabe–Ito orange (04-animation §5).
ATOM_COLOUR = {"H": "#F2F2F2", "C": "#4A4F57", "O": "#E8303A", "Br": "#A62929", "N": "#3A62F0", "Cl": "#2FC84A"}
OUTLINE, STICK, PARTIAL, ARROW = "#1A1D22", "#6b6f76", "#C9A227", "#E69F00"
INK, INK_2, SURFACE = "#0b0b0b", "#52514e", "#fcfcfb"


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--package", default=str(ROOT / "client" / "tests" / "fixtures" / "r1-sn2"))
    parser.add_argument("--out", default="~/orgoxr-runs/r1-sn2/b23")
    args = parser.parse_args(argv)
    out = Path(args.out).expanduser()
    out.mkdir(parents=True, exist_ok=True)
    if problems := package.validate(args.package):
        raise SystemExit("the package does not validate:\n  " + "\n  ".join(problems))
    stored = package.read(args.package)
    for step in stored.manifest["steps"]:
        report_lengths(step, stored.arrays[step["id"]])
        draw_arrows(out / "arrows.png", stored, step)
    draw_depiction(out / "depiction.png", stored)
    for step_id, svg in stored.manifest["depiction_2d"]["base_svg"].items():
        (out / f"base-{step_id}.svg").write_text(svg, encoding="utf-8")
    print(f"figures and base SVGs in {out}")
    return 0


def arrow_curve(step: dict, arrow: dict, positions: np.ndarray, count: int = 40) -> tuple[np.ndarray, float]:
    """The arrow on one frame, rebuilt as the client would; and its chord length."""
    pairs = [tuple(bond["atoms"]) for bond in step["bonds"]]
    bulge = np.array(arrow["bulge"]["direction"]) @ curves.axes(positions, arrow["bulge"]["frame_atoms"])
    start, end = curves.ends(positions, arrow, pairs[arrow["anchor_bond"]], bulge)
    points = curves.control_points(start, end, bulge, "lone_pair" in arrow["from"])
    return curves.curve(points, count), float(np.linalg.norm(end - start))


def progress(step: dict, arrays: dict, arrow: dict) -> np.ndarray:
    orders = arrays["bond_orders"][:, arrow["anchor_bond"]].astype(float)
    return (orders - orders[0]) / (orders[-1] - orders[0])


def report_lengths(step: dict, arrays: dict) -> None:
    positions = arrays["positions"].astype(float)
    for arrow in step["arrows"]:
        p = progress(step, arrays, arrow)
        frames = {"first": 0, "TS": step["ts_frame"], **{f"{q:.0%} formed": int(np.argmin(np.abs(p - q))) for q in (0.1, 0.5, 0.9)},
                  "last": len(positions) - 1}
        lengths = ", ".join(f"{name} {arrow_curve(step, arrow, positions[k])[1]:.2f}" for name, k in frames.items())
        print(f"step {step['id']}, arrow {arrow['number']}: chord length in A at {lengths}")


def draw_arrows(path: Path, stored: package.Package, step: dict) -> None:
    arrays = stored.arrays[step["id"]]
    positions, orders = arrays["positions"].astype(float), arrays["bond_orders"].astype(float)
    elements = [atom["element"] for atom in stored.manifest["atoms"]]
    radius = {e: 0.3 * r for e, r in {"H": 1.2, "C": 1.7, "O": 1.55, "N": 1.6, "Br": 1.85, "Cl": 1.75}.items()}
    turn = Rotation.from_quat(step["view"]["quaternion"])
    first_arrow = step["arrows"][0]
    sixty = int(np.argmin(np.abs(progress(step, arrays, first_arrow) - 0.6)))
    shown = [(0, "first frame"), (step["ts_frame"], f"TS, frame {step['ts_frame']}"), (sixty, f"frame {sixty}, forming bond 60% formed")]
    fig, axes = plt.subplots(1, 3, figsize=(13.8, 4.2), dpi=150, facecolor=SURFACE)
    for ax, (k, title) in zip(axes, shown):
        p = turn.apply(positions[k])
        for b, bond in enumerate(step["bonds"]):
            ends = list(zip(p[bond["atoms"][0], :2], p[bond["atoms"][1], :2]))
            if bond["role"] == "spectator" or orders[k, b] >= 0.9:
                ax.plot(*ends, color=STICK, linewidth=3.0, solid_capstyle="round", zorder=1)
            elif orders[k, b] >= 0.1:
                ax.plot(*ends, color=PARTIAL, linewidth=3.0, linestyle=(0, (1.5, 1.2)), zorder=1)
        for rank, i in enumerate(np.argsort(p[:, 2])):
            ax.add_patch(Circle(p[i, :2], radius[elements[i]], facecolor=ATOM_COLOUR[elements[i]], edgecolor=OUTLINE,
                                linewidth=1.1, zorder=2 + rank))
        for arrow in step["arrows"]:
            screen = turn.apply(arrow_curve(step, arrow, positions[k])[0])
            ax.plot(screen[:, 0], screen[:, 1], color=ARROW, linewidth=3.2, solid_capstyle="round", zorder=80)
            ax.annotate("", xy=screen[-1, :2], xytext=screen[-5, :2], zorder=81,
                        arrowprops=dict(arrowstyle="-|>,head_length=0.6,head_width=0.35", color=ARROW, lw=2.2))
        ax.set_aspect("equal")
        ax.axis("off")
        ax.set_title(title, color=INK_2, fontsize=9)
    fig.suptitle("Arrows rebuilt from the package, in the default view", color=INK, fontsize=10, x=0.01, ha="left")
    fig.savefig(path, facecolor=SURFACE, bbox_inches="tight")
    plt.close(fig)


def draw_depiction(path: Path, stored: package.Package) -> None:
    """The 2D panel at the first intermediate, the TS and the last, composed from the package alone."""
    manifest = stored.manifest
    drawing, step = manifest["depiction_2d"], manifest["steps"][0]
    elements = [atom["element"] for atom in manifest["atoms"]]
    inters = {inter["id"]: inter for inter in manifest["intermediates"]}
    width, height = drawing["size"]
    fig, axes = plt.subplots(1, 3, figsize=(10.5, 3.9), dpi=150, facecolor=SURFACE)
    for ax, (moment, title) in zip(axes, (("start", step["from"]), ("ts", "TS"), ("end", step["to"]))):
        key = step["from"] if moment != "end" else step["to"]
        xy = drawing["coords"][key]
        wedged = {tuple(sorted(hint["atoms"])): hint for hint in drawing["stereo"][key]}
        labelled = {k for k, e in enumerate(elements) if xy[k] is not None and e != "C"}
        for bond in step["bonds"]:
            i, j = bond["atoms"]
            if xy[i] is None or xy[j] is None:
                continue
            a, b = np.array(_trim(xy[i], xy[j], i in labelled)), np.array(_trim(xy[j], xy[i], j in labelled))
            present = bond["order_start"] if moment == "start" else bond["order_end"] if moment == "end" else 0
            if (i, j) in wedged and moment != "ts":
                hint = wedged[(i, j)]
                narrow, wide = (a, b) if hint["atoms"][0] == i else (b, a)
                _hash(ax, narrow, wide) if hint["style"] == "hash" else _wedge(ax, narrow, wide)
            elif bond["role"] == "spectator" or present:
                ax.plot(*zip(a, b), color=INK, linewidth=1.6, solid_capstyle="round")
            elif moment == "ts":
                ax.plot(*zip(a, b), color=INK, linewidth=1.6, linestyle=(0, (2.5, 2.0)))
        for k in labelled:
            charge = inters[key]["formal_charges"][k] if moment != "ts" else 0
            ax.text(*xy[k], _label(k, step, elements, xy) + ("⁻" if charge < 0 else "⁺" if charge > 0 else ""),
                    ha="center", va="center", fontsize=11, color=INK)
        ax.set_xlim(-10, width + 10)
        ax.set_ylim(height + 10, -10)
        ax.set_aspect("equal")
        ax.axis("off")
        ax.set_title(title, color=INK_2, fontsize=9)
    fig.suptitle("2D panel composed from depiction_2d and the step's bonds", color=INK, fontsize=10, x=0.01, ha="left")
    fig.savefig(path, facecolor=SURFACE, bbox_inches="tight")
    plt.close(fig)


def _label(k: int, step: dict, elements: list[str], xy: list) -> str:
    """An atom's label with its implicit hydrogens, written towards the free side: "HO" or "OH"."""
    partners = [b if a == k else a for a, b in (bond["atoms"] for bond in step["bonds"]) if k in (a, b)]
    hydrogens = sum(1 for n in partners if xy[n] is None and elements[n] == "H")
    if elements[k] == "H" or not hydrogens:
        return elements[k]
    h = "H" if hydrogens == 1 else f"H{hydrogens}"
    drawn = [xy[n][0] for n in partners if xy[n] is not None]
    return h + elements[k] if drawn and np.mean(drawn) > xy[k][0] else elements[k] + h


def _trim(a, b, labelled: bool, gap: float = 9.0):
    """Stop a bond line short of an atom label."""
    a, b = np.array(a, dtype=float), np.array(b, dtype=float)
    return a + gap * (b - a) / np.linalg.norm(b - a) if labelled else a


def _hash(ax, narrow: np.ndarray, wide: np.ndarray, lines: int = 6) -> None:
    side = np.array([-(wide - narrow)[1], (wide - narrow)[0]]) / np.linalg.norm(wide - narrow)
    for t in np.linspace(0.15, 1.0, lines):
        centre, half = narrow + t * (wide - narrow), 4.0 * t
        ax.plot(*zip(centre - half * side, centre + half * side), color=INK, linewidth=1.2)


def _wedge(ax, narrow: np.ndarray, wide: np.ndarray) -> None:
    side = np.array([-(wide - narrow)[1], (wide - narrow)[0]]) / np.linalg.norm(wide - narrow)
    ax.fill(*zip(narrow, wide + 4.0 * side, wide - 4.0 * side), color=INK)


if __name__ == "__main__":
    sys.exit(main())
