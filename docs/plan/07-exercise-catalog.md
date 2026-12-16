# Exercise catalog

Part of the [master plan](00-master-plan.md). It makes objective O3 ("≥30 exercise types with automatic validators") measurable.

Definition (ADR-12): an **exercise type** is a unique combination of template, topic and validator configuration, with at least one authored instance that passes its golden vectors. **Variants** are generated instances of a type.

Status: **draft v0.1**. Tolerances are starting values and will be tuned in the W7 pilots.

**Built (16 Dec 2026):** 38 types (28 of the 30 core types and 10 stretch types), with every validator of §2 but VAL-FACE: VAL-CIP, VAL-EZ, VAL-CHOICE, VAL-ORIENT, VAL-POSE, VAL-DIHEDRAL, VAL-AXEQ, VAL-APPROACH, VAL-RMSD, VAL-RANK, VAL-PROFILE and VAL-ARROW.

| Types | On |
|---|---|
| EX-S01, EX-S02, EX-S03, EX-S05 | The eight stereochemistry lessons with a stereocentre |
| EX-S04 | The three with two stereocentres (2,3-dibromobutane, tartaric acid, 1,2-dimethylcyclohexane) |
| EX-S08 | The stereochemistry lessons but 2,3-dibromobutane and but-2-ene |
| EX-C04 | Butane |
| EX-S06 | All nine stereochemistry lessons |
| EX-S07 | The five with one stereocentre |
| EX-S09 | But-2-ene |
| EX-C01, EX-C02, EX-C03, EX-C07 | Butane (with EX-C04, above) |
| EX-C05, EX-C06 | The chair flip of methylcyclohexane |
| EX-R1-APPROACH, EX-R1-PRODUCT, EX-R1-PROFILE | SN2 |
| EX-R2-FACES | SN1 |
| EX-R3-ANTI, EX-R3-PRODUCT | Both E2 conformers |
| EX-R4-ARROWS, EX-R4-PRODUCT, EX-R4-APPROACH | Bromine addition to cyclopentene (a schematic lesson) |
| EX-R5-REGIO | Both hydroborations |
| EX-R6-ENDO | Four Diels–Alder lessons: cyclopentadiene and furan with maleic anhydride, endo and exo |
| EX-R6-SCIS | Butadiene's rotation |
| EX-D-COMPARE | SN2 and the endo Diels–Alder of cyclopentadiene and maleic anhydride (the lessons with a density) |
| EX-R7-REGIO | Both epoxide openings |
| EX-R8-APPROACH | Cyanide and acetaldehyde |
| EX-R1-ARROWS, EX-R2-ARROWS, EX-R3-ARROWS, EX-R5-ARROWS, EX-R6-ARROWS, EX-R7-ARROWS, EX-R8-ARROWS | SN2, SN1 (the ionization), E2, hydroboration, Diels–Alder, the epoxide opened under base, cyanide addition |

Not built, of the core 30:
- **EX-R2-PROFILE.** The SN1 lesson's energies come from relaxed scans, labelled qualitative, and their highest point lies on water's capture of the cation (20.3 kcal/mol), not on the ionization (19.1). Marking the rate-determining step on that profile would teach the wrong step. It waits for the instructor (reaction catalog §4, question 15).
- **EX-R5-SYN.** The hydroboration lessons stop before the oxidation (question 6).

