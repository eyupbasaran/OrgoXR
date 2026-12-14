"""The arrow review sheet (FR-X07; docs/review/README.md): every step's curved arrows written out for a chemist to
judge, and the score of a judged sheet.

`sheet()` lists, for each step with arrows of each lesson definition, the set the lesson draws and every other set the
step's two intermediates allow (`analysis.arrows.derive`: a cyclic step can run either way round). Each set is one row,
its arrows in words ("lone pair on O6 → C2", "C2–Br3 bond → Br3"), with empty columns for the reviewer's verdict
(canonical, accepted or wrong) and correction. `score()` reads a judged sheet back: how many of the sets the lessons
draw were judged canonical, which alternatives were accepted, and the corrections. The judged sheet is also the
instructor key that FR-P13 compares the derived arrows with.
"""

from __future__ import annotations

import csv
from collections import Counter
from pathlib import Path

import yaml

from . import definitions, structures
from .analysis import arrows

COLUMNS = ["lesson", "step", "from", "to", "set", "source", "arrows", "verdict", "correction"]
VERDICTS = ("canonical", "accepted", "wrong")
BOND = {1: "–", 2: "=", 3: "≡"}


def _describe(written: list[dict], names: dict[int, str], orders: dict) -> str:
    """A set of arrows in words, one per arrow, separated by "; "."""
    def bond(a: int, b: int) -> str:
        order = orders.get(frozenset((a, b)), orders.get((min(a, b), max(a, b)), 0))
        return f"{names[a]}{BOND.get(int(round(order)), '–')}{names[b]}"

    words = []
    for arrow in written:
        start = arrow["from"]
        source = f"lone pair on {names[start['lone_pair']]}" if "lone_pair" in start else f"{bond(*start['bond'])} bond"
        end = arrow["to"]
        sink = names[end["atom"]] if "atom" in end else f"{names[end['bond'][0]]}–{names[end['bond'][1]]}"
        words.append(f"{source} → {sink}")
    return "; ".join(words)


def sheet(folder: str | Path) -> list[dict]:
    """The review rows of every definition in `folder` with arrows, the lesson's own set first for each step."""
    rows = []
    for path in sorted(Path(folder).glob("*.yaml")):
        raw = yaml.safe_load(path.read_text(encoding="utf-8"))
        defn = definitions.load(path)
        written_by_hand = {step["id"]: bool(step.get("arrows")) for step in raw.get("steps", [])}
        for step in defn.steps:
            if step.kind not in ("irc", "scan") or not step.arrows:
                continue
            before = definitions.numbered(defn, step.source)
            names = {atom.GetAtomMapNum(): f"{atom.GetSymbol()}{atom.GetAtomMapNum()}" for atom in before.GetAtoms()}
            found, orders = definitions._derived(defn, step)
            after = structures.bond_orders(definitions.numbered(defn, step.target))
            drawn = arrows.moves_of(step.arrows, orders, after)
            common = {"lesson": path.stem, "step": step.id, "from": defn.intermediates[step.source].name,
                      "to": defn.intermediates[step.target].name, "verdict": "", "correction": ""}
            rows.append({**common, "set": "drawn", "source": "written" if written_by_hand[step.id] else "derived",
                         "arrows": _describe(step.arrows, names, orders)})
            for k, other in enumerate((s for s in found if s != drawn), start=1):
                rows.append({**common, "set": f"alternative {k}", "source": "derived",
                             "arrows": _describe(arrows.as_arrows(other, orders), names, orders)})
    return rows


def write(rows: list[dict], out: str | Path) -> Path:
    """Write the sheet as CSV (UTF-8 with a byte-order mark, so a spreadsheet reads the arrows and dashes right)."""
    out = Path(out)
    out.parent.mkdir(parents=True, exist_ok=True)
    with out.open("w", encoding="utf-8-sig", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=COLUMNS, lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
    return out


def score(path: str | Path) -> dict:
    """The verdicts of a judged sheet: counts for the drawn sets and the alternatives, the rows not judged yet, any
    verdict that is not one of VERDICTS, and the corrections, by lesson and step."""
    with Path(path).open(encoding="utf-8-sig", newline="") as handle:
        rows = list(csv.DictReader(handle))
    drawn, alternatives = Counter(), Counter()
    unknown, corrections = [], []
    for row in rows:
        verdict = row.get("verdict", "").strip().lower()
        where = f"{row['lesson']} {row['step']} ({row['set']})"
        if verdict and verdict not in VERDICTS:
            unknown.append(f"{where}: {verdict}")
            continue
        (drawn if row["set"] == "drawn" else alternatives)[verdict or "not judged"] += 1
        if row.get("correction", "").strip():
            corrections.append(f"{where}: {row['correction'].strip()}")
    judged = sum(n for verdict, n in drawn.items() if verdict != "not judged")
    return {"drawn": dict(drawn), "alternatives": dict(alternatives), "unknown": unknown, "corrections": corrections,
            "agreement": round(drawn.get("canonical", 0) / judged, 3) if judged else None}
