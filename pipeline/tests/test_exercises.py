"""The exercises' answer keys (orgoxr.exercises), checked on the committed lessons: no path is
computed, so these run wherever RDKit does."""

from pathlib import Path

import numpy as np
import pytest
from scipy.spatial.transform import Rotation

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
    assert WITH_EXERCISES == ["c1-butane", "c1g-butadiene", "c2-chair-flip", "r1-sn2", "r2-sn1", "r3-e2", "r3b-e2-z",
                              "r4-br2-addition", "r5-hydroboration", "r5b-hydroboration-propene", "r6-diels-alder", "r6b-diels-alder-exo",
                              "r6h-diels-alder-furan-endo", "r6i-diels-alder-furan-exo", "r7a-epoxide-base",
                              "r7b-epoxide-acid", "r8-cyanohydrin", "s1-bromobutane", "s2-butanol", "s3-alanine",
                              "s4-lactic-acid", "s5-glyceraldehyde", "s6-dibromobutane", "s7-tartaric-acid",
                              "s8-dimethylcyclohexane", "s9-butene"] + [f"v-{kind}-{k:02d}" for kind in ("nm", "rs")
                                                                         for k in range(1, 21)]


@pytest.mark.parametrize("name", WITH_EXERCISES)
def test_the_committed_keys_are_the_ones_the_compiler_works_out(name):
    defn, stored, maps = _lesson(name)
    assert stored.manifest["exercises"] == exercises.keys(defn, stored.arrays, maps, stored.manifest["steps"])


@pytest.mark.parametrize("name", [n for n in WITH_EXERCISES if n.startswith(("s", "v-rs")) and n != "s9-butene"])  # no centre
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
    only.write_text(source.replace("exercises: [EX-S01, EX-S02, EX-S03, EX-S08, EX-S07, EX-S05, EX-S06]", "exercises: [EX-S01]"),
                    encoding="utf-8")
    defn = definitions.load(only)
    stored = package.read(FIXTURES / "s1-bromobutane")
    found = exercises.keys(defn, stored.arrays, [atom["map"] for atom in stored.manifest["atoms"]], stored.manifest["steps"])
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
    c01, c02 = stored.manifest["exercises"][:2]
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


def _frames(stored):
    return np.concatenate([stored.arrays[step["id"]]["positions"] for step in stored.manifest["steps"]]).astype(float)


def _energies(stored):
    return np.concatenate([stored.arrays[step["id"]]["energy"] for step in stored.manifest["steps"]]).astype(float)


def _key(stored, name):
    return next(key for key in stored.manifest["exercises"] if key["id"] == name)


def test_the_profile_targets_are_the_highest_point_or_each_ts():
    _, butane, _ = _lesson("c1-butane")
    energy = _energies(butane)
    assert _key(butane, "EX-C03")["targets"] == [int(np.argmax(energy))]
    _, chair, _ = _lesson("c2-chair-flip")
    steps = chair.manifest["steps"]
    assert _key(chair, "EX-C06")["targets"] == [steps[0]["ts_frame"], steps[0]["frames"]["count"] + steps[1]["ts_frame"]]


def test_the_ring_flip_starts_axial_passes_no_twist_boat_and_ends_equatorial():
    _, stored, _ = _lesson("c2-chair-flip")
    key = _key(stored, "EX-C05")
    frames = _frames(stored)
    verdicts = [validators.axeq(p, key["ring"], key["atom"], key["substituent"], key["answer"], key["tolerance"])
                for p in frames]
    assert not verdicts[0].passed and verdicts[0].measured <= key["tolerance"]  # axial, on a chair
    assert not verdicts[149].passed  # the twist-boat, where both steps meet
    assert verdicts[-1].passed


def test_butane_ranks_anti_gauche_syn_by_its_own_energies():
    _, stored, _ = _lesson("c1-butane")
    key = _key(stored, "EX-C07")
    energy = _energies(stored)
    assert key["answer"] == ["anti", "gauche", "syn"]
    assert [energy[key["items"][item]] for item in key["answer"]] == sorted(energy[key["items"][item]] for item in key["answer"])


