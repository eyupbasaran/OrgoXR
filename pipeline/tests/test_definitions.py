from pathlib import Path

import jsonschema
import pytest
import yaml

from orgoxr import cli, definitions, structures

ROOT = Path(__file__).resolve().parents[2]
REACTIONS = ROOT / "content" / "reactions"
SN2 = REACTIONS / "r1-sn2.yaml"


def test_schemas_are_valid_json_schemas():
    for name in ("reaction", "lesson"):
        jsonschema.Draft202012Validator.check_schema(definitions.schema(name))


def test_every_reaction_definition_is_sound():
    files = sorted(REACTIONS.glob("*.yaml"))
    assert files
    for path in files:
        assert definitions.check(definitions.load(path)) == [], path.name


def test_sn2_inverts_the_stereocentre():
    defn = definitions.load(SN2)
    assert structures.cip_labels(defn.intermediates["I0"].mol)[2] == "S"
    assert structures.cip_labels(defn.intermediates["I1"].mol)[2] == "R"


def test_sn2_hydrogens_keep_their_numbers_across_intermediates():
    defn = definitions.load(SN2)
    order = definitions.atom_order(defn)
    assert len(order) == 16  # C4H9Br + OH-
    assert [number for number, _ in order] == list(range(1, 17))
    parents = []
    for key in ("I0", "I1"):
        mol = definitions.numbered(defn, key)
        parents.append({a.GetAtomMapNum(): a.GetNeighbors()[0].GetAtomMapNum() for a in mol.GetAtoms() if a.GetAtomicNum() == 1})
    assert parents[0] == parents[1]


def test_embedding_keeps_atom_maps():
    defn = definitions.load(SN2)
    mol = structures.embed(definitions.numbered(defn, "I0"))
    assert mol.GetNumConformers() == 1
    assert sorted(structures.atom_maps(mol)) == list(range(1, 17))


def _problems_after(tmp_path, mutate):
    raw = yaml.safe_load(SN2.read_text(encoding="utf-8"))
    mutate(raw)
    path = tmp_path / "changed.yaml"
    path.write_text(yaml.safe_dump(raw), encoding="utf-8")
    return definitions.check(definitions.load(path))


def test_undeclared_bond_change_is_reported(tmp_path):
    problems = _problems_after(tmp_path, lambda r: r["steps"][0]["hints"].update(forming=[]))
    assert any("bonds formed" in p for p in problems)


def test_charge_mismatch_is_reported(tmp_path):
    problems = _problems_after(tmp_path, lambda r: r.update(charge=0))
    assert any("formal charge" in p for p in problems)


def test_wrong_cip_expectation_is_reported(tmp_path):
    problems = _problems_after(tmp_path, lambda r: r["intermediates"]["I1"].update(cip={"2": "S"}))
    assert any("CIP labeler" in p for p in problems)


def test_unmapped_heavy_atom_is_reported(tmp_path):
    problems = _problems_after(tmp_path, lambda r: r["intermediates"]["I1"].update(smiles="C[C@@H:2]([OH:6])[CH2:4][CH3:5].[Br-:3]"))
    assert any("without a map number" in p for p in problems)


def test_arrow_from_a_missing_bond_is_reported(tmp_path):
    problems = _problems_after(tmp_path, lambda r: r["steps"][0]["arrows"][1].update({"from": {"bond": [2, 6]}}))
    assert any("does not exist before the step" in p for p in problems)


def test_schema_violation_raises(tmp_path):
    path = tmp_path / "bad.yaml"
    path.write_text("schema: orgoxr.reaction/0.1.0\nid: Bad_Id\n", encoding="utf-8")
    with pytest.raises(definitions.DefinitionError):
        definitions.load(path)


def test_cli_validate_and_info(capsys):
    assert cli.main(["validate", str(SN2)]) == 0
    assert cli.main(["info", str(SN2)]) == 0
    out = capsys.readouterr().out
    assert "ok" in out and "16 atoms" in out
