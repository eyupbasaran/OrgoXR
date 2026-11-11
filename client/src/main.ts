// OrgoXR client: plays a lesson package in passthrough mixed reality on Meta Quest 3, and in any
// desktop browser. One scene graph serves both:
//
//   stage            in front of the viewer, its +z facing them
//     holder         the molecule's position and scale (Å → m), moved by grabs
//       spin         the molecule's rotation, turned by grabs
//         molecule   the step's default view; atoms, bonds and arrows in Å
//       brackets     ‡ brackets, facing the default view
//     panel          the energy profile and buttons
import './style.css';
import {
  Group, HemisphereLight, DirectionalLight, NeutralToneMapping, PerspectiveCamera, PMREMGenerator, Quaternion, Scene,
  Sphere, SRGBColorSpace, Vector3, WebGLRenderer,
} from 'three';
import { OrbitControls } from 'three/examples/jsm/controls/OrbitControls.js';
import { RoomEnvironment } from 'three/examples/jsm/environments/RoomEnvironment.js';
import { MousePointer, Pointers } from './interact/pointers';
import { load, type Step } from './lesson/package';
import { SPEEDS, Timeline, samplePositions, sampleSeries } from './lesson/timeline';
import { ArrowView } from './render/arrows';
import { bracketsFor } from './render/brackets';
import { MoleculeView } from './render/molecule';
import { atomRadius } from './render/palette';
import { EnergyPanel, type PanelAction } from './ui/energyPanel';
import { Overlay } from './ui/overlay';
import { arSupported, placeInFront, startAR } from './xr/session';

const LESSON = 'r1-sn2'; // the lesson shown without ?lesson=<id> in the address
const SCALE = 0.042; // m per Å: SN2 is then about 40 cm across
const HOLDER = new Vector3(0, 0.05, 0); // m, the molecule above the panel
const PANEL = new Vector3(0, -0.2, 0.03);
const PANEL_TILT = -0.32; // rad, turned up towards the eyes
const HALF_HEIGHT = 0.33; // m: the molecule and the panel, plus room for the page header and the control bar
const HEADROOM = 0.09; // m kept free above the molecule's highest point, for the page header

