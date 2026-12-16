"""`orgoxr build` and what it checks. The segment geometry and the gates run anywhere; the build
itself needs the WSL2 compute environment (tblite, Sella), so CI skips those tests."""

from pathlib import Path

import numpy as np
import pytest
import yaml
from rdkit import Chem

from orgoxr import definitions, gates, package, structures
from orgoxr.analysis import bonds
from orgoxr.animation import segments

ROOT = Path(__file__).resolve().parents[2]
SN2 = ROOT / "content" / "reactions" / "r1-sn2.yaml"
E2 = ROOT / "content" / "reactions" / "r3-e2.yaml"
DA = ROOT / "content" / "reactions" / "r6-diels-alder.yaml"
BR2 = ROOT / "content" / "reactions" / "r4-br2-addition.yaml"
R8 = ROOT / "content" / "reactions" / "r8-cyanohydrin.yaml"
FIXTURES = ROOT / "client" / "tests" / "fixtures"
FIXTURE = FIXTURES / "r1-sn2"
LESSONS = ["r1-sn2", "r2-sn1", "r3-e2", "r4-br2-addition", "r5-hydroboration", "r6-diels-alder", "r7a-epoxide-base", "r7b-epoxide-acid",
           "r8-cyanohydrin", "c1-butane", "c2-chair-flip", "s1-bromobutane", "s2-butanol", "s3-alanine", "s4-lactic-acid",
           "s5-glyceraldehyde", "s6-dibromobutane", "s7-tartaric-acid", "s8-dimethylcyclohexane", "s9-butene",
           "r3b-e2-z", "r6b-diels-alder-exo", "r9-claisen", "r9b-cope", "r10-electrocyclic",
           "r1b-menshutkin", "r6c-diels-alder-butadiene", "r11-dipolar-cycloaddition", "r10b-hexatriene",
           "r9c-hydrogen-shift", "r6d-hetero-diels-alder", "r3c-e2-tertiary", "r9d-ene", "r2b-hydride-shift",
           "r3d-e2-zaitsev", "r3e-e2-hofmann", "r5b-hydroboration-propene", "r1c-sn2-ring", "r1d-williamson",
           "r6e-diels-alder-para", "r6f-diels-alder-meta", "r10c-electrocyclic-trans", "r11b-azide-alkyne",
           "r11d-azide-propyne", "r10d-nazarov", "r2c-e1", "r1e-epoxide-closure", "r8b-aldol",
           "r3g-cope-elimination", "r1g-finkelstein", "r9e-anionic-oxy-cope", "r11f-nitrone",
           "r6h-diels-alder-furan-endo", "r6i-diels-alder-furan-exo", "r1h-sn2-vs-e2", "r3h-e2-vs-sn2", "r1i-sn2-ethyl",
           "r1j-sn2-neopentyl", "r11g-nitrile-oxide",
           "r9i-cope-racemic", "r6k-da-alkyne", "r1m-sn2-azide", "r1n-sn2-thiolate", "r1p-sn2-phosphine",
           "r1q-sn2-chloroethane", "r8c-decarboxylation", "r8d-enolization", "r3i-hofmann-elimination",
           "r3j-ammonium-zaitsev", "r3k-ammonium-hofmann", "r1s-thf-closure", "r9j-17-hydrogen-shift",
           "r1t-thp-closure", "r6m-da-acrylonitrile", "r10f-8pi", "r9l-carbonyl-ene",
           "r9m-meisenheimer", "c1b-ethane", "c1c-amide", "c1d-biphenyl",
           "c1e-dimethylbiphenyl", "r1w-enolate-c-alkylation", "r1x-enolate-o-alkylation",
           "r1y-episulfonium", "r1z-aziridinium", "c1g-butadiene", "c1h-ester", "r3o-sulfoxide-elimination",
           "r1aa-oxetane-closure", "r6n-imda", "r1ae-pyrrolidinium", "r6p-cyclopentadiene-ethylene",
           "r6q-cyclohexadiene-ethylene", "r6s-dimethylbutadiene", "r6t-furan-ethylene", "r6v-oxa-diels-alder",
           "r6w-benzoquinone", "r6x-butadiene-maleic", "r11i-diazomethane-acetylene", "r5e-hydroboration-propyne",
           "r7c-epoxide-ammonia", "c1j-dmf", "r1ah-thiirane-closure",
           "c1k-dichloroethane", "r11j-azide-ethylene"] + [f"v-{kind}-{k:02d}" for kind in ("rs", "nm") for k in range(1, 21)]  # orgoxr variants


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


def test_two_bonds_between_the_fragments_make_one_line_between_their_midpoints():
    # two ethylenes stacked 3 Å apart, as in a [2+2]: one comes off the other along the line between the
    # midpoints of the two pairs of forming atoms; with nothing else on either, nothing more is held
    mol = Chem.MolFromSmiles("[CH2:1]=[CH2:2].[CH2:3]=[CH2:4]")
    frame = np.array([[0, 0, 3.0], [1.34, 0, 3.0], [0, 0, 0], [1.34, 0, 0]])
    (line,) = segments.lines(mol, {1: 0, 2: 1, 3: 2, 4: 3}, {frozenset({0, 1}), frozenset({2, 3})}, [(0, 2), (1, 3)],
                             frame)
    assert (line.moving, line.fixed, line.fragment, line.hold) == ((0, 1), (2, 3), [0, 1], ())
    assert np.allclose(segments.point(frame, line.moving) - segments.point(frame, line.fixed), [0, 0, 3.0])
    assert line.held == (2, 3, 0, 1)


