"""The exercise validators against the shared golden vectors (validators/vectors/), which the client's
TypeScript validators must pass too (client/tests/validators.test.ts)."""

import json
from pathlib import Path

import numpy as np
import pytest

from orgoxr import validators

ROOT = Path(__file__).resolve().parents[2]
VECTORS = json.loads((ROOT / "validators" / "vectors" / "v1.json").read_text(encoding="utf-8"))["cases"]


def _verdict(case: dict) -> validators.Verdict:
    given = case["input"]
    if case["validator"] == "VAL-CIP":
        return validators.cip(given["answer"], given["key"])
    if case["validator"] == "VAL-CHOICE":
        return validators.choice(given["answer"], given["key"])
    if case["validator"] == "VAL-ORIENT":
        return validators.orient(given["positions"], given["centre"], given["away"], given["view"], given["tolerance"])
    if case["validator"] == "VAL-DIHEDRAL":
        return validators.dihedral(given["positions"], given["quad"], given["target"], given["tolerance"],
                                   given.get("absolute", False))
    if case["validator"] == "VAL-RANK":
        return validators.rank(given["answer"], given["key"])
    if case["validator"] == "VAL-ARROW":
        return validators.arrow(given["answer"], given["key"])
    if case["validator"] == "VAL-EZ":
        return validators.ez(given["answer"], given["key"])
    if case["validator"] == "VAL-PROFILE":
        return validators.profile(given["answer"], given["targets"], given["k"])
    if case["validator"] == "VAL-APPROACH":
        return validators.approach(given["positions"], given["nucleophile"], given["centre"], given["reference"],
                                   given["low"], given["high"], given.get("plane"), given.get("normal"))
    if case["validator"] == "VAL-POSE":
        return validators.pose(given["answer"], given["key"], given["tolerance"])
    if case["validator"] == "VAL-RMSD":
        return validators.rmsd(given["answer"], given["key"], given["tolerance"])
    if case["validator"] == "VAL-AXEQ":
        return validators.axeq(given["positions"], given["ring"], given["atom"], given["substituent"], given["answer"],
                               given["tolerance"])
    raise AssertionError(f"no validator {case['validator']}")


@pytest.mark.parametrize("case", [c for c in VECTORS if "validator" in c], ids=lambda c: c["name"])
def test_validators_give_the_golden_verdicts(case):
    verdict = _verdict(case)
    assert verdict.passed == case["expected"]["passed"]
    assert verdict.measured == case["expected"]["measured"]


@pytest.mark.parametrize("case", [c for c in VECTORS if c.get("function") == "turn"], ids=lambda c: c["name"])
def test_turn_gives_the_golden_positions(case):
    given = case["input"]
    turned = validators.turn(given["positions"], given["axis"], given["atoms"], given["degrees"])
    assert np.abs(turned - np.array(case["expected"]["positions"], float)).max() <= 1e-6


@pytest.mark.parametrize("case", [c for c in VECTORS if c.get("function") == "configuration"], ids=lambda c: c["name"])
def test_configuration_gives_the_golden_label(case):
    given = case["input"]
    assert validators.configuration(given["positions"], given["centre"], given["priorities"]) == case["expected"]["label"]


def test_a_turn_changes_the_dihedral_about_its_axis_by_as_much():
    positions = np.array([[-0.5, 1, 0], [0, 0, 0], [1.5, 0, 0], [2, -1, 0]], float)
    for degrees in (-120.0, 35.5, 60.0):
        turned = validators.turn(positions, [2, 1], [3], degrees)
        change = validators.dihedral_angle(turned, 0, 1, 2, 3) - validators.dihedral_angle(positions, 0, 1, 2, 3)
        assert validators.off(change, -degrees) < 1e-9  # turning d about c→b is turning it by −degrees about b→c


def test_the_dihedral_matches_the_one_conformation_steps_use():
    pytest.importorskip("tblite")  # conformers imports the xTB calculator
    from orgoxr.paths import conformers
    rng = np.random.default_rng(7)
    for _ in range(20):
        p = rng.normal(size=(4, 3))
        assert validators.dihedral_angle(p, 0, 1, 2, 3) == pytest.approx(conformers.dihedral(p, 0, 1, 2, 3))