- The compiler writes each lesson's answer keys into its manifest (`exercises[]`, `pipeline/orgoxr/exercises.py`), for the types its definition lists that are built.
- The validators are pure functions in Python (`pipeline/orgoxr/validators.py`) and TypeScript (`client/src/exercise/validators.ts`). Both pass the golden vectors in `validators/vectors/v1.json`.
- The client runs them with the feedback loop below (`client/src/exercise/`).
- **EX-S02 and EX-S01** run on every stereocentre of every isomer of the eight stereochemistry lessons with one. The CIP priorities come from rule 1a, worked out in the compiler, and are kept only if, with the 3D structure, they give the label RDKit's new labeler gives. RDKit's legacy ranks failed that check on 2,3-dibromobutane.
- **EX-R3-ANTI** runs on both E2 conformers (r3-e2, r3b-e2-z). It starts gauche, on the side where the turned atoms keep farther from the base.
- **EX-S03** comes between orienting and labelling: the student picks the four groups in priority order. The molecule turns so all four are in sight, then back, with the lowest priority away, for the label.
- **EX-C01 and EX-C02** turn butane's front carbon, from syn to anti (180° ± 15°), or from anti to gauche (60° ± 15°, either way round).
- **EX-R1-PRODUCT, EX-R3-PRODUCT, EX-R5-REGIO and EX-R7-REGIO** ask for a prediction on the step's first frame: R/S, E/Z, or the atom picked among the highlighted ones. Then the step plays, so the prediction meets the computed path.
- **The keys** come from the definition: the product's label, the double bond's E/Z label, the carbon a forming bond reaches, and acid or base from the ring oxygen's charge.
- **Atoms are picked** by clicking on the desktop, or with the trigger or a pinch on the headset.
- **The arrow types** have the student draw a step's arrows: pick where each pair starts (an atom, for its lone pair, or a bond), then where it goes (an atom or a bond).
  - VAL-ARROW compares the set, in any order, with every set the intermediates allow (`analysis.arrows.derive`). The definition's own set counts as canonical, and a cyclic step drawn the other way round as an accepted alternative.
  - A wrong set is told its error: an arrow from no electrons, electrons sent to atoms that are not neighbours, arrows missing, or too many.
  - Then the step plays.
