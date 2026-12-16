// A lesson's storyboard (FR-P12; docs/build/07-quality.md §2), what the chemistry reviewer sees: for each step,
// a contact sheet of its approach, 25 %, TS, 75 % and departure, drawn by the same renderer the app uses (atoms,
// changing bonds and the curved arrows at that moment), with the frame, its reaction coordinate and energy, and the
// step's energy profile underneath, the shown frames marked on it and each arrow's window shaded (from 10 % to 90 %
// of its anchor bond's change, as the arrows draw on). Open it with ?storyboard on any lesson's address; Save image
// keeps one PNG of each step.
import {
  DirectionalLight, Group, HemisphereLight, NeutralToneMapping, PerspectiveCamera, PMREMGenerator, Quaternion, Scene,
  SRGBColorSpace, Vector3, WebGLRenderer,
} from 'three';
import { RoomEnvironment } from 'three/examples/jsm/environments/RoomEnvironment.js';
import { schematic, type Lesson, type Step } from './lesson/package';
import { ArrowView, arrowTiming } from './render/arrows';
import { MoleculeView } from './render/molecule';
import { ARROW, INK } from './render/palette';

const THUMB = { width: 380, height: 240 }; // px
const SHARP = 2; // the renderer draws at this many pixels per thumbnail pixel
const PLOT_HEIGHT = 150; // px
const FOV = 30; // degrees
const MUTED = '#B9B8B2';

/** The frames a step's sheet shows, with their names: the first (the approach), 25 % and 75 % of the path, the TS (or
 * the path's middle), and the last (the departure). */
export function keyframes(step: Step): { frame: number; name: string }[] {
  // the computed path, not a bridge interpolated onto it (R7b's second step)
  const paths = step.manifest.segments.filter((segment) => segment.kind === 'path');
  const path = paths.find((segment) => !segment.interpolated) ?? paths[0] ?? { start: 0, end: step.frames - 1 };
  const along = (k: number) => Math.round(path.start + k * (path.end - path.start));
  const ts = step.manifest.ts_frame;
  const picks = [
    { frame: 0, name: step.manifest.segments.some((s) => s.kind === 'approach') ? 'approach' : 'start' },
    { frame: along(0.25), name: '25 %' },
    { frame: ts ?? along(0.5), name: ts !== null ? 'TS' : 'middle' },
    { frame: along(0.75), name: '75 %' },
    { frame: step.frames - 1, name: step.manifest.segments.some((s) => s.kind === 'departure') ? 'departure' : 'end' },
  ];
  return picks.filter((pick, k) => picks.findIndex((other) => other.frame === pick.frame) === k);
}

/** Draw the storyboard of `lesson` into `root`. */
export async function storyboard(lesson: Lesson, root: HTMLElement): Promise<void> {
  const renderer = new WebGLRenderer({ antialias: true, alpha: true, preserveDrawingBuffer: true });
  renderer.setPixelRatio(SHARP);
  renderer.setSize(THUMB.width, THUMB.height, false);
  renderer.setClearColor(0x16181c, 1);
  renderer.outputColorSpace = SRGBColorSpace;
  renderer.toneMapping = NeutralToneMapping;
  const scene = new Scene();
  scene.environment = new PMREMGenerator(renderer).fromScene(new RoomEnvironment(), 0.04).texture;
  scene.environmentIntensity = 0.55;
  scene.add(new HemisphereLight(0xffffff, 0x30343b, 1.1));
  const key = new DirectionalLight(0xffffff, 2.0);
  key.position.set(0.6, 1.2, 1.0);
  scene.add(key);
  const camera = new PerspectiveCamera(FOV, THUMB.width / THUMB.height, 0.1, 200);

  const page = document.createElement('div');
  page.className = 'storyboard';
  page.innerHTML = `<h1>${lesson.manifest.title}</h1><p>${lesson.manifest.provenance.method} · storyboard: each step's
    approach, 25 %, TS, 75 % and departure, with its energy profile (the frames shown marked, each arrow's window
    shaded). For the chemistry review.</p>`;
  root.append(page);

  for (const [index, step] of lesson.steps.entries()) {
    const holder = new Group();
    const view = step.manifest.view?.quaternion ?? [0, 0, 0, 1];
    holder.quaternion.copy(new Quaternion(...view));
    const atoms = new MoleculeView(step, lesson.elements);
    const arrows = new ArrowView(step);
    holder.add(atoms.group, arrows.group);
    scene.add(holder);
    frameCamera(camera, step, holder.quaternion);

    const section = document.createElement('section');
    const from = lesson.manifest.intermediates.find((inter) => inter.id === step.manifest.from)?.name ?? step.manifest.from;
    const to = lesson.manifest.intermediates.find((inter) => inter.id === step.manifest.to)?.name ?? step.manifest.to;
    section.innerHTML = `<h2>Step ${index + 1} of ${lesson.steps.length}: ${from} → ${to}</h2>
      <p>${schematic(step.manifest) ? 'schematic · no computed path, no energies'
    : `${step.manifest.kind}${step.manifest.qualitative ? ' · energies qualitative' : ''}`} · ${step.frames} frames</p>`;
    const sheet = document.createElement('canvas');
    const picks = keyframes(step);
    sheet.width = picks.length * THUMB.width + (picks.length - 1) * 8;
    sheet.height = THUMB.height + 44 + PLOT_HEIGHT;
    const c = sheet.getContext('2d')!;
    c.fillStyle = '#101216';
    c.fillRect(0, 0, sheet.width, sheet.height);
    const size = step.atoms * 3;
    for (const [k, { frame, name }] of picks.entries()) {
      const positions = step.positions.slice(frame * size, (frame + 1) * size);
      atoms.update(positions, frame);
      arrows.update(positions, frame, step.t[frame]);
      renderer.render(scene, camera);
      const x = k * (THUMB.width + 8);
      c.drawImage(renderer.domElement, x, 0, THUMB.width, THUMB.height);
      const energy = step.energy[frame];
      c.fillStyle = INK;
      c.font = '600 16px system-ui, sans-serif';
      c.fillText(name, x + 8, THUMB.height + 20);
      c.fillStyle = MUTED;
      c.font = '14px system-ui, sans-serif';
      c.fillText(schematic(step.manifest) ? `frame ${frame} · no energy computed`
        : `frame ${frame} · s ${step.s[frame].toFixed(2)} · ${energy >= 0 ? '+' : ''}${energy.toFixed(1)} kcal/mol`,
        x + 8, THUMB.height + 38);
    }
    drawProfile(c, step, picks.map((pick) => pick.frame), { top: THUMB.height + 48, width: sheet.width, height: PLOT_HEIGHT - 8 });
    scene.remove(holder);
    section.append(sheet);
    const save = document.createElement('a');
    save.textContent = 'Save image';
    save.download = `${lesson.manifest.id}-step${index + 1}.png`;
    save.href = sheet.toDataURL('image/png');
    section.append(save);
    page.append(section);
  }
  renderer.dispose();
  page.dataset.done = 'true'; // every step drawn: the screenshot check saves the sheets from here (FR-P12)
}

