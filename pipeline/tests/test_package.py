import dataclasses
import json
from pathlib import Path

import numpy as np
import pytest

from orgoxr import cli, definitions, lesson, package, structures
from orgoxr.analysis import arrows

ROOT = Path(__file__).resolve().parents[2]
SN2 = ROOT / "content" / "reactions" / "r1-sn2.yaml"
FIXTURE = ROOT / "client" / "tests" / "fixtures" / "r1-sn2"
C2, BR3, O6 = 1, 2, 5  # rows of map numbers 2, 3 and 6


def _drawing_loads() -> bool:
    try:
        from rdkit.Chem.Draw import rdMolDraw2D  # noqa: F401
    except ImportError:  # Smart App Control on Windows can block RDKit's drawing library
        return False
    return True


needs_drawing = pytest.mark.skipif(not _drawing_loads(), reason="assembling a lesson draws its 2D depiction")


def _sn2_frames(count: int = 12, interpolated: tuple[int, ...] = ()) -> lesson.StepFrames:
    """Made-up SN2 frames in the lesson's atom order: O6–C2 forms while C2–Br3 breaks."""
    defn = definitions.load(SN2)
    maps = [number for number, _ in definitions.atom_order(defn)]
    row = {number: i for i, number in enumerate(maps)}
    progress = np.linspace(0.0, 1.0, count)
    orders = np.zeros((count, len(maps), len(maps)))
    for key, weight in (("I0", 1 - progress), ("I1", progress)):
        for pair in structures.bonds(definitions.numbered(defn, key)):
            i, j = (row[n] for n in pair)
            orders[:, i, j] += weight
            orders[:, j, i] += weight
    orders[:, BR3, O6] = orders[:, O6, BR3] = 0.12 * np.sin(np.pi * progress)  # a contact at the TS, not a bond
    charges = np.zeros((count, len(maps)))
    charges[:, O6], charges[:, BR3] = -1 + 0.5 * progress, -progress
    flags = np.zeros(count, dtype=bool)
    flags[list(interpolated)] = True
    return lesson.StepFrames(maps=np.array(maps), positions=np.random.default_rng(3).normal(size=(count, len(maps), 3)),
                             energies=0.4 * np.sin(np.pi * progress), bond_orders=orders, charges=charges,
                             s=np.linspace(-3.0, 3.0, count), ts_frame=count // 2, interpolated=flags)


def _sn2_step() -> dict:
    return lesson.assemble(SN2, {"s1": _sn2_frames()}).manifest["steps"][0]


@needs_drawing
def test_sn2_package_round_trips_and_validates(tmp_path):
    built = lesson.assemble(SN2, {"s1": _sn2_frames()})
    folder = package.write(built, tmp_path / "r1-sn2")
    assert package.validate(folder) == []
    stored = package.read(folder)
    for name, array in built.arrays["s1"].items():
        assert stored.arrays["s1"][name].dtype == array.dtype and np.array_equal(stored.arrays["s1"][name], array)
    frames = stored.manifest["steps"][0]["frames"]
    assert frames["count"] == 12 and stored.manifest["steps"][0]["ts_frame"] == 6
    assert all(view["offset"] % 4 == 0 for name, view in frames.items() if name != "count")
    assert stored.arrays["s1"]["energy"][0] == 0.0  # kcal/mol from the first frame
    t = stored.arrays["s1"]["t"]
    assert t[0] == 0 and np.isclose(t[-1], 3.5) and np.all(np.diff(t) > 0)
    orientation = stored.manifest["steps"][0]["view"]
    assert np.isclose(np.linalg.norm(orientation["quaternion"]), 1.0, atol=1e-5) and orientation["pivot"] == [0.0, 0.0, 0.0]
    for arrow in stored.manifest["steps"][0]["arrows"]:
        assert arrow["bulge"]["frame_atoms"][:2] == sorted(arrow["bulge"]["frame_atoms"][:2])
        assert np.isclose(np.linalg.norm(arrow["bulge"]["direction"]), 1.0, atol=1e-3)
    assert set(stored.manifest["depiction_2d"]["base_svg"]) == {"s1"}


@needs_drawing
def test_the_same_inputs_give_the_same_bytes(tmp_path):
    first = package.write(lesson.assemble(SN2, {"s1": _sn2_frames()}), tmp_path / "a")
    second = package.write(lesson.assemble(SN2, {"s1": _sn2_frames()}), tmp_path / "b")
    for name in (package.MANIFEST, package.BINARY):
        assert (first / name).read_bytes() == (second / name).read_bytes()


@needs_drawing
def test_sn2_bonds_are_those_of_the_intermediates_with_their_roles():
    bonds = {tuple(bond["atoms"]): bond for bond in _sn2_step()["bonds"]}
    assert len(bonds) == 15  # 13 in 2-bromobutane, O–H, and the C–O that forms
    assert (BR3, O6) not in bonds
    assert (bonds[(C2, O6)]["role"], bonds[(C2, O6)]["order_start"], bonds[(C2, O6)]["order_end"]) == ("forming", 0, 1)
    assert (bonds[(C2, BR3)]["role"], bonds[(C2, BR3)]["order_start"], bonds[(C2, BR3)]["order_end"]) == ("breaking", 1, 0)
    assert {bond["role"] for pair, bond in bonds.items() if pair not in ((C2, O6), (C2, BR3))} == {"spectator"}


@needs_drawing
def test_sn2_arrows_are_timed_by_the_bonds_they_make_and_break():
    step = _sn2_step()
    pairs = [tuple(bond["atoms"]) for bond in step["bonds"]]
    assert [arrow["from"] for arrow in step["arrows"]] == [{"lone_pair": O6}, {"bond": [C2, BR3]}]
    assert [pairs[arrow["anchor_bond"]] for arrow in step["arrows"]] == [(C2, O6), (C2, BR3)]
    assert [(arrow["group"], arrow["number"]) for arrow in step["arrows"]] == [(0, 1), (0, 2)]
    assert [arrow["bulge"]["frame_atoms"][:2] for arrow in step["arrows"]] == [[C2, O6], [C2, BR3]]  # the anchor pairs


@needs_drawing
def test_sn2_focus_marks_the_reacting_atoms_and_their_neighbours():
    focus = _sn2_step()["focus"]
    assert [k for k, w in enumerate(focus) if w == 1.0] == [C2, BR3, O6]
    assert [k for k, w in enumerate(focus) if w == 0.5] == [0, 3, 9, 15]  # C1, C4, H10 on C2, H16 on O6


@needs_drawing
def test_sn2_intermediates_carry_charges_lone_pairs_and_cip():
    inter = {i["id"]: i for i in lesson.assemble(SN2, {"s1": _sn2_frames()}).manifest["intermediates"]}
    assert inter["I0"]["formal_charges"][O6] == -1 and inter["I1"]["formal_charges"][BR3] == -1
    assert (inter["I0"]["lone_pairs"][O6], inter["I0"]["lone_pairs"][BR3]) == (3, 3)
    assert (inter["I1"]["lone_pairs"][O6], inter["I1"]["lone_pairs"][BR3]) == (2, 4)
    assert inter["I0"]["cip"][C2] == "S" and inter["I1"]["cip"][C2] == "R"
    assert sum(label is not None for label in inter["I0"]["cip"]) == 1


@needs_drawing
def test_interpolated_frames_get_their_own_segment():
    step = lesson.assemble(SN2, {"s1": _sn2_frames(interpolated=(10, 11))}).manifest["steps"][0]
    assert step["segments"] == [{"kind": "path", "start": 0, "end": 9, "interpolated": False},
                                {"kind": "path", "start": 10, "end": 11, "interpolated": True}]


def test_anchor_finds_the_bond_an_arrow_forms_from_a_pi_bond():
    # an alkene's π bond (rows 0-1) takes a proton (row 2): the bond 1-2 forms
    bonds, roles = [(0, 1), (1, 2), (2, 3)], ["changing", "forming", "breaking"]
    assert arrows.anchor({"from": {"bond": [0, 1]}, "to": {"atom": 2}}, bonds, roles) == 1
    with pytest.raises(arrows.ArrowError):
        arrows.anchor({"from": {"lone_pair": 3}, "to": {"atom": 0}}, bonds, roles)


@needs_drawing
def test_frames_for_another_atom_order_are_refused():
    frames = _sn2_frames()
    shuffled = dataclasses.replace(frames, maps=frames.maps[::-1])
    with pytest.raises(ValueError, match="atom order"):
        lesson.assemble(SN2, {"s1": shuffled})


@needs_drawing
def test_validate_finds_a_damaged_package(tmp_path):
    folder = package.write(lesson.assemble(SN2, {"s1": _sn2_frames()}), tmp_path / "r1-sn2")
    binary, manifest_path = folder / package.BINARY, folder / package.MANIFEST
    binary.write_bytes(binary.read_bytes()[:-8])
    problems = package.validate(folder)
    assert any("bytes" in p for p in problems) and any("SHA-256" in p for p in problems)
    assert any("frames/charges: runs past the end" in p for p in problems)

    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    manifest["steps"][0]["frames"]["charges"]["shape"] = [12, 15]
    manifest["steps"][0]["segments"][0]["end"] = 10
    manifest_path.write_text(json.dumps(manifest), encoding="utf-8")
    problems = package.validate(folder)
    assert any("frames/charges: shape [12, 15], expected [12, 16]" in p for p in problems)
    assert any("segments: end on frame 10" in p for p in problems)

    manifest["schema"] = "orgoxr.lesson/0.1.0"
    manifest_path.write_text(json.dumps(manifest), encoding="utf-8")
    assert package.validate(folder)[0].startswith("schema:")


def test_definition_hash_ignores_formatting(tmp_path):
    text = SN2.read_text(encoding="utf-8")
    reformatted = tmp_path / "reformatted.yaml"
    reformatted.write_bytes(("# another comment\n" + text).replace("\n", "\r\n").encode("utf-8"))
    assert definitions.sha256(reformatted) == definitions.sha256(SN2)
    retitled = tmp_path / "retitled.yaml"
    retitled.write_text(text.replace("SN2: (S)", "SN2 (S)"), encoding="utf-8")
    assert definitions.sha256(retitled) != definitions.sha256(SN2)


@needs_drawing
def test_cli_writes_and_validates_a_package(tmp_path, capsys):
    frames, source = tmp_path / "frames.npz", _sn2_frames()
    np.savez(frames, maps=source.maps, positions=source.positions, energies_eV=source.energies,
             bond_orders=source.bond_orders, charges=source.charges, s=source.s, ts_frame=source.ts_frame,
             interpolated=source.interpolated)
    out = tmp_path / "r1-sn2"
    assert cli.main(["package", str(SN2), "--frames", str(frames), "--out", str(out)]) == 0
    assert capsys.readouterr().out.startswith("ok  ")
    assert cli.main(["validate", str(SN2), str(out)]) == 0


def test_the_committed_sn2_package_is_valid_and_current():
    assert package.validate(FIXTURE) == []
    provenance = package.read(FIXTURE).manifest["provenance"]
    assert provenance["definition_sha256"] == definitions.sha256(SN2), "rebuild the fixture: the definition changed"


@needs_drawing
def test_segments_split_the_step_by_kind(tmp_path):
    frames = _sn2_frames()
    kinds = np.array([0] * 3 + [1] * 6 + [2] * 3)  # approach, path, departure
    built = lesson.assemble(SN2, {"s1": dataclasses.replace(frames, segments=kinds)})
    step = built.manifest["steps"][0]
    assert [(s["kind"], s["start"], s["end"]) for s in step["segments"]] == [
        ("approach", 0, 2), ("path", 3, 8), ("departure", 9, 11)]
    assert np.all(np.diff(built.arrays["s1"]["t"]) > 0)
    assert package.validate(package.write(built, tmp_path / "r1-sn2")) == []


@needs_drawing
def test_only_a_summary_step_has_no_energies(tmp_path):
    # the schema asks for energies of every step but a summary step, which must not have any
    bare = tmp_path / "bare.yaml"  # without the exercises, one of which reads the profile
    bare.write_text(SN2.read_text(encoding="utf-8").split("exercises:")[0], encoding="utf-8")
    built = lesson.assemble(bare, {"s1": dataclasses.replace(_sn2_frames(), energies=None)})
    assert "energy" not in built.arrays["s1"]
    assert any("'energy' is a required property" in p for p in package.validate(package.write(built, tmp_path / "none")))
    stored = FIXTURE.with_name("r4-br2-addition")
    assert package.validate(stored) == []
    manifest = json.loads((stored / "manifest.json").read_text(encoding="utf-8"))
    frames = manifest["steps"][0]["frames"]
    frames["energy"] = dict(frames["s"])
    folder = tmp_path / "some"
    folder.mkdir()
    (folder / "lesson.bin").write_bytes((stored / "lesson.bin").read_bytes())
    (folder / "manifest.json").write_text(json.dumps(manifest), encoding="utf-8")
    assert package.validate(folder), "energies that were never computed"
