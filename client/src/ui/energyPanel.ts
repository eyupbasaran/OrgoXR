// The energy panel under the molecule: the step's energy profile, a dot that follows playback,
// and three buttons. The profile is drawn once; the texture is redrawn only when the play state or
// the speed changes, never during playback (uploads mid-frame cause hitches on the Quest).
import {
  CanvasTexture, Mesh, MeshBasicMaterial, PlaneGeometry, SphereGeometry, SRGBColorSpace, type Vector2,
} from 'three';
import type { Step } from '../lesson/package';
import { ARROW, INK } from '../render/palette';

export type PanelAction = { kind: 'scrub'; s: number } | { kind: 'play' } | { kind: 'speed' } | { kind: 'recenter' };

const W = 1024;
const H = 470;
export const PANEL_WIDTH = 0.34; // m
const PLOT = { left: 74, right: 980, top: 150, bottom: 340 };
const BUTTONS = {
  play: { left: 40, right: 196, top: 382, bottom: 444 },
  speed: { left: 212, right: 330, top: 382, bottom: 444 },
  recenter: { left: 346, right: 520, top: 382, bottom: 444 },
};
const MUTED = '#B9B8B2';

export class EnergyPanel {
  readonly mesh: Mesh;
  private readonly canvas = document.createElement('canvas');
  private readonly texture: CanvasTexture;
  private readonly dot: Mesh;
  private readonly range: { s: [number, number]; e: [number, number] };
  private state = '';

  constructor(private readonly step: Step, private readonly title: string, private readonly subtitle: string) {
    this.canvas.width = W;
    this.canvas.height = H;
    this.texture = new CanvasTexture(this.canvas);
    this.texture.colorSpace = SRGBColorSpace;
    this.texture.anisotropy = 4;
    const height = (PANEL_WIDTH * H) / W;
    this.mesh = new Mesh(new PlaneGeometry(PANEL_WIDTH, height),
      new MeshBasicMaterial({ map: this.texture, transparent: true, toneMapped: false, depthWrite: false }));
    this.mesh.renderOrder = 3;
    this.dot = new Mesh(new SphereGeometry(0.0055, 20, 14), new MeshBasicMaterial({ color: ARROW, toneMapped: false }));
    this.dot.position.z = 0.004;
    this.mesh.add(this.dot);
    const s = Array.from(step.s);
    const e = Array.from(step.energy);
    const span = Math.max(...e) - Math.min(...e);
    this.range = { s: [Math.min(...s), Math.max(...s)], e: [Math.min(...e) - 0.08 * span, Math.max(...e) + 0.18 * span] };
    this.setState(true, 0.5);
  }

  setState(playing: boolean, speed: number): void {
    const state = `${playing}/${speed}`;
    if (state === this.state) return;
    this.state = state;
    this.draw(playing, speed);
    this.texture.needsUpdate = true;
  }

  setCursor(s: number, energy: number): void {
    const [x, y] = this.toPlot(s, energy);
    const height = (PANEL_WIDTH * H) / W;
    this.dot.position.x = (x / W - 0.5) * PANEL_WIDTH;
    this.dot.position.y = (0.5 - y / H) * height;
  }

  hit(uv: Vector2): PanelAction | null {
    const x = uv.x * W;
    const y = (1 - uv.y) * H;
    const inside = (box: { left: number; right: number; top: number; bottom: number }) =>
      x >= box.left && x <= box.right && y >= box.top && y <= box.bottom;
    if (inside(BUTTONS.play)) return { kind: 'play' };
    if (inside(BUTTONS.speed)) return { kind: 'speed' };
    if (inside(BUTTONS.recenter)) return { kind: 'recenter' };
    if (x >= PLOT.left - 20 && x <= PLOT.right + 20 && y >= PLOT.top - 40 && y <= PLOT.bottom + 30) {
      const [s0, s1] = this.range.s;
      const u = Math.min(Math.max((x - PLOT.left) / (PLOT.right - PLOT.left), 0), 1);
      return { kind: 'scrub', s: s0 + u * (s1 - s0) };
    }
    return null;
  }

  private toPlot(s: number, energy: number): [number, number] {
    const [s0, s1] = this.range.s;
    const [e0, e1] = this.range.e;
    return [PLOT.left + ((s - s0) / (s1 - s0)) * (PLOT.right - PLOT.left),
      PLOT.bottom - ((energy - e0) / (e1 - e0)) * (PLOT.bottom - PLOT.top)];
  }

