"""The arrow review sheet (orgoxr.review, FR-X07): written from the definitions, and scored once judged."""

import csv
from pathlib import Path

from orgoxr import review

ROOT = Path(__file__).resolve().parents[2]
REACTIONS = ROOT / "content" / "reactions"


def test_every_step_with_arrows_has_its_drawn_set_first_then_its_alternatives():
    rows = review.sheet(REACTIONS)
    steps = [(row["lesson"], row["step"]) for row in rows if row["set"] == "drawn"]
    assert len(steps) == len(set(steps)) > 80
    sn2 = [row for row in rows if row["lesson"] == "r1-sn2"]
    assert [row["set"] for row in sn2] == ["drawn"]
    assert sn2[0]["arrows"] == "lone pair on O6 → C2; C2–Br3 bond → Br3" and sn2[0]["source"] == "written"
    da = [row for row in rows if row["lesson"] == "r6-diels-alder"]
    assert [row["set"] for row in da] == ["drawn", "alternative 1"]  # the other way round the ring
    assert all(row["verdict"] == "" and row["correction"] == "" for row in rows)


def test_the_committed_sheet_is_what_the_command_writes(tmp_path):
    fresh = review.write(review.sheet(REACTIONS), tmp_path / "arrows.csv")
    assert fresh.read_bytes() == (ROOT / "docs" / "review" / "arrows.csv").read_bytes()


def test_a_judged_sheet_is_scored(tmp_path):
    rows = review.sheet(REACTIONS)[:6]
    for row, verdict in zip(rows, ["canonical", "accepted", "wrong", "", "Canonical", "maybe"]):
        row["verdict"] = verdict
    rows[2]["correction"] = "draw the C–Br bond to Br"
    path = review.write(rows, tmp_path / "judged.csv")
    result = review.score(path)
    drawn = [row["set"] == "drawn" for row in rows]
    assert sum(result["drawn"].values()) + sum(result["alternatives"].values()) + len(result["unknown"]) == len(rows)
    assert result["unknown"] == [f"{rows[5]['lesson']} {rows[5]['step']} ({rows[5]['set']}): maybe"]
    assert result["corrections"] == [f"{rows[2]['lesson']} {rows[2]['step']} ({rows[2]['set']}): draw the C–Br bond to Br"]
    assert any(drawn)
    with path.open(encoding="utf-8-sig", newline="") as handle:
        assert next(csv.reader(handle)) == review.COLUMNS