def test_three_bonds_to_one_molecule_are_not_supported():
    mol = Chem.MolFromSmiles("[CH:1]1=[CH:2][CH2:3]1.[CH2:4]=[CH:5][CH3:6]")
    with pytest.raises(ValueError, match="3 reacting bonds"):
        segments.lines(mol, {n: n - 1 for n in range(1, 7)}, set(), [(0, 3), (1, 4), (2, 5)], np.eye(6, 3))


def test_diels_alder_line_holds_both_pairs_and_one_atom_on_each_side():
    defn, row, numbered, graphs, first, _ = _committed(DA, FIXTURES / "r6-diels-alder")
    forming = [tuple(sorted(row[n] for n in pair)) for pair in defn.steps[0].forming]
    number = {i: n for n, i in row.items()}
    (line,) = segments.lines(numbered["I0"], row, graphs["I0"], forming, first)
    # the dienophile (C4H2O3, nine atoms) comes off the diene (C5H6, eleven) along the C1,C4 -> C6,C7 line
    assert ([number[k] for k in line.fixed], [number[k] for k in line.moving]) == ([1, 4], [6, 7])
    assert sorted(number[k] for k in line.fragment) == [6, 7, 8, 9, 10, 11, 12, 19, 20]
    diene, dienophile = (number[k] for k in line.hold)
    assert diene in (2, 3, 5) and dienophile in (8, 11)  # heavy neighbours, which keep each molecule from turning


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


def test_distance_cross_check_leaves_a_pi_complex_to_the_wiberg_order():
    # B over a C=C at 1.96 A (1.23 x their radii sum) with Wiberg 0.34, as in BH3's pi complex: no sigma bond yet
    numbers = [6, 5]
    orders = np.array([[0, 0.34], [0.34, 0]])
    assert bonds.mismatch(set(), orders, numbers, np.array([[0, 0, 0], [1.96, 0, 0]])) == []
    assert bonds.mismatch(set(), orders, numbers, np.array([[0, 0, 0], [1.75, 0, 0]])) == [
        "distance graph has extra bonds [[0, 1]]"]  # 1.09 x: bonded, whatever the Wiberg order
    bonded = {frozenset({0, 1})}
    assert "distance graph lacks bonds [[0, 1]]" in bonds.mismatch(bonded, orders * 3, numbers, np.array([[0, 0, 0], [2.2, 0, 0]]))


def test_a_named_dihedral_no_embedding_reaches_is_turned_to_rigidly():
    pytest.importorskip("tblite")  # conformers imports the xTB calculator
    from orgoxr.paths import conformers

    positions = np.array([[1.0, 1.0, 0], [0, 0, 0], [1.5, 0, 0], [2.5, 1.0, 0], [2.5, 2.0, 0.0]])  # a 0 deg chain
    graph = {frozenset(pair) for pair in ((0, 1), (1, 2), (2, 3), (3, 4))}
    turned = conformers._turned(positions, graph, (0, 1, 2, 3), 180.0)
    assert abs(abs(conformers.dihedral(turned, 0, 1, 2, 3)) - 180.0) < 1e-6
    assert np.allclose(turned[:3], positions[:3])  # a and b's side stay put; c's side turns
    assert np.isclose(np.linalg.norm(turned[4] - turned[3]), 1.0)  # rigidly
    ring = graph | {frozenset((0, 3))}
    assert np.array_equal(conformers._turned(positions, ring, (0, 1, 2, 3), 180.0), positions)  # b-c in a ring


def test_a_wiberg_order_across_a_dipole_is_no_bond():
    # an azide N=N=N bent at 2.30 A between its ends, with Wiberg 0.66 across the centre, as GFN2 gives it
    numbers = [7, 7, 7]
    positions = np.array([[0, 0, 0], [1.15, 0.25, 0], [2.30, 0, 0]])  # bonds 1.18 A, ends 2.30 A apart
    orders = np.array([[0, 1.3, 0.66], [1.3, 0, 2.0], [0.66, 2.0, 0]])
    chain = {frozenset({0, 1}), frozenset({1, 2})}
    assert bonds.mismatch(chain, orders, numbers, positions) == []
    # the same order between two atoms with no common neighbour is still a bond the graph lacks
    assert bonds.mismatch({frozenset({0, 1})}, orders, numbers, positions) == ["Wiberg graph has extra bonds [[0, 2], [1, 2]]",
                                                                               "distance graph has extra bonds [[1, 2]]"]


def test_check_holds_a_plain_bool():
    assert gates.Check("numpy", np.bool_(True), "").passed is True


def test_a_molecule_that_takes_no_part_stays_with_the_rest():
    # R8 step 1: the cyanide comes off the aldehyde along C2-C4; the water on the carbonyl O takes no part and stays
    defn = definitions.load(R8)
    row = {n: i for i, (n, _) in enumerate(definitions.atom_order(defn))}
    number = {i: n for n, i in row.items()}
    mol = definitions.numbered(defn, "I0")
    graph = {frozenset(row[n] for n in pair) for pair in structures.bonds(mol)}
    first = package.read(FIXTURES / "r8-cyanohydrin").arrays["s1"]["positions"][0].astype(float)
    forming = [tuple(sorted(row[n] for n in pair)) for pair in defn.steps[0].forming]
    (line,) = segments.lines(mol, row, graph, forming, first)
    assert (number[line.fixed], number[line.moving], sorted(number[k] for k in line.fragment)) == (2, 4, [4, 5])