- **EX-C03, EX-C06 and EX-R1-PROFILE** put the energy profile on the panel, with the dial under it; the dial moves through every frame of every step in turn, and the knob rides on the curve. The key is the frame of the profile's highest point (EX-C03, butane's syn), or of each step's TS (EX-C06: either half-chair passes; EX-R1-PROFILE), within 3 frames.
- **EX-C05** runs the chair flip with the dial; the check passes only on a chair (all six ring dihedrals 30° or more, alternating in sign) with the methyl equatorial (more than 30° from the ring's normal), so the twist-boat between the chairs fails.
- **EX-C07** has three buttons, anti, gauche and syn, pressed in order of energy, the most stable first; each shows its conformation as it is pressed. The order and the energies are the lesson's own (0.0, 0.6 and 4.9 kcal/mol).
- **EX-R4-PRODUCT** asks cis or trans, with the bromide still on the first bromine's side; the answer is read from the product's 3D structure (each new C–Br bond's side of the ring's mean plane). It comes before **EX-R4-APPROACH**, which gives it away: there the bromide waits as below, and the attack must come within 30° of the back of the C–Br bond.
- **EX-R4-ARROWS**: the double bond's arrow goes to the bridging bromine, which bonds to both its carbons, so where it is drawn does not say which bond it makes; the client settles it by the other arrow (`settled`).
- **EX-R1-APPROACH and EX-R8-APPROACH** hold the nucleophile still on the student's left, with a line to the carbon, while the student turns the substrate. On the desktop, Shift-drag turns it in the screen's plane, the turn a trackball cannot give. A wrong SN2 approach is told which way the leaving group must still turn (towards or away from the student, up or down). The windows:
  - SN2: Nu–C–LG 150–180°. The catalog's 160° was a starting value; the lesson's computed TS has O–C–Br at 160°, and its path dips to 156° just before.
  - Carbonyl: Nu–C=O 95–120°, and within 30° of the carbonyl's normal. The lesson's scan holds the window from 2.5 Å in; its far end, made by pulling the cyanide out of the product along the new bond, comes in 36° off the normal.
  - Once the approach passes, the step's own first frame takes over, turned so its nucleophile comes in from where the student held it, and the step plays.
- **EX-R6-ENDO** looks along the dienophile's C=C: the diene's middle and its bridge show on either side, and the anhydride leans over one of them. The key is read from the TS: endo when the substituents lie on the side of the diene's middle C–C bond.
- **EX-R2-FACES** asks what water's attack on each face of the flat tert-butyl cation gives: the same product, since the carbon is no stereocentre.
- **EX-R3-PRODUCT** now uses VAL-EZ, as this catalog had it.
- **EX-D-COMPARE** is the arrow exercise with the density change shown and no arrows: the molecule stands at the first keyframe by which half of the electrons that the step moves have moved, blue where electrons have gathered since the start and red where they have left, and the student draws the arrows that account for it.
  - The check is VAL-ARROW, against the same sets as EX-R1-ARROWS and EX-R6-ARROWS. The regions are the compiler's: each atom's Hirshfeld share of the change, and for each bond the change in an ellipsoid around it, 0.3 Å wider in all than the bond is long. An arrow that starts where electrons have gathered, or ends on an atom that has lost them, is told so with the number, unless an accepted set does the same.
  - The answer says how the arrows and the map agree, in electrons. In the Diels–Alder all six ends agree: the three C=C bonds lose and the three new bonds gain. In the SN2 the two ends of the chain agree (the oxygen loses, the bromine gains), but the new O–C bond shows no gain, because hydroxide brings the pair with it; the answer says that too.
- **Stereochemistry exercises after the per-isomer ones** run one type at a time over every isomer, or pair:
  - **EX-S04**: four buttons, R or S for each of the two centres, which are tagged with their names. The meso isomer is told it is meso.
  - **EX-S07**: pick one atom bonded to the centre, then another; both groups turn half a turn about the line that bisects their bonds, so they trade places, and the check reads the label from the structure as it now is. Any one swap turns R into S (the compiler checks every pair); two swaps turn it back.
  - **EX-S05**: the left isomer, turned by the student, against a target held still on the right. First a copy of the same isomer, turned 120° about (1, 1, 1): it superimposes (RMSD 0.5 Å or less, each molecule centred on its own middle). Then its enantiomer, turned the same way: the student must say it cannot be done; the closest a proper rotation brings them (1.3 to 1.9 Å in these lessons) is told afterwards.
  - **EX-S06**: each pair of isomers where the lesson lays them out, then each meso isomer beside its own mirror image (identical). The answers are the lesson's own relations.
  - **EX-S09**: E or Z, for each isomer of but-2-ene.
  - **EX-S08**: the isomer's wedge-dash drawing (the lesson's 2D drawing) stands beside the exercise panel; the student turns the molecule until it looks like it. The target is the best fit (no mirror) of the stereocentres and the drawn atoms bonded to them to the drawing, a wedged atom lifted out of the page and a hashed one pushed back; the fits are within 0.2–0.7 Å in the page's plane. A wrong view is told which way the larger part of the turn still lies (tip the top towards or away, turn the front left or right, turn in the screen's plane). 2,3-Dibromobutane has none: its minimized conformers hold the bromines anti, not the zigzag the drawing shows, so no turn alone matches it.
