# Reaction catalog (draft for instructor review)

Part of the [master plan](00-master-plan.md). This is what we will ask the CHEM 206/207 instructor to sign off at T1.1.3 (spike S12). It also sizes the compiler work: effort scales with elementary steps, not with modules (CH10).

Status: **draft v0.1**. Substrates are textbook-standard defaults chosen to stay small (≤ ~26 atoms incl. explicit solvent), so GFN2-xTB runs take minutes. The instructor may replace any of them with the example used in lectures.

Step kinds:

- **irc**: transition state + intrinsic reaction coordinate.
- **scan**: constrained scan along a bond distance, used when there is no clean TS in implicit solvent. The profile is labeled qualitative.
- **summary**: structures and arrows only, no computed path, labeled as such.

## 1. Summary

| Module | Default example (solvent) | Steps | irc | scan | summary | Max atoms | Expected difficulty | Density (O4) |
|---|---|---|---|---|---|---|---|---|
| R1 SN2 | (S)-2-bromobutane + HO⁻ (water) | 1 | 1 | – | – | 16 | Low | **Yes** |
| R2 SN1 | tert-butyl bromide in water | 3 | – | 3 | – | 20 | High (qualitative) | – |
| R3 E2 | 2-bromobutane + EtO⁻ (ethanol) | 1 | 1 | – | – | 22 | Medium | – |
| R4 Br₂ addition | cyclopentene + Br₂ (CH₂Cl₂) | 2 | 1–2 (built: 2 summary) | 0–1 | – | 15 | Medium–high | – |
| R5 Hydroboration | 1-methylcyclopentene + BH₃ (THF) | 2 | 1 | – | 1 | 20 | Medium | – |
| R6 Diels–Alder | cyclopentadiene + maleic anhydride | 1 (+1 exo, optional) | 1 (+1) | – | – | 20 | Low | **Yes** |
| R7a Epoxide, base | 2,2-dimethyloxirane + CH₃O⁻ (methanol) | 2 | 1 | 1 | – | 24 | Medium | – |
| R7b Epoxide, acid | 2,2-dimethyloxirane + CH₃OH / H⁺ (methanol) | 3 | 1 | 2 | – | 26 | Medium–high | – |
| R8 Carbonyl addition | CN⁻ + acetaldehyde (water) | 2 | 1 | 1 | – | 12 | Low–medium | – |
| **Total** | | **17** | **8–10** | **7–8** | **1** | | | |

Non-reaction content (conformation and stereochemistry modules, §3) adds two path computations: a butane torsion scan and a cyclohexane chair flip.

Proton transfers to or from solvent (R2 step 3, R7a step 2, R7b steps 1 and 3, R8 step 2) are scans with one explicit water or methanol if S03 shows this works; otherwise they become summary steps. This choice changes the scan count by up to 5.

## 2. Modules

### R1 — SN2
- **Example.** (S)-2-bromobutane + HO⁻ → (R)-butan-2-ol + Br⁻, in water.
- **Step 1 (irc).** Concerted backside attack.
  - TS hints: forming O–C2, breaking C2–Br, O–C2–Br collinear.
  - In implicit water the ion–dipole complexes are shallow.
- **Teaching points.** Backside attack; inversion of configuration (Walden); a single transition state; bond making and breaking at the same time.
- **Exercises.** EX-R1-APPROACH, EX-R1-ARROWS, EX-R1-PRODUCT, EX-R1-PROFILE.
- **Density.** Total, deformation and difference views (O4).
- **For the instructor.** Is hydroxide in water fine, or should we use a polar aprotic example (e.g., cyanide or iodide in acetone or DMSO) as taught in lectures?

### R2 — SN1
- **Example.** tert-Butyl bromide + H₂O → tert-butanol + HBr. The stereochemistry exercise uses a static chiral tertiary substrate, (R)-3-bromo-3-methylhexane → racemic 3-methylhexan-3-ol, without a computed path.
- **Steps.**
  1. Ionization: C–Br heterolysis → tert-butyl cation + Br⁻ (scan along C–Br).
  2. Capture: H₂O + carbocation → oxonium ion (scan along O–C; often barrierless).
  3. Deprotonation by a second water (scan along O–H, explicit water).
- **Expected issues.** Charge separation in implicit solvent makes the ionization energy unreliable, so the whole profile is labeled qualitative.
- **Teaching points.** Carbocation intermediate; the rate-determining step is ionization; a planar cation is attacked from both faces, giving a racemic product.
- **Exercises.** EX-R2-PROFILE, EX-R2-FACES (stretch: EX-R2-ARROWS).
- **Built (W5).** `content/reactions/r2-sn1.yaml`, in implicit water with two explicit waters: three scan steps, as planned. Both waters are in place before step 1, put there by the later steps' collinear hints: water 1 behind C1, on the C–Br line opposite the bromide, and water 2 on water 1's O–H line, ready to take its proton.
  - Ionization: the bromide is pulled out along the C–Br line to 6.5 Å. The energy climbs to 19.1 kcal/mol by about 4 Å and then stays level (18.9 at 6.5 Å), with no barrier back. The C–Br Wiberg order falls from 0.85 to 0, and the cation flattens: its C–C–C angles add up to 358.7° (335.9° in the bromide). The lesson holds on the flat cation (1.5 s at 1×).
  - Capture: the C1–O bond is scanned from 3.31 Å to 1.51 Å. The energy rises 1.4 kcal/mol as the water turns its lone pair to the carbon, then falls 26.3 kcal/mol to the oxonium ion.
  - Proton transfer: 3.5 kcal/mol down. The oxonium is no minimum next to water 2. At the end of the capture its proton is already shared (O–H 1.06 Å, H···O 1.47 Å), and when released it passes the proton on. That is the expected direction, since a protonated alcohol is a stronger acid than hydronium. The capture step ends where its scan stops, on the oxonium the definition names.
  - The relaxed scan of the capture jumps three times, where a methyl snaps round as the rest relaxes. The frames between those points come from geodesic interpolation. A straight line would squeeze C–H bonds to 0.94 Å (30 kcal/mol up). The interpolation's random numbers are seeded, so the build repeats byte for byte.
  - The water comes in on the face away from the bromide, so the lesson shows one face of the planar cation; for tert-butyl both faces give the same product. EX-R2-FACES stays a static exercise on a chiral substrate, as planned.
  - Over the lesson, from tert-butyl bromide and two waters: +18.9 kcal/mol (the ions apart), −7.4 (the oxonium), −10.9 (tert-butanol, hydronium and bromide). Qualitative, as expected: the charges separate in implicit solvent.

### R3 — E2
- **Example.** 2-Bromobutane + EtO⁻ → (E)-but-2-ene (main path) + EtOH + Br⁻, in ethanol. HO⁻ is a smaller alternative (16 atoms).
- **Step 1 (irc).** Concerted.
  - TS hints: H–C3–C2–Br dihedral 180° (anti-periplanar); forming O–H; breaking C3–H and C2–Br.
  - The guess must enforce E2 geometry, because the SN2 TS competes.
- **Optional.** The Z-forming TS from the other anti-periplanar conformer, for comparison.
  - **Built (W7)**, `content/reactions/r3b-e2-z.yaml`. The same definition, with (Z)-but-2-ene as the product; the anti-periplanar hint then turns the substrate so that the other C3 hydrogen is anti to Br, the methyls gauche.
  - One TS, −417.4 cm⁻¹, 6.24 kcal/mol above its own complex. It lies 0.89 kcal/mol above the E TS, and the Z alkene 1.53 above the E one (same atoms, so the energies compare): E2 favours E, as the textbook says, though by less than experiment.
