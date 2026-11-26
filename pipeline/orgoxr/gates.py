"""The correctness gates of docs/build/02-reaction-pipeline.md §3, as checks on a built step.

`orgoxr build` writes a lesson into the lessons folder only when every check passes. Gate 6,
the chemistry review, is a person's. Gate 5 checks the hand-written arrows: their sites, the
electron bookkeeping (`analysis.arrows.push`) and their timing windows; deriving the arrows
from bond-electron matrices is still to come (W4).
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np

from .analysis import bonds

MAX_STEP = 0.15  # Å an atom may move between consecutive frames (gate 4)
MAX_SPEED_RATIO = 1.5  # the fastest atom's speed may change at most this much where a segment meets the path
TS_REGION = 1.0  # kcal/mol below the TS energy: the frames where the client shows the ‡ brackets
TS_REGION_SHARE = 0.25  # ... or this share of the barrier from the lowest frame before the TS, when that is less

Bond = frozenset[int]


@dataclass(frozen=True)
class Check:
    name: str
    passed: bool
    detail: str

    def __post_init__(self):
        object.__setattr__(self, "passed", bool(self.passed))  # a NumPy bool would not go into JSON


def topology(start: set[Bond], end: set[Bond], orders: np.ndarray, numbers, positions: np.ndarray) -> Check:
    """Gate 1: the first and last frames have the bond graphs of the step's two intermediates."""
    problems = [f"first frame: {p}" for p in bonds.mismatch(start, orders[0], numbers, positions[0])]
    problems += [f"last frame: {p}" for p in bonds.mismatch(end, orders[-1], numbers, positions[-1])]
    return Check("gate 1, topology: the ends have the intermediates' bond graphs", not problems,
                 "; ".join(problems) or "both ends match")


def transition_state(imaginary: list[float], overlap: float, passed: bool, rates: dict[str, float] | None = None) -> Check:
    """Gate 2: exactly one imaginary frequency, below −100 cm⁻¹, with its mode along the reacting bonds.
    `rates`, bond -> how fast its length changes along the mode, shows that bonds that form together
    (Diels–Alder) shorten together."""
    values = ", ".join(f"{v:.1f}" for v in imaginary) or "none"
    along = f"; along the mode {', '.join(f'{bond} {rate:+.3f}' for bond, rate in rates.items())}" if rates else ""
    return Check("gate 2, transition state: one imaginary mode along the reacting bonds", passed,
                 f"imaginary {values} cm-1, overlap {overlap:.3f}{along}")


def stereo(expected: dict[str, dict], found: dict[str, dict]) -> Check:
    """Gate 3: the CIP labels read from the 3D frames match the definition: R/S keyed by an atom's
    map number, E/Z by the (map number, map number) of a double bond."""
    detail = "; ".join(f"{key}: {_labels(found[key])} (expected {_labels(expected[key])})" for key in expected)
    return Check("gate 3, stereochemistry: CIP labels from 3D match the definition", found == expected, detail)


def contact(numbers, positions: np.ndarray, bonded: set[Bond]) -> Check:
    """Gate 4, first half: no non-bonded pair closer than CLASH_SCALE × their covalent-radius sum."""
    closest = min(bonds.closest_contact(numbers, frame, bonded) for frame in positions)
    return Check(f"gate 4, no clash (non-bonded atoms at least {bonds.CLASH_SCALE} x the radii sum)",
                 closest >= bonds.CLASH_SCALE, f"closest contact {closest:.3f} x the radii sum")


def steps(positions: np.ndarray, limit: float = MAX_STEP) -> Check:
    """Gate 4, second half: no atom moves more than `limit` Å between consecutive frames."""
    largest = float(np.linalg.norm(np.diff(positions, axis=0), axis=2).max(initial=0.0))
    return Check(f"gate 4, no atom moves more than {limit} A between frames", largest <= limit,
                 f"largest step {largest:.4f} A")


