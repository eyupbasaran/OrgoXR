# client

The OrgoXR client: one three.js/WebXR app for Meta Quest 3 (passthrough mixed reality) and desktop browsers. It plays lesson packages ([docs/build/01-architecture.md §3](../docs/build/01-architecture.md#3-lesson-package-v1)): SN2, SN1 in three steps, E2, hydroboration (its first step), Diels–Alder, both epoxide openings, the two-step carbonyl addition, E2 to the Z alkene, the exo Diels–Alder, the Claisen and Cope rearrangements, a [1,5]-hydrogen shift, electrocyclic ring openings (cis and trans) and closing, the parent Diels–Alder, a para and a meta Diels–Alder, two Huisgen azide–alkyne cycloadditions, the Nazarov cyclization, E1, an epoxide closure, an aldol addition, the Cope elimination, the Finkelstein SN2, a nitrone cycloaddition, the anionic oxy-Cope, furan Diels–Alder endo and exo, SN2 against E2, an SN2 at a hindered carbon, a nitrile oxide cycloaddition, the (R,R) Cope, a Diels–Alder with an alkyne, SN2s with azide, a thiolate and a phosphine, chloroethane against bromoethane, a decarboxylation, a keto–enol tautomerization, the Hofmann elimination and the Hofmann rule pair, tetrahydrofuran and tetrahydropyran closures, a [1,7]-hydrogen shift, butadiene + acrylonitrile, an 8π electrocyclic closure, ethane, amide, biphenyl and 2,2'-dimethylbiphenyl, butadiene and ester rotations, a sulfoxide elimination, an oxetane closure, an intramolecular Diels–Alder, cyclopentadiene, cyclohexadiene, 2,3-dimethylbutadiene and furan + ethylene, an oxa-Diels–Alder, butadiene + p-benzoquinone and + maleic anhydride, diazomethane + acetylene, hydroboration of propyne, ethylene oxide + ammonia, the DMF and 1,2-dichloroethane rotations, a thiirane closure, methyl azide + ethylene, a pyrrolidinium closure, an enolate's C- and O-alkylation, episulfonium and aziridinium closures, the carbonyl-ene reaction, the Meisenheimer rearrangement, a hetero-Diels–Alder, a 1,3-dipolar cycloaddition, an ene reaction, the Menshutkin SN2, an SN2 in a ring, the Williamson ether synthesis, hydroboration of propene, an E2 at a tertiary carbon, E2 to the Zaitsev and to the Hofmann alkene, a carbocation hydride shift, butane's rotation, the chair flip and nine stereochemistry lessons so far, from [`tests/fixtures/`](tests/fixtures/).

This is the first WebXR slice. ADR-02 still picks the client at G1, after spike S09, and the S09 frame-rate measurements are still to be made. The fallback is a single Unity project ([ADR-02](../docs/plan/05-decisions.md)).

## Run it

It needs Node 20 or later (tested with 24). From the repository root:

```bash
npm --prefix client install
npm --prefix client run dev        # desktop, at http://localhost:5173
npm --prefix client test           # vitest
npm --prefix client run typecheck
```

### Screenshot check

`npm --prefix client run screenshots -- --base <url>` opens every authored lesson (`--all` adds the generated practice lessons; `--only id,id` picks some; `--storyboards` also saves each lesson's storyboard sheets, one PNG per step, in `client/screenshots/storyboards/`) in a headless Chromium at 1280×800, checks that it starts (the page names the lesson, nothing like "Could not start", no error thrown or logged to the console), and saves a screenshot of each in `client/screenshots/`. It speaks the DevTools protocol over the browser's own WebSocket, so it needs no package. It uses Edge on Windows and `google-chrome` elsewhere (`--browser <path>` or `BROWSER` picks another). Serve the client first: `npm run build && npx vite preview --port 4173` (the default `--base`), or the dev server. Each line also gives the frame's draw calls and triangles (from `renderer.info`, which the page exposes as `window.__orgoxrStats()`), and the end the median and the most, for NFR-04's budget of about 20 draw calls per eye. CI runs it on every pull request and keeps the screenshots as an artifact. Comparing them with stored images is not done yet.

### Hosting the built client

`npm --prefix client run build` writes a static site to `client/dist/`, every committed lesson included; any host that serves HTTPS can serve it (Quest Browser enters mixed reality only over HTTPS). A host that serves no binary files, such as a Claude artifact, takes `npm --prefix client run build:text`: each `lesson.bin` is written as base64 text beside it (`lesson.bin.base64.txt`), and the client reads that when it finds no `lesson.bin`. Inside a Claude artifact the page runs in a sandboxed frame, so the lessons play on the desktop, but mixed reality does not start.

### On the Quest 3

1. **Network.** Put the laptop and the headset on the same Wi-Fi. School networks often stop devices from reaching each other; a phone hotspot works.
2. **Serve.** Run `npm --prefix client run quest`. It serves over HTTPS on every network address and prints them; the Wi-Fi one looks like `https://192.168.1.111:5173`.
3. **Firewall.** The first time, Windows asks whether Node.js may accept connections on private networks. Allow it.
4. **Open.** In Quest Browser, open the Wi-Fi address. The certificate is self-signed, so the browser warns once: choose Advanced, then Proceed.
5. **Enter.** Press **Enter mixed reality** and allow what the headset asks for.

## Controls

**In mixed reality.** The molecule appears 65 cm ahead of you, a little below your eyes, with the energy panel under it. The first time, a small card to the left lists what to try (set the lesson on your desk, hold the molecule, scrub); each line is struck through once done, and the card goes when all are.

- **Panel.** Point with a controller and pull the trigger, or pinch with your hand:
  - Play/Pause, the speed (0.25× to 2×) and Recenter;
  - anywhere on the energy curve, to jump there; hold and drag to scrub.
- **Grab.** Squeeze the grip, or pinch while pointing at the molecule; turn your hand to turn it. The molecule brightens a little while you point at it, and more while you hold it.
- **Scale.** Grab with both hands, then pull them apart or together.
- **On the desk.** Point at your desk: a small ring shows where the ray meets a level surface. Pull the trigger (or pinch) there, away from the panels and the molecule, and the stage is set down on the desk, facing you, the panel just above it. Recenter brings it back in front of you. This needs the headset's hit testing; without it the stage stays in front of you.
- **Move a panel.** Point at a panel where it has no button and pull the trigger (or pinch), or squeeze the grip while pointing at it: it follows your hand and stays where you let go. Recenter puts every panel back. On the desktop, drag a panel where it has no button.

**Lessons.** The menu under the title switches between the lessons, grouped as conformations, stereochemistry and reactions (the camera stands back so no atom goes under the header), before or after entering mixed reality; `#r3-e2` (or `?lesson=r3-e2`) in the address opens one directly. `npm run lessons` copies the committed packages into `public/lessons/` and lists every package there in `public/lessons/index.json`, so a lesson that `orgoxr build` has just written appears too.

**Exercises.** A lesson with exercises has an **Exercise** button on its panel; the exercise panel then takes the panel's place until **Exit** or **Done**. Each task follows one loop: commit an answer and press **Check** (or R/S), ask for a **Hint** (two levels), retry; after the third wrong answer the answer is shown.

- **Stereochemistry (EX-S02, EX-S01).** One isomer at a time, turning about the highlighted stereocentre: turn it so the lowest-priority group points away from you (by hand, or by dragging on the desktop), then call the centre R or S. The priorities are numbered afterwards, or with the second hint. **Next** goes on to the next stereocentre, then the next isomer.
- **Rank (EX-S03).** Between the two, pick the four groups from the highest priority to the lowest; the molecule turns so all four are in sight.
- **More stereochemistry (EX-S04 to S09).** After the isomers: turn the molecule until it looks like its wedge-dash drawing, shown beside the panel; label both centres at once; superimpose the left molecule on the right one by turning it, or press **Cannot be done**; say how two isomers relate (a meso isomer is shown beside its mirror image); swap two groups on a centre (pick one atom bonded to it, then another) to turn R into S; call an alkene E or Z.
- **Conformations (EX-C01, EX-C02, EX-C04, EX-R6-SCIS).** Turn the front carbon of butane to anti, or to gauche, or butadiene to s-cis, with the dial, or hold the bond (or an atom that turns with it) and twist: drag across with the mouse, or roll the hand holding the trigger in the headset. EX-C04 draws a Newman projection on the panel: set the conformation with the dial, then turn the molecule to the view drawn (Newman view lines up the bond).
- **Along the lesson (EX-C03, EX-C05, EX-C06, EX-C07, EX-R1-PROFILE).** The dial (or ← and →) moves through every frame of the lesson. For a point on the energy profile (butane's highest-energy conformation, a half-chair, the SN2's TS) the panel draws the profile and the knob rides on it; for the chair flip, stop where the methyl is equatorial on a chair. To rank butane's conformations, press anti, gauche and syn in order of energy; each shows itself as it is pressed.
- **Predictions (EX-R1-PRODUCT, EX-R3-PRODUCT, EX-R4-PRODUCT, EX-R5-REGIO, EX-R7-REGIO, EX-R6-ENDO, EX-R2-FACES).** R or S for the SN2 product, E or Z for the alkene, cis or trans for the dibromide, endo or exo, what the two faces of a carbocation give, or pick the carbon the reagent bonds to (click it, or press on it with the trigger or a pinch); then the step plays.
- **Approach (EX-R1-APPROACH, EX-R4-APPROACH, EX-R8-APPROACH).** The nucleophile waits on the left; turn the substrate so it can attack (from the back for SN2 and for the bromonium ion, onto a face at the Bürgi–Dunitz angle for a carbonyl), then Check; then the step plays.
- **Draw the arrows (EX-R1-ARROWS, EX-R2-ARROWS, EX-R3-ARROWS, EX-R4-ARROWS, EX-R5-ARROWS, EX-R6-ARROWS, EX-R7-ARROWS, EX-R8-ARROWS).** Drag from where an electron pair starts (an atom, for its lone pair, or a bond) to where it goes (an atom or a bond), or pick the two in turn: a curved arrow appears. In the headset, press (trigger or pinch) on the start and let go on the end, or press each in turn. A drag that starts on a bond or atom draws, and does not turn the molecule; while it is held, the site under the pointer is ringed and a faint arrow snaps to it. Undo and Clear fix mistakes; Check compares the set with the textbook one and its accepted alternatives, and names the error when it is neither. Then the step plays.
- **E2 (EX-R3-ANTI).** The front carbon starts gauche: turn it with the dial (or ← and → on the desktop) until the C–Br bond is anti-periplanar to the C–H the base pulls on. **Newman view** looks down the C–C bond. Once it passes, the atoms turn on to the computed start and the elimination plays.
- Every check, hint and shown answer is kept in the browser's local storage, with no personal data.

**Schematic lessons.** Bromine addition has no computed path (its steps are summary steps). The title line says so, the panel draws a dashed line to scrub along instead of an energy profile, and the storyboard gives no energies. Its charges and bond orders are those of the Lewis structures.

**Storyboard.** Add `?storyboard` to a lesson's address (`?lesson=r1-sn2&storyboard`) for its contact sheets, the chemistry reviewer's view (FR-P12): for each step, the approach, 25 %, TS, 75 % and departure drawn by the app's renderer, with the frame, reaction coordinate and energy, and the step's energy profile with those frames marked and each arrow's window shaded. **Save image** keeps a PNG per step.

**Depth.** Each atom is drawn darker the more atoms are close round it, worked out each frame, so the buried middle of a molecule recedes and its rim stands out. It stands in for the baked ambient occlusion of the visual design, which the pipeline does not write yet.

**View options.** The panel's **View** button shows, in the plot's place: Hydrogens (hide those that take no part), Arrows (with a lobe on each lone pair an arrow starts from, fading as the arrow draws on), Labels (each atom's element and map number), Charges (δ+ and δ− from the computed charges, a whole + or − on an ion, each with a soft halo of its colour), Focus (dim and shrink the atoms that take no part) and the drawing style (ball and stick, sticks, space-filling, changing smoothly). On the desktop the keys H, A, L, C, F and S do the same, on every lesson.

**First run.** A card at the top right lists what can be done; each hint is ticked off and goes once done, and the browser remembers it. **Got it** closes the card.

**On the desktop.** Drag to orbit and use the wheel to zoom (during an exercise, dragging turns the molecule instead, and Shift-drag turns it in the screen's plane). Click the panel, or use the bar:

- Space plays and pauses;
- ← and → step a frame;
- 1–4 pick a speed.
- on a lesson of several steps, the Step menu plays from the start of the step chosen, and ‹ › (or [ and ]) go to the previous or next step.
- R starts recording mode, for demo videos: the page's controls and the cursor hide, and the camera sways slowly from side to side; R or Esc ends it. `?record` in the address starts in it.

## What it shows

Everything follows [03-visual-design.md](../docs/build/03-visual-design.md) and [04-animation.md](../docs/build/04-animation.md):

- **Molecule.** The computed step, ball-and-stick in the OrgoXR palette, with outlines. SN2: the hydroxide comes in from 6.5 Å, the IRC path, and the bromide leaves to 6.5 Å. E2: from the complex, ethoxide takes the hydrogen anti to the bromine as the π bond forms and Br⁻ leaves; then ethanol and bromide leave the alkene together. Diels–Alder: from the stacked complex, the maleic anhydride over the diene with its anhydride over C2=C3 (endo), both C–C bonds form at once and the ring closes. Hydroboration: BH₃ over the alkene, B adds to the less substituted carbon and an H to the other, from the same face. Carbonyl addition, in two steps: cyanide comes in along the Bürgi–Dunitz line and adds, then the water on the oxygen gives it its proton. SN1, in three steps: the bromide leaves, the playback holds on the flat cation, a water's oxygen bonds to it, and a second water takes the proton. Epoxide opening under base: methoxide comes in and opens the ring at its CH₂, the playback holds on the alkoxide, and the methanol hands it a proton. Epoxide opening under acid: the epoxide takes a proton, methanol comes in behind the more substituted carbon as the ring opens, and another methanol takes the proton. Butane rotation: a full turn about C2–C3 in a Newman view, holding on each staggered conformer. Chair flip: the axial methyl's chair passes a half-chair into the twist-boat, then another into the chair with the methyl equatorial. Positions use Catmull–Rom between frames, and the package's time map slows the motion where the bonds change.
- **Stereoisomers.** A stereochemistry lesson does not play: its isomers stand side by side, an enantiomer pair with the mirror between them. An R/S badge sits by each stereocentre and E/Z by a double bond, a short name ("(2R,3R)", "meso (2R,3S)") under each isomer. The panel lists them, whether each is chiral, their energies and how each pair relates; it has only Recenter, and the bar has no controls.
- **Bonds.** Bonds that stay the same are solid, double and triple bonds as two or three sticks. Changing bonds are dashed, and the dashes follow the Wiberg bond order. Forming and breaking bonds lean towards the arrow colour.
- **Arrows.** Both arrows draw on with their bond's progress: first a faint ghost, then the arrow growing, then a trail. An x-ray pass shows any part hidden behind atoms. [`src/render/curves.ts`](src/render/curves.ts) follows the same rules as the pipeline's `orgoxr.animation.curves`, and a test checks that the two agree.
- **Transition state.** ‡ brackets appear within 1 kcal/mol of the TS energy, or within a quarter of the barrier when that is less: Diels–Alder climbs only 1 kcal/mol at GFN2-xTB, and the brackets would otherwise show from its first frame.
- **Steps.** A lesson of several steps plays them in turn and holds 1.5 s on each intermediate between them. The panel's caption names the step playing or the intermediate held, and ← and → step frames across the joins. Each step starts on the last frame of the one before, but bond styles are per step: a bond that changes in one step and not the next switches style at the join.
- **2D panel.** Beside the energy panel, the skeletal formula of the lesson, in the pipeline's layout: every atom keeps its place. The bonds that change are drawn as in 3D (solid for the whole bond order, dashes filling for the fraction, leaning towards the arrow colour when they form or break), the arrows draw on with the 3D timing, and the wedges and formal charges are those of the step's start until its TS, then of its end. Point at an atom, in 3D or on the panel (the mouse, or a hand's ray), and it is ringed in both. The textures are drawn when the lesson loads; playback only swaps them and moves meshes. Stereochemistry lessons keep their isomer panel instead.
- **Electron density.** A lesson with `density.json` (SN2, Diels–Alder) has a **Density** button on its panel (D on the desktop) that goes round three views and off again; while one shows, the button names it and the subtitle explains it.
  - **Total**: the valence density, a lavender cloud of about a hundred Gaussian splats. Each splat's quad covers exactly what its integral along the line of sight absorbs, and the cloud has one colour, so the splats are drawn in any order without sorting ([`src/render/cloud.ts`](src/render/cloud.ts)).
  - **Bonding**: ± isosurfaces of the deformation density at ±0.1 e/Å³, blue where bonding gathers electrons and red where it takes them away.
  - **Change**: ± isosurfaces at ±0.05 e/Å³ of what has changed since the step began, with the density at the start carried along by the atoms: blue where electrons have gathered, red where they have left.

  Splats move with their atoms and are interpolated between the keyframes the pipeline computed; surfaces move with their nearest atoms and fade from one keyframe to the next. `density.bin`, 5 to 7 MB, is fetched when the layer is first shown. The surfaces are in it as triangle meshes, so the client computes none.
- **Energy panel.** The whole lesson's profile, each step with an equal share of the axis, intermediates marked I, scanned steps shaded "scan · qualitative" and interpolated frames shaded "interpolated"; a dot that follows playback, and the buttons. A lesson about conformations names its ends and the conformers between steps instead (anti, gauche, twist-boat), and its caption says "Conformer". Its texture is drawn only when the play state, the speed or the caption changes, never during playback.

## Layout

```text
src/
  main.ts           scene graph and frame loop
  lesson/           package loader; timeline (holds, speeds, Catmull–Rom sampling)
  render/           atoms and bonds, arrows and their curves, ‡ brackets, palette
  ui/               the 3D energy, isomer and 2D panels (skeletal.ts: the 2D panel's geometry); the desktop overlay
  exercise/         exercises: the flow, the panel, the validators, the scene controller and the attempt log
  xr/               the immersive-ar session and placement in front of the viewer
  interact/         controllers, hands and the mouse
tests/              vitest; fixtures/ holds the committed lesson packages
scripts/lessons.mjs copies tests/fixtures/* to public/lessons/ before dev, quest and build
scripts/screenshots.mjs opens every lesson headless, checks it starts, and saves its screenshot
```

## Not yet

- charge halos and lone-pair lobes;
- baked ambient occlusion;
- placement on the desk by hit test;
- a recording mode;
- the S09 frame-rate numbers.