- **Teaching points.** The anti-periplanar requirement; one concerted step; stereospecificity: which H is anti to Br decides E vs Z.
- **Exercises.** EX-R3-ANTI (the proposal's demo scenario), EX-R3-PRODUCT, EX-R3-ARROWS.
- **Built (W3).** `content/reactions/r3-e2.yaml`, from (S)-2-bromobutane; H6 is the hydrogen the base takes.
  - One concerted TS: −412.3 cm⁻¹, mode overlap 0.695. At the TS O–H is 1.41 Å, C–H 1.25 Å and C–Br 2.39 Å, with H–C3–C2–Br at 179.8°; all four bond changes pass halfway within four frames of it.
  - E-but-2-ene, as the conformer predicts. The barrier from the reactant complex is 6.2 kcal/mol at GFN2-xTB/ALPB(ethanol), far below experiment.
  - No approach segment: the separated reactants lie 7.5 kcal/mol above the complex, so the profile would start 1.5 kcal/mol above the TS. The lesson starts at the complex, with ethoxide at the anti hydrogen, and ends with ethanol and bromide leaving together.

### R4 — Bromine addition to an alkene
- **Example.** Cyclopentene + Br₂ → trans-1,2-dibromocyclopentane (racemic), in CH₂Cl₂.
- **Steps.**
  1. Br₂ + alkene → bromonium ion + Br⁻, via a π complex. Try a TS first; if that fails, scan along Br–Br with constraints (qualitative).
  2. Br⁻ attacks one bromonium carbon anti to the bridge (irc).
- **Expected issues.** Step 1 separates charge in a low-polarity solvent and is the hardest step in the catalog (spike S03). In nonpolar solvents a second Br₂ often assists the heterolysis by forming Br₃⁻, and computing it that way may be the only route to a TS. An extra Br₂ would confuse students, so the lesson shows the textbook one-Br₂ step as a qualitative scan or a summary step.
- **Teaching points.** The bridged bromonium ion; anti addition; stereospecificity.
- **Exercises.** EX-R4-APPROACH, EX-R4-PRODUCT (stretch: EX-R4-ARROWS).
- **For the instructor.** Which arrow convention do you use for bromonium formation (two or three arrows)?
- **Built (16 Dec) as a schematic lesson**, `content/reactions/r4-br2-addition.yaml`: both steps are summary steps, with no computed path and no energies, and the client says so. It is there for the instructor to accept or refuse (question 13).
  - **Br₂ on the alkene**, a GFN2-xTB minimum: end-on over the middle of the double bond, both C–Br 3.01 Å, Br–Br 2.36 Å. (The side-on complex below came from another starting pose.)
  - **Bromonium ion and bromide**, no minimum: both C–Br held at 2.13 Å, as the DFT probe below has them, everything else relaxed. The bromide is drawn 3.5 Å from the bridging bromine, a distance chosen for the picture.
  - **trans-1,2-dibromocyclopentane**, a GFN2-xTB minimum: the conformer with Br–C–C–Br near 165°, as anti attack leaves it. Relaxed instead from the bromide pushed in at GFN2-xTB, the model takes a ring proton (HBr).
  - **Between them** the atoms move by geodesic interpolation. In step 2 the bromide first swings round to 3.56 Å behind C1, in line with the C–Br bond it breaks.
  - The arrows are the three-arrow set; the set with the two carbons swapped is accepted too (question 4).
- **Tried (W6): computing it.** With one Br₂ in implicit CH₂Cl₂, at GFN2-xTB the textbook bromonium does not appear.
  - Br₂ lies side-on over the double bond, both Br atoms about 4 Å from the carbons.
  - Pushing Br₂ onto the double bond, both C–Br shortened together, climbs about 22 kcal/mol. Near 2.5 Å the Br–Br bond snaps, which gives the bromonium and bromide 24–25 kcal/mol above the complex. The saddle search from there finds no saddle: no imaginary mode.
  - Released, the bridged bromonium opens to a β-bromo carbocation, with Br on one carbon. With the bromide nearby it collapses to the dibromide from the same face (syn, the cis product). With the bromide placed on the far face, behind C1, it stays apart.
  - The fallback planned above, stretching Br–Br from the complex, climbs to +33 kcal/mol at 4 Å. It then jumps to a loose Br over the double bond (C–Br 2.6–2.7 Å) at +26 kcal/mol and never reaches a bromonium.
  - The force fields cannot embed the bromonium either: MMFF and UFF put both C–Br at 1.02 Å.
  - In this low-polarity solvent the method does not separate the charges, which is the expected issue above.
  - A second Br₂, with Br₃⁻ as the leaving group, was tried as well. The end-on complex forms: Br6 2.96 Å over the double bond, the second Br₂ halogen-bonded in line (Br7···Br8 3.57 Å). But as Br6 comes within 2.8 Å of the carbons, GFN2-xTB's SCF stops converging. It fails with small steps, with 1000 cycles and with 1500 K electronic temperature alike. (RDKit cannot write Br₃⁻ as a bonded ion either.)
  - **DFT probe (3 Dec).** B3LYP/def2-SVP with C-PCM (CH₂Cl₂), without dispersion, one thread. Two optimizations started from the GFN2 bromonium:
    - With the bromide above Br6, where step 1 would end, the bromonium stays bridged and symmetric (both C–Br 2.13 Å), the bromide 3.5 Å from C1: a genuine bromonium–bromide ion pair, which GFN2-xTB cannot hold.
    - With the bromide behind C1, where step 2 would start, the bridge opens towards a β-bromo carbocation (C1–Br 2.89 Å, C2–Br 2.04 Å), the bromide 3.86 Å away, 26 kcal/mol lower than the bridged pair above.
    - Cost: about 1 min per DFT gradient and 1 hour per optimization on one thread, against seconds at GFN2-xTB.
  - The bromide's attack cannot be computed from a free bromonium either, since that opens at this level. So the ways forward were summary steps, which is what is built, or DFT for both steps. Question 13 asks the instructor.

### R5 — Hydroboration (–oxidation)
- **Example.** 1-Methylcyclopentene + BH₃ → (2-methylcyclopentyl)borane, in THF. B adds to C2 and H to C1, syn. Oxidation with H₂O₂/NaOH then gives trans-2-methylcyclopentan-1-ol with retention.
- **Steps.**
  1. Concerted four-center addition (irc; π complex → TS → alkylborane).
  2. Oxidation (**summary**): the hydroperoxide adduct, the 1,2-alkyl shift with retention, and hydrolysis, shown as structures and arrows only.
- **Expected issues.**
  - A shallow π complex.
  - Free BH₃ is used; the THF complex and B₂H₆ are ignored, as in most textbooks.
  - MMFF94 has no standard boron parameters, so starting geometries use UFF before the GFN2-xTB optimization.
  - Two arrow sets pass electron bookkeeping, but they are not equivalent. Only the textbook set is kept (ADR-04).
- **Teaching points.** Anti-Markovnikov regiochemistry; syn addition; a concerted four-center TS; retention in the oxidation.
- **Exercises.** EX-R5-REGIO, EX-R5-SYN (stretch: EX-R5-ARROWS).
- **For the instructor.** Is a summary step for the oxidation acceptable?
- **Built (W5): step 1 only.** `content/reactions/r5-hydroboration.yaml`, in implicit THF. The embedding falls back to UFF for boron, as planned, and works. The pipeline stacks BH₃ on the alkene face, B over C2 and H over C1. The product's labels, C1 R and C2 R (methyl and BH₂ trans), are reachable only from that syn pose: anti-addition labels are refused.
  - One four-centre TS: −661.7 cm⁻¹, mode overlap 0.513. Along the mode C1–H forms fastest (0.99), C2–B forms (0.17) and B–H breaks (−0.11): one concerted, asynchronous step, H transfer leading. At the TS C2–B is 1.69 Å, C1–H 1.67 Å and B–H 1.23 Å.
  - BH₃ and the alkene fall into a π complex, B 1.96 Å over C2 (Wiberg 0.34), 10.8 kcal/mol below the separated molecules. The TS lies 4.2 kcal/mol above the complex, so 6.6 kcal/mol below the separated molecules, as high-level studies find for free BH₃. The lesson starts at the π complex, with no approach.
  - Gate gap: the distance cross-check of the bond graphs counted the π complex's B···C2 as a bond (inside 1.3 × the radii sum). It now counts a pair as bonded only below 1.15 × the radii sum, and a bond as broken beyond 1.3 ×; in between, the Wiberg order decides.
  - 150 frames, the TS at frame 37, 3.95 kcal/mol above the first frame.
  - **Step 2, the oxidation, is not built.** A lesson package has one atom list for every step. The oxidation brings in reagents (HOO⁻, then water), which would have to sit beside the alkene through step 1, where they would bind the Lewis-acidic BH₃. A summary step therefore needs a design decision: atoms that join a lesson at a step, or a summary drawn in the 2D panel only.

### R6 — Diels–Alder
- **Example.** Cyclopentadiene + maleic anhydride → endo adduct (cis-5-norbornene-*endo*-2,3-dicarboxylic anhydride). Neutral, so gas phase or implicit toluene.
- **Step 1 (irc).** Concerted endo TS. The exo TS is an optional second computation.
- **Expected issues.** GFN2-xTB may not reproduce the endo preference quantitatively. The endo/exo exercise is validated against the textbook answer, not against computed energies.
- **Teaching points.** A concerted pericyclic reaction; the s-cis diene; suprafacial addition; the endo rule; stereospecificity.
- **Exercises.** EX-R6-ENDO, EX-R6-ARROWS (either cyclic direction accepted). Stretch: EX-R6-SCIS uses butadiene, because cyclopentadiene is locked s-cis.
- **Density.** Total, deformation and difference views (O4).
- **For the instructor.** Is either cyclic arrow direction accepted in your grading?
- **Built (W5).** `content/reactions/r6-diels-alder.yaml`, in implicit toluene. The product's CIP labels (C1 R, C4 S, C6 S, C7 R) make it the endo adduct, and the pipeline stacks the dienophile on the diene in the pose that gives them.
  - One concerted TS: −238.5 cm⁻¹, mode overlap 0.798. It is synchronous: both new C···C bonds are 2.35 Å at the TS and shorten together along the mode (0.793 and 0.802).
  - Gate 3 reads all four labels of the adduct from 3D: endo, with a cis ring fusion. The three cyclic arrows pass gate 5; the reverse direction passes too.
  - The barrier from the stacked complex (C···C 2.80 Å) is 1.0 kcal/mol, and the complex lies 9.3 kcal/mol below the separated reactants. So the separated reactants are 8.2 kcal/mol above the TS, as for E2: GFN2-xTB overbinds the complex and puts the barrier far below experiment. The reaction energy, −54.7 kcal/mol from the separated reactants, is too large as well.
  - The lesson starts at the complex, with no approach, and the adduct is one molecule, so there is no departure: 150 frames, the TS at frame 46.
- **Built (W7), exo.** `content/reactions/r6b-diels-alder-exo.yaml`: the same cycloaddition, the product labels C6 R, C7 S, so the anhydride stacks over the CH2 bridge. One synchronous TS (both C···C 2.36 Å, −258.6 cm⁻¹), 3.26 kcal/mol above its own complex.
  - Endo against exo (same atoms): the exo TS lies 3.06 kcal/mol above the endo TS, so endo forms faster, as the endo rule says. The two adducts come out equal (exo 0.04 kcal/mol lower), while experiment has the exo adduct as the more stable one: GFN2-xTB gets the kinetic preference, not the thermodynamic one.

### R7 — Epoxide ring opening under basic and acidic conditions
One module, two mechanisms, same substrate. 2,2-Dimethyloxirane is used because its regiochemistry is clean (primary vs tertiary carbon); inversion is already taught in R1.

- **R7a — base.** CH₃O⁻ attacks the less hindered CH₂ → 1-methoxy-2-methylpropan-2-olate → protonation by methanol → 1-methoxy-2-methylpropan-2-ol.
  - Steps: 1 SN2 opening (irc); 2 proton transfer (scan or summary).
- **R7b — acid.**
  1. Protonation of the epoxide oxygen (scan or summary).
  2. CH₃OH attacks the more substituted carbon (irc; a loose SN2 TS with SN1 character).
  3. Deprotonation (scan or summary).
  - Product: 2-methoxy-2-methylpropan-1-ol.
- **Expected issues.** Step 2 of R7b has a loose TS. GFN2-xTB's preference may differ from experiment; the regiochemistry comes from the definition, and the path is constrained to it.
- **Teaching points.** Steric control under basic conditions vs electronic control (partial positive charge on the more substituted carbon) under acidic conditions.
- **Exercises.** EX-R7-REGIO and EX-R7-ARROWS (stretch: EX-R7-PRODUCT).
- **For the instructor.** Do you want a chiral substrate as well, to show inversion at the attacked carbon (e.g., (R)-2-ethyl-2-methyloxirane)?
- **Built (W6): R7a, base.** `content/reactions/r7a-epoxide-base.yaml`, in implicit methanol: an irc step, then a scan, as planned. Step 2's collinear hint puts the methanol on the epoxide oxygen before step 1 starts, as R8's water.
  - Step 1, the SN2 opening at the CH₂: the collinear hint (O6···C3–O1) makes the less hindered carbon the path, as planned. One TS: −620.2 cm⁻¹, mode overlap 0.84; at the TS O6···C3 is 2.02 Å and C3–O1 1.69 Å.
  - The TS is 15.4 kcal/mol above the reactant complex. The complex lies 4.5 kcal/mol below the separated reactants, so the TS is 11.1 above them, and the methoxide comes in from 6.5 Å, as in SN2.
  - The first saddle had a second imaginary mode (−56.4 cm⁻¹): the methoxide's methyl, caught eclipsed. The pipeline now moves such a saddle along that mode and searches again (`paths.ts.refine`); the mode became real (+20.5 cm⁻¹).
  - **The alkoxide is no minimum next to the methanol.** The IRC runs on from the ring opening straight into the proton transfer, with no barrier and no plateau. That is the expected direction: tertiary alcohols are weaker acids than methanol, so in solution the alkoxide is the stronger base.
  - Step 1 therefore ends where the IRC last has the alkoxide's bonds, 36.5 kcal/mol below the TS. The proton is already on its way there: O8–H 1.12 Å, H···O1 1.38 Å. Step 2 goes on from there as a relaxed scan of O1–H down to 1.03 Å, 2.8 kcal/mol further down. Released, its end stays the alcohol and methoxide.
  - Over the lesson, from the separated reactants: the TS at +11.1 kcal/mol, the alkoxide at −25.2 and the alcohol with methoxide at −28.0. The energies are qualitative.
- **Built (W6): R7b, acid.** `content/reactions/r7b-epoxide-acid.yaml`, in implicit methanol: a scan, an irc step and a scan, as planned. Protonated methanol is the acid; a second methanol attacks, and a third takes the proton at the end. The hints of steps 2 and 3 place those two methanols before step 1, and they move with the epoxide when step 1's hint puts it on the acid's proton.
  - Step 1, the protonation. Placed and minimized, the proton stays on the methanol, H-bonded to O1 (1.49 Å). The step is therefore a relaxed scan of O1–H from there. It passes a 0.8 kcal/mol bump and ends 0.5 kcal/mol lower, on the protonated epoxide, which stays when released.
  - Step 2, the opening at C2, the more substituted carbon (the collinear hint O9···C2–O1). One TS, −287.9 cm⁻¹, mode overlap 0.58, 11.0 kcal/mol above the protonated epoxide. It is loose, with SN1 character, as expected: at the TS C2–O1 is already 1.97 Å while O9···C2 is still 2.44 Å.
  - Gate 2 passes with little to spare. Besides the two bonds, the methyls on C2 flatten in the mode, so its overlap with the reacting bonds is only 0.58. With the spectator methanols placed slightly differently, the same kind of TS came out at 0.46 and failed the gate's 0.5. The lesson keeps the placement that gives 0.58, and the threshold may need a second look for SN1-like TSs.
  - The first saddle the search found was the wrong one. The scan of O9–C2 snaps the ring open between two points (C2–O1 from 1.55 to 2.35 Å), so its peak lies short of the ridge, and the search found an H-bond wobble instead (−70.7 cm⁻¹). The search now starts again from the highest image of a geodesic bridge across that snap.
  - An irc step after a scan step can now be built. It starts on the scan's last frame, which, minimized, is its reactant complex. A geodesic bridge joins that frame to the IRC, and the lesson labels it interpolated. Here the bridge is long, 65 of 150 frames: released, the methanols around the protonated epoxide settle, and one methyl carbon moves 1.75 Å.
  - Step 3, the deprotonation by the third methanol: a relaxed scan, about 1.2 kcal/mol uphill at this level. Released, the end stays the ether and protonated methanol.
  - Over the lesson, from the first complex: the protonated epoxide at −0.5 kcal/mol, the TS at +8.6, the oxonium at −18.6, and the product with protonated methanol at −17.4. The energies are qualitative.
  - For comparison, R7a's TS lies 15.4 kcal/mol above its complex. In both lessons the definition chooses the attacked carbon; the other carbon was not computed, so the lessons show the textbook regiochemistry and do not test it.

### R8 — Nucleophilic addition to a carbonyl
- **Example.** CN⁻ + acetaldehyde → alkoxide → protonation by water → 2-hydroxypropanenitrile (racemic), in water. Alternative if preferred: NaBH₄ reduction of butan-2-one.
- **Steps.** 1 addition along the Bürgi–Dunitz trajectory (irc); 2 protonation of the alkoxide (scan or summary).
- **Expected issues.** In implicit water the alkoxide may be only weakly bound and the barrier small. Check in S03.
- **Teaching points.** The ~107° Bürgi–Dunitz angle; sp² → sp³; Re and Si faces → racemic product.
- **Exercises.** EX-R8-APPROACH (stretch: EX-R8-ARROWS, EX-R8-FACE).
- **For the instructor.** Cyanohydrin formation or hydride reduction?
- **Built (W5), as two scan steps.** `content/reactions/r8-cyanohydrin.yaml`: acetaldehyde, cyanide and one water, which sits on the carbonyl O from the start. The lesson follows the face that gives (R)-2-hydroxypropanenitrile.
  - **Step 1 is a scan, not an IRC: GFN2-xTB/ALPB(water) has no barrier for the addition.**
    - Cyanide placed at the Bürgi–Dunitz angle, 3.1 Å from the carbon, falls straight into the alkoxide.
    - A free scan of the C–C distance lets the cyanide take a methyl proton instead, to HCN + enolate, which the method puts 25 kcal/mol downhill; in water it is about 10 kcal/mol uphill.
    - So the step is a relaxed scan along the line of the new C–C bond, out from the alkoxide to 6.5 Å with the line held, played inwards: 107.6° to C=O at the alkoxide, no homing.
  - **The energies are far off.**
    - The addition drops 63.9 kcal/mol along the scan (57 kcal/mol between isolated species).
    - pKa and equilibrium data put it near thermoneutral (CN⁻ + MeCHO → alkoxide, about −2 kcal/mol).
    - GFN1-xTB is no better (−61 kcal/mol): the tight-binding methods do not describe the small cyanide anion well.
  - **Step 2 is a scan of the proton transfer** from the H-bonded water to the alkoxide O (O–H from 1.55 to 1.05 Å).
    - It only climbs, 7.7 kcal/mol, and released, the proton returns to the water: the hydroxide is the stronger base, as the pKa values say (water 15.7, the cyanohydrin about 11).
    - The step therefore ends where the scan stops. Both steps are labelled qualitative.
  - 2 × 150 frames, the second step starting on the first one's last frame. It builds in 10 s.

### Added beyond the catalog (W7): pericyclic reactions within one molecule

These need a step within one molecule: nothing is placed, and the molecule, in the conformation its definition may name by dihedrals, is its own reactant complex. The TS guess is a relaxed scan that shortens the forming bond, or, when nothing forms, lengthens the breaking one (`paths.ts.scan_stretch`). All in the gas phase.

- **R9, Claisen rearrangement** (`r9-claisen.yaml`): allyl vinyl ether → pent-4-enal, one [3,3] step through a chair TS (ring dihedrals ±55–68°, alternating), −493.1 cm⁻¹.
  - 18.4 kcal/mol above the reactant conformer; product −10.7.
  - Experiment puts the activation energy near 30 kcal/mol: GFN2-xTB is far too low.
  - Its TS is also tighter than DFT's (C1···C6 1.94 Å, O3–C4 1.59 Å).
- **R9, Cope rearrangement** (`r9b-cope.yaml`): meso-3,4-dimethylhexa-1,5-diene → (2E,6Z)-octa-2,6-diene, Doering and Roth's test of the chair.
  - Chair TS, −366.3 cm⁻¹, and gate 3 reads one E and one Z double bond from 3D, as a chair gives (a boat would give E,E or Z,Z).
  - Barrier 16.2 kcal/mol, against about 33 in experiment.
- **R10, electrocyclic ring opening** (`r10-electrocyclic.yaml`): cis-3,4-dimethylcyclobutene → (2E,4Z)-hexa-2,4-diene.
  - Conrotatory, as Woodward–Hoffmann says for four electrons on heating: gate 3 reads E,Z from 3D. TS −603.0 cm⁻¹, C3···C4 2.13 Å.
  - The imaginary mode mostly turns the two ends, the conrotation itself, so its overlap with the C3–C4 stretch is 0.30. Gate 2 judges a step in which nothing forms by how fast the breaking bond changes along the mode instead (0.42; at least 0.2).
  - Barrier 41.6 kcal/mol (about 34 in experiment).
  - The diene ends 1.4 kcal/mol above the cyclobutene, where experiment has the opening some 10 kcal/mol downhill: GFN2-xTB underrates the ring strain.
- **Both meso reactants.** Either sense of the chair, or of the conrotation, gives the same product. The definitions number the product as the computed path takes it.
- **R10, the trans isomer's opening** (`r10c-electrocyclic-trans.yaml`): (3S,4S)-trans-3,4-dimethylcyclobutene → (2E,4E)-hexa-2,4-diene.
  - Conrotatory, both methyls turning out: gate 3 reads E,E from 3D. Beside the cis lesson's E,Z it shows that the opening is stereospecific.
  - TS −546.0 cm⁻¹, 38.6 kcal/mol above the reactant. That is 3 below the cis barrier, where experiment has the trans isomer opening about 2 kcal/mol slower.
- **R10, 6π electrocyclic ring closure** (`r10b-hexatriene.yaml`): (2E,4Z,6E)-octa-2,4,6-triene → cis-5,6-dimethylcyclohexa-1,3-diene.
  - Disrotatory, as Woodward–Hoffmann says for six electrons on heating: gate 3 reads the cis (meso) product's R/S from 3D. Beside the cyclobutene opening it shows the rule's alternation.
  - The triene can only close s-cis,s-cis, which is no minimum (relaxed freely it unfolds). So the build turns the embedding to the named dihedrals and relaxes it with them held. The lesson then starts where the IRC settles, with no bridge to the unfolded minimum.
  - Scanning the new bond shut from the held triene climbs 49 kcal/mol with no maximum, since the relaxation does not turn the ends. The TS guess comes from the other side instead: the same bond stretched from the minimized product.
  - TS −475.4 cm⁻¹, C1···C6 2.25 Å. Its mode overlaps the bond's stretch at 0.46, so gate 2's electrocyclic rule applies: one bond forming or breaking within one molecule, judged by its rate along the mode (0.65).
  - 14.2 kcal/mol above the lesson's first frame (experiment: about 29). Product −31.
- **R9, [1,5]-hydrogen shift** (`r9c-hydrogen-shift.yaml`): 5-methylcyclopenta-1,3-diene → 1-methylcyclopenta-1,3-diene.
  - Suprafacial: the hydrogen stays over one face of the ring, as a test checks on every frame.
  - TS −1162.1 cm⁻¹ (C···H 1.30 and 1.28 Å), 25.3 kcal/mol above the reactant. Experiment gives about 24 for such shifts, the closest GFN2-xTB barrier in the library.
  - Product −4.4: the more substituted alkene.

### Added beyond the catalog (W7): four more one-step lessons

Each built at the first try, with no pipeline change:
- **R6, hetero-Diels–Alder** (`r6d-hetero-diels-alder.yaml`): butadiene (named s-cis) + formaldehyde → 3,6-dihydro-2H-pyran, gas phase.
  - The C=O group is the dienophile. The TS is asynchronous (C···C 2.22 Å, C···O 2.29 Å), −235.6 cm⁻¹.
  - Only 1.0 kcal/mol above the lesson's first frame, far too low; product −58.
- **R3, E2 at a tertiary carbon** (`r3c-e2-tertiary.yaml`): tert-butyl bromide + ethoxide → 2-methylpropene, ethanol.
  - The substrate of the SN1 lesson, now with a strong base.
  - TS −354.5 cm⁻¹ (O–H 1.43, C–H 1.23, C–Br 2.48 Å), 6.1 kcal/mol above the complex; ethanol and bromide leave together.
- **R9, ene reaction** (`r9d-ene.yaml`): propene + formaldehyde → but-3-en-1-ol, gas phase.
  - The allylic hydrogen moves to the oxygen as the C–C bond forms: −413.4 cm⁻¹ (C···C 1.91, O···H 1.59, C–H 1.16 Å).
  - 4.0 kcal/mol above the first frame (too low); product −26.
- **R2, carbocation rearrangement** (`r2b-hydride-shift.yaml`): the 3-methylbutan-2-yl cation (secondary) → the 2-methylbutan-2-yl cation (tertiary) by a 1,2-hydride shift, water.
  - TS −458.4 cm⁻¹, C···H 1.56 and 1.18 Å.
  - The secondary cation is barely a minimum at GFN2-xTB: the TS lies 0.7 kcal/mol above the lesson's first frame and 2.9 above the minimized cation. The tertiary cation is 15.5 lower.
  - This is why SN1 and E1 products of such substrates rearrange.
- **R3, E2 regiochemistry: Zaitsev and Hofmann** (`r3d-e2-zaitsev.yaml`, `r3e-e2-hofmann.yaml`): 2-bromo-2-methylbutane + ethoxide, in ethanol.
  - One lesson takes the hydrogen from the CH₂, giving 2-methylbut-2-ene; the other from the methyl, giving 2-methylbut-1-ene.
  - Same atoms, so the energies compare. The Hofmann TS lies 0.36 kcal/mol above the Zaitsev TS, and its alkene 2.2 above: with a small base the more substituted alkene wins, though only just at GFN2-xTB.
  - TSs −335.9 and −328.9 cm⁻¹.
- **Tried, not built:** nitration of benzene (nitronium + benzene, then a water takes the proton). The water must be in the lesson from the start, and as the complex relaxes it binds the nitronium (O···N 2.33 Å, the hydrated nitronium) while benzene stays in a π complex (C···N 3.05 Å): neither intermediate. A lesson that adds the base only at step 2 would need atoms that join at a step, as R5's oxidation does.
- **Tried, not built:** a 1,2-methyl shift (Wagner–Meerwein) in the 3,3-dimethylbutan-2-yl cation. Its IRC does not run back to the secondary cation, which is no minimum at GFN2-xTB.
- **R5, hydroboration regiochemistry** (`r5b-hydroboration-propene.yaml`): BH₃ + propene → propylborane in THF, boron to the CH₂ end (anti-Markovnikov).
  - Four-centre TS: −627.3 cm⁻¹, mode overlap 0.504.
  - The Markovnikov path, boron to C2, was computed too. Its TS lies 2.17 kcal/mol higher and its product 1.26 higher, so the regiochemistry comes out right.
  - It is not a lesson: its mode, mostly the hydrogen moving to C1, overlaps the reacting bonds at 0.494, just under gate 2's 0.5. The gate was not loosened for it.
- **R1, SN2 in a ring** (`r1c-sn2-ring.yaml`): cis-1-bromo-3-methylcyclohexane + hydroxide → trans-3-methylcyclohexan-1-ol, water.
  - The back-side attack inverts C1, from R to S, while C3 keeps its S: gate 3 reads both from 3D.
  - TS −413.5 cm⁻¹ (O···C 2.33, C···Br 2.32 Å), 9.7 kcal/mol above the complex.
  - No approach: the separated reactants lie above the TS.
  - The product complex is left out of the report, since the placed bromide's SCF does not converge. The build now leaves out a product complex it cannot build, instead of failing.
- **R1, Williamson ether synthesis** (`r1d-williamson.yaml`): methoxide + bromoethane → methyl ethyl ether, methanol.
  - SN2 at a primary carbon, symmetric TS (both 2.20 Å, −418.1 cm⁻¹), 4.5 kcal/mol above the complex.
  - No approach: the separated reactants lie 8.0 above the complex, above the TS.
- **R6, Diels–Alder regiochemistry: para and meta** (`r6e-diels-alder-para.yaml`, `r6f-diels-alder-meta.yaml`): 2-methoxybuta-1,3-diene (named s-cis) + acrylonitrile, toluene.
  - The two orientations of the dienophile give the methoxy and the nitrile 1,4 (para) or 1,3 (meta) on the new ring.
  - Same atoms, so the energies compare. The meta TS lies 1.42 kcal/mol above the para one, so para wins, as the textbook's "ortho/para rule" says.
  - Both TSs are asynchronous: the bond to the nitrile-bearing carbon forms later (para C···C 2.10 and 2.72 Å, meta 2.12 and 2.59 Å). TSs −322.2 and −370.3 cm⁻¹.
- **R11, the Huisgen azide–alkyne cycloaddition** (`r11b-azide-alkyne.yaml`, `r11d-azide-propyne.yaml`): methyl azide + acetylene → 1-methyl-1,2,3-triazole, and methyl azide + propyne → the 1,4-dimethyltriazole, gas phase.
  - Concerted, asynchronous: N···C 2.28 and 2.09 Å (−374.5 cm⁻¹) and 2.29 and 2.07 Å (−380.0 cm⁻¹). 9.9 and 13.0 kcal/mol above the complexes; GFN2-xTB puts these far below the 25 or so that DFT and experiment give.
  - The 1,5 path with propyne was computed on the same atoms: its TS lies 0.78 kcal/mol below the 1,4 one and its product 1.51 below. Within a kcal/mol, so heated, the two form together, which is why the copper-catalysed "click" reaction (stepwise, not shown) is used to get the 1,4 product alone.
  - The 1,5 path is not a lesson: its frames fail gate 4 (a step of 0.156 Å) and the bridge from its complex rises above the TS.
  - Gate 1 needed one rule for it. GFN2-xTB gives the azide's two end nitrogens a Wiberg order of 0.66 across the centre, 2.30 Å apart (1.6 × their radii sum), and the graph read that as a bond. A Wiberg bond between two atoms bonded to one common neighbour, farther apart than 1.3 × their radii sum, is now that 1,3 order of a three-centre π system and not a bond. No other lesson changes.
- **R11, methyl azide + ethylene** (`r11j-azide-ethylene.yaml`) → the triazoline, gas phase.
  - 6.9 kcal/mol above the complex (−317.3 cm⁻¹), against 9.9 with acetylene (`r11b`).
- **R11, diazomethane + acetylene** (`r11i-diazomethane-acetylene.yaml`) → 3H-pyrazole, gas phase.
  - 9.3 kcal/mol above the complex (−433.4 cm⁻¹), against 5.7 with ethylene (`r11`). The 3H-pyrazole then shifts a hydrogen to the aromatic 1H-pyrazole (not shown).
- **R11, a nitrone cycloaddition** (`r11f-nitrone.yaml`): N-methylnitrone + ethylene → 2-methylisoxazolidine, gas phase.
  - Concerted: C···C 2.36 Å, O···C 2.24 Å, −292.5 cm⁻¹, 3.4 kcal/mol above the complex; product 53 below.
- **R9, the anionic oxy-Cope rearrangement** (`r9e-anionic-oxy-cope.yaml`): (R)-hexa-1,5-dien-3-olate → the (E)-enolate of hex-5-enal, THF, potassium left out.
  - Chair TS, the alkoxide pseudo-equatorial, so the enolate is E (gate 3). TS −403.7 cm⁻¹ (C1···C6 2.17 Å, C3···C4 1.86 Å), 7.5 kcal/mol above the alkoxide; enolate 19.9 below.
  - From the other enantiomer's embedding the search found the boat TS: 6.2 kcal/mol above the chair, close to the 6 or so measured for the parent Cope. The lesson follows the enantiomer whose path runs through the chair.
- **R10, an 8π electrocyclic closure** (`r10f-8pi.yaml`): (2E,4Z,6Z,8E)-deca-2,4,6,8-tetraene → trans-7,8-dimethylcycloocta-1,3,5-triene, gas phase.
  - Eight electrons close conrotatory, like four and unlike six: gate 3 reads the methyls trans (and the ring's three double bonds Z). With the 4π and 6π lessons it shows the rule alternating.
  - The helix that can close is no minimum, so it is held while it relaxes. The TS (−227.5 cm⁻¹, C···C 2.39 Å) lies only 0.6 kcal/mol above it, so that number is no barrier; experiment has about 17. The product is 23 below.
- **R10, the Nazarov cyclization** (`r10d-nazarov.yaml`): protonated (2E,5E)-hepta-2,5-dien-4-one → the trans-4,5-dimethyl-2-hydroxycyclopentenyl cation, dichloromethane.
  - A pentadienyl cation (four π electrons) closes conrotatory, like the cyclobutene opening: gate 3 reads the two methyls trans from 3D. The lesson follows one of the two enantiomers.
  - The U-shaped cation, named by two dihedrals, is a minimum, so it is not held. TS −276.5 cm⁻¹, C···C 2.09 Å, 11.0 kcal/mol above it; the cyclic cation 4.5 below.
  - Gate 2 judges it by the forming bond's rate along the mode, as for the other electrocyclic steps (overlap 0.458).
- **R2, E1** (`r2c-e1.yaml`): tert-butyl bromide in water → 2-methylpropene + hydronium + bromide, two scans.
  - The ionization is the SN1 lesson's (it climbs to a 20.5 kcal/mol plateau). A water placed on the line of a C–H of a methyl then takes that proton; the scan is nearly flat (within 2 kcal/mol) and snaps three times as the water turns. It ends with the hydronium still on the alkene's π face (H···C 1.73 Å).
  - Beside r2-sn1 it shows the cation's two fates: water at the carbon (SN1) or at a neighbouring hydrogen (E1).
- **R1, an SN2 within one molecule** (`r1e-epoxide-closure.yaml`): 2-bromoethanolate → oxirane + bromide, water.
  - The O–C–C–Br chain is named anti, so the oxygen reaches the back of the C–Br bond. TS −449.5 cm⁻¹ (O···C 1.94 Å, C···Br 2.31 Å), 6.2 kcal/mol above the anti conformer; products 25.9 below.
- **R3, a syn elimination: the Cope elimination** (`r3g-cope-elimination.yaml`): N,N-dimethylethylamine N-oxide → ethylene + N,N-dimethylhydroxylamine, gas phase.
  - The oxide's own oxygen takes a hydrogen from the carbon next to the C–N bond, on the same side: a five-membered ring, syn, against E2's anti. The O–N–C–C chain is named near eclipsed.
  - TS −973.5 cm⁻¹ (O···H 1.22, H···C 1.39, C···N 2.07 Å), 22.3 kcal/mol above the oxide; the products lie 13.2 above it in the gas phase, which the heat of the real reaction pays.
- **R1, the Finkelstein reaction** (`r1g-finkelstein.yaml`): iodide + bromomethane → iodomethane + bromide, acetone.
  - TS −382.2 cm⁻¹ (I···C 2.66 Å, C···Br 2.38 Å), 8.9 kcal/mol above the complex; the products 3.9 below it. With the approach and the bromide's departure.
- **R6, Diels–Alder of furan: endo and exo** (`r6h-diels-alder-furan-endo.yaml`, `r6i-diels-alder-furan-exo.yaml`): furan + maleic anhydride, toluene. Same atoms, so the energies compare.
  - Both synchronous: C···C 2.12 Å (endo, −410.6 cm⁻¹) and 2.14 Å (exo, −383.0 cm⁻¹); 6.5 and 6.0 kcal/mol above their complexes.
  - The exo adduct is 1.64 kcal/mol below the endo one: furan's adducts revert on warming, so the exo adduct is the one isolated (thermodynamic control), as the textbook says.
  - But the exo TS also lies 0.39 below the endo TS, where the textbook has the endo adduct forming faster. GFN2-xTB does not reproduce that kinetic preference; the two TSs are within half a kcal/mol (§4, question 14).
- **R1 and R3, SN2 against E2** (`r1h-sn2-vs-e2.yaml`, `r3h-e2-vs-sn2.yaml`): 2-bromopropane + ethoxide, ethanol. Same atoms, so the TS energies compare.
  - SN2: TS −403.8 cm⁻¹ (O···C 2.25, C···Br 2.32 Å), with the bromide's departure. E2, anti-periplanar: TS −434.1 cm⁻¹ (O···H 1.39, H···C 1.25, C···Br 2.41 Å), without the departure (three molecules leave, which the departure does not handle yet).
  - The E2 TS lies 4.23 kcal/mol below the SN2 TS, so a strong, unhindered base gives mostly propene from a secondary bromide, as the textbook says. The ether products lie 28.8 below the alkene ones: kinetic control.
- **R5, hydroboration of an alkyne** (`r5e-hydroboration-propyne.yaml`): BH₃ + propyne → (E)-prop-1-enylborane, THF.
  - Boron to the CH end, syn: gate 3 reads the vinylborane E. Four-centre TS −741.1 cm⁻¹ (mode overlap 0.504), 7.6 kcal/mol above the complex; product 25.6 below. Oxidized (not shown), it gives propanal, the anti-Markovnikov hydration of a terminal alkyne.
- **R7a, an epoxide opened by ammonia** (`r7c-epoxide-ammonia.yaml`): ethylene oxide + ammonia → the 2-ammonioethanolate zwitterion, water.
  - A neutral nucleophile against r7a's alkoxide. TS −568.9 cm⁻¹ (N···C 1.92, C···O 1.87 Å), 26.6 kcal/mol above the complex; the zwitterion lies 9.0 above it, and the proton transfer that follows (not shown) gives ethanolamine, downhill.
- **R1, steric hindrance in SN2** (`r1i-sn2-ethyl.yaml`, `r1j-sn2-neopentyl.yaml`): bromoethane and neopentyl bromide + hydroxide, water.
  - Both primary, but neopentyl bromide has a tert-butyl next to the carbon. Barriers from the complex: 5.2 kcal/mol (ethyl, −422.7 cm⁻¹) and 14.2 (neopentyl, −400.4 cm⁻¹). Experiment has neopentyl bromide about 10⁵ times slower, some 7 kcal/mol.
- **R11, a nitrile oxide cycloaddition** (`r11g-nitrile-oxide.yaml`): acetonitrile oxide + ethylene → 3-methyl-2-isoxazoline, gas phase.
  - C···C 2.32 Å, O···C 2.39 Å, −291.3 cm⁻¹, 3.9 kcal/mol above the complex; product 54.6 below.
- **R9, the Cope rearrangement of the (R,R) diene** (`r9i-cope-racemic.yaml`): (3R,4R)-3,4-dimethylhexa-1,5-diene → (2E,6E)-octa-2,6-diene, gas phase.
  - Beside the meso lesson's E,Z it completes Doering and Roth's test: through a chair, both methyls pseudo-equatorial, both new double bonds E (gate 3).
  - The TS is checked to be a chair (C2 and C5 on opposite sides of the C1/C3/C4/C6 plane). −378.8 cm⁻¹, 15.0 kcal/mol above the diene (the meso diene's, 16.2).
- **R6, Diels–Alder with an alkyne** (`r6k-da-alkyne.yaml`): s-cis butadiene + acetylene → cyclohexa-1,4-diene, gas phase.
  - Synchronous, both C···C 2.26 Å, −447.9 cm⁻¹, 8.9 kcal/mol above the complex; the product 75 below.
- **R1, SN2 with azide, a thiolate and a phosphine** (`r1m-sn2-azide.yaml`, `r1n-sn2-thiolate.yaml`, `r1p-sn2-phosphine.yaml`): each + bromomethane.
  - Azide (methanol): TS −470.6 cm⁻¹, 7.5 kcal/mol above the complex, giving methyl azide.
  - Methanethiolate (methanol): TS −384.1 cm⁻¹, 2.3 above the complex.
  - Trimethylphosphine (toluene): two neutral molecules become the tetramethylphosphonium bromide, as in phosphonium salts for the Wittig reaction. TS −454.0 cm⁻¹, 16.0 above the complex.
- **R1, the leaving group** (`r1q-sn2-chloroethane.yaml`): chloroethane + hydroxide, water, beside bromoethane (`r1i`).
  - Barrier from the complex 9.3 kcal/mol against bromoethane's 5.2 (TS −535.7 cm⁻¹): chloride is the poorer leaving group, as the textbook says.
  - Iodoethane was computed too. Its barrier is 5.2, no lower than bromoethane's, so GFN2-xTB does not order Br and I, and its path fails the pace check (a speed ratio of 1.61 at a join, limit 1.5). Not built.
- **R1, ring size in an SN2 within one molecule** (`r1s-thf-closure.yaml`): 4-bromobutan-1-olate → tetrahydrofuran + bromide, water.
  - Five-membered (5-exo-tet), beside the epoxide closure (three-membered). The chain is named folded so the oxygen reaches the back of the C–Br bond; two different folds gave the same TS.
  - TS −404.3 cm⁻¹ (O···C 2.25, C···Br 2.18 Å), 4.8 kcal/mol above the folded chain, against 6.2 for the epoxide: the five-membered ring closes faster, as the textbook says.
- **R1, a ring closure by sulfur** (`r1ah-thiirane-closure.yaml`): 2-bromoethanethiolate → thiirane + bromide, water.
  - Beside the epoxide closure: 3.1 kcal/mol against 6.2 (TS −334.9 cm⁻¹), the softer sulfur closing faster; thiirane lies 15.1 below, oxirane 25.9.
- **R1, a ring closure by nitrogen** (`r1ae-pyrrolidinium.yaml`): 4-bromobutan-1-amine → pyrrolidinium bromide, water.
  - A neutral nucleophile makes a ring and a salt. TS −454.4 cm⁻¹, 8.5 kcal/mol above the folded chain, against the alkoxide's 4.8 for tetrahydrofuran; the salt lies 34.8 below.
- **R1, a four-membered ring closure** (`r1aa-oxetane-closure.yaml`): 3-bromopropan-1-olate → oxetane + bromide, water.
  - TS −525.6 cm⁻¹ (O···C 2.07, C···Br 2.22 Å), 10.6 kcal/mol above the folded chain; two folds gave the same TS. With the others, the barriers run 4.8 (five), 6.2 (three), 6.6 (six), 10.6 (four): the textbook's order of ring-closure rates, 5 > 3 > 6 > 4.
- **R1, a six-membered ring closure** (`r1t-thp-closure.yaml`): 5-bromopentan-1-olate → tetrahydropyran + bromide, water.
  - It completes the ring-size series with the epoxide and tetrahydrofuran closures. Barriers from the folded chains: 4.8 (five), 6.2 (three), 6.6 kcal/mol (six), so five closes fastest. Two folds gave the same TS, −384.9 cm⁻¹.
- **R6, an intramolecular Diels–Alder** (`r6n-imda.yaml`): (3E)-nona-1,3,8-triene → the trans-fused hexahydroindene, gas phase.
  - The tether holds diene and dienophile together, and two rings form at once. Heated, this triene gives the cis- and trans-fused products about equally; the TS found (−402.0 cm⁻¹, C···C 2.35 and 2.23 Å, 10.6 kcal/mol above the s-cis conformer) leads to trans (gate 3). Two other named tether folds also led to trans; the cis path was not found, so there is no pair.
- **R6, cyclopentadiene + ethylene** (`r6p-cyclopentadiene-ethylene.yaml`) → norbornene, gas phase.
  - Synchronous (both 2.29 Å, −397.9 cm⁻¹), 8.3 kcal/mol above the complex. Butadiene's is 6.7 from its s-cis complex, 8.8 with the 2.1 it costs to turn s-cis (`c1g`): GFN2-xTB puts the locked diene ahead by only 0.5, where experiment has it several kcal/mol faster.
- **R6, cyclohexa-1,3-diene + ethylene** (`r6q-cyclohexadiene-ethylene.yaml`) → bicyclo[2.2.2]oct-2-ene, gas phase.
  - Also locked s-cis, but its ends sit farther apart and the CH₂CH₂ bridge must swing aside: 10.9 kcal/mol above the complex against cyclopentadiene's 8.3 (−386.9 cm⁻¹, both C···C 2.33 Å). It reacts far more slowly, as measured.
- **R6, the diene series** (`r6s-dimethylbutadiene.yaml`, `r6t-furan-ethylene.yaml`), each + ethylene, gas phase, beside butadiene (`r6c`), cyclopentadiene (`r6p`) and cyclohexadiene (`r6q`).
  - 2,3-Dimethylbutadiene: 6.5 kcal/mol from the complex against butadiene's 6.7, a small step the right way for an electron-rich diene. TS −394.8 cm⁻¹.
  - Furan: 11.9 against cyclopentadiene's 8.3, and its adduct lies only 25 below the reactants where norbornene lies 50: the aromaticity furan gives up. TS −494.6 cm⁻¹.
  - Thiophene was tried too; RDKit cannot embed its adduct.
- **R6, a hetero-Diels–Alder with the oxygen in the diene** (`r6v-oxa-diels-alder.yaml`): acrolein + ethylene → 3,4-dihydro-2H-pyran, gas phase.
  - The carbonyl oxygen becomes the ring oxygen. TS −328.0 cm⁻¹ (O···C and C···C both 2.24 Å), 5.2 kcal/mol above the complex.
- **R6, butadiene + p-benzoquinone and + maleic anhydride** (`r6w-benzoquinone.yaml`, `r6x-butadiene-maleic.yaml`), toluene.
  - Diels and Alder's 1928 reaction, and the teaching laboratory's. Both dienophiles stay cis: the ring fusion (quinone) and the anhydride (maleic) come out cis, read by gate 3.
  - Barriers from the complex: 4.6 (quinone, −287.4 cm⁻¹) and 2.2 kcal/mol (maleic anhydride, −259.6 cm⁻¹), against 1.0 for cyclopentadiene + maleic anhydride (`r6`), the locked diene ahead.
- **R6, butadiene + acrylonitrile** (`r6m-da-acrylonitrile.yaml`), toluene.
  - The reference for the 2-methoxybutadiene lesson: 5.7 kcal/mol from the complex here, 5.0 with the methoxy, a small step the right way. Asynchronous: C···C 2.15 and 2.62 Å, −358.3 cm⁻¹.
- **R1, neighbouring-group participation** (`r1y-episulfonium.yaml`, `r1z-aziridinium.yaml`): a sulfur and a nitrogen mustard, water.
  - 2-Chloroethyl methyl sulfide closes to the episulfonium ion, and 2-chloro-N,N-dimethylethylamine to the aziridinium ion, each displacing its own chloride from the back. The chains are named anti.
  - Sulfur: TS −533.5 cm⁻¹, 23.0 kcal/mol, the ion pair 10.1 *above* the sulfide (it lives only until a nucleophile opens it). Nitrogen: TS −615.8 cm⁻¹, 19.7, the ion pair 8.1 below.
- **R1, an ambident enolate: C- against O-alkylation** (`r1w-enolate-c-alkylation.yaml`, `r1x-enolate-o-alkylation.yaml`): the enolate of acetaldehyde + iodomethane, THF. Same atoms, so the TS energies compare.
  - The C-attack TS lies 0.47 kcal/mol below the O-attack TS: the soft iodomethane alkylates carbon, as the textbook says. Propanal ends 12.6 below the enol ether.
  - TSs −427.7 (C, C···C 2.30 Å) and −406.1 cm⁻¹ (O, O···C 2.06 Å). The iodide's departure is left out of both: in the C lesson it fails the no-homing check by 0.023 Å.
- **R9, the Meisenheimer [2,3]-rearrangement** (`r9m-meisenheimer.yaml`): allyldimethylamine N-oxide → O-allyl-N,N-dimethylhydroxylamine, gas phase.
  - The nitrogen analogue of the Mislow–Evans, which was not built because GFN2-xTB reverses that equilibrium. Here the product lies 20.1 kcal/mol below, the right way. TS −301.2 cm⁻¹ (O···C 2.06 Å, N···C 1.84 Å), 7.6 above the oxide.
- **R9, the carbonyl-ene reaction** (`r9l-carbonyl-ene.yaml`): formaldehyde + propene → but-3-en-1-ol, gas phase.
  - The ene reaction with C=O as the enophile; the allylic H moves to the oxygen as the C–C bond forms. TS −413.9 cm⁻¹ (C···C 1.91 Å, O···H 1.59 Å), 4.3 kcal/mol above the complex. A Lewis acid, which usually helps, is left out.
- **R9, a [1,7]-hydrogen shift** (`r9j-17-hydrogen-shift.yaml`): (3Z,5Z)-hepta-1,3,5-triene, degenerate (the same triene, numbered the other way), gas phase.
  - Eight electrons: a thermal shift is antarafacial, and the TS is. The hydrogen sits on the same side of the two ends' planes read inward along the chain, where in the suprafacial [1,5] shift (`r9c`) it sits on opposite sides; a check run on both TSs.
  - TS −1109.4 cm⁻¹, H 1.33 Å from both ends, 9.4 kcal/mol above the named helical conformer.
- **R8, decarboxylation of a β-keto acid** (`r8c-decarboxylation.yaml`): acetoacetic acid → acetone's enol + CO₂, gas phase.
  - The ketone's oxygen takes the acid's proton as the C–C bond breaks, through a six-membered ring: the last step of the acetoacetic ester synthesis. The acid is named in that ring-shaped conformation, which is a minimum.
  - TS −975.5 cm⁻¹ (O···H 1.15 Å, H···O 1.33 Å, C···C 1.70 Å), 10.3 kcal/mol above the named conformer; experiment gives about 24. The enol and CO₂ lie 7.8 below.
- **R8, keto–enol tautomerization with one water** (`r8d-enolization.yaml`): acetaldehyde + water → vinyl alcohol + water, gas phase.
  - Two protons move at once through a six-membered ring: H from C1 to the water, the water's H to the carbonyl O. TS −1828.1 cm⁻¹, 37.1 kcal/mol above the complex, which is why the textbook calls on acid or base catalysis.
  - The product complex could not be placed and is left out of the report (the build's rule from #64).
- **R3, a sulfoxide elimination** (`r3o-sulfoxide-elimination.yaml`): ethyl methyl sulfoxide → ethylene + methanesulfenic acid, gas phase.
  - Syn through a five-membered ring, like the Cope elimination. TS −809.5 cm⁻¹, 32.3 kcal/mol, against the amine oxide's 22.3: sulfoxides need more heat, as measured. The sulfur is a stereocentre; the lesson follows (S).
  - A selenoxide was computed too (25.4 kcal/mol, TS −1127.7 cm⁻¹). It eliminates at room temperature, below the amine oxide, but GFN2-xTB puts it 3 kcal/mol above, so it is not shown.
- **R3, the Hofmann elimination** (`r3i-hofmann-elimination.yaml`): ethyltrimethylammonium + hydroxide → ethylene + trimethylamine + water.
  - An E2 with a neutral leaving group, anti-periplanar. TS −1191.8 cm⁻¹ (after the refinement of a soft methyl rotation), 16.7 kcal/mol above the complex.
- **R3, the Hofmann rule: the leaving group turns the regiochemistry** (`r3j-ammonium-zaitsev.yaml`, `r3k-ammonium-hofmann.yaml`): (2-methylbutan-2-yl)trimethylammonium + ethoxide, ethanol.
  - The skeleton, base and solvent of the bromide pair (`r3d`, `r3e`), so only the leaving group differs. Same atoms within the pair, so the TS energies compare.
  - With trimethylammonium the Hofmann TS (the base on a methyl) lies 3.8 kcal/mol below the Zaitsev TS. With bromide the Zaitsev TS is the lower, by 0.36. The Hofmann alkene is 2.0 the less stable, so its preference is kinetic, as the textbook says.
  - TSs −486.0 (Zaitsev) and −416.2 cm⁻¹ (Hofmann), 12.3 and 8.7 kcal/mol above their complexes.
- **R8, aldol addition** (`r8b-aldol.yaml`): the enolate of acetaldehyde + formaldehyde → 3-oxidopropanal, water.
  - Like cyanide in the cyanohydrin lesson, the addition has no barrier at GFN2-xTB/ALPB(water): the placed molecules fall into the alkoxide. A relaxed scan of the new C–C bond from 6.5 Å, played inwards, with the qualitative label. It falls 36 kcal/mol.

### Added beyond the catalog (W7): more cycloadditions and an SN2 with a neutral nucleophile

- **R6, the parent Diels–Alder** (`r6c-diels-alder-butadiene.yaml`): buta-1,3-diene + ethylene → cyclohexene, gas phase.
  - The definition names butadiene's C1–C2–C3–C4 dihedral near 0°, and the complex is built s-cis from it (the embedding gives s-trans).
  - Synchronous TS: both C···C 2.32 Å, −393.4 cm⁻¹.
  - 6.7 kcal/mol above the stacked complex; experiment puts the activation energy near 27. The adduct is 64 below.
- **R11, 1,3-dipolar cycloaddition** (`r11-dipolar-cycloaddition.yaml`): diazomethane + ethylene → 1-pyrazoline, gas phase.
  - Concerted, a little asynchronous: C···C 2.38 Å, N···C 2.26 Å, −367.4 cm⁻¹.
  - 5.7 kcal/mol above the complex; product −57.
- **R1, SN2 with a neutral nucleophile** (`r1b-menshutkin.yaml`, the Menshutkin reaction): ammonia + bromomethane → methylammonium + bromide, in water.
  - Two neutral molecules become two ions.
  - TS −529.1 cm⁻¹ (N···C 2.11 Å, C···Br 2.30 Å), 10.1 kcal/mol above the complex.
  - With the approach from 6.5 Å and the bromide's departure, 210 frames.
- **Tried, not built.**
  - *Epoxidation by a peracid* (ethylene + performic acid). The butterfly TS is found: both C–O 2.03 Å, O–O 1.68 Å, −406.7 cm⁻¹, 8.2 kcal/mol above the complex. But the peracid's proton moves to its carbonyl O only after the TS, so the two arrows of that transfer grow after the TS region, and gate 5 refuses them. Splitting the step would need an intermediate, and there is none: the IRC runs straight on. This needs a decision on arrows for asynchronous concerted steps.
  - *Hydride addition by borohydride* (BH₄⁻ + acetaldehyde, methanol). The scan of the forming C–H bond is nearly flat, with no clean maximum, and ends in a B–H–C bridge with the hydride not fully moved.
  - *Ester hydrolysis under base* (methyl acetate + hydroxide, water). The hydroxide adds with no barrier, and the methoxide's departure climbs 19 kcal/mol with no maximum, so all three steps would be scans. Even so, the addition scan snaps once, and its bridge leaves the line by 1.0 Å (the no-homing check fails), and the final proton transfer climbs 24 kcal/mol before it drops. Not built.
  - *Ozone + ethylene* (the first step of ozonolysis, a 1,3-dipolar cycloaddition). At GFN2-xTB there is no barrier: the stacked complex relaxes straight into the primary ozonide (both C–O 1.41 Å). Experiment gives about 5 kcal/mol, and ozone's diradical character is beyond a closed-shell tight-binding method.
  - *Cheletropic addition of SO₂ to butadiene* (to 3-sulfolene). The TS is found once SO₂'s sulfur is stacked over the diene's ends, but its mode overlaps the two forming bonds at 0.462, under gate 2's 0.5. It is also only 1.35 kcal/mol above the complex, which experiment does not support (the addition needs heating). Not built, and the stacking for a shared atom was not kept.
  - *E2 with a bulky base* (2-bromo-2-methylbutane + tert-butoxide, as a Zaitsev/Hofmann pair beside the ethoxide pair). The Hofmann TS comes out 0.39 kcal/mol above the Zaitsev TS, about as with ethoxide (0.36), so GFN2-xTB does not reproduce the bulky base's Hofmann preference. A pair that showed no change would teach the wrong thing, so it is not built.
  - *Strain-promoted click* (methyl azide + cyclooctyne). RDKit cannot embed cyclooctyne.
  - *The parent Cope, chair against boat* (hexa-1,5-diene, from named folds). The boat fold gives a boat TS that passes every gate (18.6 kcal/mol), but the chair fold's scan has no maximum, so the pair cannot be shown, and a boat alone would teach the wrong TS.
  - *Anthracene + ethylene* (the central ring as the diene). The definitions' Kekulé structures are RDKit's, and for the benzo ring the reaction does not touch it picks different double bonds in anthracene and in the adduct, so the arrows cannot account for every bond order. Building it needs the arrow check to accept a Kekulé change in a ring that stays aromatic.
  - *Propylene oxide + methoxide, CH₂ against CH* (the base-opened epoxide's regiochemistry). The CH attack builds (18.1 kcal/mol), but the search for the CH₂ attack, the main path under base, finds an unrelated TS whose IRC breaks the C–C bond, so the pair cannot be shown, and the minor path alone would mislead.
  - *SN2 on a sulfonate ester* (iodide + methyl mesylate, acetone). It passes every gate, but GFN2-xTB gives a barrier of 22.9 kcal/mol and products 4.2 above the reactants, far worse than bromide (8.9, and 3.9 below, in the Finkelstein lesson), where a mesylate leaves about as well as a bromide. A lesson would teach the wrong thing, so it is not built.
  - *SN2 with an acetylide* (+ bromomethane, THF). The scan of the forming C–C bond has no maximum.
  - *Aza-Claisen* (N-allylethenamine → pent-4-enimine). The first build found a TS 20.3 kcal/mol up (Claisen: 18.4) leading to the E imine. Named with its N–H mapped, it found a different TS, 34.9 up, leading to Z. Two inconsistent paths, so it is not built.
  - *SN2 on a protonated alcohol and a protonated ether* (bromide + methyloxonium, iodide + dimethyloxonium, water). Neither scan of the forming bond has a maximum.
  - *[2,3]-Rearrangement of a sulfonium ylide* and *SN2 at a benzylic carbon* (benzyl bromide + hydroxide). In both the IRC from the TS found does not run between the two intermediates.
  - *Corey–Chaykovsky epoxidation* (dimethylsulfonium methylide + formaldehyde, DMSO). The addition scan passes, but the IRC of the ring closure from the betaine does not run between the two intermediates.
  - *Torquoselectivity* (3-methylcyclobutene, the methyl turned outward or inward). From either definition the search finds the same TS (−667.9 cm⁻¹, 41.2 kcal/mol), which turns the methyl outward to the E diene; the inward TS is not found, so there is no comparison to show and nothing beyond the trans lesson.
  - *SN2 next to a carbonyl* (chloroacetone + iodide, acetone, against 1-chloropropane). The chloroacetone scan has no maximum, so the pair could not be built; 1-chloropropane alone passes (17.7 kcal/mol) but repeats the Finkelstein lesson.
  - *[2,3]-Wittig rearrangement* (the carbanion of allyl methyl ether, THF). The IRC from the TS found does not end at both intermediates.
  - *Divinylcyclopropane rearrangement* (cis-1,2-divinylcyclopropane → cyclohepta-1,4-diene). The scan of the forming C–C bond has no maximum.
  - *Acyl substitution in one step* (methoxide + acetyl chloride, methanol). The TS the search finds is a proton transfer: the methoxide takes a proton from the acetyl's methyl instead of adding to the carbonyl.
  - *Acid-catalysed hydration* of 2-methylpropene (hydronium and two waters, three scans). The placed complex of four molecules does not minimize: the optimizer's internal-coordinate step fails.
  - *Diimide + ethylene* (a syn transfer of two hydrogens). There is no barrier at GFN2-xTB: the stacked complex relaxes straight on.
  - *Neutral oxy-Cope* (hexa-1,5-dien-3-ol, to compare with the anionic lesson). From either enantiomer's embedding the search finds a boat TS, which passes every gate (23.0 kcal/mol). Starting from a named chair fold, it finds the chair, 7.5 below the boat, but the IRC stalls on both sides and the path fails the TS-highest-frame and smoothing checks. A lesson through a boat would teach the wrong TS, so it is not built.
  - *Thiolate against methoxide* as a nucleophilicity pair (+ bromomethane, methanol). GFN2-xTB gives methoxide the lower barrier from the complex (1.85 against 2.28 kcal/mol), the opposite of the order in protic solvents, and the methoxide path fails the pace check. The thiolate is a lesson on its own, without the comparison.
  - *Osmium tetroxide + ethylene* (the [3+2] step of syn dihydroxylation). The TS the search finds is not the cycloaddition: both IRC branches return to complexes of the two molecules.
  - *The (2E,4Z,6Z)-octatriene closure* (to trans, the partner of the E,Z,E lesson). From two named folds GFN2-xTB finds only a conrotatory TS, 38.7 kcal/mol up, that closes to the cis product, which is the thermally forbidden path. The disrotatory TS to trans was not found.
  - *Tetrazine + ethylene* (inverse-demand Diels–Alder). There is no barrier at GFN2-xTB: the stacked complex relaxes straight into the adduct.
  - *Aromatic Claisen rearrangement* (allyl phenyl ether → 6-allylcyclohexa-2,4-dienone). The scan of the forming C–C bond has no maximum, from the embedded conformer or from a named chair-like fold.
  - *Mislow–Evans [2,3]-shift* (allyl methyl sulfoxide → allyl methanesulfenate). It passes every gate (TS −350.0 cm⁻¹, 13.1 kcal/mol), but GFN2-xTB puts the sulfenate 2.1 below the sulfoxide, where the equilibrium lies far on the sulfoxide's side (the sulfenate has to be trapped). A lesson would show the wrong direction, so it is not built.
  - *Ketene + ethylene* ([2+2], cyclobutanone). The TS is very asynchronous (C···C 1.66 and 2.34 Å) and its mode overlaps the forming bonds at 0.360, under gate 2's 0.5.
  - *SN2 at an allylic carbon* (allyl bromide + hydroxide). Its barrier is 1.6 kcal/mol below 1-bromopropane's (4.2 against 5.8), the right way, but the TS is soft (−180.1 cm⁻¹ after a refinement) and gate 5 fails: the bromide's arrow grows after the TS region.
  - *Ester pyrolysis* (ethyl formate → ethylene + formic acid, a six-membered syn elimination). The relaxed scan of the forming O–H bond has no maximum from the named conformer.
  - *SN2 with cyanide* (cyanide + bromoethane, DMSO and then water). The relaxed scan of the forming C–C bond has no maximum in either solvent.
  - *Radical hydrogen abstraction*, Cl· or Br· + methane (a doublet). At GFN2-xTB neither has a maximum along the H–X scan: Br· climbs 17.7 kcal/mol to the products with the TS merged into them. As a qualitative scan it fails too, since the relaxed Br···H–CH3 complex does not match either intermediate's bond graph. Arrows for single electrons (fishhooks) are not supported either.

## 3. Non-reaction modules

### Conformation (C)
- **C1 Butane rotation.** A relaxed C1–C2–C3–C4 dihedral scan from 0° to 360° in 10° steps (GFN2-xTB). It gives the torsional profile and the frames for the Newman exercises.
- **Built (W6), C1.** `content/reactions/c1-butane.yaml`, in the gas phase. A full turn as three irc steps, anti → gauche → gauche → anti, rather than one scan:
  - each eclipsed conformation is then a computed TS, marked ‡ in the energy panel, and the lesson holds on each staggered conformer;
  - each step's TS guess is the highest point of a relaxed scan of the dihedral (5° steps);
  - TSs: H/CH₃ eclipsed at ±120°, −114.4 cm⁻¹; syn at 0°, −174.3 cm⁻¹;
  - energies from anti: gauche +0.60 kcal/mol, H/CH₃ eclipsed +2.57, syn +4.95. Textbooks give about 0.9, 3.6–3.8 and 4.5–6. GFN2-xTB has the order right but puts the H/CH₃ eclipsing about 1 kcal/mol low;
  - the default view is the Newman projection along C2→C3, turned 20° aside so that C3 shows; C1 and C2 stay still, and only the far side turns;
  - 3 × 150 frames; it builds in 14 s.
- **C2 Cyclohexane chair flip (methylcyclohexane, axial ↔ equatorial).**
  - Path: chair → half-chair → twist-boat → chair, computed as a chain-of-states or a constrained scan.
  - If too costly, a schematic interpolation labeled schematic. This is item 6 on the cut list.
- **Built (W6), C2.** `content/reactions/c2-chair-flip.yaml`, in the gas phase. Two irc steps: the axial chair → half-chair → twist-boat, then twist-boat → half-chair → the equatorial chair.
  - A relaxed scan of one ring dihedral would not do as the path. It climbs to the half-chair, then drops 5 kcal/mol between two points into the twist-boat. So the scan only gives the TS guess, and each step is an IRC from a Sella saddle.
  - Step 1 turns C6–C1–C2–C3, next to the methyl; step 2 turns C3–C4–C5–C6, across the ring. A twist-boat lies next to both chairs, so the boat is not on the way.
  - Half-chair 1: −160.2 cm⁻¹, 9.75 kcal/mol above the axial chair. Twist-boat: +3.81. Half-chair 2: −230.5 cm⁻¹, +9.50. Equatorial chair: −1.51.
  - From the equatorial chair, that is: half-chairs 11.3 and 11.0, twist-boat 5.3, axial chair 1.5. Textbooks give about 10.8, 5.5 and 1.7 (cyclohexane's half-chair and twist-boat, methyl's A-value). GFN2-xTB is close on all three.
  - The default view looks at the ring edge-on from 20° above, C1 on the right with its axial methyl up.
  - 2 × 150 frames; it builds in 24 s.
- **Added (14 Dec), C1.** Three more rotations, gas phase, one irc step each:
  - *Ethane* (`c1b-ethane.yaml`): staggered → eclipsed → staggered, H3–C1–C2–H4 from 180° to 60°. TS −292.9 cm⁻¹ at 120°, 2.6 kcal/mol (experiment about 2.9).
  - *An amide C–N bond* (`c1c-amide.yaml`): N-methylacetamide, trans → cis. The lone pair's overlap with C=O makes the barrier 19.9 kcal/mol (experiment 18–21), against ethane's 2.6. Cis lies only 0.6 above trans at GFN2-xTB (experiment about 2.5). The TS (−194.5 cm⁻¹) has the nitrogen pyramidal; the scan to it snaps once, 15 kcal/mol down, which is why the path is the IRC.
  - *Biphenyl* (`c1d-biphenyl.yaml`): twisted +42° → planar → −42°. TS −88.6 cm⁻¹, 2.7 kcal/mol (experiment about 1.5–2; the twist about 44°).
  - *2,2'-Dimethylbiphenyl* (`c1e-dimethylbiphenyl.yaml`): twisted 96° → planar, methyls passing hydrogens → −96°. TS −105.5 cm⁻¹, 19.8 kcal/mol (experiment about 18): the hindered rotation behind atropisomers.
  - *Butadiene* (`c1g-butadiene.yaml`): s-trans → s-cis, the shape a Diels–Alder diene must take. s-cis lies 2.1 kcal/mol up, twisted only 18° (about 35° measured); the TS at 96° lies 5.4 up (experiment: about 3 and 6). TS −161.3 cm⁻¹.
  - *An ester C–O bond* (`c1h-ester.yaml`): methyl formate, Z → E. E lies 5.3 kcal/mol up and the TS 16.1 (experiment: about 4.8 and 13). TS −308.8 cm⁻¹. Why lactones, forced E, react faster.
  - *N,N-Dimethylformamide* (`c1j-dmf.yaml`): the C–N rotation that swaps its two methyls, slow on the NMR timescale. TS −226.7 cm⁻¹, 22.1 kcal/mol (experiment about 21).
  - *1,2-Dichloroethane* (`c1k-dichloroethane.yaml`): anti → gauche. Anti is the more stable, gauche 1.4 kcal/mol up (about 1.1 measured); TS −86.0 cm⁻¹, 3.0. The chlorines' preference for anti is what the difluoro case would have reversed.
  - *Tried, not built:* the gauche effect in 1,2-difluoroethane. GFN2-xTB puts gauche 0.94 kcal/mol above anti, where it lies about 0.8 below.
  - *Tried, not built:* ammonia's inversion. The definitions name conformers by dihedrals along bonds, and an inversion is no rotation about a bond.
- **Both.** The conformers are named in the definition by dihedrals. The build takes, of 30 ETKDG embeddings, the one closest to those values and minimizes it. When none comes within 30°, as for a cis amide (ETKDG embeds every amide trans), the closest is first turned rigidly to the named values about each b–c bond not in a ring. (A reaction step's named conformer is not turned: one that is no minimum is held, as for the 6π closure.) Each IRC must end, minimized, at the conformers the step joins, or the build fails. The energy panel names the conformers instead of reactants, I and products. Exercises are not built yet.
- **Exercises.** EX-C01 to EX-C05 ([exercise catalog](07-exercise-catalog.md)).

### Stereochemistry (S)
Static molecules, with geometries optimized by MMFF and then GFN2-xTB. No reaction path. The scaffold library for generated variants:

- butan-2-ol and 2-bromobutane;
- alanine and lactic acid;
- glyceraldehyde;
- 2,3-dibromobutane (meso form and the chiral pair);
- tartaric acid;
- cis/trans-1,2-dimethylcyclohexane;
- (E)/(Z)-but-2-ene;
- substituted halo-alkanes produced by the variant generator (T4.2.1).

Exercises: EX-S01 to EX-S08.

- **Built (W6).** Nine lessons, one per scaffold, `content/reactions/s1-bromobutane.yaml` to `s9-butene.yaml`, in the gas phase. The variant generator is not built.
  - Each stereoisomer is a `static` step: one frame, from its intermediate to itself. It is embedded, minimized at GFN2-xTB, and checked by gate 3, its R/S and E/Z read from 3D.
  - The isomers stand in one row. An enantiomer that follows its partner is built as that one's exact mirror image, with the mirror plane between the two, so a pair stands as a textbook draws it and has the same energy.
  - Every other isomer gets its own view: its heavy atoms' largest axis across, or a ring seen edge-on, as a chair is drawn. It is then turned half a turn about a view axis, if that puts it nearer the first isomer.
  - The lesson works out from the SMILES which pairs are enantiomers or diastereomers, and which isomers are meso.
  - The client shows all the isomers at once, with an R/S badge by each stereocentre, E/Z by the double bond, a short name under each ("(2R,3R)", "meso (2R,3S)"), and the mirror. Its panel lists the isomers, whether each is chiral, their energies and how each pair relates.
  - Diastereomer energies at GFN2-xTB, for the conformer shown:
    - Z-but-2-ene +1.53 kcal/mol above E;
    - cis-1,2-dimethylcyclohexane +1.42 above trans (diequatorial);
    - meso-2,3-dibromobutane +0.03 above (2R,3R), both anti;
    - meso-tartaric acid −0.72, which depends on the embedded conformers and their hydrogen bonds.
  - Each lesson builds in about a second.

## 4. Questions for the instructor (meeting checklist, S12)

1. Which textbook and edition does CHEM 206/207 use? We follow its arrow and stereo conventions.
2. Approve each default substrate above, or name the one used in lectures.
3. SN2: hydroxide in water, or a polar aprotic example?
4. Bromonium formation: two or three arrows?
5. Proton transfers: show as separate steps, or summarize?
6. Hydroboration: is the oxidation as a summary step acceptable?
7. Diels–Alder: is either cyclic arrow direction accepted?
8. Carbonyl addition: cyanohydrin or NaBH₄ reduction?
9. Epoxide opening: 2,2-dimethyloxirane only, or add a chiral example?
10. Could you review the compiled paths and arrows for 45 minutes in W6 (30 Nov – 6 Dec)? Could you help us reach students for the study (W6–W7 announcement)?
11. At GFN2-xTB the separated reactants of E2 and of Diels–Alder lie above the TS (by 1.5 and 8.2 kcal/mol), because the method overbinds the complexes and underestimates these barriers. Both lessons therefore start at the reactant complex, with no approach, and label their energies qualitative. Is that acceptable, or would you rather see the approach with a schematic energy profile, labelled as such?
12. Carbonyl addition at GFN2-xTB: the addition of cyanide has no barrier and is about 60 kcal/mol too exothermic, and water cannot protonate the alkoxide (uphill, as the pKa values also say). The lesson shows both steps as qualitative scans. Would you rather see hydride from NaBH₄ (question 8), protonation by HCN as textbooks often draw it, or the energy profile hidden for this module?
13. Bromine addition at GFN2-xTB: with one Br₂ in implicit CH₂Cl₂ the bromonium does not form. There is no TS; the bromonium and bromide lie about 24 kcal/mol above the Br₂ complex and collapse to the cis dibromide; and the free bromonium opens to a β-bromo carbocation. A second Br₂, Br₃⁻ leaving, does not converge at this level either. It is now built as a schematic lesson, labelled so (summary steps: structures and arrows, no computed path, no energies), for you to look at. Would you accept it? Or should we compute it with DFT?
14. Where GFN2-xTB gets an ordering wrong, should the lesson be shown? For furan + maleic anhydride it puts the exo TS 0.39 kcal/mol below the endo TS, so the faster endo addition is not reproduced (the exo adduct's greater stability is). We built the pair and say so in the lesson. A Mislow–Evans lesson was not built, since it reverses the sulfoxide–sulfenate equilibrium. Barriers are generally too low (Huisgen 10–13 against about 25; Diels–Alder 6.7 against 27), and the lessons label energies qualitative.
15. SN1's energy profile at GFN2-xTB comes from relaxed scans, and its highest point lies on water's capture of the tert-butyl cation (20.3 kcal/mol), not on the ionization (19.1). So the exercise that asks for the rate-determining step on the profile (EX-R2-PROFILE) is not built. Should the ionization be computed with a proper TS search (or DFT), or should the exercise mark the RDS on a schematic profile, labelled as such?
16. The approach exercises use windows that fit the computed paths: SN2 accepts 150–180° (the computed TS has O–C–Br at 160°, against the catalog's 160° minimum), and cyanide addition accepts 95–120° within 30° of the carbonyl's normal. Are these the angles you would accept from a student?
