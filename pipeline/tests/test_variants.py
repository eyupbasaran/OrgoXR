"""The R/S practice variants (orgoxr.variants, FR-X05): the generator, and the definitions committed from it."""

from pathlib import Path

from rdkit import Chem

from orgoxr import definitions, structures, variants

ROOT = Path(__file__).resolve().parents[2]
REACTIONS = ROOT / "content" / "reactions"


def test_the_same_seed_writes_the_same_variants_and_another_seed_others():
    first = variants.generate()
    assert first == variants.generate()
    assert len(first) == variants.COUNT >= 20  # FR-X05: at least 20 per type
    assert [text for _, text in variants.generate(seed=variants.SEED + 1)] != [text for _, text in first]


def test_the_committed_definitions_are_what_the_generator_writes():
    committed = {path.stem: path.read_text(encoding="utf-8") for path in REACTIONS.glob(f"{variants.PREFIX}-*.yaml")}
    assert committed == dict(variants.generate())
    newman = {path.stem: path.read_text(encoding="utf-8") for path in REACTIONS.glob(f"{variants.NEWMAN_PREFIX}-*.yaml")}
    assert newman == dict(variants.generate_newman())


def test_each_newman_variant_turns_x_ch2_ch2_y_from_anti_to_gauche():
    seen = set()
    for name, _ in variants.generate_newman():
        defn = definitions.load(REACTIONS / f"{name}.yaml")
        assert definitions.check(defn) == []
        assert [step.kind for step in defn.steps] == ["irc"] and defn.steps[0].dihedral == (3, 1, 2, 4)
        assert list(defn.exercises) == variants.NEWMAN_TYPES and defn.module == "P"
        plain = Chem.MolToSmiles(Chem.RemoveHs(defn.intermediates["I0"].mol), isomericSmiles=False)
        assert plain not in seen
        seen.add(plain)
    assert ("F", "OH") in variants.NEWMAN_LEFT_OUT and len(seen) == variants.COUNT


def test_each_variant_is_an_enantiomer_pair_of_one_carbon_with_h_and_three_different_groups():
    seen = set()
    for name, _ in variants.generate():
        defn = definitions.load(REACTIONS / f"{name}.yaml")
        assert definitions.check(defn) == []
        r, s = (defn.intermediates[key].mol for key in ("I0", "I1"))
        assert structures.cip_labels(r) == {1: "R"} and structures.cip_labels(s) == {1: "S"}
        assert structures.canonical(r, mirror=True) == structures.canonical(s)
        centre = next(atom for atom in r.GetAtoms() if atom.GetAtomMapNum() == 1)
        assert centre.GetTotalNumHs() == 1 and centre.GetDegree() == 3
        plain = Chem.MolToSmiles(Chem.RemoveHs(r), isomericSmiles=False)
        assert plain not in seen  # no molecule twice
        seen.add(plain)
        assert defn.module == "P" and list(defn.exercises) == variants.TYPES


def test_unstable_or_authored_sets_are_left_out():
    assert not variants.allowed({"OH", "Cl", "CH3"})  # an alpha-chloro alcohol
    assert not variants.allowed({"OH", "NH2", "CH3"})  # a hemiaminal
    assert not variants.allowed({"Br", "CH3", "C2H5"})  # 2-bromobutane, lesson s1
    assert variants.allowed({"F", "Cl", "Br"})  # bromochlorofluoromethane
    assert variants.allowed({"NH2", "COOH", "CH2OH"})  # serine


def test_rule_1a_must_rank_the_groups_apart():
    # CH2CH3 and CH2CH2CH3 differ only in the third sphere, which rule 1a still reads; a variant whose groups
    # tie to the end would be left out
    assert variants.ranked(variants.definition(1, ["CH3", "C2H5", "iPr"]))
