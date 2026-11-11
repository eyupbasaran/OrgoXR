"""`orgoxr build` and what it checks. The segment geometry and the gates run anywhere; the build
itself needs the WSL2 compute environment (tblite, Sella), so CI skips those tests."""

from pathlib import Path

import numpy as np
import pytest
from rdkit import Chem

from orgoxr import definitions, gates, package, structures
from orgoxr.animation import segments

ROOT = Path(__file__).resolve().parents[2]
SN2 = ROOT / "content" / "reactions" / "r1-sn2.yaml"
E2 = ROOT / "content" / "reactions" / "r3-e2.yaml"
FIXTURES = ROOT / "client" / "tests" / "fixtures"
FIXTURE = FIXTURES / "r1-sn2"


def _committed(definition: Path, fixture: Path):
    """A definition, its rows, numbered intermediates and bond graphs, and the committed package's
    path ends: the frames where an approach and a departure join the path."""
    defn = definitions.load(definition)
    row = {n: i for i, (n, _) in enumerate(definitions.atom_order(defn))}
    numbered = {key: definitions.numbered(defn, key) for key in ("I0", "I1")}
    graphs = {key: {frozenset(row[n] for n in pair) for pair in structures.bonds(mol)} for key, mol in numbered.items()}
    stored = package.read(fixture)
    path = next(s for s in stored.manifest["steps"][0]["segments"] if s["kind"] == "path")
    positions = stored.arrays["s1"]["positions"].astype(float)
    return defn, row, numbered, graphs, positions[path["start"]], positions[path["end"]]


@pytest.fixture(scope="module")
def sn2():
    return _committed(SN2, FIXTURE)


def test_sn2_lines_hold_the_atom_across_the_carbon(sn2):
    defn, row, numbered, graphs, first, last = sn2
    step = defn.steps[0]
    forming = [tuple(sorted(row[n] for n in pair)) for pair in step.forming]
    breaking = [tuple(sorted(row[n] for n in pair)) for pair in step.breaking]
    number = {i: n for n, i in row.items()}
    (approach,) = segments.lines(numbered["I0"], row, graphs["I0"], forming, first)
    (departure,) = segments.lines(numbered["I1"], row, graphs["I1"], breaking, last)
    # the hydroxide (O6 and its H) comes in to C2 with Br3 held; the bromide leaves C2 with O6 held
    assert (number[approach.fixed], number[approach.moving], [number[k] for k in approach.hold]) == (2, 6, [3])
    assert len(approach.fragment) == 2 and row[6] in approach.fragment
    assert (number[departure.fixed], number[departure.moving], [number[k] for k in departure.hold]) == (2, 3, [6])
    assert departure.fragment == [row[3]]


def test_e2_departure_pulls_the_alcohol_and_the_bromide_off_the_alkene():
    defn, row, numbered, graphs, _, last = _committed(E2, FIXTURES / "r3-e2")
    breaking = [tuple(sorted(row[n] for n in pair)) for pair in defn.steps[0].breaking]
    number = {i: n for n, i in row.items()}
    alcohol, bromide = segments.lines(numbered["I1"], row, graphs["I1"], breaking, last)
    # ethanol leaves C3 along the line of the hydrogen it took, the bromide leaves C2, and the butene stays
    assert (number[alcohol.fixed], number[alcohol.moving]) == (3, 6)
    assert [number[k] for k in alcohol.fragment][:4] == [6, 7, 8, 9]
    assert (number[bromide.fixed], number[bromide.moving], bromide.fragment) == (2, 5, [row[5]])
    butene = {row[n] for n in (1, 2, 3, 4)}
    assert all(len(line.hold) == 1 and number[line.hold[0]] not in (5, 6, 7, 8, 9) for line in (alcohol, bromide))
    assert {alcohol.fixed, bromide.fixed} <= butene


def test_no_line_when_an_end_is_one_molecule():
    mol = Chem.MolFromSmiles("[CH3:1][OH:2]")
    assert segments.lines(mol, {1: 0, 2: 1}, {frozenset({0, 1})}, [(0, 1)], np.zeros((2, 3))) == []


def test_two_bonds_between_the_fragments_are_not_supported_yet():
    mol = Chem.MolFromSmiles("[CH2:1]=[CH2:2].[CH2:3]=[CH2:4]")  # two bonds form between the fragments, as in a cycloaddition
    with pytest.raises(ValueError, match="2 reacting bonds"):
        segments.lines(mol, {1: 0, 2: 1, 3: 2, 4: 3}, {frozenset({0, 1}), frozenset({2, 3})}, [(0, 2), (1, 3)],
                       np.zeros((4, 3)))


def test_scan_becomes_evenly_spaced_frames_with_the_centre_pinned():
    # atom 3 leaves atoms 0-2 along x, in uneven scan steps
    points = np.array([[[0, 0, 0], [0, 1.0, 0], [0, 0, 1.0], [x, 0, 0]] for x in (2.0, 2.2, 3.1, 4.0, 6.5)])
    made = segments.frames(points, np.ones(4), np.ones(4), [0, 1, 2], points[0], [0], count=4)
    assert made.shape == (5, 4, 3)
    assert np.allclose(made[:, 0], 0.0)  # the centre stays at the origin
    assert np.allclose(made[:, 1:3], points[0, 1:3])  # the fragment that stays does not move
    assert np.allclose(np.diff(made[:, 3, 0]), (6.5 - 2.0) / 4)  # even steps along the line