def test_a_scan_step_has_no_ts_and_starts_where_the_last_step_ended():
    stored = package.read(FIXTURES / "r8-cyanohydrin")
    first, second = stored.manifest["steps"]
    assert (first["kind"], first["ts_frame"], first["qualitative"]) == ("scan", None, True)
    assert np.array_equal(stored.arrays["s2"]["positions"][0], stored.arrays["s1"]["positions"][-1])
    positions = stored.arrays["s1"]["positions"].astype(float)
    row = {atom["map"]: i for i, atom in enumerate(stored.manifest["atoms"])}
    approach = positions[:, row[4]] - positions[:, row[2]]  # the cyanide C, along one line from 6.5 A to the bond
    assert np.linalg.norm(approach[0]) == pytest.approx(6.5, abs=1e-3)
    assert np.allclose(np.cross(approach, approach[-1]), 0.0, atol=1e-3)


def test_sn1_ionizes_along_the_c_br_line_and_holds_the_cation_before_the_water_comes_in():
    stored = package.read(FIXTURES / "r2-sn1")
    steps = stored.manifest["steps"]
    assert [step["kind"] for step in steps] == ["scan", "scan", "scan"]
    row = {atom["map"]: i for i, atom in enumerate(stored.manifest["atoms"])}
    first = stored.arrays["s1"]["positions"].astype(float)
    leaving = first[:, row[5]] - first[:, row[1]]  # the bromide, along one line from the C-Br bond out to 6.5 A
    assert np.linalg.norm(leaving[-1]) == pytest.approx(6.5, abs=1e-3)
    assert np.allclose(np.cross(leaving, leaving[-1]), 0.0, atol=1e-3)
    bonds_out = [first[-1][row[n]] - first[-1][row[1]] for n in (2, 3, 4)]  # C1 to its three carbons
    unit = [v / np.linalg.norm(v) for v in bonds_out]
    angles = sum(np.degrees(np.arccos(unit[a] @ unit[b])) for a, b in ((0, 1), (1, 2), (0, 2)))
    assert angles > 355  # the cation is flat (360 degrees; 328.5 tetrahedral), as it waits for the water
    energy = np.concatenate([stored.arrays[step["id"]]["energy"] for step in steps])
    assert energy.argmax() < 3 * 150 // 2  # the climb is the ionization (the rate-determining step); no spike later


def test_epoxide_opens_at_its_ch2_and_step_1_ends_where_the_irc_still_has_the_alkoxide():
    stored = package.read(FIXTURES / "r7a-epoxide-base")
    first, second = stored.manifest["steps"]
    assert [first["kind"], second["kind"]] == ["irc", "scan"]
    row = {atom["map"]: i for i, atom in enumerate(stored.manifest["atoms"])}

    def length(frame, a, b):
        return float(np.linalg.norm(frame[row[a]] - frame[row[b]]))

    alkoxide = stored.arrays["s1"]["positions"][-1].astype(float)
    assert length(alkoxide, 6, 3) < 1.5 < 2.3 < length(alkoxide, 6, 2)  # methoxide on the CH2, not the quaternary C2
    assert length(alkoxide, 3, 1) > 2.2 and length(alkoxide, 1, 2) < 1.5  # the ring opened at C3; O1 stays on C2
    # The IRC ran on: the proton is moving to the alkoxide, still on the methanol where step 1 ends.
    assert length(alkoxide, 8, 10) < length(alkoxide, 1, 10) < 1.5
    end = stored.arrays["s2"]["positions"][-1].astype(float)
    assert length(end, 1, 10) < 1.1 < length(end, 8, 10)
    assert int(np.argmax(stored.arrays["s1"]["energy"])) == first["ts_frame"]


def test_acid_opens_the_protonated_epoxide_at_its_tertiary_carbon_through_a_loose_ts():
    stored = package.read(FIXTURES / "r7b-epoxide-acid")
    steps = stored.manifest["steps"]
    assert [step["kind"] for step in steps] == ["scan", "irc", "scan"]
    row = {atom["map"]: i for i, atom in enumerate(stored.manifest["atoms"])}

    def length(frame, a, b):
        return float(np.linalg.norm(frame[row[a]] - frame[row[b]]))

    opening = stored.arrays["s2"]["positions"].astype(float)
    ts = opening[steps[1]["ts_frame"]]
    assert length(ts, 2, 1) > 1.8 and length(ts, 9, 2) > 2.2  # loose: C2-O1 mostly broken, the methanol still far
    end = opening[-1]
    assert length(end, 9, 2) < 1.6 < 2.2 < length(end, 9, 3)  # methanol on C2, the tertiary carbon, not on the CH2
    assert length(end, 2, 1) > 2.2 and length(end, 3, 1) < 1.5  # the ring opened at C2; O1 stays on C3
    # the irc step starts on the scan's last frame, joined to its IRC by an interpolated bridge
    assert steps[1]["segments"][0]["interpolated"] and not steps[1]["segments"][-1]["interpolated"]
    assert np.array_equal(opening[0], stored.arrays["s1"]["positions"][-1].astype(float))
    assert int(np.argmax(stored.arrays["s2"]["energy"])) == steps[1]["ts_frame"]


def _dihedral(frame: np.ndarray, quad) -> float:
    b0, b1, b2 = frame[quad[0]] - frame[quad[1]], frame[quad[2]] - frame[quad[1]], frame[quad[3]] - frame[quad[2]]
    axis = b1 / np.linalg.norm(b1)
    v, w = b0 - (b0 @ axis) * axis, b2 - (b2 @ axis) * axis
    return float(np.degrees(np.arctan2(np.cross(axis, v) @ w, v @ w)))