async function main(): Promise<void> {
  const renderer = new WebGLRenderer({ antialias: true, alpha: true });
  renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
  renderer.setClearColor(0x000000, 0); // the page shows through on the desktop, the room in passthrough
  renderer.outputColorSpace = SRGBColorSpace;
  renderer.toneMapping = NeutralToneMapping;
  renderer.xr.enabled = true;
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
  const step = lesson.steps[0];
  const timeline = new Timeline(step);
  const { manifest } = lesson;
  const kinds = new Set(step.manifest.segments.map((segment) => segment.kind));
  const scans = kinds.has('approach') && kinds.has('departure') ? ', with relaxed scans in and out'
    : kinds.has('approach') ? ', with a relaxed scan in' : kinds.has('departure') ? ', with a relaxed scan out' : '';
  const subtitle = `${manifest.provenance.method} · energies qualitative · IRC path${scans}`;

  const stage = new Group();
  const holder = new Group();
  const spin = new Group();
  const molecule = new Group();
  holder.position.copy(HOLDER);
  holder.scale.setScalar(SCALE);
  const view = step.manifest.view?.quaternion ?? [0, 0, 0, 1];
  molecule.quaternion.set(...view);
  const atoms = new MoleculeView(step, lesson.elements);
  const arrows = new ArrowView(step);
  molecule.add(atoms.group, arrows.group);
  spin.add(molecule);
  const brackets = bracketsFor(step, lesson.elements, new Quaternion(...view));
  holder.add(spin, brackets.group);
  const panel = new EnergyPanel(step, manifest.title, subtitle);
  panel.mesh.position.copy(PANEL);
  panel.mesh.rotation.x = PANEL_TILT;
  stage.add(holder, panel.mesh);
  scene.add(stage);

  const extent = reachOf(step, lesson.elements);
  const reach = () => new Sphere(holder.getWorldPosition(new Vector3()), extent * holder.scale.x);
  const halfWidth = widthOf(step, lesson.elements, new Quaternion(...view)) / 2 * SCALE + 0.03; // m, over the whole step
  const top = HOLDER.y + topOf(step, lesson.elements, new Quaternion(...view)) * SCALE; // m, over the whole step

  let placed = true; // false asks the next XR frame to place the stage in front of the viewer
  const recenter = () => {
    holder.position.copy(HOLDER);
    holder.scale.setScalar(SCALE);
    spin.quaternion.identity();
    if (renderer.xr.isPresenting) placed = false;
    else controls.reset();
  };
  const onPanel = (action: PanelAction, held: boolean) => {
    if (action.kind === 'play') timeline.playing = !timeline.playing;
    else if (action.kind === 'speed') timeline.speed = SPEEDS[(SPEEDS.indexOf(timeline.speed) + 1) % SPEEDS.length];
    else if (action.kind === 'recenter') recenter();
    else {
      timeline.playing = !held && timeline.playing;
      timeline.seek(timeline.timeOf(frameAtS(step.s, action.s)));
    }
  };

  // The mouse pointer first, so a press on the panel can be kept from the orbit controls.
  new MousePointer(renderer.domElement, camera, panel, onPanel, (enabled) => (controls.enabled = enabled));
  const controls = new OrbitControls(camera, renderer.domElement);
  controls.target.set(0, -0.085, 0);
  controls.enableDamping = true;
  controls.minDistance = 0.25;
  controls.maxDistance = 2.5;
  // Fit the whole step, from the far reactants to the far products, and the panel, into the window,
  // with the header clear of molecules that leave upwards (E2's ethanol).
  // The page can start hidden (a background tab reports a zero-sized window), so follow the container.
  const fit = () => {
    const tan = Math.tan((camera.fov * Math.PI) / 360);
    const halfHeight = Math.max(HALF_HEIGHT, top - controls.target.y + HEADROOM);
    const distance = Math.max(halfWidth / (tan * camera.aspect), halfHeight / tan, 0.6);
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
  new ResizeObserver(resize).observe(container);
  resize();
  const pointers = new Pointers(renderer, scene, { panel, reach, holder, spin }, onPanel);

  const overlay = new Overlay(timeline, manifest.title, subtitle);
  void overlay.listLessons(id);
  if (await arSupported()) {
    overlay.offerXR(async () => {
      if (renderer.xr.isPresenting) return;
      await startAR(renderer, () => {
        stage.position.set(0, 0, 0);
        stage.quaternion.identity();
        recenter();
      });
      placed = false;
    });
  }

  const positions = new Float32Array(step.atoms * 3);
  let last = performance.now();
  renderer.setAnimationLoop((now: number, frame?: XRFrame) => {
    const seconds = Math.min((now - last) / 1000, 0.1);
    last = now;
    if (frame && !placed) placed = placeInFront(stage, frame, renderer.xr.getReferenceSpace()!);
    timeline.advance(seconds);
    const at = timeline.frameAt(timeline.time);
    samplePositions(step, at, positions);
    atoms.update(positions, at);
    arrows.update(positions, at, timeline.time);
    const energy = sampleSeries(step.energy, 1, 0, at);
    brackets.update(energy, seconds);
    panel.setCursor(sampleSeries(step.s, 1, 0, at), energy);
    panel.setState(timeline.playing, timeline.speed);
    if (renderer.xr.isPresenting) pointers.update();
    else controls.update();
    overlay.update();
    renderer.render(scene, camera);
  });
}

/** The lesson named by ?lesson=<id> in the address, else the default one. */
function lessonId(): string {
  const asked = new URLSearchParams(window.location.search).get('lesson');
  return asked && /^[a-z0-9]+(-[a-z0-9]+)*$/.test(asked) ? asked : LESSON;
}

/** How wide the molecule gets across the default view over the whole step, Å. */
function widthOf(step: Step, elements: string[], view: Quaternion): number {
  const point = new Vector3();
  let [left, right] = [0, 0];
  for (let k = 0; k < step.frames; k++) {
    for (let i = 0; i < step.atoms; i++) {
      point.fromArray(step.positions, 3 * (k * step.atoms + i)).applyQuaternion(view);
      left = Math.min(left, point.x - atomRadius(elements[i]));
      right = Math.max(right, point.x + atomRadius(elements[i]));
    }
  }
  return 2 * Math.max(-left, right); // about the centre, which the camera looks at
}

/** How high the molecule reaches above its centre in the default view over the whole step, Å. */
function topOf(step: Step, elements: string[], view: Quaternion): number {
  const point = new Vector3();
  let top = 0;
  for (let k = 0; k < step.frames; k++) {
    for (let i = 0; i < step.atoms; i++) {
      point.fromArray(step.positions, 3 * (k * step.atoms + i)).applyQuaternion(view);
      top = Math.max(top, point.y + atomRadius(elements[i]));
    }
  }
  return top;
}

/** How far the molecule reaches from its centre over the path, Å, for grabbing it. */
function reachOf(step: Step, elements: string[]): number {
  let reach = 0;
  for (let k = 0; k < step.frames; k++) {
    for (let i = 0; i < step.atoms; i++) {
      const j = 3 * (k * step.atoms + i);
      reach = Math.max(reach, Math.hypot(step.positions[j], step.positions[j + 1], step.positions[j + 2]) + atomRadius(elements[i]));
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

main().catch((error) => {
  document.querySelector('#lesson-subtitle')!.textContent = `Could not start: ${error instanceof Error ? error.message : error}`;
  console.error(error);
});