@pytest.mark.parametrize("name", ["r6-diels-alder", "r6b-diels-alder-exo", "r6h-diels-alder-furan-endo",
                                  "r6i-diels-alder-furan-exo"])
def test_endo_or_exo_is_what_the_title_says(name):
    _, stored, _ = _lesson(name)
    assert _key(stored, "EX-R6-ENDO")["answer"] == ("exo" if "exo" in stored.manifest["title"] else "endo")


def test_the_approach_window_holds_on_the_steps_own_path():
    for name in ("r1-sn2", "r8-cyanohydrin"):
        _, stored, _ = _lesson(name)
        key = _key(stored, "EX-R1-APPROACH" if name == "r1-sn2" else "EX-R8-APPROACH")
        p = _frames(stored)[:stored.manifest["steps"][0]["frames"]["count"]]
        reach = np.linalg.norm(p[:, key["nucleophile"]] - p[:, key["centre"]], axis=1)
        here = int(np.argmin(np.abs(reach - 2.5)))
        assert validators.approach(p[here], key["nucleophile"], key["centre"], key["reference"], key["low"], key["high"],
                                   key.get("plane"), key.get("normal")).passed


def test_bromide_opens_the_bromonium_from_the_back_and_the_dibromide_is_trans():
    _, stored, _ = _lesson("r4-br2-addition")
    assert _key(stored, "EX-R4-PRODUCT")["answer"] == "trans"
    key = _key(stored, "EX-R4-APPROACH")
    step = next(s for s in stored.manifest["steps"] if s["id"] == key["step"])
    start = next(s for s in step["segments"] if s["kind"] == "path")["start"]
    for frame, passes in ((0, False), (start, True)):  # the bromide starts over the first bromine, then goes round
        assert validators.approach(stored.arrays[key["step"]]["positions"][frame].astype(float), key["nucleophile"],
                                   key["centre"], key["reference"], key["low"], key["high"]).passed == passes
    # either carbon may take the bridging bromine's lone pair: both sets are accepted
    assert len(_key(stored, "EX-R4-ARROWS")["sets"]) == 2


def test_both_faces_of_the_tert_butyl_cation_give_one_product():
    _, stored, _ = _lesson("r2-sn1")
    assert _key(stored, "EX-R2-FACES")["answer"] == "The same product"


@pytest.mark.parametrize("name", ["s6-dibromobutane", "s7-tartaric-acid", "s8-dimethylcyclohexane"])
def test_both_labels_are_the_ones_the_structure_gives(name):
    _, stored, _ = _lesson(name)
    keys = [key for key in stored.manifest["exercises"] if key["id"] == "EX-S04"]
    assert len(keys) == 3
    for key in keys:
        positions = stored.arrays[key["step"]]["positions"][0].astype(float)
        labels = [validators.configuration(positions, c, ranked) for c, ranked in zip(key["centres"], key["priorities"])]
        assert ",".join(labels) == key["answer"]


@pytest.mark.parametrize("name", ["s1-bromobutane", "s2-butanol", "s3-alanine", "s4-lactic-acid", "s5-glyceraldehyde"])
def test_any_one_swap_gives_the_answer_and_two_give_it_back(name):
    _, stored, _ = _lesson(name)
    for key in (k for k in stored.manifest["exercises"] if k["id"] == "EX-S07"):
        positions = stored.arrays[key["step"]]["positions"][0].astype(float)
        groups, centre = key["groups"], key["centre"]
        assert sorted(sum(groups, [])) == sorted(set(sum(groups, [])))  # no atom in two groups
        for a in range(4):
            for b in range(a + 1, 4):
                once = exercises._swap(positions, centre, groups[a], groups[b])
                assert validators.configuration(once, centre, key["priorities"]) == key["answer"]
                assert np.abs(np.linalg.norm(once - once[centre], axis=1)
                              - np.linalg.norm(positions - positions[centre], axis=1)).max() < 1e-9
        twice = exercises._swap(exercises._swap(positions, centre, groups[0], groups[1]), centre, groups[2], groups[3])
        assert validators.configuration(twice, centre, key["priorities"]) != key["answer"]