- **EX-C04** draws butane's Newman projection on the panel: gauche (+60°), looking down C2→C3, the back methyl straight down. The student turns the front carbon with the dial and the molecule by hand; the check needs the dihedral within 15° and the view within 20°, and says which is still off: the methyls' angle (or that it is the other gauche), or the way to turn. It starts a quarter turn away and turned in the screen's plane, so Newman view lines up the bond but leaves the student the roll.
- **Variants (FR-X05).** `orgoxr variants` writes 20 R/S practice lessons (`v-rs-01` to `v-rs-20`, the menu's Practice group): each is one carbon with H and three other groups, shuffled from a fixed list of 16 with a fixed seed, as its two enantiomers, compiled like any other lesson. Each variant carries EX-S01, S02, S03, S05, S06 and S07, so each of these six types has 20 generated instances beside the authored ones.
  - Left out: sets that would fall apart on one carbon (a halogen with OH, NH₂, SH or OCH₃, or two of those), the authored lessons' molecules, and sets CIP rule 1a cannot rank.
  - The variants carry EX-S08 too, so seven types have 20 generated instances.
  - **Newman practice** (`v-nm-01` to `v-nm-20`): ethanes with a group on each carbon, X–CH₂–CH₂–Y (X and Y from CH₃, F, Cl, Br, I, OH, NH₂ and SH), each computed like the conformation lessons, anti to gauche through the eclipsed TS. They carry EX-C01, C02 and C04, so those three have 20 generated instances too. Butane and 1,2-dichloroethane (authored) are left out, and so is 2-fluoroethanol: at GFN2-xTB its turn from anti to gauche meets no barrier (the gauche effect and an O–H···F contact), so the step has no TS.
  - The conformation words now name the groups and give the lesson's own anti–gauche gap, since some pairs prefer gauche.

## 1. Templates (proposal §2.1)

| Code | Template | What the student does |
|---|---|---|
| ORI | Orient | Rotates the molecule into a required view |
| LAB | Label | Assigns a descriptor (R/S, E/Z) |
| SUP | Superimpose | Moves one molecule onto another, or decides it cannot be done |
| MOD | Modify | Changes the structure (e.g., swaps two substituents) |
| CON | Set a conformation | Rotates about a bond or flips a ring |
| ARR | Draw arrows | Pinch-drags from an electron source to a sink |
| APP | Choose an approach vector | Brings the reagent in from a direction |
| PRD | Predict a product | Picks or builds the product |
| RNK | Rank | Orders items |
| PRO | Identify a point on the energy profile | Picks a frame on the scrubber |

## 2. Validators

All validators are pure functions of geometry and of answer keys precomputed by the compiler. Each one is implemented in Python (reference), and in C# and/or TypeScript depending on ADR-02. All implementations are checked against the shared golden vectors (ADR-08).

| Validator | Check | Default tolerance |
|---|---|---|
| VAL-CIP | Chosen R/S labels equal the RDKit labels from the new CIP labeler | exact |
| VAL-EZ | Chosen E/Z label equals the RDKit label | exact |
| VAL-ORIENT | Angle between the stereocenter→lowest-priority-atom vector and the viewing direction | ≤ 25° |
| VAL-RMSD | RMSD between corresponding atoms after the student's placement (no automatic alignment) | ≤ 0.5 Å |
| VAL-DIHEDRAL | Dihedral angle inside a target window | per exercise (e.g., 180° ± 20°) |
| VAL-AXEQ | Substituent axial vs equatorial: angle between the C–X bond and the local ring normal | axial if ≤ 30° |
| VAL-APPROACH | Angle between the approach vector and a reference axis. SN2: Nu–C–LG ≥ 160° (built at ≥ 150°, see above). Bromonium opening: anti, ≥ 150°. Bürgi–Dunitz: Nu···C=O angle in 95°–120°, and ≤ 30° from the carbonyl-plane normal | per exercise |
| VAL-ARROW | Apply the student's arrows to the reactant bond-electron matrix and compare with the next intermediate, modulo the declared equivalent arrow sets (both cyclic directions for Diels–Alder; ADR-04). Checks on the way: every source holds electrons, every target is adjacent or bond-forming, no valence violations. Feedback has three levels: canonical, accepted alternative, or wrong with the error type (arrow from no electrons, electrons moved to a non-adjacent atom, valence violation, missing arrow) | exact |
| VAL-CHOICE | Selection equals the answer key | exact |
| VAL-RANK | Ordering equals the answer key | exact |
| VAL-PROFILE | Chosen frame within ±k frames of the target feature (TS = energy maximum of the step; intermediate = local minimum between steps) | k = 3 |
| VAL-FACE | The sign of the approach vector against the trigonal-center normal (oriented by CIP priorities) gives Re or Si, and so the product configuration | exact |
| VAL-POSE | Rotation angle between the student's orientation of the molecule and a target orientation (quaternion distance); optionally only about the viewing axis (not built) | ≤ 20° |

Every exercise gives the same feedback loop on both platforms: check → hint (two levels) → retry → show answer after three attempts. Telemetry records attempts, time and hints.

**Design principles from the literature** (chemistry-education theme):

1. **Predict, then check against the model.** In the model-use studies (Stull, Hegarty and colleagues), the active ingredient is students checking their own drawing or prediction against a model; verbal feedback alone did not help. So each exercise first asks for a committed answer (a label, a drawing, a choice), then lets the student verify it in 3D.
2. **Translate between representations.** Gains are strongest for translating wedge-dash ↔ Newman ↔ 3D. The hardest documented tasks are wedge-dash → rotated Newman and rotations about out-of-plane axes. Hence EX-S08 and EX-C04.
3. **Make the energy plot part of the task.** Students confuse transition states with intermediates and ignore the energy axis. Given several representations at once, they tend to ignore the non-visual one. Profile exercises (EX-R1-PROFILE, EX-R2-PROFILE) and explicit TS/intermediate labels on the scrubber make reading the plot unavoidable.
4. **Target known arrow errors.** Arrow feedback names the documented error types (ADR-04). Correct-looking arrows on the page are a poor gauge of understanding.
5. **Teach rules as well as rotation.** Experts assign R/S mostly by rules rather than by mental rotation. Hints teach the CIP procedure alongside the 3D view.
6. **The input device is not what makes the difference.** Virtual and concrete models worked equally well, and how natural the input was did not matter. The web version may teach as well as the headset. This is one more reason the study measures usability, not learning.

## 3. Core types (30)

"Auto" = variants come from the RDKit variant generator (T4.2.1, ≥ 20 per type). "Study" marks types proposed for the usability study set; the final set is fixed in the [evaluation plan](09-evaluation-plan.md).

### Stereochemistry (8)

| ID | Template | Task | Validator | Variants | Study |
|---|---|---|---|---|---|
| EX-S01 | LAB | Assign R/S to the stereocenter | VAL-CIP | Auto | ✓ |
| EX-S02 | ORI | Rotate so the lowest-priority group points away from you | VAL-ORIENT | Auto | ✓ |
| EX-S03 | RNK | Rank the four substituents by CIP priority | VAL-RANK | Auto | |
| EX-S04 | LAB | Assign R/S to both stereocenters | VAL-CIP | Auto | |
| EX-S05 | SUP | Superimpose A onto B, or state that it is impossible | VAL-RMSD + VAL-CHOICE | Auto | ✓ |
| EX-S06 | PRD | Identical, enantiomers, diastereomers or meso? | VAL-CHOICE | Auto | |
| EX-S07 | MOD | Swap two substituents to reach the target configuration | VAL-CIP | Auto | |
| EX-S08 | ORI | Rotate the 3D model until it matches the wedge-dash drawing on the panel | VAL-POSE | Auto | ✓ |

### Conformation (5)

| ID | Template | Task | Validator | Variants | Study |
|---|---|---|---|---|---|
| EX-C01 | CON | Rotate C2–C3 of butane to the anti conformation | VAL-DIHEDRAL (180° ± 15°) | Auto (substituted ethanes) | ✓ |
| EX-C02 | CON | Make a gauche conformation | VAL-DIHEDRAL (45°–75°) | Auto | |
| EX-C03 | PRO | Point to the highest-energy conformation on the torsion profile | VAL-PROFILE | Auto | |
| EX-C04 | CON | Set the conformation and the view so the 3D model matches the given Newman projection | VAL-DIHEDRAL + VAL-POSE | Auto | ✓ |
| EX-C05 | CON | Flip the chair so the substituent is equatorial | VAL-AXEQ | Auto (substituents) | |

### Reactions (17)

| ID | Module | Template | Task | Validator | Study |
|---|---|---|---|---|---|
| EX-R1-APPROACH | SN2 | APP | Bring the nucleophile in so the reaction can proceed | VAL-APPROACH (≥ 160°) | ✓ |
| EX-R1-ARROWS | SN2 | ARR | Draw the arrows for the step | VAL-ARROW | ✓ |
| EX-R1-PRODUCT | SN2 | LAB | Configuration of the product | VAL-CIP | ✓ |
| EX-R1-PROFILE | SN2 | PRO | Mark the transition state | VAL-PROFILE | |
| EX-R2-PROFILE | SN1 | PRO | Mark the rate-determining step and the carbocation intermediate | VAL-PROFILE (two picks) | |
| EX-R2-FACES | SN1 | PRD | Product(s) when water attacks each face | VAL-CHOICE | |
| EX-R3-ANTI | E2 | CON | Rotate into the anti-periplanar conformation; elimination plays only then | VAL-DIHEDRAL (H–C–C–Br 180° ± 20°) | ✓ |
| EX-R3-PRODUCT | E2 | PRD | E or Z alkene from this conformer? | VAL-EZ | |
| EX-R3-ARROWS | E2 | ARR | Draw the three arrows | VAL-ARROW | |
| EX-R4-APPROACH | Br₂ | APP | Bring bromide in to open the bromonium ion | VAL-APPROACH (anti, ≥ 150°) | |
| EX-R4-PRODUCT | Br₂ | PRD | Relative configuration of the product | VAL-CHOICE | |
| EX-R5-REGIO | Hydroboration | PRD | Which carbon gets boron? | VAL-CHOICE | |
| EX-R5-SYN | Hydroboration | PRD | Relative stereochemistry of the alcohol after oxidation | VAL-CHOICE | |
| EX-R6-ENDO | Diels–Alder | PRD | Endo or exo product? | VAL-CHOICE | |
| EX-R6-ARROWS | Diels–Alder | ARR | Draw the three arrows (either cyclic direction) | VAL-ARROW (direction-agnostic) | |
| EX-R7-REGIO | Epoxide | PRD | Which carbon is attacked under base, and which under acid? | VAL-CHOICE (two picks) | |
| EX-R8-APPROACH | Carbonyl | APP | Bring cyanide in along the Bürgi–Dunitz trajectory | VAL-APPROACH (95°–120°) | ✓ |

Validator coverage across the 30 types: VAL-CIP, VAL-EZ (via EX-R3-PRODUCT), VAL-ORIENT, VAL-POSE, VAL-RMSD, VAL-DIHEDRAL, VAL-AXEQ, VAL-APPROACH, VAL-ARROW, VAL-CHOICE, VAL-RANK (via EX-S03) and VAL-PROFILE. VAL-FACE appears only in stretch types.

## 4. Stretch types

These are cheap once the module is compiled, because they reuse existing validators.

| ID | Task | Validator |
|---|---|---|
| EX-R2-ARROWS, EX-R4-ARROWS, EX-R5-ARROWS, EX-R7-ARROWS, EX-R8-ARROWS | Arrows for the remaining modules | VAL-ARROW |
| EX-R6-SCIS | Rotate butadiene into the s-cis conformation | VAL-DIHEDRAL (0° ± 30°) |
| EX-R7-PRODUCT | Product structure under acid and under base | VAL-CHOICE |
| EX-R8-FACE | Attack the Re or Si face → product configuration | VAL-FACE |
| EX-C06 | Find the half-chair TS on the chair-flip profile | VAL-PROFILE |
| EX-S09 | Assign E/Z to an alkene (moved from core; little 3D benefit) | VAL-EZ |
| EX-C07 | Rank anti, gauche and eclipsed by energy (moved from core) | VAL-RANK |
| EX-D-COMPARE | Compare drawn arrows with the density change (WP5 T5.3; required if G2 = go) | VAL-ARROW + region overlap with density depletion and accumulation. **Built** (§1) |

## 5. Open points

- **Matched sets for the within-subjects study.** S and C types can use different generated variants per condition. Reaction types cannot (one compiled substrate per module). Options:
  - pair modules of similar difficulty across conditions;
  - accept repeated items and counterbalance order.
  Decided in the [evaluation plan](09-evaluation-plan.md).
- **Tolerances.** Tune in pilots. Log every attempt's measured value, so tolerances can be checked afterwards.
- **Hand vs mouse.** The web version uses the same validators. Only the input differs: dragging with a mouse replaces grabbing and pinching.
