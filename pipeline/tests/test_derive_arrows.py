"""Curved arrows derived from the intermediates (analysis.arrows.derive, FR-P08), against every arrow set
the definitions write by hand."""

from pathlib import Path

import pytest
import yaml

from orgoxr import definitions, structures
from orgoxr.analysis import arrows

ROOT = Path(__file__).resolve().parents[2]
REACTIONS = sorted((ROOT / "content" / "reactions").glob("*.yaml"))


def _steps():
    for path in REACTIONS:
        defn = definitions.load(path)
        for step in defn.steps:
            if step.arrows and step.kind in ("irc", "scan"):
                yield path.stem, defn, step


def _sets(defn, step):
    before, after = (definitions.numbered(defn, key) for key in (step.source, step.target))
    orders, later = structures.bond_orders(before), structures.bond_orders(after)
    found = arrows.derive(orders, structures.lone_pairs(before), later, structures.lone_pairs(after))
    return found, arrows.moves_of(step.arrows, orders, later)


def test_every_written_arrow_set_is_one_the_intermediates_imply():
    unique = either_way = 0
    for name, defn, step in _steps():
        found, written = _sets(defn, step)
        assert written in found, f"{name} {step.id}"
        if len(found) == 1:
            unique += 1
        else:  # a cyclic flow: the same bonds, each pair moving the other way round
            assert len(found) == 2, f"{name} {step.id}"
            sources = [{source for source, _, _ in moves} for moves in found]
            assert sources[0] == sources[1], f"{name} {step.id}"
            either_way += 1
    assert unique >= 58 and either_way >= 36  # as of 14 Dec 2026; more lessons only add to both


def test_sn2_has_one_arrow_set_the_textbook_one():
    defn = definitions.load(ROOT / "content" / "reactions" / "r1-sn2.yaml")
    (moves,), written = _sets(defn, defn.steps[0])
    assert moves == written
    drawn = arrows.as_arrows(moves, structures.bond_orders(definitions.numbered(defn, "I0")))
    assert drawn[0]["from"].keys() == {"lone_pair"}  # the nucleophile's lone pair comes first
    assert [arrow["to"] for arrow in drawn] == [arrow["to"] for arrow in defn.steps[0].arrows]


def _without_arrows(name: str, tmp_path: Path) -> Path:
    raw = yaml.safe_load((ROOT / "content" / "reactions" / f"{name}.yaml").read_text(encoding="utf-8"))
    for step in raw["steps"]:
        step.pop("arrows", None)
    path = tmp_path / f"{name}.yaml"
    path.write_text(yaml.safe_dump(raw, allow_unicode=True), encoding="utf-8")
    return path


@pytest.mark.parametrize("name", ["r1-sn2", "r3-e2", "r7b-epoxide-acid", "r2-sn1"])
def test_a_definition_without_arrows_gets_the_one_set_its_intermediates_imply(name, tmp_path):
    defn = definitions.load(_without_arrows(name, tmp_path))
    assert all(step.arrows for step in defn.steps)
    assert definitions.check(defn) == []  # gate 5's bookkeeping included


def test_a_cyclic_step_without_arrows_must_write_one_way_round(tmp_path):
    defn = definitions.load(_without_arrows("r6-diels-alder", tmp_path))
    assert not defn.steps[0].arrows
    assert any("allow 2 sets" in problem for problem in definitions.check(defn))