def test_butane_turns_a_full_turn_through_its_eclipsed_transition_states():
    stored = package.read(FIXTURES / "c1-butane")
    steps = stored.manifest["steps"]
    assert [(step["kind"], step["dihedral"]) for step in steps] == [("irc", [0, 1, 2, 3])] * 3
    energy = {step["id"]: stored.arrays[step["id"]]["energy"].astype(float) for step in steps}
    frames = {step["id"]: stored.arrays[step["id"]]["positions"].astype(float) for step in steps}
    turned = [[_dihedral(frames[step["id"]][k], step["dihedral"]) for k in (0, step["ts_frame"], -1)] for step in steps]
    expected = [[180, 120, 67], [67, 0, -67], [-67, -120, 180]]  # anti, H/CH3 eclipsed, gauche, syn, gauche, anti
    assert all(abs((got - want + 180) % 360 - 180) < 3 for row, want_row in zip(turned, expected)
               for got, want in zip(row, want_row)), turned
    gauche, syn = energy["s1"][-1], energy["s2"][steps[1]["ts_frame"]]
    assert 0.3 < gauche < 1.0 and abs(energy["s3"][-1]) < 0.01  # back to the anti energy
    assert max(e.max() for e in energy.values()) == syn > energy["s1"].max()  # syn is the highest point of the turn
    for step in steps:
        assert int(np.argmax(energy[step["id"]])) == step["ts_frame"]
    near = frames["s1"][:, [0, 1]]  # C1 and C2 stay still: in the Newman view along C2→C3 only the far side turns
    assert np.abs(near - near[0]).max() < 0.05


def test_chair_flip_passes_two_half_chairs_and_a_twist_boat():
    stored = package.read(FIXTURES / "c2-chair-flip")
    steps = stored.manifest["steps"]
    assert [(step["kind"], step["dihedral"]) for step in steps] == [("irc", [5, 0, 1, 2]), ("irc", [2, 3, 4, 5])]
    first, second = (stored.arrays[step["id"]] for step in steps)
    methyl = [_dihedral(f["positions"][k].astype(float), [6, 0, 1, 2]) for f, k in ((first, 0), (second, -1))]
    assert abs(methyl[0]) < 90 and abs(methyl[1]) > 150  # axial at the start, equatorial at the end
    boat, last = float(first["energy"][-1]), float(second["energy"][-1])
    tops = [float(first["energy"][steps[0]["ts_frame"]]), float(second["energy"][steps[1]["ts_frame"]])]
    assert 9 < tops[0] < 11 and 9 < tops[1] < 11  # the half-chairs, about 10 kcal/mol above the axial chair
    assert 3 < boat < 5 and -2.5 < last < -1  # the twist-boat; the equatorial chair below the axial one
    turned = [_dihedral(f["positions"][step["ts_frame"]].astype(float), step["dihedral"]) for f, step in zip((first, second), steps)]
    assert all(abs(value) < 20 for value in turned)  # each half-chair has its turning dihedral near zero


def test_a_chiral_pair_stands_as_mirror_images_beside_the_meso_form():
    stored = package.read(FIXTURES / "s6-dibromobutane")
    steps = stored.manifest["steps"]
    assert [(step["kind"], step["from"], step["to"], step["frames"]["count"]) for step in steps] == [
        ("static", "I0", "I0", 1), ("static", "I1", "I1", 1), ("static", "I2", "I2", 1)]
    rr, ss, meso = (stored.arrays[step["id"]]["positions"][0].astype(float) for step in steps)
    (mirror,) = stored.manifest["stereo"]["mirrors"]
    assert mirror["between"] == ["I0", "I1"]
    assert np.abs(ss - (rr * [-1.0, 1.0, 1.0] + [2 * mirror["x"], 0.0, 0.0])).max() < 1e-3  # (2S,3S) is (2R,3R)'s mirror image
    assert rr[:, 0].max() < mirror["x"] < ss[:, 0].min() < ss[:, 0].max() < meso[:, 0].min()  # one row, the mirror between
    energy = [float(stored.arrays[step["id"]]["energy"][0]) for step in steps]
    assert energy[0] == 0.0 and abs(energy[1]) < 1e-3  # enantiomers have the same energy
    defn = definitions.load(ROOT / "content" / "reactions" / "s6-dibromobutane.yaml")
    for key, frame in zip(("I0", "I1", "I2"), (rr, ss, meso)):  # the labels read from 3D are the definition's
        assert structures.cip_labels_from_3d(definitions.numbered(defn, key), frame) == defn.intermediates[key].expected_cip
    assert stored.manifest["stereo"]["chiral"] == {"I0": True, "I1": True, "I2": False}
    assert stored.manifest["steps"][0]["view"]["quaternion"] == [0.0, 0.0, 0.0, 1.0]  # laid out in the view frame


def test_the_other_anti_periplanar_conformer_gives_the_z_alkene_and_exo_gives_the_exo_adduct():
    stored = package.read(FIXTURES / "r3b-e2-z")
    row = {atom["map"]: i for i, atom in enumerate(stored.manifest["atoms"])}
    step = stored.manifest["steps"][0]
    frames = stored.arrays["s1"]["positions"].astype(float)
    ts = frames[step["ts_frame"]]
    assert abs(_dihedral(ts, [row[6], row[3], row[2], row[5]])) > 150  # H6 and Br anti at the TS
    assert abs(_dihedral(frames[-1], [row[n] for n in (1, 2, 3, 4)])) < 20  # the methyls cis: Z-but-2-ene
    stored = package.read(FIXTURES / "r6b-diels-alder-exo")
    defn = definitions.load(ROOT / "content" / "reactions" / "r6b-diels-alder-exo.yaml")
    end = stored.arrays["s1"]["positions"][-1].astype(float)
    assert structures.cip_labels_from_3d(definitions.numbered(defn, "I1"), end) == {1: "R", 4: "S", 6: "R", 7: "S"}


