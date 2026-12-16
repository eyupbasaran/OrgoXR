from pathlib import Path

import jsonschema
import pytest
import yaml

from orgoxr import cli, definitions, structures
from orgoxr.analysis import arrows

ROOT = Path(__file__).resolve().parents[2]
REACTIONS = ROOT / "content" / "reactions"
SN2 = REACTIONS / "r1-sn2.yaml"
DA = REACTIONS / "r6-diels-alder.yaml"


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


def _problems_after(tmp_path, mutate, source=SN2):
    raw = yaml.safe_load(source.read_text(encoding="utf-8"))
    mutate(raw)
    path = tmp_path / "changed.yaml"
    path.write_text(yaml.safe_dump(raw), encoding="utf-8")
    return definitions.check(definitions.load(path))


def test_either_direction_of_the_diels_alder_arrows_balances(tmp_path):
    reverse = [{"from": {"bond": [3, 4]}, "to": {"atom": 7}}, {"from": {"bond": [6, 7]}, "to": {"atom": 1}},
               {"from": {"bond": [1, 2]}, "to": {"bond": [2, 3]}}]
    assert _problems_after(tmp_path, lambda r: r["steps"][0].update(arrows=reverse), DA) == []


def test_arrows_that_do_not_balance_are_reported(tmp_path):
    # without its third arrow the cycle leaves C3=C4 double and C2-C3 single
    problems = _problems_after(tmp_path, lambda r: r["steps"][0]["arrows"].pop(), DA)
    assert problems == ["step s1, arrows: they leave 2-3 at order 1, but I1 has 2",
                        "step s1, arrows: they leave 3-4 at order 2, but I1 has 1"]
    # sending the C3=C4 pair into C1=C2, which it does not touch
    problems = _problems_after(tmp_path, lambda r: r["steps"][0]["arrows"][2].update(to={"bond": [1, 2]}), DA)
    assert problems == ["step s1, arrows: arrow 3 ends at bond [1, 2], which does not touch its source"]


def test_electron_pairs_are_pushed_from_lone_pairs_and_bonds():
    orders = {frozenset({1, 2}): 1}
    pairs = {1: 0, 2: 3, 3: 3}  # C1-Br2 and an O3 anion (three pairs each)
    after = {frozenset({1, 3}): 1}
    found, lone, problems = arrows.push(orders, pairs, [{"from": {"lone_pair": 3}, "to": {"atom": 1}},
                                                         {"from": {"bond": [1, 2]}, "to": {"atom": 2}}], after)
    assert (found, lone, problems) == ({frozenset({1, 3}): 1}, {1: 0, 2: 4, 3: 2}, [])
    _, _, problems = arrows.push(orders, {1: 0, 2: 3, 3: 0}, [{"from": {"lone_pair": 3}, "to": {"atom": 1}}], after)
    assert problems == ["arrow 1 starts at atom 3, which has no lone pair"]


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


def test_attack_angle_with_an_unknown_atom_is_reported(tmp_path):
    source = REACTIONS / "r8-cyanohydrin.yaml"
    problems = _problems_after(tmp_path, lambda r: r["steps"][0]["hints"].update(attack_angle=[4, 2, 99, 107]), source)
    assert "step s1: hints.attack_angle uses unknown atoms [99]" in problems


def test_conformers_and_the_dihedral_a_step_turns_are_checked(tmp_path):
    butane, chair = REACTIONS / "c1-butane.yaml", REACTIONS / "c2-chair-flip.yaml"
    assert definitions.load(butane).intermediates["I1"].dihedral((4, 3, 2, 1)) == 65.0  # either direction
    problems = _problems_after(tmp_path, lambda r: r["steps"][0].update(kind="scan"), butane)
    assert "step s1: a step that turns a dihedral is an irc step" in problems
    problems = _problems_after(tmp_path, lambda r: r["intermediates"]["I1"].update(dihedrals=[[1, 3, 2, 4, 65]]), butane)
    assert "I1: dihedral [1, 3, 2, 4] does not run along bonds" in problems
    problems = _problems_after(tmp_path, lambda r: r["steps"][0]["hints"].update(dihedral=[2, 3, 4, 5]), chair)
    assert "step s1: I1 declares no value for the dihedral [2, 3, 4, 5]" in problems
    problems = _problems_after(tmp_path, lambda r: r["intermediates"]["I0"].pop("dihedrals"), chair)
    assert "step s1: I0 declares no dihedrals, so its conformation is not known" in problems


def test_static_steps_show_one_isomer_each(tmp_path):
    isomers = REACTIONS / "s6-dibromobutane.yaml"
    problems = _problems_after(tmp_path, lambda r: r["steps"][0].update(to="I1"), isomers)
    assert "step s1: a static step shows one stereoisomer, so it goes from I0 to itself" in problems
    step = {"id": "s4", "from": "I0", "to": "I1", "kind": "irc"}
    problems = _problems_after(tmp_path, lambda r: r["steps"].append(step), isomers)
    assert "a lesson of static steps (stereoisomers) has no other kind of step" in problems


def test_stereoisomers_relate_as_enantiomers_or_diastereomers():
    from orgoxr import lesson

    pairs, chiral = lesson.relations(definitions.load(REACTIONS / "s6-dibromobutane.yaml"), ["I0", "I1", "I2"])
    assert [(pair["between"], pair["relation"]) for pair in pairs] == [
        (["I0", "I1"], "enantiomers"), (["I0", "I2"], "diastereomers"), (["I1", "I2"], "diastereomers")]
    assert chiral == {"I0": True, "I1": True, "I2": False}  # the meso form is its own mirror image
    pairs, chiral = lesson.relations(definitions.load(REACTIONS / "s9-butene.yaml"), ["I0", "I1"])
    assert pairs == [{"between": ["I0", "I1"], "relation": "diastereomers"}] and chiral == {"I0": False, "I1": False}


def test_held_distances_belong_to_a_structure_a_summary_step_reaches(tmp_path):
    bromine = REACTIONS / "r4-br2-addition.yaml"
    assert definitions.load(bromine).intermediates["I1"].held == ((1, 6, 2.13), (2, 6, 2.13), (6, 7, 3.5))
    problems = _problems_after(tmp_path, lambda r: r["intermediates"]["I1"].update(held=[[1, 99, 2.1]]), bromine)
    assert "I1: held distances use unknown atoms [99]" in problems
    problems = _problems_after(tmp_path, lambda r: r["intermediates"]["I1"].update(held=[[1, 2, 2.1]]), SN2)
    assert "I1: held distances are for a structure that a summary step reaches" in problems


def test_a_summary_step_that_lists_its_bonds_must_balance(tmp_path):
    bromine = REACTIONS / "r4-br2-addition.yaml"
    problems = _problems_after(tmp_path, lambda r: r["steps"][0]["arrows"].pop(), bromine)
    assert any(p.startswith("step s1, arrows:") for p in problems)
    # one that lists none is a sketch with reagents left out, and is not checked
    def sketched(r):
        r["steps"][0]["hints"] = {}
        r["steps"][0]["arrows"].pop()
    assert not any(p.startswith("step s1, arrows") for p in _problems_after(tmp_path, sketched, bromine))
