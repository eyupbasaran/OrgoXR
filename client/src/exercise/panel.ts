// The exercise panel, in place of the energy panel while an exercise runs: where the student is, the task,
// the hint asked for, the feedback on the last answer, a dial for turning a bond (conformation tasks) and
// the buttons the task takes. The same panel serves the headset and the desktop (UI-07).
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
const MUTED = '#B9B8B2';
const TONES: Record<Tone, string> = { plain: INK, good: '#8FD9A8', bad: '#F4B183' };

export interface ExerciseView {
  heading: string;
  prompt: string;
  hint: string; // the last hint asked for, or ''
  feedback: string;
  tone: Tone;
  buttons: { name: ExerciseButton; label: string }[];
  dial: boolean;
}

export class ExercisePanel implements Panel {
  readonly mesh: Mesh;
  private readonly canvas = document.createElement('canvas');
  private readonly texture: CanvasTexture;
  private readonly knob: Mesh;
  private boxes: { name: ExerciseButton; left: number; right: number }[] = [];
  private dial = false;
  private shown = '';

  constructor() {
    this.canvas.width = W;
    this.canvas.height = H;
    this.texture = new CanvasTexture(this.canvas);
    this.texture.colorSpace = SRGBColorSpace;
    this.texture.anisotropy = 4;
    const height = (PANEL_WIDTH * H) / W;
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
    this.knob.visible = view.dial;
    this.draw(view);
    this.texture.needsUpdate = true;
  }

  /** Put the dial's knob at `value`, 0–1 along the dial. */
  setDial(value: number): void {
    const x = DIAL.left + Math.min(Math.max(value, 0), 1) * (DIAL.right - DIAL.left);
    this.knob.position.x = (x / W - 0.5) * PANEL_WIDTH;
  }

  hit(uv: Vector2): PanelAction | null {
    const x = uv.x * W;
    const y = (1 - uv.y) * H;
    if (y >= ROW.top && y <= ROW.bottom) {
      const box = this.boxes.find((item) => x >= item.left && x <= item.right);
      return box ? { kind: 'ex', name: box.name } : null;
    }
    if (this.dial && Math.abs(y - DIAL.y) <= DIAL.reach && x >= DIAL.left - 30 && x <= DIAL.right + 30) {
      return { kind: 'turn', value: Math.min(Math.max((x - DIAL.left) / (DIAL.right - DIAL.left), 0), 1) };
    }
    return null;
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
    let y = 94;
    for (const line of wrap(c, view.prompt, W - 80).slice(0, 3)) {
      c.fillText(line, 40, y);
      y += 36;
    }
    if (view.hint) {
      c.font = '22px system-ui, sans-serif';
      c.fillStyle = '#F6D58E';
      y += 4;
      for (const line of wrap(c, `Hint: ${view.hint}`, W - 80).slice(0, 2)) {
        c.fillText(line, 40, y);
        y += 29;
      }
    }
    if (view.feedback) {
      c.font = '600 24px system-ui, sans-serif';
      c.fillStyle = TONES[view.tone];
      y = Math.max(y + 6, view.dial ? 284 : 300);
      for (const line of wrap(c, view.feedback, W - 80).slice(0, 2)) {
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
      c.fillStyle = MUTED;
      c.font = '18px system-ui, sans-serif';
      c.textAlign = 'center';
      c.fillText('◀ turn the front carbon ▶', (DIAL.left + DIAL.right) / 2, DIAL.y - 14);
      c.textAlign = 'left';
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