def test_sigmatropic_shifts_pass_a_chair_and_the_ring_opening_turns_its_ends_one_way():
    for name in ("r9-claisen", "r9b-cope"):
        stored = package.read(FIXTURES / name)
        step = stored.manifest["steps"][0]
        row = {atom["map"]: i for i, atom in enumerate(stored.manifest["atoms"])}
        ts = stored.arrays["s1"]["positions"][step["ts_frame"]].astype(float)
        ring = [row[n] for n in range(1, 7)]
        signs = [np.sign(_dihedral(ts, [ring[(k + i) % 6] for i in range(4)])) for k in range(6)]
        assert all(a != b for a, b in zip(signs, signs[1:] + signs[:1])), name  # signs alternate: a chair
    # cis-3,4-dimethylcyclobutene: the methyls end one E and one Z, as a conrotatory opening gives
    stored = package.read(FIXTURES / "r10-electrocyclic")
    defn = definitions.load(ROOT / "content" / "reactions" / "r10-electrocyclic.yaml")
    end = stored.arrays["s1"]["positions"][-1].astype(float)
    assert sorted(structures.bond_labels_from_3d(definitions.numbered(defn, "I1"), end).values()) == ["E", "Z"]
    stored = package.read(FIXTURES / "r10c-electrocyclic-trans")  # the trans ring opens to E,E
    defn = definitions.load(ROOT / "content" / "reactions" / "r10c-electrocyclic-trans.yaml")
    end = stored.arrays["s1"]["positions"][-1].astype(float)
    assert sorted(structures.bond_labels_from_3d(definitions.numbered(defn, "I1"), end).values()) == ["E", "E"]


def test_a_ring_opening_is_judged_by_how_fast_its_bond_breaks_along_the_mode():
    pytest.importorskip("sella")
    from orgoxr.paths import ts  # needs the compute environment

    opening = ts.ModeCheck([-603.0], 0.30, True, True, {(2, 3): -0.424}, electrocyclic=True)
    assert opening.passed  # the mode turns the ends: low overlap, but the bond breaks along it
    assert not ts.ModeCheck([-603.0], 0.30, True, True, {(2, 3): -0.424}).passed  # otherwise, overlap rules
    assert not ts.ModeCheck([-603.0], 0.30, True, True, {(2, 3): -0.1}, electrocyclic=True).passed


def test_butadiene_is_turned_s_cis_and_both_cycloadditions_close_their_rings_together():
    stored = package.read(FIXTURES / "r6c-diels-alder-butadiene")
    row = {atom["map"]: i for i, atom in enumerate(stored.manifest["atoms"])}
    frames = stored.arrays["s1"]["positions"].astype(float)
    assert abs(_dihedral(frames[0], [row[n] for n in (1, 2, 3, 4)])) < 45  # s-cis, as the definition names it
    ts = frames[stored.manifest["steps"][0]["ts_frame"]]
    length = lambda frame, a, b: float(np.linalg.norm(frame[row[a]] - frame[row[b]]))
    assert abs(length(ts, 1, 5) - length(ts, 4, 6)) < 0.05  # synchronous
    stored = package.read(FIXTURES / "r11-dipolar-cycloaddition")
    row = {atom["map"]: i for i, atom in enumerate(stored.manifest["atoms"])}
    end = stored.arrays["s1"]["positions"][-1].astype(float)
    assert length(end, 1, 4) < 1.65 and length(end, 3, 5) < 1.6  # the five-membered ring closed


def test_the_six_electron_closure_is_disrotatory_and_the_hydrogen_shifts_across_one_face():
    stored = package.read(FIXTURES / "r10b-hexatriene")
    defn = definitions.load(ROOT / "content" / "reactions" / "r10b-hexatriene.yaml")
    end = stored.arrays["s1"]["positions"][-1].astype(float)
    assert structures.cip_labels_from_3d(definitions.numbered(defn, "I1"), end) == {1: "S", 6: "R"}  # cis: meso
    stored = package.read(FIXTURES / "r9c-hydrogen-shift")
    row = {atom["map"]: i for i, atom in enumerate(stored.manifest["atoms"])}
    frames = stored.arrays["s1"]["positions"].astype(float)
    ring = frames[:, [row[n] for n in (1, 2, 3, 4, 5)]]
    normal = np.linalg.svd(ring[0] - ring[0].mean(axis=0))[2][-1]
    side = (frames[:, row[7]] - ring.mean(axis=1)) @ normal
    assert np.all(side > 0) or np.all(side < 0)  # H7 stays over one face of the ring: suprafacial