/** Aim the camera at the step: every atom of every frame in sight, seen as the lesson's default view shows it. */
function frameCamera(camera: PerspectiveCamera, step: Step, turn: Quaternion): void {
  const low = new Vector3(Infinity, Infinity, Infinity);
  const high = new Vector3(-Infinity, -Infinity, -Infinity);
  const point = new Vector3();
  for (let i = 0; i < step.positions.length; i += 3) {
    point.fromArray(step.positions, i).applyQuaternion(turn);
    low.min(point);
    high.max(point);
  }
  const middle = low.clone().add(high).multiplyScalar(0.5);
  const half = high.clone().sub(low).multiplyScalar(0.5).addScalar(0.9); // Å, room for the atoms and arrows
  const tan = Math.tan((FOV * Math.PI) / 360);
  const distance = Math.max(half.y / tan, half.x / (tan * camera.aspect)) + half.z;
  camera.position.set(middle.x, middle.y, middle.z + distance);
  camera.lookAt(middle);
  camera.updateProjectionMatrix();
}

/** The step's energy against its reaction coordinate, the shown frames marked, each arrow's window shaded. */
function drawProfile(c: CanvasRenderingContext2D, step: Step, shown: number[],
  box: { top: number; width: number; height: number }): void {
  const [left, right] = [60, box.width - 20];
  const [s0, s1] = [step.s[0], step.s[step.frames - 1]];
  let [e0, e1] = [Infinity, -Infinity];
  for (const e of step.energy) [e0, e1] = [Math.min(e0, e), Math.max(e1, e)];
  const x = (frame: number) => left + ((step.s[frame] - s0) / (s1 - s0 || 1)) * (right - left);
  const y = (energy: number) => box.top + box.height - 18 - ((energy - e0) / (e1 - e0 || 1)) * (box.height - 30);
  for (const arrow of step.manifest.arrows) {
    const { progress } = arrowTiming(arrow, step);
    const start = progress.findIndex((p) => p >= 0.1);
    const end = progress.findIndex((p) => p >= 0.9);
    if (start < 0) continue;
    c.fillStyle = 'rgba(230, 159, 0, 0.16)';
    c.fillRect(x(start), box.top, x(end < 0 ? step.frames - 1 : end) - x(start), box.height - 14);
  }
  c.beginPath();
  for (let k = 0; k < step.frames; k++) (k ? c.lineTo(x(k), y(step.energy[k])) : c.moveTo(x(k), y(step.energy[k])));
  c.strokeStyle = INK;
  c.lineWidth = 2.5;
  c.stroke();
  for (const frame of shown) {
    c.fillStyle = ARROW;
    c.beginPath();
    c.arc(x(frame), y(step.energy[frame]), 5, 0, 2 * Math.PI);
    c.fill();
  }
  c.fillStyle = MUTED;
  c.font = '13px system-ui, sans-serif';
  if (!schematic(step.manifest)) {
    c.fillText(`${e1.toFixed(1)}`, 8, box.top + 14);
    c.fillText(`${e0.toFixed(1)}`, 8, box.top + box.height - 18);
    c.fillText('kcal/mol', 8, box.top + box.height / 2);
  }
  c.fillText(`${schematic(step.manifest) ? 'schematic, no energies' : 'reaction coordinate'} →   (shaded: the arrows draw on)`, left,
    box.top + box.height + 2);
}
