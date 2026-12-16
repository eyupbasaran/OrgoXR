// OrgoXR client: plays a lesson package in passthrough mixed reality on Meta Quest 3, and in any
// desktop browser. One scene graph serves both:
//
//   stage            in front of the viewer, its +z facing them
//     holder         the molecule's position and scale (Å → m), moved by grabs
//       spin         the molecule's rotation, turned by grabs
//         molecule   the first step's default view; each step's atoms, bonds and arrows in Å
//       brackets     ‡ brackets of each step with a TS, facing the default view
//     panel          the energy profile and buttons
//     skeletal       the 2D panel: the skeletal formula, in step with the molecule (not for stereoisomers)
// The electron density, where a lesson has it, is drawn in the molecule's frame and toggled from the panel.
//
// A lesson of several steps plays them in turn, holding on each intermediate between them with its
// name in the caption. Every step starts on the last frame of the one before, so one view serves all.
// A stereochemistry lesson does not play: its static steps are stereoisomers, shown all at once in the
// row the pipeline laid out, with R/S and E/Z badges, a caption under each, and the mirror between an
// enantiomer pair; its panel lists the isomers and how they relate.
// A lesson with exercises has an Exercise button on its panel: the exercise panel then takes the panel's
// place, and the exercise controller shows the step it is set on until the exercise ends.
import './style.css';
import {
  Group, HemisphereLight, DirectionalLight, Mesh, MeshBasicMaterial, NeutralToneMapping, PerspectiveCamera, PMREMGenerator,
  Quaternion, Raycaster, Scene, Sphere, SphereGeometry, SRGBColorSpace, Vector2, Vector3, WebGLRenderer, type Object3D,
} from 'three';
import { OrbitControls } from 'three/examples/jsm/controls/OrbitControls.js';
import { RoomEnvironment } from 'three/examples/jsm/environments/RoomEnvironment.js';
import { ExerciseController } from './exercise/controller';
import { storyboard } from './storyboard';
import { Annotations } from './render/annotations';
import { Onboarding } from './ui/onboarding';
import { XrHints } from './ui/xrHints';
import { LonePairs } from './render/lonepairs';
import { advanceDisplay, display, toggle, type Toggle } from './render/display';
import { HELD, MousePointer, MouseTurner, Pointers } from './interact/pointers';
import { load, schematic, type Lesson, type Step } from './lesson/package';
import { LessonTimeline, SPEEDS, samplePositions, sampleSeries, type Place } from './lesson/timeline';
import { ArrowView } from './render/arrows';
import { DensityView, describeDensity, loadArrays, loadDensity, type DensityMode } from './render/density';
import { bracketsFor } from './render/brackets';
import { stereoLabels } from './render/labels';
import { MoleculeView } from './render/molecule';
import { INK, atomRadius } from './render/palette';
import { EnergyPanel, PANEL_WIDTH, type Panel, type PanelAction, type PlotLabels } from './ui/energyPanel';
import { IsomerPanel } from './ui/isomerPanel';
import { SkeletalPanel } from './ui/skeletalPanel';
import { Overlay } from './ui/overlay';
import { arSupported, placeInFront, startAR } from './xr/session';
import { DeskFinder } from './xr/desk';

const LESSON = 'r1-sn2'; // the lesson shown without ?lesson=<id> in the address
const SCALE = 0.042; // m per Å: SN2 is then about 40 cm across
const HOLDER = new Vector3(0, 0.05, 0); // m, the molecule above the panel
const PANEL = new Vector3(0, -0.2, 0.03);
const PANEL_TILT = -0.32; // rad, turned up towards the eyes
const HALF_HEIGHT = 0.33; // m: the molecule and the panel, plus room for the page header and the control bar
const HEADROOM = 0.09; // m kept free above the molecule's highest point, for the page header
const HEADER_GAP = 0.04; // of the window's half-height, kept between the page header and the molecule's highest point
const LABEL_ROOM = 1.1; // Å above the highest atom of a stereochemistry lesson, for the word "mirror"
const ROW = 0.75; // m: a row of stereoisomers is shrunk to at most this wide, so three fit beside the panel
const BESIDE = 0.012; // m between the energy panel and the 2D panel
const SKELETAL_TURN = -0.22; // rad: the 2D panel turned a little towards the middle
const TWIST_PER_PIXEL = 0.6; // degrees a held bond turns per pixel the mouse moves across
const SWAY = 14; // degrees either side, in recording mode
const SWAY_PERIOD = 16; // s for a sway there and back