@pytest.mark.parametrize("name, bonded, apart", [
    ("r6d-hetero-diels-alder", [(1, 5), (4, 6)], []),  # the pyran ring closes on C and O
    ("r3c-e2-tertiary", [(7, 6)], [(4, 6), (2, 5)]),  # ethanol formed, the C-H and C-Br bonds gone
    ("r9d-ene", [(1, 6), (7, 5)], [(3, 5)]),  # the allylic hydrogen ends on the oxygen
    ("r2b-hydride-shift", [(2, 6)], [(3, 6)]),  # the hydride on the former cation centre
    ("r3d-e2-zaitsev", [(8, 7)], [(3, 7), (2, 6)]),  # the hydrogen from the CH2: the more substituted alkene
    ("r3e-e2-hofmann", [(8, 7)], [(1, 7), (2, 6)]),  # the hydrogen from the methyl: the less substituted one
    ("r5b-hydroboration-propene", [(1, 5), (2, 6)], [(5, 6)]),  # boron on the CH2 end: anti-Markovnikov
    ("r1c-sn2-ring", [(9, 1)], [(1, 7)]),  # hydroxide on C1, bromide gone (gate 3 checks the inversion)
    ("r1d-williamson", [(1, 2)], [(2, 4)]),  # the ether formed
    ("r6e-diels-alder-para", [(1, 7), (4, 8)], [(1, 8), (4, 7)]),  # methoxy and nitrile 1,4 on the ring
    ("r6f-diels-alder-meta", [(1, 8), (4, 7)], [(1, 7), (4, 8)]),  # and 1,3
    ("r11b-azide-alkyne", [(2, 5), (4, 6)], [(2, 6), (4, 5)]),  # the triazole closed
    ("r11d-azide-propyne", [(2, 5), (4, 6)], [(2, 6), (4, 5)]),  # the 1,4 orientation: N2 on the CH end
    ("r10d-nazarov", [(1, 5)], [(1, 4)]),  # the five-membered ring closed (gate 3 reads it trans)
    ("r2c-e1", [(6, 7)], [(1, 5)]),  # the proton on the water (still over the alkene, 1.73 A), the bromide gone
    ("r1e-epoxide-closure", [(3, 2)], [(2, 4)]),  # the three-membered ring closed, the bromide gone
    ("r8b-aldol", [(1, 4)], [(1, 5)]),  # the new C-C bond
    ("r3g-cope-elimination", [(6, 9)], [(1, 9), (2, 3)]),  # syn: the oxide's own oxygen takes the hydrogen
    ("r1g-finkelstein", [], [(1, 2)]),  # bromide off (C-I, 2.1 A, is past this test's 1.7 A for a bond)
    ("r9e-anionic-oxy-cope", [(1, 6)], [(3, 4)]),  # the [3,3] shift: C1-C6 formed, C3-C4 broken
    ("r11f-nitrone", [(1, 4), (3, 5)], [(1, 5), (3, 4)]),  # the isoxazolidine closed
    ("r6h-diels-alder-furan-endo", [(1, 6), (4, 7)], [(1, 7), (4, 6)]),  # the oxanorbornene closed (gate 3: endo)
    ("r6i-diels-alder-furan-exo", [(1, 6), (4, 7)], [(1, 7), (4, 6)]),  # and exo
    ("r1h-sn2-vs-e2", [(7, 2)], [(2, 5)]),  # substitution: the ether
    ("r3h-e2-vs-sn2", [(7, 6)], [(1, 6), (2, 5)]),  # elimination: the base took H6, the bromide left
    ("r1i-sn2-ethyl", [(4, 2)], [(2, 3)]),
    ("r1j-sn2-neopentyl", [(7, 5)], [(5, 6)]),
    ("r11g-nitrile-oxide", [(1, 4), (3, 5)], [(1, 5), (3, 4)]),  # the isoxazoline closed
    ("r9i-cope-racemic", [(1, 6)], [(3, 4)]),  # gate 3 reads E,E
    ("r6k-da-alkyne", [(1, 5), (4, 6)], [(1, 6), (4, 5)]),  # the six-membered ring closed
    ("r1m-sn2-azide", [(3, 1)], [(1, 2)]),
    ("r1n-sn2-thiolate", [], [(1, 2)]),  # bromide off (C-S, 1.8 A, is past this test's 1.7 A for a bond)
    ("r1p-sn2-phosphine", [], [(1, 2)]),  # bromide off (C-P, 1.8 A, likewise)
    ("r1q-sn2-chloroethane", [(4, 2)], [(2, 3)]),
    ("r8c-decarboxylation", [(3, 8)], [(7, 8), (4, 5)]),  # the enol's O-H formed, CO2 gone
    ("r8d-enolization", [(4, 6), (3, 7)], [(1, 6)]),  # both protons moved (H7 still H-bonded to the water, 1.89 A)
    ("r3i-hofmann-elimination", [(8, 6)], [(1, 6), (2, 3)]),  # the base took H6, trimethylamine left
    ("r3j-ammonium-zaitsev", [(8, 7)], [(3, 7), (2, 6)]),  # H7 from C3: the more substituted alkene
    ("r3k-ammonium-hofmann", [(8, 7)], [(1, 7), (2, 6)]),  # H7 from the methyl: the less substituted one
    ("r1s-thf-closure", [(5, 4)], [(4, 6)]),  # the five-membered ring closed, the bromide gone
    ("r9j-17-hydrogen-shift", [(1, 8)], [(7, 8)]),  # H8 moved end to end
    ("r1t-thp-closure", [(6, 5)], [(5, 7)]),  # the six-membered ring closed, the bromide gone
    ("r6m-da-acrylonitrile", [(1, 7), (4, 8)], [(1, 8), (4, 7)]),
    ("r10f-8pi", [(1, 8)], []),  # the eight-membered ring closed (gate 3 reads the methyls trans)
    ("r9l-carbonyl-ene", [(3, 6), (7, 5)], [(1, 5)]),  # C-C formed, H5 moved to the oxygen
    ("r9m-meisenheimer", [(1, 7)], [(3, 4)]),  # O7-C1 formed, N4-C3 broken
    ("r1w-enolate-c-alkylation", [(1, 4)], [(3, 4)]),  # the methyl on carbon
    ("r1x-enolate-o-alkylation", [(3, 4)], [(1, 4)]),  # the methyl on oxygen
    ("r1y-episulfonium", [], [(2, 1)]),  # the chloride gone (S-C, 1.8 A, is past this test's 1.7 A)
    ("r1z-aziridinium", [(4, 2)], [(2, 1)]),  # the three-membered ring closed, the chloride gone
    ("r1aa-oxetane-closure", [(5, 3)], [(3, 6)]),  # the four-membered ring closed, the bromide gone
    ("r6n-imda", [(1, 9), (4, 8)], [(1, 8), (4, 9)]),  # both rings closed (gate 3 reads the fusion trans)
    ("r1ae-pyrrolidinium", [(5, 4)], [(4, 6)]),  # the five-membered ring closed, the bromide gone
    ("r6p-cyclopentadiene-ethylene", [(1, 6), (4, 7)], [(1, 7), (4, 6)]),  # norbornene
    ("r6q-cyclohexadiene-ethylene", [(1, 7), (4, 8)], [(1, 8), (4, 7)]),  # bicyclo[2.2.2]octene
    ("r6s-dimethylbutadiene", [(1, 5), (4, 6)], [(1, 6), (4, 5)]),
    ("r6t-furan-ethylene", [(1, 6), (4, 7)], [(1, 7), (4, 6)]),  # the oxanorbornene
    ("r6v-oxa-diels-alder", [(1, 5), (4, 6)], [(1, 6), (4, 5)]),  # the dihydropyran: O1-C5 and C4-C6
    ("r6w-benzoquinone", [(1, 5), (4, 6)], [(1, 6), (4, 5)]),  # cis-fused (gate 3)
    ("r6x-butadiene-maleic", [(1, 5), (4, 6)], [(1, 6), (4, 5)]),  # the anhydride cis on the new ring
    ("r11i-diazomethane-acetylene", [(1, 4), (3, 5)], [(1, 5), (3, 4)]),  # the 3H-pyrazole
    ("r5e-hydroboration-propyne", [(2, 6), (1, 5)], [(5, 6)]),  # boron on C1, H6 moved from boron to C2
    ("r7c-epoxide-ammonia", [(4, 1)], [(1, 3)]),  # the ring opened at C1
    ("r11j-azide-ethylene", [(2, 5), (4, 6)], [(2, 6), (4, 5)]),  # the triazoline closed
    ("r1ah-thiirane-closure", [], [(2, 4)]),  # the bromide gone (C-S, 1.8 A, is past this test's 1.7 A)
    ("r3o-sulfoxide-elimination", [(5, 7)], [(2, 3)]),  # syn: the oxide's oxygen took H7 (1.96 A from C1 still), C-S broken
])
def test_the_bonds_end_where_the_definitions_say(name, bonded, apart):
    stored = package.read(FIXTURES / name)
    row = {atom["map"]: i for i, atom in enumerate(stored.manifest["atoms"])}
    end = stored.arrays[stored.manifest["steps"][-1]["id"]]["positions"][-1].astype(float)
    length = lambda a, b: float(np.linalg.norm(end[row[a]] - end[row[b]]))
    assert all(length(a, b) < 1.7 for a, b in bonded) and all(length(a, b) > 2.0 for a, b in apart)