def pace(positions: np.ndarray, t: np.ndarray, segments: np.ndarray, limit: float = MAX_SPEED_RATIO) -> Check:
    """Where the segment kind changes (approach to path, path to departure), the fastest atom's
    speed at 1× changes by at most `limit` from one frame step to the next."""
    largest = np.linalg.norm(np.diff(positions, axis=0), axis=2).max(axis=1)
    speed = largest / np.diff(np.asarray(t, dtype=float))
    ratios = []
    for join in np.flatnonzero(np.diff(segments) != 0):  # the last frame before each change
        around = [speed[k] for k in (join - 1, join, join + 1) if 0 <= k < len(speed)]
        ratios += [max(a, b) / min(a, b) for a, b in zip(around, around[1:])]
    ratio = float(max(ratios, default=1.0))
    return Check("the pace carries across the joins", ratio <= limit,
                 f"largest speed ratio at a join {ratio:.3f} (limit {limit})")


def arrows(problems: list[str]) -> Check:
    """Gate 5, first half: every arrow starts at a lone pair or a bond that exists and ends where a bond
    forms or breaks, and the set, applied to the step's first intermediate, gives the second (either
    direction of a cyclic set does)."""
    return Check("gate 5, arrows: the arrows turn the first intermediate into the second", not problems,
                 "; ".join(problems) or "every site fits, and the electron pairs balance")


def ts_region(energy: np.ndarray, ts_frame: int) -> tuple[int, int]:
    """The first and last frame of the TS region, where the client shows the ‡ brackets: the frames
    around the TS within TS_REGION kcal/mol of its energy, or within TS_REGION_SHARE of the barrier from
    the lowest frame before it when that is less (Diels–Alder at GFN2-xTB: 1 kcal/mol). `energy` is in
    kcal/mol, as in the package."""
    energy = np.asarray(energy, dtype=float)
    top = energy[ts_frame]
    within = min(TS_REGION, TS_REGION_SHARE * (top - energy[:ts_frame + 1].min()))
    first, last = ts_frame, ts_frame
    while first > 0 and energy[first - 1] >= top - within:
        first -= 1
    while last < len(energy) - 1 and energy[last + 1] >= top - within:
        last += 1
    return first, last


def windows(orders: np.ndarray, anchors: list[int], energy: np.ndarray, ts_frame: int | None) -> Check:
    """Gate 5, second half: every arrow's window, where its anchor bond's progress runs from 0.1 to 0.9
    as the client draws it, overlaps the TS region (`ts_region`), where the ‡ brackets show. `orders`
    holds each bond's Wiberg order per frame, `energy` is in kcal/mol."""
    name = "gate 5, arrows: every arrow grows while the step passes its TS"
    if ts_frame is None or not anchors:
        return Check(name, True, "no TS or no arrows")
    first, last = ts_region(energy, ts_frame)
    spans = []
    for k in anchors:
        b = np.asarray(orders[:, k], dtype=float)
        progress = np.clip((b - b[0]) / (b[-1] - b[0]), 0.0, 1.0) if b[-1] != b[0] else np.zeros_like(b)
        spans.append((int(np.argmax(progress >= 0.1)), int(np.argmax(progress >= 0.9))))
    late = [number for number, (start, end) in enumerate(spans, 1) if end < first or start > last]
    detail = f"TS region frames {first}-{last}; windows " + ", ".join(
        f"{number}: {start}-{end}" for number, (start, end) in enumerate(spans, 1))
    return Check(name, not late, detail + (f"; arrows {late} miss it" if late else ""))


def _labels(labels: dict) -> str:
    """Atoms first, then double bonds, each in map-number order: "2:S", "2=3:E"."""
    def order(item):
        site = item[0]
        return (1, site) if isinstance(site, tuple) else (0, (site,))

    def text(site) -> str:
        return "=".join(map(str, site)) if isinstance(site, tuple) else str(site)

    return ", ".join(f"{text(site)}:{label}" for site, label in sorted(labels.items(), key=order)) or "none"