def test_scan_keeps_the_part_of_the_centre_that_stays():
    # atom 3 arrives at atoms 0-2; the centre is atoms 0 and 3, as when both ends of a new bond count
    points = np.array([[[1.0, 0, 0], [1.0, 1.0, 0], [1.0, 0, 1.0], [x, 0, 0]] for x in (3.0, 4.0, 6.5)])
    made = segments.frames(points[::-1], np.ones(4), np.ones(4), [0, 1, 2], points[0], [0, 3], count=4)
    assert np.allclose(made[:, :3], points[0, :3])  # no drift while atom 3 arrives: atoms 0-2 keep their places


def test_arc_is_mass_weighted():
    frames = np.array([[[0, 0, 0]], [[1, 0, 0]], [[1, 2, 0]]], dtype=float)
    assert np.allclose(segments.arc(frames, np.array([4.0])), [0, 2, 6])


def test_off_line_measures_the_sideways_drift():
    joint = np.array([[0, 0, 0], [2.0, 0, 0]])
    pulled = segments.Line(fixed=0, moving=1, fragment=[1], hold=())
    frames = np.array([[[0, 0, 0], [3.0, 0, 0]], [[0, 0, 0], [4.0, 0.3, 0]]])
    assert segments.off_line(frames, pulled, joint) == pytest.approx(0.3)


def test_topology_gate_reads_both_ends():
    positions = np.array([[[0, 0, 0], [0.74, 0, 0]]] * 2)
    orders = np.array([[[0, 1.0], [1.0, 0]]] * 2)
    bonded = {frozenset({0, 1})}
    assert gates.topology(bonded, bonded, orders, [1, 1], positions).passed
    assert not gates.topology(set(), bonded, orders, [1, 1], positions).passed


def test_steps_gate_catches_a_jump():
    frames = np.zeros((3, 2, 3))
    frames[2, 1, 0] = 0.2
    assert gates.steps(frames[:2]).passed
    assert not gates.steps(frames).passed


def test_contact_gate_catches_a_clash_but_not_a_bond():
    near = np.array([[[0, 0, 0], [0.5, 0, 0]]])
    assert gates.contact([6, 6], np.array([[[0, 0, 0], [3.0, 0, 0]]]), set()).passed
    assert not gates.contact([6, 6], near, set()).passed
    assert gates.contact([6, 6], near, {frozenset({0, 1})}).passed


def test_stereo_gate_compares_the_labels():
    assert gates.stereo({"I0": {2: "S"}}, {"I0": {2: "S"}}).passed
    assert not gates.stereo({"I1": {2: "R"}}, {"I1": {2: "S"}}).passed


def test_stereo_gate_reads_double_bonds_too():
    found = gates.stereo({"I1": {(2, 3): "E"}}, {"I1": {(2, 3): "Z"}})
    assert not found.passed
    assert found.detail == "I1: 2=3:Z (expected 2=3:E)"
    assert gates.stereo({"I0": {2: "S", (5, 6): "E"}}, {"I0": {(5, 6): "E", 2: "S"}}).passed


def test_pace_gate_flags_a_change_of_speed_at_a_join():
    positions = np.zeros((7, 1, 3))
    positions[1:, 0, 0] = np.cumsum([0.1, 0.1, 0.1, 0.3, 0.3, 0.3])
    kinds = np.array([0, 0, 0, 1, 1, 1, 1])
    assert not gates.pace(positions, np.arange(7.0), kinds).passed  # three times faster past the join
    slower = np.array([0, 1, 2, 3, 6, 9, 12.0])  # the longer steps take longer: the same speed throughout
    assert gates.pace(positions, slower, kinds).passed


def test_check_holds_a_plain_bool():
    assert gates.Check("numpy", np.bool_(True), "").passed is True


def test_build_refuses_steps_it_cannot_compute_yet(tmp_path):
    pytest.importorskip("tblite")
    pytest.importorskip("sella")
    from orgoxr import build

    scan = tmp_path / "r1-scan.yaml"
    scan.write_text(SN2.read_text(encoding="utf-8").replace("kind: irc", "kind: scan"), encoding="utf-8")
    with pytest.raises(build.BuildError, match="only irc steps"):
        build.build(scan, tmp_path / "lesson", tmp_path / "work")


@pytest.mark.parametrize("name", ["r1-sn2", "r3-e2"])
def test_build_reproduces_the_committed_lesson(tmp_path, name):
    pytest.importorskip("tblite")
    pytest.importorskip("sella")
    from orgoxr import build

    result = build.build(ROOT / "content" / "reactions" / f"{name}.yaml", tmp_path / "lesson", tmp_path / "work")
    assert result.passed, [check for checks in result.checks.values() for check in checks if not check.passed]
    for file in ("manifest.json", "lesson.bin"):
        assert (tmp_path / "lesson" / file).read_bytes() == (FIXTURES / name / file).read_bytes(), file
    assert (tmp_path / "work" / "report.json").exists()
    assert (tmp_path / "work" / "s1-frames.npz").exists()