def test_ts_region_shrinks_to_a_quarter_of_a_small_barrier():
    small = np.array([0.0, 0.5, 0.9, 1.0, 0.9, 0.5, -5.0])  # a barrier of 1 kcal/mol, as Diels–Alder at GFN2-xTB
    assert gates.ts_region(small, 3) == (2, 4)  # within 0.25 kcal/mol; within 1, it would start on the first frame
    tall = np.array([0.0, 3.0, 5.4, 6.0, 5.4, 3.0, -30.0])
    assert gates.ts_region(tall, 3) == (2, 4)  # within 1 kcal/mol of a 6 kcal/mol barrier


def test_windows_gate_wants_every_arrow_to_grow_through_the_ts_region():
    k = np.arange(11)
    energy = -0.5 * (k - 5.0) ** 2  # the TS at frame 5; the region is frames 4-6
    orders = np.stack([k / 10, np.clip(k / 2, 0.0, 1.0)], axis=1)  # the second bond is done by frame 2
    assert gates.windows(orders, [0], energy, 5).passed
    late = gates.windows(orders, [0, 1], energy, 5)
    assert not late.passed and late.detail.endswith("arrows [2] miss it")
    assert gates.windows(orders, [], energy, None).passed


@pytest.mark.parametrize("name", LESSONS)
def test_committed_arrows_grow_through_the_ts(name):
    stored = package.read(FIXTURES / name)
    step = stored.manifest["steps"][0]
    arrays = stored.arrays[step["id"]]
    check = gates.windows(arrays["bond_orders"], [arrow["anchor_bond"] for arrow in step["arrows"]], arrays.get("energy"),
                          step["ts_frame"])
    assert check.passed, check.detail


def test_transition_state_gate_shows_how_each_bond_moves_along_the_mode():
    check = gates.transition_state([-238.1], 0.798, True, {"1-6": 0.793, "4-7": 0.802})
    assert check.passed and check.detail == "imaginary -238.1 cm-1, overlap 0.798; along the mode 1-6 +0.793, 4-7 +0.802"