  private draw(playing: boolean, speed: number): void {
    const c = this.canvas.getContext('2d')!;
    c.clearRect(0, 0, W, H);
    rounded(c, 0, 0, W, H, 30);
    c.fillStyle = 'rgba(16, 18, 22, 0.86)';
    c.fill();

    c.fillStyle = INK;
    c.font = '600 34px system-ui, sans-serif';
    c.fillText(this.title, 40, 62, W - 80);
    c.fillStyle = MUTED;
    c.font = '22px system-ui, sans-serif';
    c.fillText(this.subtitle, 40, 100, W - 80);

    const { s, energy, frames, manifest } = this.step;
    const ts = manifest.ts_frame ?? 0;
    // the approach and the departure are relaxed scans, not the IRC: shaded and named
    c.font = '18px system-ui, sans-serif';
    for (const segment of manifest.segments.filter((piece) => piece.kind === 'approach' || piece.kind === 'departure')) {
      const [x0] = this.toPlot(s[segment.start], 0);
      const [x1] = this.toPlot(s[segment.end], 0);
      c.fillStyle = 'rgba(240, 239, 236, 0.06)';
      c.fillRect(x0, PLOT.top - 20, x1 - x0, PLOT.bottom - PLOT.top + 26);
      c.fillStyle = MUTED;
      c.textAlign = 'center';
      c.fillText(segment.kind, (x0 + x1) / 2, PLOT.top - 2);
    }
    c.textAlign = 'left';
    c.beginPath();
    for (let k = 0; k < frames; k++) {
      const [x, y] = this.toPlot(s[k], energy[k]);
      if (k === 0) c.moveTo(x, y);
      else c.lineTo(x, y);
    }
    c.strokeStyle = INK;
    c.lineWidth = 5;
    c.lineJoin = 'round';
    c.stroke();

    const [tx, ty] = this.toPlot(s[ts], energy[ts]);
    c.setLineDash([6, 8]);
    c.strokeStyle = 'rgba(240, 239, 236, 0.35)';
    c.lineWidth = 2;
    c.beginPath();
    c.moveTo(tx, ty + 14);
    c.lineTo(tx, PLOT.bottom + 6);
    c.stroke();
    c.setLineDash([]);
    c.fillStyle = INK;
    c.font = '600 30px system-ui, sans-serif';
    c.textAlign = 'center';
    c.fillText('‡', tx, ty - 16);
    c.fillStyle = MUTED;
    c.font = '20px system-ui, sans-serif';
    c.textAlign = 'left';
    c.fillText(`+${(energy[ts] - energy[0]).toFixed(1)} kcal/mol`, tx + 16, ty - 6);
    const [, ry] = this.toPlot(s[0], energy[0]);
    const [px, py] = this.toPlot(s[frames - 1], energy[frames - 1]);
    c.fillText('reactants', PLOT.left, ry + 30);
    c.textAlign = 'right';
    c.fillText('products', px, py - 14);
    c.textAlign = 'left';
    c.fillText('reaction coordinate →', PLOT.left, PLOT.bottom + 30);

    button(c, BUTTONS.play, playing ? 'Pause' : 'Play', playing ? 'pause' : 'play');
    button(c, BUTTONS.speed, `${speed}×`);
    button(c, BUTTONS.recenter, 'Recenter');
  }
}

function rounded(c: CanvasRenderingContext2D, x: number, y: number, w: number, h: number, r: number): void {
  c.beginPath();
  c.roundRect(x, y, w, h, r);
}

function button(c: CanvasRenderingContext2D, box: { left: number; right: number; top: number; bottom: number },
  text: string, icon?: 'play' | 'pause'): void {
  rounded(c, box.left, box.top, box.right - box.left, box.bottom - box.top, 16);
  c.fillStyle = 'rgba(240, 239, 236, 0.12)';
  c.fill();
  c.fillStyle = INK;
  const middle = (box.top + box.bottom) / 2;
  let x = box.left + 22;
  if (icon === 'play') {
    c.beginPath();
    c.moveTo(x, middle - 13);
    c.lineTo(x + 22, middle);
    c.lineTo(x, middle + 13);
    c.fill();
    x += 36;
  } else if (icon === 'pause') {
    c.fillRect(x, middle - 13, 7, 26);
    c.fillRect(x + 13, middle - 13, 7, 26);
    x += 36;
  }
  c.font = '600 24px system-ui, sans-serif';
  c.textBaseline = 'middle';
  c.fillText(text, x, middle + 1);
  c.textBaseline = 'alphabetic';
}