async function main(): Promise<void> {
  const renderer = new WebGLRenderer({ antialias: true, alpha: true });
  renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
  renderer.setClearColor(0x000000, 0); // the page shows through on the desktop, the room in passthrough
  renderer.outputColorSpace = SRGBColorSpace;
  renderer.toneMapping = NeutralToneMapping;
  renderer.xr.enabled = true;
  // the last frame's draw calls and triangles, and what the GPU holds, for the screenshot check (NFR-04)
  Object.assign(window, { __orgoxrStats: () => ({ calls: renderer.info.render.calls, triangles: renderer.info.render.triangles,
    geometries: renderer.info.memory.geometries, textures: renderer.info.memory.textures }) });
  const container = document.querySelector<HTMLElement>('#view')!;
  container.append(renderer.domElement);

  const scene = new Scene();
  const environment = new PMREMGenerator(renderer).fromScene(new RoomEnvironment(), 0.04).texture;
  scene.environment = environment;
  scene.environmentIntensity = 0.55;
  scene.add(new HemisphereLight(0xffffff, 0x30343b, 1.1));
  const key = new DirectionalLight(0xffffff, 2.0);
  key.position.set(0.6, 1.2, 1.0);
  scene.add(key);

  const camera = new PerspectiveCamera(38, 1, 0.01, 30);
  camera.position.set(0, -0.03, 0.95);

  const id = lessonId();
  const lesson = await load(`lessons/${id}`);
  if (new URLSearchParams(window.location.search).has('storyboard')) { // the chemistry reviewer's contact sheets
    renderer.domElement.remove();
    document.querySelector<HTMLElement>('.controls')?.setAttribute('hidden', '');
    await storyboard(lesson, document.body);
    return;
  }
  const steps = lesson.steps;
  const still = steps.every((step) => step.manifest.kind === 'static'); // stereoisomers, shown at once
  const timeline = new LessonTimeline(still ? [] : steps);
  const { manifest } = lesson;
  const subtitle = still ? `${manifest.provenance.method} · ${steps.length} stereoisomers, each minimized`
    : lesson.steps.every((step) => schematic(step.manifest)) ? describe(lesson)
      : `${manifest.provenance.method} · energies qualitative · ${describe(lesson)}`;

  const stage = new Group();
  const holder = new Group();
  const spin = new Group();
  const molecule = new Group();
  const view = steps[0].manifest.view?.quaternion ?? [0, 0, 0, 1];
  const scale = still ? Math.min(SCALE, ROW / widthOf(steps, lesson.elements, new Quaternion(...view))) : SCALE; // m per Å
  holder.position.copy(HOLDER);
  holder.scale.setScalar(scale);
  molecule.quaternion.set(...view);
  const views = steps.map((step) => ({
    atoms: new MoleculeView(step, lesson.elements),
    arrows: withLonePairs(new ArrowView(step), step, lesson.elements),
    brackets: step.manifest.ts_frame !== null ? bracketsFor(step, lesson.elements, new Quaternion(...view)) : null,
  }));
  for (const shown of views) molecule.add(shown.atoms.group, shown.arrows.group);
  const labels = still ? stereoLabels(lesson) : null;
  const annotations = still ? null : new Annotations(lesson); // names and charges on the step playing
  if (annotations) molecule.add(annotations.group);
  if (labels) {
    views.forEach((shown, k) => shown.atoms.update(steps[k].positions, 0));
    molecule.add(labels);
  }
  spin.add(molecule);
  holder.add(spin, ...views.flatMap((shown) => (shown.brackets ? [shown.brackets.group] : [])));
  let active = -1;
  const activate = (index: number) => {
    views.forEach((shown, k) => {
      shown.atoms.group.visible = k === index;
      shown.arrows.group.visible = k === index && display.arrows;
    });
    active = index;
  };
  const density = still ? null : await loadDensity(`lessons/${id}`);
  if (density?.exercises) manifest.exercises = [...(manifest.exercises ?? []), ...density.exercises];
  const exercisable = (manifest.exercises?.length ?? 0) > 0;
  const densityView = density ? new DensityView(density, steps, () => loadArrays(`lessons/${id}`, density)) : null;
  if (densityView) molecule.add(densityView.group);
  const extras = [...(exercisable ? ['exercise' as const] : []), ...(density ? ['density' as const] : [])];
  const panel: Panel = still ? new IsomerPanel(lesson, manifest.title, subtitle, exercisable)
    : new EnergyPanel(steps, manifest.title, subtitle, plotLabels(lesson), extras);
  const showDensity = (mode: DensityMode | null) => { // total, bonding, change, none: the button and D go round them
    if (!density || !densityView) return;
    void densityView.show(mode);
    const shown = mode && describeDensity(density, mode);
    (panel as EnergyPanel).setDensity(shown ? shown.name : null, shown ? shown.legend : '');
  };
  window.addEventListener('keydown', (event) => {
    if (event.code === 'KeyD' && densityView && !exercises.active) showDensity(densityView.next);
    // the view options (FR-L09): hydrogens, arrows, labels, charges, focus, and the drawing style
    const keys: Record<string, Toggle> = { KeyH: 'hydrogens', KeyA: 'arrows', KeyL: 'labels', KeyC: 'charges', KeyF: 'focus',
      KeyS: 'style' };
    const target = event.target as HTMLElement | null;
    if (keys[event.code] && !event.ctrlKey && !event.metaKey && target?.tagName !== 'SELECT' && target?.tagName !== 'INPUT') {
      toggle(keys[event.code]);
      hints.mark('view');
    }
  });
  const panels: Panel[] = [panel]; // those the pointers can press; the exercise panel joins them
  panel.mesh.position.copy(PANEL);
  panel.mesh.rotation.x = PANEL_TILT;
  stage.add(holder, panel.mesh);
  const skeletal = !still && manifest.depiction_2d ? new SkeletalPanel(lesson) : null;
  if (skeletal) {
    // the two panels side by side, together centred under the molecule and level with each other
    panel.mesh.position.x = PANEL.x - (BESIDE + skeletal.width) / 2;
    skeletal.mesh.position.set(panel.mesh.position.x + PANEL_WIDTH / 2 + BESIDE + skeletal.width / 2, PANEL.y, PANEL.z);
    skeletal.mesh.rotation.set(PANEL_TILT, SKELETAL_TURN, 0, 'YXZ');
    stage.add(skeletal.mesh);
    void skeletal.load(renderer);
  }
  // A stereochemistry lesson's drawing, beside the exercise panel only while an exercise asks to match it (EX-S08)
  const drawing = still && manifest.depiction_2d && manifest.exercises?.some((key) => key.id === 'EX-S08')
    ? new SkeletalPanel(lesson) : null;
  let drawn: number | null = null; // the isomer it shows, or null when it is hidden
  let drawingLoaded = false;
  const showDrawing = (index: number | null) => {
    drawn = index;
    if (!drawing || !drawingLoaded) return;
    drawing.mesh.visible = index !== null;
    if (index !== null) drawing.update(index, 0, 0);
  };
  if (drawing) {
    drawing.mesh.position.set(PANEL.x + PANEL_WIDTH / 2 + BESIDE + drawing.width / 2, PANEL.y, PANEL.z);
    drawing.mesh.rotation.set(PANEL_TILT, SKELETAL_TURN, 0, 'YXZ');
    stage.add(drawing.mesh);
    void drawing.load(renderer).then(() => {
      drawingLoaded = true;
      showDrawing(drawn);
    });
  }
  scene.add(stage);
  // the panels can be carried (FR-U04); Recenter puts them back where they started
  const movable: Object3D[] = [panel.mesh, ...(skeletal ? [skeletal.mesh] : []), ...(drawing ? [drawing.mesh] : [])];
  const homes = movable.map((mesh) => ({ mesh, position: mesh.position.clone(), quaternion: mesh.quaternion.clone() }));

  const extent = reachOf(steps, lesson.elements);
  const reach = () => new Sphere(holder.getWorldPosition(new Vector3()), extent * holder.scale.x);
  const halfWidth = Math.max(widthOf(steps, lesson.elements, new Quaternion(...view)) / 2 * scale + 0.03, // m, over the whole lesson
    skeletal ? skeletal.mesh.position.x + skeletal.width / 2 + 0.02 : 0, // and the panels below it
    -panel.mesh.position.x + PANEL_WIDTH / 2 + 0.02);
  const top = HOLDER.y + topOf(steps, lesson.elements, new Quaternion(...view)) * scale; // m, over the whole lesson
  const tops = topsOf(steps, lesson.elements, new Quaternion(...view), scale); // each atom's highest point in every frame, m
  if (still) for (let k = 0; k < tops.length; k += 2) tops[k] += LABEL_ROOM * scale;

  let desk: DeskFinder | null = null; // finds the real desk in the headset, to set the stage on (FR-I04)
  // first-run hints in the headset, left of the energy panel (FR-I08)
  const xrHints = new XrHints(still ? ['desk', 'grab'] : ['desk', 'grab', 'scrub']);
  xrHints.mesh.position.set(panel.mesh.position.x - PANEL_WIDTH / 2 - 0.13, PANEL.y + 0.02, PANEL.z);
  xrHints.mesh.rotation.set(PANEL_TILT, 0.22, 0, 'YXZ');
  xrHints.mesh.visible = false;
  stage.add(xrHints.mesh);
  let placed = true; // false asks the next XR frame to place the stage in front of the viewer
  const recenter = () => {
    holder.position.copy(HOLDER);
    holder.scale.setScalar(scale);
    spin.quaternion.identity();
    for (const home of homes) {
      home.mesh.position.copy(home.position);
      home.mesh.quaternion.copy(home.quaternion);
    }
    if (renderer.xr.isPresenting) placed = false;
    else controls.reset();
  };
  // first-run hints on the desktop, each gone once done (FR-I08)
  const hints = new Onboarding(['orbit', 'zoom', ...(still ? [] : ['scrub', 'view'] as const),
    ...(exercisable ? ['exercise'] as const : [])]);
  let scrubbed: { index: number; s: number; at: number } | null = null; // where a held scrub handle was, and when
  const onPanel = (action: PanelAction, held: boolean) => {
    if (action.kind === 'scrub' || action.kind === 'view' || action.kind === 'exercise') hints.mark(action.kind);
    if (action.kind === 'scrub' && renderer.xr.isPresenting) xrHints.mark('scrub');
    if (exercises.onAction(action, held)) return;
    if (action.kind === 'play') timeline.playing = !timeline.playing;
    else if (action.kind === 'speed') timeline.speed = SPEEDS[(SPEEDS.indexOf(timeline.speed) + 1) % SPEEDS.length];
    else if (action.kind === 'recenter') recenter();
    else if (action.kind === 'density') showDensity(densityView?.next ?? null);
    else if (action.kind === 'view') (panel as EnergyPanel).toggleView();
    else if (action.kind === 'show') toggle(action.name);
    else if (action.kind === 'scrub') {
      timeline.playing = !held && timeline.playing;
      timeline.seek(timeline.timeAt(action.index, frameAtS(steps[action.index].s, action.s)));
      // a pulse as the handle passes a TS or moves on to another step, over an intermediate (FR-I05)
      const ts = steps[action.index].manifest.ts_frame;
      const tsAt = ts === null ? null : steps[action.index].s[ts];
      const now = performance.now();
      const dragged = held && scrubbed !== null && now - scrubbed.at < 150; // the same drag, not a new press
      const crossed = dragged && scrubbed!.index === action.index && tsAt !== null
        && (scrubbed!.s - tsAt) * (action.s - tsAt) < 0;
      if (dragged && (crossed || scrubbed!.index !== action.index)) pointers.buzz(crossed ? 0.7 : 0.45, 35);
      scrubbed = held ? { index: action.index, s: action.s, at: now } : null;
    }
  };

  // The mouse pointer first, so a press on the panel can be kept from the orbit controls.
  new MousePointer(renderer.domElement, camera, () => panels, onPanel, (enabled) => (controls.enabled = enabled),
    () => movable);
  const lift = (level: number) => { // brighter while pointed at or held
    views.forEach((view) => view.atoms.lift(level));
    if (level === HELD && renderer.xr.isPresenting) xrHints.mark('grab');
  };
  // an arrow exercise: a press on a bond or atom starts an arrow, and the release ends it (FR-I06), so the drag does
  // not turn the molecule; registered before the turner so it can keep the press from it
  let arrowing = false; // a press on a bond or atom in an arrow exercise, until its release
  let twisting = false; // a press on the bond a dihedral task turns: dragging across turns it (FR-I07)
  renderer.domElement.addEventListener('pointerdown', (event) => {
    if (event.button === 0 && exercises.active && exercises.holdTwist(aim(event), event.clientX * TWIST_PER_PIXEL)) {
      twisting = true;
      event.stopImmediatePropagation();
      return;
    }
    if (event.button !== 0 || !exercises.drawingArrows || !exercises.pick(aim(event))) return;
    arrowing = true;
    event.stopImmediatePropagation();
  });
  window.addEventListener('pointerup', (event) => {
    if (arrowing) exercises.drop(aim(event));
    if (twisting) exercises.releaseTwist();
    arrowing = twisting = false;
  });
  renderer.domElement.addEventListener('pointermove', (event) => {
    if (arrowing) exercises.aim(aim(event)); // the arrow snaps to the site under the mouse
    if (twisting) exercises.turnHeld(event.clientX * TWIST_PER_PIXEL);
  });
  const turner = new MouseTurner(renderer.domElement, camera, spin, (held) => lift(held ? HELD : 0)); // turns the molecule during an exercise
  const controls = new OrbitControls(camera, renderer.domElement);
  controls.target.set(0, -0.085, 0);
  controls.enableDamping = true;
  controls.minDistance = 0.25;
  controls.maxDistance = 2.5;
  // Recording mode (FR-L12), for the demo videos: R or ?record hides the page's controls and the cursor, and the camera
  // sways slowly from side to side about where it stands; R or Esc ends it, back where it started.
  const recording = { on: false, t: 0, from: new Vector3() };
  const record = (on: boolean) => {
    if (on === recording.on || renderer.xr.isPresenting) return;
    recording.on = on;
    recording.t = 0;
    document.body.classList.toggle('recording', on);
    if (on) recording.from.copy(camera.position).sub(controls.target);
    else camera.position.copy(controls.target).add(recording.from);
    controls.enabled = !on;
  };
  /** The desktop camera each frame: the orbit controls, or the recording sway. */
  const steer = (seconds: number) => {
    if (!recording.on) {
      controls.update();
      return;
    }
    recording.t += seconds;
    const angle = (SWAY * Math.PI) / 180 * Math.sin((2 * Math.PI * recording.t) / SWAY_PERIOD);
    camera.position.copy(recording.from).applyAxisAngle(new Vector3(0, 1, 0), angle).add(controls.target);
    camera.lookAt(controls.target);
  };
  window.addEventListener('keydown', (event) => {
    const target = event.target as HTMLElement | null;
    if (target?.tagName === 'SELECT' || target?.tagName === 'INPUT') return;
    if (event.code === 'KeyR' && !event.ctrlKey && !event.metaKey) record(!recording.on);
    else if (event.code === 'Escape') record(false);
  });
  // Fit the whole step, from the far reactants to the far products, and the panel, into the window,
  // with the header clear of molecules that leave upwards (E2's ethanol), however many lines the
  // lesson links take (they wrap on a narrow window).
  // The page can start hidden (a background tab reports a zero-sized window), so follow the container.
  const header = document.querySelector<HTMLElement>('.title')!;
  /** How far back the camera must stand for every atom to stay below the page header, in perspective:
   * an atom nearer the camera shows higher (the front methyl of butane's Newman view). */
  const clearOfHeader = (tan: number): number => {
    const below = 1 - (2 * header.getBoundingClientRect().bottom) / container.clientHeight - HEADER_GAP; // of the half-height
    if (below < 0.2) return 0; // a header over most of the window: nothing sensible to fit
    const centre = controls.target.y; // the camera looks at the target, so the middle of the view passes through it
    let distance = 0;
    for (let k = 0; k < tops.length; k += 2) distance = Math.max(distance, tops[k + 1] + (tops[k] - centre) / (tan * below));
    return distance;
  };
  const fit = () => {
    const tan = Math.tan((camera.fov * Math.PI) / 360);
    const halfHeight = Math.max(HALF_HEIGHT, top - controls.target.y + HEADROOM);
    const distance = Math.max(halfWidth / (tan * camera.aspect), halfHeight / tan, 0.6, clearOfHeader(tan));
    camera.position.set(controls.target.x, controls.target.y + 0.055, distance);
    controls.update();
    controls.saveState();
  };
  const resize = () => {
    const width = container.clientWidth;
    const height = container.clientHeight;
    if (!width || !height || renderer.xr.isPresenting) return;
    renderer.setSize(width, height, false); // the stylesheet sizes the canvas
    camera.aspect = width / height;
    camera.updateProjectionMatrix();
    fit();
  };
  const watch = new ResizeObserver(resize);
  watch.observe(container);
  watch.observe(header); // the lesson links arrive after the first fit
  resize();
  if (new URLSearchParams(window.location.search).has('record')) record(true); // once the camera is fitted
  // Pointing at an atom, in 3D or on the 2D panel, rings it in both (FR-U02): the mouse on the desktop, a
  // hand's ray in the headset.
  let hovered: number | null = null;
  const halo = new Mesh(new SphereGeometry(1, 24, 16),
    new MeshBasicMaterial({ color: INK, transparent: true, opacity: 0.28, depthWrite: false, toneMapped: false }));
  halo.visible = false;
  molecule.add(halo);
  const hover = (ray: Raycaster | null): boolean => {
    let atom: number | null = null;
    if (ray && skeletal && !exercises.active && active >= 0) {
      const hit = ray.intersectObject(skeletal.mesh, false)[0];
      atom = hit?.uv ? skeletal.atomAt(hit.uv) : views[active].atoms.atomAt(ray);
    }
    hovered = atom;
    skeletal?.highlight(atom);
    halo.visible = atom !== null;
    if (atom !== null) halo.scale.setScalar(atomRadius(lesson.elements[atom]) * 1.75);
    return atom !== null;
  };
  const mouseRay = new Raycaster();
  const aim = (event: PointerEvent) => {
    const box = renderer.domElement.getBoundingClientRect();
    mouseRay.setFromCamera(new Vector2(((event.clientX - box.left) / box.width) * 2 - 1,
      -((event.clientY - box.top) / box.height) * 2 + 1), camera);
    return mouseRay;
  };
  renderer.domElement.addEventListener('pointermove', (event) => {
    if (!event.buttons && !renderer.xr.isPresenting) hover(aim(event));
  });
  // a click without a drag picks an atom, when an exercise asks for one
  let down: Vector2 | null = null;
  renderer.domElement.addEventListener('pointerdown', (event) => (down = new Vector2(event.clientX, event.clientY)));
  renderer.domElement.addEventListener('wheel', () => hints.mark('zoom'), { passive: true });
  renderer.domElement.addEventListener('pointerup', (event) => {
    if (down && down.distanceTo(new Vector2(event.clientX, event.clientY)) >= 5) hints.mark('orbit');
    if (down && down.distanceTo(new Vector2(event.clientX, event.clientY)) < 5) exercises.pick(aim(event));
    down = null;
  });
  const pointers = new Pointers(renderer, scene, { panels: () => panels, reach, holder, spin, hover,
    pick: (ray) => exercises.pick(ray, false), drop: (ray) => exercises.drop(ray), aim: (ray) => exercises.aim(ray),
    place: (source) => {
      if (!desk?.place(source, stage, renderer.xr.getCamera().getWorldPosition(new Vector3()))) return false;
      xrHints.mark('desk');
      return true;
    },
    twist: { hold: (ray, degrees) => exercises.holdTwist(ray, degrees), to: (degrees) => exercises.turnHeld(degrees),
      release: () => exercises.releaseTwist() }, movable: () => movable, lift }, onPanel);
  const exercises = new ExerciseController({
    lesson, views, molecule, spin, holder, labels, panel, timeline: still ? null : timeline, scale: SCALE,
    camera: () => (renderer.xr.isPresenting ? renderer.xr.getCamera() : camera),
    setMouse: (exercise) => {
      turner.enabled = exercise;
      controls.enableRotate = !exercise;
      controls.enablePan = !exercise;
    },
    footer: still ? null : document.querySelector<HTMLElement>('.controls'),
    buzz: (intensity, milliseconds) => pointers.buzz(intensity, milliseconds),
    headset: () => renderer.xr.isPresenting,
    showDrawing,
  });
  panels.push(exercises.panel);
  movable.push(exercises.panel.mesh); // it takes the energy panel's place when it shows, and gives it back

  const overlay = new Overlay(still ? null : timeline, manifest.title, subtitle);
  void overlay.listLessons(id).then(() => overlay.listSteps(still ? [] : steps.map((step) => {
    const name = (key: string) => manifest.intermediates.find((inter) => inter.id === key)?.name ?? key;
    return `${name(step.manifest.from)} → ${name(step.manifest.to)}`;
  })));
  if (await arSupported()) {
    overlay.offerXR(async () => {
      if (renderer.xr.isPresenting) return;
      const session = await startAR(renderer, () => {
        desk = null;
        stage.position.set(0, 0, 0);
        stage.quaternion.identity();
        recenter();
      });
      desk = new DeskFinder(session, scene);
      placed = false;
    });
  }

  const positions = new Float32Array(steps[0].atoms * 3);
  let last = performance.now();
  let drawnVersion = display.version;
  // the density view playback shows, kept while an exercise hides it or shows the change instead
  let kept: { mode: DensityMode | null } | null = null;
  let exerciseDrawn: number | null = null; // the step whose start the 2D panel shows for an exercise
  // each step's caption, playing and held, made once rather than each frame
  const captions = steps.map((_, index) => [false, true].map((hold) => caption(lesson, { index, frame: 0, hold })));
  renderer.setAnimationLoop((now: number, frame?: XRFrame) => {
    const seconds = Math.min((now - last) / 1000, 0.1);
    last = now;
    if (frame && !placed) placed = placeInFront(stage, frame, renderer.xr.getReferenceSpace()!);
    if (frame && desk) desk.update(frame, renderer.xr.getReferenceSpace()!);
    xrHints.mesh.visible = renderer.xr.isPresenting && !xrHints.finished;
    const exercising = exercises.update(seconds); // an exercise shows its own step, so playback waits
    advanceDisplay(seconds);
    if (annotations) annotations.group.visible = !exercising;
    // during an exercise the 2D panel shows its step's start, without arrows: what playback left there gives answers away
    if (exercising && exercises.shownStep !== exerciseDrawn) skeletal?.update(exerciseDrawn = exercises.shownStep, 0, 0);
    if (!exercising) exerciseDrawn = null;
    if (still && !exercising && display.version !== drawnVersion) { // a still lesson redraws only when the view changes
      views.forEach((shown, k) => shown.atoms.update(steps[k].positions, 0));
    }
    drawnVersion = display.version;
    const mapped = exercises.mapped; // an exercise about the density change shows it
    if (exercising && densityView) {
      kept ??= { mode: densityView.mode };
      if (mapped) kept.mode = 'change'; // and leaves it on, for the step to play with
      if (densityView.mode !== (mapped ? 'change' : null)) void densityView.show(mapped ? 'change' : null);
      if (mapped) densityView.update(mapped.step, mapped.frame, mapped.positions);
    } else if (kept) {
      showDensity(kept.mode);
      kept = null;
    }
    if (still || exercising) {
      if (renderer.xr.isPresenting) pointers.update();
      else steer(seconds);
      renderer.render(scene, camera);
      return;
    }
    timeline.advance(seconds);
    const place = timeline.place(timeline.time);
    if (place.index !== active) activate(place.index);
    const step = steps[place.index];
    const shown = views[place.index];
    samplePositions(step, place.frame, positions);
    shown.atoms.update(positions, place.frame);
    shown.arrows.update(positions, place.frame, timeline.time - timeline.starts[place.index]);
    (shown.arrows.group.userData.pairs as LonePairs | undefined)?.update(positions, place.frame);
    shown.arrows.group.visible = display.arrows;
    annotations?.update(step, positions, place.frame);
    skeletal?.update(place.index, place.frame, timeline.time - timeline.starts[place.index]);
    densityView?.update(place.index, place.frame, positions);
    if (hovered !== null) halo.position.fromArray(positions, 3 * hovered);
    const energy = sampleSeries(step.energy, 1, 0, place.frame);
    for (let k = 0; k < views.length; k++) {
      views[k].brackets?.update(k === place.index ? energy : Number.POSITIVE_INFINITY, seconds);
    }
    const plot = panel as EnergyPanel;
    plot.setCursor(place.index, sampleSeries(step.s, 1, 0, place.frame), energy);
    plot.setState(timeline.playing, timeline.speed, captions[place.index][place.hold ? 1 : 0]);
    if (renderer.xr.isPresenting) pointers.update();
    else {
      steer(seconds);
      overlay.update(); // the page's playback bar is not seen in the headset
    }
    renderer.render(scene, camera);
  });
}