def test_a_turned_copy_superimposes_and_the_enantiomer_does_not():
    _, stored, _ = _lesson("s1-bromobutane")
    copy, mirror = [key for key in stored.manifest["exercises"] if key["id"] == "EX-S05"]
    first = stored.arrays[copy["step"]]["positions"][0].astype(float)
    x, y, z, w = copy["turn"]
    turned = first @ np.array(Rotation.from_quat([x, y, z, w]).as_matrix()).T + 3.0
    assert validators.rmsd(turned, turned, 0.5).passed
    assert not validators.rmsd(first, turned, 0.5).passed  # it must be turned back
    other = stored.arrays[mirror["other"]]["positions"][0].astype(float)
    assert exercises._kabsch(first, turned) < 1e-6
    assert exercises._kabsch(first, other) == pytest.approx(mirror["closest"], abs=0.005) and mirror["closest"] > 0.5


@pytest.mark.parametrize("name", ["s1-bromobutane", "s6-dibromobutane", "s9-butene"])
def test_the_relations_are_the_lessons_own(name):
    _, stored, _ = _lesson(name)
    keys = [key for key in stored.manifest["exercises"] if key["id"] == "EX-S06"]
    steps = {step["id"]: step["from"] for step in stored.manifest["steps"]}
    told = {tuple(r["between"]): r["relation"] for r in stored.manifest["stereo"]["relations"]}
    for key in keys:
        if key.get("mirror"):
            assert key["answer"] == "identical" and not stored.manifest["stereo"]["chiral"][steps[key["step"]]]
        else:
            assert told[(steps[key["step"]], steps[key["other"]])] == key["answer"]


@pytest.mark.parametrize("name", ["s1-bromobutane", "s3-alanine", "s7-tartaric-acid", "s8-dimethylcyclohexane", "v-rs-02"])
def test_each_drawn_view_points_wedges_at_the_viewer_and_dashes_away(name):
    _, stored, _ = _lesson(name)
    keys = [key for key in stored.manifest["exercises"] if key["id"] == "EX-S08"]
    assert len(keys) == len(stored.manifest["steps"])
    sources = {step["id"]: step["from"] for step in stored.manifest["steps"]}
    for key in keys:
        positions = stored.arrays[key["step"]]["positions"][0].astype(float)
        seen = positions @ Rotation.from_quat(key["pose"]).as_matrix().T
        for wedge in stored.manifest["depiction_2d"]["stereo"][sources[key["step"]]]:
            a, b = wedge["atoms"]
            assert (seen[b, 2] - seen[a, 2]) * (1 if wedge["style"] == "wedge" else -1) > 0


def test_butane_newman_shows_gauche_down_the_c2_c3_bond_with_the_back_methyl_down():
    _, stored, _ = _lesson("c1-butane")
    key = _key(stored, "EX-C04")
    front, back = key["newman"]["front"], key["newman"]["back"]
    methyl = lambda groups: next(angle for angle, text in groups if text == "CH₃")  # noqa: E731
    assert methyl(back) == -90.0 and validators.off(methyl(front) - methyl(back), key["conformation"]["target"]) < 0.5
    assert sorted(text for _, text in front) == ["CH₃", "H", "H"] == sorted(text for _, text in back)
    p = stored.arrays["s1"]["positions"][0].astype(float)
    seen = Rotation.from_quat(key["pose"]).apply(p[key["conformation"]["turn"]["axis"][0]] - p[key["conformation"]["turn"]["axis"][1]])
    assert seen[2] > 1.4  # the front carbon straight towards the viewer
