// The exercise panel, in place of the energy panel while an exercise runs: where the student is, the task,
// the hint asked for, the feedback on the last answer, a dial (for turning a bond, or moving along the lesson's
// frames) and the buttons the task takes. The same panel serves the headset and the desktop (UI-07).
// A task on the energy profile draws the profile over the dial, its knob riding on the curve.
// The texture is redrawn only when the text or the buttons change; the dial's knob is a mesh of its own,
// so turning it uploads nothing.
import { CanvasTexture, CircleGeometry, Mesh, MeshBasicMaterial, PlaneGeometry, SRGBColorSpace, type Vector2 } from 'three';
import { ARROW, INK } from '../render/palette';
import { PANEL_WIDTH, button, rounded, type ExerciseButton, type Panel, type PanelAction } from '../ui/energyPanel';
import type { Tone } from './session';

const W = 1024;
const H = 470;
const ROW = { top: 382, bottom: 444 };
const DIAL = { left: 60, right: 964, y: 352, reach: 26 };
const CURVE = { top: 262, bottom: 344 }; // the profile's band, above the dial's line
const MUTED = '#B9B8B2';
const TONES: Record<Tone, string> = { plain: INK, good: '#8FD9A8', bad: '#F4B183' };

export interface ExerciseView {
  heading: string;
  prompt: string;
  hint: string; // the last hint asked for, or ''
  feedback: string;
  tone: Tone;
  buttons: { name: ExerciseButton; label: string }[];
  dial: Dial | null;
  controls?: string; // how to turn the molecule, on the desktop
  newman?: { front: [number, string][]; back: [number, string][] }; // a Newman projection to match, drawn on the right
}

/** The dial: what it does, and for a task on the energy profile the profile itself (energies, one per frame) and
 * where the lesson's steps meet (frame numbers). */
export interface Dial {
  label: string;
  curve?: number[];
  joins?: number[];
}

export class ExercisePanel implements Panel {
  readonly mesh: Mesh;
  private readonly canvas = document.createElement('canvas');
  private readonly texture: CanvasTexture;
  private readonly knob: Mesh;
  private boxes: { name: ExerciseButton; left: number; right: number }[] = [];
  private dial: Dial | null = null;
  private shown = '';
  private readonly height: number;
  private value = 0.5; // where the knob is, 0–1 along the dial

  constructor() {
    this.canvas.width = W;
    this.canvas.height = H;
    this.texture = new CanvasTexture(this.canvas);
    this.texture.colorSpace = SRGBColorSpace;
    this.texture.anisotropy = 4;
    const height = (PANEL_WIDTH * H) / W;
    this.height = height;
    this.mesh = new Mesh(new PlaneGeometry(PANEL_WIDTH, height),
      new MeshBasicMaterial({ map: this.texture, transparent: true, toneMapped: false, depthWrite: false }));
    this.mesh.renderOrder = 3;
    this.knob = new Mesh(new CircleGeometry(0.0062, 28), new MeshBasicMaterial({ color: ARROW, toneMapped: false }));
    this.knob.position.set(0, (0.5 - DIAL.y / H) * height, 0.002);
    this.mesh.add(this.knob);
  }

  show(view: ExerciseView): void {
    const state = JSON.stringify(view);
    if (state === this.shown) return;
    this.shown = state;
    this.dial = view.dial;
    this.knob.visible = view.dial !== null;
    this.setDial(this.value); // on the curve, if there is one now
    this.draw(view);
    this.texture.needsUpdate = true;
  }

  /** Put the dial's knob at `value`, 0–1 along the dial; on a profile, on the curve there. */
  setDial(value: number): void {
    const k = Math.min(Math.max(value, 0), 1);
    this.value = k;
    const x = DIAL.left + k * (DIAL.right - DIAL.left);
    this.knob.position.x = (x / W - 0.5) * PANEL_WIDTH;
    const curve = this.dial?.curve;
    const y = curve ? curveY(curve, curve[Math.round(k * (curve.length - 1))]) : DIAL.y;
    this.knob.position.y = (0.5 - y / H) * this.height;
  }