/** `arrows` with the lobes of the lone pairs its arrows start from, drawn in its group, so they show and hide with
 * the arrows (the display's Arrows option, an exercise). */
function withLonePairs(arrows: ArrowView, step: Step, elements: string[]): ArrowView {
  const pairs = new LonePairs(step, elements);
  arrows.group.add(pairs.group);
  arrows.group.userData.pairs = pairs;
  return arrows;
}

/** The lesson named in the address, by #<id> or ?lesson=<id>, else the default one. The hash comes first:
 * a host that serves the page in a frame may pass on only a plain #name (a Claude artifact does). */
function lessonId(): string {
  const valid = (id: string | null) => (id && /^[a-z0-9]+(-[a-z0-9]+)*$/.test(id) ? id : null);
  return valid(window.location.hash.slice(1)) ?? valid(new URLSearchParams(window.location.search).get('lesson')) ?? LESSON;
}

/** What the lesson computes, for the subtitle: one IRC with its relaxed scans in and out, or its steps. */
function describe(lesson: Lesson): string {
  const [first] = lesson.steps;
  if (lesson.steps.every((step) => schematic(step.manifest))) {
    return `Schematic: structures relaxed with ${lesson.manifest.provenance.method}; no computed path, no energies`;
  }
  if (lesson.steps.length === 1 && first.manifest.kind === 'irc') {
    const kinds = new Set(first.manifest.segments.map((segment) => segment.kind));
    const scans = kinds.has('approach') && kinds.has('departure') ? ', with relaxed scans in and out'
      : kinds.has('approach') ? ', with a relaxed scan in' : kinds.has('departure') ? ', with a relaxed scan out' : '';
    return `IRC path${scans}`;
  }
  const kinds = lesson.steps.map((step) => (step.manifest.kind === 'irc' ? 'IRC path'
    : schematic(step.manifest) ? 'schematic' : `relaxed ${step.manifest.kind}`));
  return lesson.steps.length === 1 ? kinds[0] : `${lesson.steps.length} steps: ${kinds.join(', ')}`;
}

