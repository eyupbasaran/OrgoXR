// The panel under the molecules of a stereochemistry lesson: each isomer with its short name, full name,
// whether it is chiral and its energy, then how each pair relates (enantiomers, diastereomers), the
// Recenter button, and the Exercise button for a lesson with exercises. Drawn once: nothing on it changes.
import { CanvasTexture, Mesh, MeshBasicMaterial, PlaneGeometry, SRGBColorSpace, type Vector2 } from 'three';
import type { Lesson } from '../lesson/package';
import { descriptor } from '../render/labels';
import { INK } from '../render/palette';
import { PANEL_WIDTH, type Panel, type PanelAction } from './energyPanel';

const W = 1024;
const H = 470;
const RECENTER = { left: 40, right: 214, top: 382, bottom: 444 };
const EXERCISE = { left: 230, right: 404, top: 382, bottom: 444 }; // only for a lesson with exercises
const MUTED = '#B9B8B2';

export class IsomerPanel implements Panel {
  readonly mesh: Mesh;

  constructor(lesson: Lesson, title: string, subtitle: string, private readonly exercise = false) {
    const canvas = document.createElement('canvas');
    canvas.width = W;
    canvas.height = H;
    const texture = new CanvasTexture(canvas);
    texture.colorSpace = SRGBColorSpace;
    texture.anisotropy = 4;
    draw(canvas.getContext('2d')!, lesson, title, subtitle, exercise);
    const height = (PANEL_WIDTH * H) / W;
    this.mesh = new Mesh(new PlaneGeometry(PANEL_WIDTH, height),
      new MeshBasicMaterial({ map: texture, transparent: true, toneMapped: false, depthWrite: false }));
    this.mesh.renderOrder = 3;
  }

  hit(uv: Vector2): PanelAction | null {
    const x = uv.x * W;
    const y = (1 - uv.y) * H;
    const inside = (box: typeof RECENTER) => x >= box.left && x <= box.right && y >= box.top && y <= box.bottom;
    if (inside(RECENTER)) return { kind: 'recenter' };
    return this.exercise && inside(EXERCISE) ? { kind: 'exercise' } : null;
  }
}

function draw(c: CanvasRenderingContext2D, lesson: Lesson, title: string, subtitle: string, exercise: boolean): void {
  const { manifest, steps } = lesson;
  const stereo = manifest.stereo!;
  c.beginPath();
  c.roundRect(0, 0, W, H, 30);
  c.fillStyle = 'rgba(16, 18, 22, 0.86)';
  c.fill();
  c.fillStyle = INK;
  c.font = '600 34px system-ui, sans-serif';
  c.fillText(title, 40, 62, W - 80);
  c.fillStyle = MUTED;
  c.font = '22px system-ui, sans-serif';
  c.fillText(subtitle, 40, 100, W - 80);

  const short = Object.fromEntries(steps.map((step) => [step.manifest.from, descriptor(lesson, step.manifest.from)]));
  let y = 152;
  for (const step of steps) {
    const id = step.manifest.from;
    const name = manifest.intermediates.find((inter) => inter.id === id)?.name ?? id;
    const centres = manifest.intermediates.find((inter) => inter.id === id)!.cip.some((cip) => cip !== null);
    const kind = stereo.chiral[id] ? 'chiral' : centres ? 'achiral: meso' : 'achiral';
    c.fillStyle = INK;
    c.font = '600 26px system-ui, sans-serif';
    c.fillText(short[id], 40, y, 230);
    c.font = '24px system-ui, sans-serif';
    c.fillText(name, 290, y, 470);
    c.fillStyle = MUTED;
    c.font = '22px system-ui, sans-serif';
    c.textAlign = 'right';
    c.fillText(`${kind} · ${signed(step.energy[0])} kcal/mol`, W - 40, y);
    c.textAlign = 'left';
    y += 40;
  }
  y += 8;
  c.font = '22px system-ui, sans-serif';
  for (const { between: [a, b], relation } of stereo.relations) {
    c.fillStyle = MUTED;
    c.fillText(`${short[a]} and ${short[b]}:`, 40, y, 520);
    c.fillStyle = INK;
    c.fillText(relation, 580, y);
    y += 32;
  }

  const buttons: [typeof RECENTER, string][] = [[RECENTER, 'Recenter'], ...(exercise ? [[EXERCISE, 'Exercise'] as [typeof RECENTER, string]] : [])];
  for (const [box, text] of buttons) {
    c.beginPath();
    c.roundRect(box.left, box.top, box.right - box.left, box.bottom - box.top, 14);
    c.fillStyle = 'rgba(240, 239, 236, 0.1)';
    c.fill();
    c.strokeStyle = 'rgba(240, 239, 236, 0.16)';
    c.lineWidth = 2;
    c.stroke();
    c.fillStyle = INK;
    c.font = '600 24px system-ui, sans-serif';
    c.textAlign = 'center';
    c.textBaseline = 'middle';
    c.fillText(text, (box.left + box.right) / 2, (box.top + box.bottom) / 2);
  }
  c.textAlign = 'left';
  c.textBaseline = 'alphabetic';
  c.fillStyle = MUTED;
  c.font = '20px system-ui, sans-serif';
  const note = exercise ? EXERCISE.right + 26 : RECENTER.right + 26;
  c.fillText('Energies: GFN2-xTB, of the conformer shown, from the first isomer', note, 420, W - 40 - note);
}

function signed(value: number): string {
  const rounded = Math.abs(value) < 0.05 ? 0 : value;
  return `${rounded > 0 ? '+' : rounded < 0 ? '−' : ''}${Math.abs(rounded).toFixed(1)}`;
}