def test_the_bromine_lesson_is_schematic_and_says_so():
    defn = definitions.load(BR2)
    row = {n: i for i, (n, _) in enumerate(definitions.atom_order(defn))}
    stored = package.read(FIXTURES / "r4-br2-addition")
    for step in stored.manifest["steps"]:
        assert step["kind"] == "summary" and step["qualitative"] and step["ts_frame"] is None
        assert "energy" not in step["frames"], "a summary step has no energies"
        assert all(segment["interpolated"] for segment in step["segments"])
    first, second = (stored.arrays[key]["positions"].astype(float) for key in ("s1", "s2"))
    c1, c2, bridge, bromide = (row[n] for n in (1, 2, 6, 7))

    def length(frame, i, j):
        return float(np.linalg.norm(frame[i] - frame[j]))

    # Br2 end-on over the double bond, as GFN2-xTB has it; then the bromonium with both C-Br held at 2.13 A
    assert length(first[0], c1, bridge) == pytest.approx(length(first[0], c2, bridge), abs=0.02) == pytest.approx(3.01, abs=0.05)
    assert [length(first[-1], c, bridge) for c in (c1, c2)] == pytest.approx([2.13, 2.13], abs=1e-3)
    assert np.allclose(first[-1], second[0], atol=1e-4)
    # the bromide swings round to the far side of C1, in line with the bond it breaks, before anything changes
    path = next(s for s in stored.manifest["steps"][1]["segments"] if s["kind"] == "path")["start"]
    a, b = second[path][bromide] - second[path][c1], second[path][bridge] - second[path][c1]
    assert np.degrees(np.arccos(a @ b / np.linalg.norm(a) / np.linalg.norm(b))) > 179.0
    still = [k for k in range(len(row)) if k != bromide]
    assert np.allclose(second[:path + 1, still], second[0, still], atol=1e-5)
    # and the two bromines end on opposite faces: trans
    ring = [row[n] for n in (1, 2, 3, 4, 5)]
    normal = np.linalg.svd(second[-1][ring] - second[-1][ring].mean(axis=0))[2][-1]
    assert ((second[-1][bromide] - second[-1][c1]) @ normal) * ((second[-1][bridge] - second[-1][c2]) @ normal) < 0


def test_the_schematic_motion_keeps_held_lengths_goes_round_and_blends_lewis_orders():
    from orgoxr.paths import schematic

    # two carbons and a bromine over them, with another on top: the bromines move, the carbons do not
    numbers = [6, 6, 35, 35]
    start = np.array([[-0.7, 0.0, 0.0], [0.7, 0.0, 0.0], [0.0, 0.0, 2.9], [0.0, 0.0, 5.2]])
    tied = schematic.tied(start, numbers, [(0, 2), (1, 2), (2, 3)], [2.13, 2.13, 3.5])
    assert np.allclose(tied[:2], start[:2])
    assert [np.linalg.norm(tied[i] - tied[j]) for i, j in ((0, 2), (1, 2), (2, 3))] == pytest.approx([2.13, 2.13, 3.5])
    assert np.allclose(tied[2:, :2], 0.0), "the bromine comes straight down, and the bromide stays on the line"
    with pytest.raises(ValueError, match="cannot all be kept"):
        schematic.tied(start, numbers, [(0, 2), (1, 2), (0, 1)], [0.1, 0.1, 5.0])

    goal = np.array([-1.5, 0.0, -3.2])
    frames = schematic.swing(tied, 3, goal, np.zeros(3))
    moves = np.linalg.norm(np.diff(frames[:, 3], axis=0), axis=1)
    assert np.allclose(frames[-1, 3], goal) and np.allclose(frames[:, :3], tied[:3])
    assert moves.max() <= schematic.SWING_STEP + 1e-6 and moves.min() > 0.9 * moves.max()
    assert np.linalg.norm(frames[:, 3], axis=1).min() > 3.4, "round the molecule, not through it"
    with pytest.raises(ValueError, match="straight through"):
        schematic.swing(tied, 3, -tied[3], np.zeros(3))

    path = np.array([start + (tied - start) * k / 20 for k in range(21)])
    charges = (np.zeros(4), np.array([0.0, 0.0, 1.0, -1.0]))
    orders, blended = schematic.blend(path, {(0, 1): (2, 1), (0, 2): (0, 1), (2, 3): (1, 0), (1, 2): (0, 1)}, charges)
    assert orders[0, 0, 1] == 2 and orders[-1, 0, 1] == 1 and orders[-1, 2, 3] == pytest.approx(0.0)
    assert np.all(np.diff(orders[:, 0, 2]) >= 0) and np.allclose(orders, orders.transpose(0, 2, 1))
    assert np.allclose(blended[0], 0.0) and np.allclose(blended[-1], charges[1]) and np.allclose(blended.sum(axis=1), 0.0)


def test_build_refuses_steps_it_cannot_compute_yet(tmp_path):
    pytest.importorskip("tblite")
    pytest.importorskip("sella")
    from orgoxr import build

    # a summary step's approach swings a lone ion round; SN2's hydroxide is a molecule
    summary = tmp_path / "r1-summary.yaml"
    summary.write_text(SN2.read_text(encoding="utf-8").replace("kind: irc", "kind: summary"), encoding="utf-8")
    with pytest.raises(build.BuildError, match="brings in a single atom"):
        build.build(summary, tmp_path / "lesson", tmp_path / "work")
    # one that lists no bonds is a sketch, whose reagents the lesson's one atom list cannot hold
    raw = yaml.safe_load(BR2.read_text(encoding="utf-8"))
    raw["steps"][0]["hints"] = {}
    sketch = tmp_path / "r4-sketch.yaml"
    sketch.write_text(yaml.safe_dump(raw), encoding="utf-8")
    with pytest.raises(build.BuildError, match="lists no bonds"):
        build.build(sketch, tmp_path / "lesson", tmp_path / "work")
    # SN2 as a scan: the placed molecules stay apart, so the step has a barrier and needs a TS
    scan = tmp_path / "r1-scan.yaml"
    scan.write_text(SN2.read_text(encoding="utf-8").replace("kind: irc", "kind: scan"), encoding="utf-8")
    with pytest.raises(build.BuildError, match="with a barrier, make it an irc step"):
        build.build(scan, tmp_path / "lesson", tmp_path / "work")


@pytest.mark.parametrize("name", LESSONS)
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
