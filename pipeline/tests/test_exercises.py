"""The exercises' answer keys (orgoxr.exercises), checked on the committed lessons: no path is
computed, so these run wherever RDKit does."""

from pathlib import Path

import pytest

from orgoxr import definitions, exercises, package, structures, validators

ROOT = Path(__file__).resolve().parents[2]
FIXTURES = ROOT / "client" / "tests" / "fixtures"
REACTIONS = ROOT / "content" / "reactions"
WITH_EXERCISES = sorted(folder.name for folder in FIXTURES.iterdir()
                        if (REACTIONS / f"{folder.name}.yaml").exists()
                        and set(definitions.load(REACTIONS / f"{folder.name}.yaml").exercises) & set(exercises.BUILT))


def _lesson(name: str):
    defn = definitions.load(REACTIONS / f"{name}.yaml")
    stored = package.read(FIXTURES / name)
    return defn, stored, [atom["map"] for atom in stored.manifest["atoms"]]


def test_every_lesson_that_lists_a_built_type_has_keys():
    assert WITH_EXERCISES == ["c1-butane", "r1-sn2", "r3-e2", "r3b-e2-z", "r5-hydroboration", "r5b-hydroboration-propene",
                              "r6-diels-alder", "r7a-epoxide-base", "r7b-epoxide-acid", "s1-bromobutane", "s2-butanol",
                              "s3-alanine",
                              "s4-lactic-acid", "s5-glyceraldehyde", "s6-dibromobutane", "s7-tartaric-acid",
                              "s8-dimethylcyclohexane"]


@pytest.mark.parametrize("name", WITH_EXERCISES)
def test_the_committed_keys_are_the_ones_the_compiler_works_out(name):
    defn, stored, maps = _lesson(name)
    assert stored.manifest["exercises"] == exercises.keys(defn, stored.arrays, maps)


@pytest.mark.parametrize("name", [n for n in WITH_EXERCISES if n.startswith("s")])
def test_the_priorities_give_each_label_and_the_lowest_one_points_away(name):
    _, stored, _ = _lesson(name)
    elements = [atom["element"] for atom in stored.manifest["atoms"]]
    labels = [key for key in stored.manifest["exercises"] if key["id"] == "EX-S01"]
    orient = {(key["step"], key["centre"]): key["away"] for key in stored.manifest["exercises"] if key["id"] == "EX-S02"}
    assert labels
    ranks = {(key["step"], key["centre"]): key["answer"] for key in stored.manifest["exercises"] if key["id"] == "EX-S03"}
    for key in labels:
        assert ranks[(key["step"], key["centre"])] == key["priorities"]
        positions = stored.arrays[key["step"]]["positions"][0].astype(float)
        assert exercises.handedness(positions, key["centre"], key["priorities"]) == key["answer"]
        assert orient[(key["step"], key["centre"])] == key["priorities"][3]
        assert elements[key["priorities"][3]] == "H"  # every centre in these lessons carries a hydrogen


def test_rule_1a_puts_the_other_bromine_carbon_above_the_methyl():
    # RDKit's legacy ranks put C4 above C2 around C3 of 2,3-dibromobutane
    _, stored, maps = _lesson("s6-dibromobutane")
    row = {number: i for i, number in enumerate(maps)}
    key = next(k for k in stored.manifest["exercises"] if k["id"] == "EX-S01" and k["centre"] == row[3])
    assert key["priorities"][:3] == [row[6], row[2], row[4]]  # Br, then C2 (Br, C, H), then C4 (H, H, H)


@pytest.mark.parametrize("name", ["r3-e2", "r3b-e2-z"])
def test_the_anti_exercise_starts_gauche_and_the_first_frame_passes(name):
    _, stored, _ = _lesson(name)
    key = next(key for key in stored.manifest["exercises"] if key["id"] == "EX-R3-ANTI")
    assert key["then"] == "play"
    positions = stored.arrays[key["step"]]["positions"][0].astype(float)
    start = validators.turn(positions, key["turn"]["axis"], key["turn"]["atoms"], key["turn"]["start"])
    begun = validators.dihedral(start, key["dihedral"], key["target"], key["tolerance"])
    assert not begun.passed
    assert min(validators.off(begun.measured, 60.0), validators.off(begun.measured, -60.0)) < 0.1
    assert validators.dihedral(positions, key["dihedral"], key["target"], key["tolerance"]).passed
    assert key["dihedral"][2] == key["turn"]["axis"][0] and key["dihedral"][1] == key["turn"]["axis"][1]
    assert key["dihedral"][3] in key["turn"]["atoms"] and key["dihedral"][0] not in key["turn"]["atoms"]