/** Whether the lesson is about conformations: its steps turn a dihedral, and no bond changes. */
function conformational(lesson: Lesson): boolean {
  return lesson.steps.every((step) => step.manifest.dihedral !== undefined);
}

/** The name of an intermediate, or of a conformer, by its id. */
function nameOf(lesson: Lesson, id: string): string {
  return lesson.manifest.intermediates.find((inter) => inter.id === id)?.name ?? id;
}

/** The energy plot's labels: reactants, I and products, or in a lesson about conformations the conformers' names. */
function plotLabels(lesson: Lesson): PlotLabels | undefined {
  if (!conformational(lesson)) return undefined;
  const { steps } = lesson;
  return { start: nameOf(lesson, steps[0].manifest.from), end: nameOf(lesson, steps[steps.length - 1].manifest.to),
    between: steps.slice(1).map((step) => nameOf(lesson, step.manifest.from)) };
}

/** The panel's caption in a lesson of several steps: the step playing, or the intermediate it holds on. */
function caption(lesson: Lesson, place: Place): string {
  const { steps } = lesson;
  if (steps.length === 1) return '';
  const step = steps[place.index].manifest;
  const name = nameOf(lesson, step.to);
  if (place.hold) return `${conformational(lesson) ? 'Conformer' : 'Intermediate'}: ${name}`;
  return `Step ${place.index + 1} of ${steps.length} → ${name}`;
}