  hit(uv: Vector2): PanelAction | null {
    const x = uv.x * W;
    const y = (1 - uv.y) * H;
    if (y >= ROW.top && y <= ROW.bottom) {
      const box = this.boxes.find((item) => x >= item.left && x <= item.right);
      return box ? { kind: 'ex', name: box.name } : null;
    }
    const top = this.dial?.curve ? CURVE.top : DIAL.y - DIAL.reach;
    if (this.dial && y >= top && y <= DIAL.y + DIAL.reach && x >= DIAL.left - 30 && x <= DIAL.right + 30) {
      return { kind: 'turn', value: Math.min(Math.max((x - DIAL.left) / (DIAL.right - DIAL.left), 0), 1) };
    }
    return null;
  }

  /** The energy profile over the dial: a faint fill under the curve, the curve, and a tick where steps meet. */
  private profile(c: CanvasRenderingContext2D, curve: number[], joins: number[]): void {
    const x = (i: number) => DIAL.left + (i / Math.max(curve.length - 1, 1)) * (DIAL.right - DIAL.left);
    c.strokeStyle = 'rgba(240, 239, 236, 0.18)';
    c.lineWidth = 2;
    for (const join of joins) {
      c.beginPath();
      c.moveTo(x(join), CURVE.top - 4);
      c.lineTo(x(join), DIAL.y - 8);
      c.stroke();
    }
    c.beginPath();
    curve.forEach((energy, i) => (i ? c.lineTo(x(i), curveY(curve, energy)) : c.moveTo(x(i), curveY(curve, energy))));
    c.strokeStyle = INK;
    c.lineWidth = 3;
    c.lineJoin = 'round';
    c.stroke();
    c.lineTo(x(curve.length - 1), DIAL.y - 8);
    c.lineTo(x(0), DIAL.y - 8);
    c.closePath();
    c.fillStyle = 'rgba(240, 239, 236, 0.08)';
    c.fill();
    c.fillStyle = MUTED;
    c.font = '16px system-ui, sans-serif';
    c.save();
    c.translate(DIAL.left - 22, (CURVE.top + DIAL.y) / 2);
    c.rotate(-Math.PI / 2);
    c.textAlign = 'center';
    c.fillText('energy', 0, 0);
    c.restore();
  }

  private draw(view: ExerciseView): void {
    const c = this.canvas.getContext('2d')!;
    c.clearRect(0, 0, W, H);
    rounded(c, 0, 0, W, H, 30);
    c.fillStyle = 'rgba(16, 18, 22, 0.9)';
    c.fill();

    c.fillStyle = MUTED;
    c.font = '22px system-ui, sans-serif';
    c.fillText(view.heading, 40, 50, W - 80);
    c.fillStyle = INK;
    c.font = '600 28px system-ui, sans-serif';
    const curve = view.dial?.curve;
    const width = view.newman ? W - 80 - NEWMAN.room : W - 80; // a Newman projection takes the right of the panel
    if (view.newman) drawNewman(c, view.newman);
    let y = 94;
    for (const line of wrap(c, view.prompt, width).slice(0, curve ? 2 : 3)) {
      c.fillText(line, 40, y);
      y += 36;
    }
    if (view.hint) {
      c.font = '22px system-ui, sans-serif';
      c.fillStyle = '#F6D58E';
      y += 4;
      for (const line of wrap(c, `Hint: ${view.hint}`, width).slice(0, curve ? 1 : 2)) {
        c.fillText(line, 40, y);
        y += 29;
      }
    }
    if (view.feedback) {
      c.font = '600 24px system-ui, sans-serif';
      c.fillStyle = TONES[view.tone];
      y = curve ? y + 8 : Math.max(y + 6, view.dial ? 284 : 300);
      for (const line of wrap(c, view.feedback, width).slice(0, view.newman ? 3 : curve ? 1 : view.controls || view.dial ? 2 : 3)) {
        c.fillText(line, 40, y);
        y += 30;
      }
    }
    if (view.dial) {
      c.strokeStyle = 'rgba(240, 239, 236, 0.35)';
      c.lineWidth = 6;
      c.lineCap = 'round';
      c.beginPath();
      c.moveTo(DIAL.left, DIAL.y);
      c.lineTo(DIAL.right, DIAL.y);
      c.stroke();
      if (curve) this.profile(c, curve, view.dial.joins ?? []);
      c.fillStyle = MUTED;
      c.font = '18px system-ui, sans-serif';
      c.textAlign = 'center';
      c.fillText(view.dial.label, (DIAL.left + DIAL.right) / 2, curve ? DIAL.y + 22 : DIAL.y - 14);
      c.textAlign = 'left';
    }
    if (view.controls && !view.dial) {
      c.fillStyle = MUTED;
      c.font = '17px system-ui, sans-serif';
      c.fillText(view.controls, 40, ROW.top - 14, W - 80);
    }
    this.boxes = [];
    let x = 40;
    const exit = view.buttons.find((item) => item.name === 'exit');
    for (const item of view.buttons.filter((other) => other !== exit)) {
      c.font = '600 24px system-ui, sans-serif';
      const width = Math.max(110, c.measureText(item.label).width + 48);
      this.boxes.push({ name: item.name, left: x, right: x + width });
      button(c, { left: x, right: x + width, ...ROW }, item.label);
      x += width + 16;
    }
    if (exit) {
      const width = 120;
      this.boxes.push({ name: exit.name, left: W - 40 - width, right: W - 40 });
      button(c, { left: W - 40 - width, right: W - 40, ...ROW }, exit.label);
    }
  }
}