def test_only_listed_types_get_keys(tmp_path):
    source = (REACTIONS / "s1-bromobutane.yaml").read_text(encoding="utf-8")
    only = tmp_path / "s1.yaml"
    only.write_text(source.replace("exercises: [EX-S01, EX-S02, EX-S03, EX-S05, EX-S06]", "exercises: [EX-S01]"), encoding="utf-8")
    defn = definitions.load(only)
    stored = package.read(FIXTURES / "s1-bromobutane")
    found = exercises.keys(defn, stored.arrays, [atom["map"] for atom in stored.manifest["atoms"]])
    assert {key["id"] for key in found} == {"EX-S01"}


def test_the_product_and_regiochemistry_keys_say_what_the_textbook_says():
    keyed = {}
    for name in ("r1-sn2", "r3-e2", "r3b-e2-z", "r5-hydroboration", "r5b-hydroboration-propene", "r7a-epoxide-base",
                 "r7b-epoxide-acid"):
        _, stored, maps = _lesson(name)
        for key in stored.manifest["exercises"]:
            if "answer" not in key:  # a conformation task has a target instead
                continue
            answer = key["answer"]
            keyed[(name, key["id"])] = maps[answer] if isinstance(answer, int) else answer
    assert keyed[("r1-sn2", "EX-R1-PRODUCT")] == "R"  # (S)-2-bromobutane inverts to (R)-butan-2-ol
    assert keyed[("r3-e2", "EX-R3-PRODUCT")] == "E" and keyed[("r3b-e2-z", "EX-R3-PRODUCT")] == "Z"
    assert keyed[("r7a-epoxide-base", "EX-R7-REGIO")] == 3  # the CH2, under base
    assert keyed[("r7b-epoxide-acid", "EX-R7-REGIO")] == 2  # the tertiary carbon, under acid
    for name in ("r5-hydroboration", "r5b-hydroboration-propene"):  # boron on the carbon with more hydrogens
        defn, stored, maps = _lesson(name)
        mol = definitions.numbered(defn, defn.steps[0].source)
        hydrogens = {atom.GetAtomMapNum(): atom.GetTotalNumHs(includeNeighbors=True) for atom in mol.GetAtoms()}
        key = stored.manifest["exercises"][0]
        options = [maps[row] for row in key["options"]]
        assert keyed[(name, "EX-R5-REGIO")] == max(options, key=lambda n: hydrogens[n])


def test_butane_starts_syn_for_anti_and_anti_for_gauche():
    _, stored, _ = _lesson("c1-butane")
    c01, c02 = stored.manifest["exercises"]
    positions = stored.arrays["s1"]["positions"][0].astype(float)
    for key, start in ((c01, 0.0), (c02, 180.0)):
        turned = validators.turn(positions, key["turn"]["axis"], key["turn"]["atoms"], key["turn"]["start"])
        assert validators.off(validators.dihedral_angle(turned, *key["dihedral"]), start) < 0.5
    assert c02["absolute"] and not c01.get("absolute")


@pytest.mark.parametrize("name, sets", [("r1-sn2", 1), ("r3-e2", 1), ("r6-diels-alder", 2)])
def test_the_arrow_key_puts_the_written_set_first_and_holds_every_derived_one(name, sets):
    from orgoxr.analysis import arrows
    defn, stored, maps = _lesson(name)
    key = next(k for k in stored.manifest["exercises"] if k["validator"] == "VAL-ARROW")
    assert len(key["sets"]) == sets and key["then"] == "play"
    step = defn.steps[0]
    orders = structures.bond_orders(definitions.numbered(defn, step.source))
    written = arrows.moves_of(step.arrows, orders, structures.bond_orders(definitions.numbered(defn, step.target)))

    def back(site):
        return ("lp", maps[site[1]]) if site[0] == "lp" else ("bond", *sorted((maps[site[1]], maps[site[2]])))

    first = frozenset((back(source), back(sink), 1) for source, sink in key["sets"][0])
    assert first == written
    assert validators.arrow(list(reversed(key["sets"][0])), key["sets"]).measured == 0.0