/** Each atom's position in the default view, for every frame of every step. */
function* viewed(steps: Step[], view: Quaternion): Generator<[Vector3, number]> {
  const point = new Vector3();
  for (const step of steps) {
    for (let k = 0; k < step.frames; k++) {
      for (let i = 0; i < step.atoms; i++) yield [point.fromArray(step.positions, 3 * (k * step.atoms + i)).applyQuaternion(view), i];
    }
  }
}

/** How wide the molecule gets across the default view over the whole lesson, Å. */
function widthOf(steps: Step[], elements: string[], view: Quaternion): number {
  let [left, right] = [0, 0];
  for (const [point, i] of viewed(steps, view)) {
    left = Math.min(left, point.x - atomRadius(elements[i]));
    right = Math.max(right, point.x + atomRadius(elements[i]));
  }
  return 2 * Math.max(-left, right); // about the centre, which the camera looks at
}

/** How high the molecule reaches above its centre in the default view over the whole lesson, Å. */
function topOf(steps: Step[], elements: string[], view: Quaternion): number {
  let top = 0;
  for (const [point, i] of viewed(steps, view)) top = Math.max(top, point.y + atomRadius(elements[i]));
  return top;
}

/** Each atom's highest point in every frame, in the default view on the desktop stage: [y, z] pairs in m. */
function topsOf(steps: Step[], elements: string[], view: Quaternion, scale: number): Float32Array {
  const count = steps.reduce((sum, step) => sum + step.frames * step.atoms, 0);
  const tops = new Float32Array(2 * count);
  let k = 0;
  for (const [point, i] of viewed(steps, view)) {
    tops[k++] = HOLDER.y + (point.y + atomRadius(elements[i])) * scale;
    tops[k++] = HOLDER.z + point.z * scale;
  }
  return tops;
}

/** How far the molecule reaches from its centre over the lesson, Å, for grabbing it. */
function reachOf(steps: Step[], elements: string[]): number {
  let reach = 0;
  for (const step of steps) {
    for (let k = 0; k < step.frames; k++) {
      for (let i = 0; i < step.atoms; i++) {
        const j = 3 * (k * step.atoms + i);
        reach = Math.max(reach, Math.hypot(step.positions[j], step.positions[j + 1], step.positions[j + 2]) + atomRadius(elements[i]));
      }
    }
  }
  return reach;
}

/** The fractional frame where the reaction coordinate reaches `s` (s rises along the path). */
function frameAtS(s: Float32Array, value: number): number {
  if (value <= s[0]) return 0;
  for (let k = 1; k < s.length; k++) {
    if (s[k] >= value) return k - 1 + (value - s[k - 1]) / (s[k] - s[k - 1]);
  }
  return s.length - 1;
}

window.addEventListener('hashchange', () => window.location.reload()); // #<id> opens another lesson

main().catch((error) => {
  document.querySelector('#lesson-subtitle')!.textContent = `Could not start: ${error instanceof Error ? error.message : error}`;
  console.error(error);
});