const NEWMAN = { room: 290, x: W - 165, y: 178, ring: 50, reach: 86 }; // canvas px

/** A Newman projection: the back carbon as a circle with its bonds from the rim, the front carbon as the point where
 * its bonds meet, each group labelled at the end of its bond. Angles are degrees on the page, anticlockwise from the
 * right. */
function drawNewman(c: CanvasRenderingContext2D, { front, back }: { front: [number, string][]; back: [number, string][] }): void {
  const { x, y, ring, reach } = NEWMAN;
  const at = (degrees: number, r: number): [number, number] => {
    const a = (degrees * Math.PI) / 180;
    return [x + r * Math.cos(a), y - r * Math.sin(a)];
  };
  c.save();
  c.strokeStyle = INK;
  c.fillStyle = INK;
  c.lineWidth = 4;
  c.lineCap = 'round';
  const label = (degrees: number, text: string) => {
    const [lx, ly] = at(degrees, reach + (text === 'H' ? 16 : 30));
    c.font = '600 24px system-ui, sans-serif';
    c.textAlign = 'center';
    c.textBaseline = 'middle';
    c.fillText(text, lx, ly);
  };
  for (const [degrees, text] of back) {
    const [ax, ay] = at(degrees, ring);
    const [bx, by] = at(degrees, reach);
    c.beginPath();
    c.moveTo(ax, ay);
    c.lineTo(bx, by);
    c.stroke();
    label(degrees, text);
  }
  c.beginPath();
  c.arc(x, y, ring, 0, 2 * Math.PI);
  c.fillStyle = 'rgba(16, 18, 22, 1)';
  c.fill();
  c.stroke();
  c.fillStyle = INK;
  for (const [degrees, text] of front) {
    const [bx, by] = at(degrees, reach);
    c.beginPath();
    c.moveTo(x, y);
    c.lineTo(bx, by);
    c.stroke();
    label(degrees, text);
  }
  c.restore();
}

/** Where an energy sits in the profile's band: the curve's lowest point at the bottom, its highest at the top. */
function curveY(curve: number[], energy: number): number {
  const [low, high] = [Math.min(...curve), Math.max(...curve)];
  return CURVE.bottom - ((energy - low) / Math.max(high - low, 1e-6)) * (CURVE.bottom - CURVE.top);
}

/** `text` broken into lines no wider than `width` in the context's current font. */
function wrap(c: CanvasRenderingContext2D, text: string, width: number): string[] {
  const lines: string[] = [];
  let line = '';
  for (const word of text.split(' ')) {
    const next = line ? `${line} ${word}` : word;
    if (line && c.measureText(next).width > width) {
      lines.push(line);
      line = word;
    } else {
      line = next;
    }
  }
  if (line) lines.push(line);
  return lines;
}
