// The energy panel under the molecule: the lesson's energy profile, step after step, a dot that follows
// playback, a caption and three buttons, and Exercise and Density when the lesson has them. Each step gets an equal share of the axis, over its own reaction
// coordinate; intermediates between steps are marked I, scanned steps are shaded and labelled qualitative,
// and interpolated frames are shaded and labelled interpolated. A summary step has no energies: a dashed level line
// to scrub along, labelled schematic. A lesson about conformations names its
// ends and the conformers between its steps instead (anti, gauche, twist-boat).
// The texture is redrawn only when the play state, the speed or the caption changes, never during playback
// (uploads mid-frame cause hitches on the Quest).
import {
  CanvasTexture, Mesh, MeshBasicMaterial, PlaneGeometry, SphereGeometry, SRGBColorSpace, type Vector2,
} from 'three';
import { schematic, type Step } from '../lesson/package';
import { STYLE_NAMES, display, type Toggle } from '../render/display';
import { ARROW, INK } from '../render/palette';

export type PanelAction = { kind: 'scrub'; index: number; s: number } | { kind: 'play' } | { kind: 'speed' } | { kind: 'recenter' }
  | { kind: 'exercise' } // start the lesson's exercises
  | { kind: 'density' } // the electron density's next view, or none
  | { kind: 'ex'; name: ExerciseButton } // a button of the exercise panel
  | { kind: 'turn'; value: number } // the exercise panel's dial, 0–1
  | { kind: 'view' } // show or hide the view options, in the plot's place
  | { kind: 'show'; name: Toggle }; // flip a view option

export type ExerciseButton = string; // check, hint, newman, next, clear, exit, or an answer (R, S, E, Z)

/** Whether an action continues while the press is held and dragged: scrubbing, or turning the dial. */
export const dragging = (action: PanelAction | null): boolean => action?.kind === 'scrub' || action?.kind === 'turn';

/** A panel the pointers can press: the energy panel, or a stereochemistry lesson's isomer panel. */
export interface Panel {
  readonly mesh: Mesh;
  hit(uv: Vector2): PanelAction | null;
}

/** What the plot calls its two ends and the minima between steps. */
export interface PlotLabels {
  start: string;
  end: string;
  between: string[]; // one per step after the first
}

const REACTION: (steps: number) => PlotLabels = (steps) =>
  ({ start: 'reactants', end: 'products', between: Array.from({ length: Math.max(steps - 1, 0) }, () => 'I') });

const W = 1024;
const H = 470;
export const PANEL_WIDTH = 0.34; // m
const PLOT = { left: 74, right: 980, top: 150, bottom: 340 };
const BUTTONS = {
  play: { left: 40, right: 196, top: 382, bottom: 444 },
  speed: { left: 212, right: 330, top: 382, bottom: 444 },
  recenter: { left: 346, right: 520, top: 382, bottom: 444 },
};
const EXTRA = { left: 536, width: 164, gap: 16, top: 382, bottom: 444 }; // Exercise and Density, when the lesson has them
const CAPTION = { left: 544, right: 980, middle: 413 };
const VIEW = { left: 864, right: 984, top: 26, bottom: 74 }; // the View button, top right
// the view options, three by two in the plot's place
const OPTIONS: Toggle[] = ['hydrogens', 'arrows', 'labels', 'charges', 'focus', 'style'];
const OPTION = { left: 74, top: 150, width: 290, height: 76, gap: 18 };
const OPTION_NAMES: Record<Exclude<Toggle, 'style'>, string> = {
  hydrogens: 'Hydrogens', arrows: 'Arrows', labels: 'Labels', charges: 'Charges δ±', focus: 'Focus',
};
const MUTED = '#B9B8B2';

export class EnergyPanel implements Panel {
  readonly mesh: Mesh;
  private readonly canvas = document.createElement('canvas');
  private readonly texture: CanvasTexture;
  private readonly dot: Mesh;
  private readonly spans: [number, number][]; // each step's reaction coordinate, first to last
  private readonly energies: [number, number];
  private shown: [boolean, number, string, boolean, number] | null = null; // what the texture was last drawn with
  private readonly cursorAt: [number, number] = [0, 0];
  private density: string | null = null; // the density view shown
  private legend = '';
  private viewing = false; // the view options show in the plot's place

  constructor(private readonly steps: Step[], private readonly title: string, private readonly subtitle: string,
    private readonly labels: PlotLabels = REACTION(steps.length),
    private readonly extras: ('exercise' | 'density')[] = []) {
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
    this.spans = steps.map((step) => [Math.min(...step.s), Math.max(...step.s)]);
    const e = steps.flatMap((step) => Array.from(step.energy));
    const span = Math.max(...e) - Math.min(...e);
    // a lesson with no energies (every step a summary) runs along a level line
    this.energies = span > 0 ? [Math.min(...e) - 0.08 * span, Math.max(...e) + 0.18 * span] : [e[0] - 1, e[0] + 1];
    this.setState(true, 0.5);
  }

  setState(playing: boolean, speed: number, caption = ''): void {
    const shown = this.shown; // compared field by field, so a frame makes no string
    if (shown && shown[0] === playing && shown[1] === speed && shown[2] === caption && shown[3] === this.viewing
      && shown[4] === display.version) return;
    this.shown = [playing, speed, caption, this.viewing, display.version];
    this.draw(playing, speed, caption);
    this.texture.needsUpdate = true;
  }

  setCursor(index: number, s: number, energy: number): void {
    const [x, y] = this.toPlot(index, s, energy, this.cursorAt);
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
    if (inside(VIEW)) return { kind: 'view' };
    if (this.viewing) {
      const option = OPTIONS.find((_, k) => inside(this.optionBox(k)));
      return option ? { kind: 'show', name: option } : null;
    }
    const extra = this.extras.find((_, k) => inside(this.extraBox(k)));
    if (extra) return { kind: extra };
    if (x >= PLOT.left - 20 && x <= PLOT.right + 20 && y >= PLOT.top - 40 && y <= PLOT.bottom + 30) {
      const u = Math.min(Math.max((x - PLOT.left) / (PLOT.right - PLOT.left), 0), 1) * this.steps.length;
      const index = Math.min(Math.floor(u), this.steps.length - 1);
      const [s0, s1] = this.spans[index];
      return { kind: 'scrub', index, s: s0 + (u - index) * (s1 - s0) };
    }
    return null;
  }

  /** Where step `index`'s point (s, energy) sits on the canvas: each step has an equal share of the axis. */
  private toPlot(index: number, s: number, energy: number, out: [number, number] = [0, 0]): [number, number] {
    const [s0, s1] = this.spans[index];
    const [e0, e1] = this.energies;
    const share = (PLOT.right - PLOT.left) / this.steps.length;
    out[0] = PLOT.left + share * (index + (s - s0) / (s1 - s0));
    out[1] = PLOT.bottom - ((energy - e0) / (e1 - e0)) * (PLOT.bottom - PLOT.top);
    return out;
  }

  private draw(playing: boolean, speed: number, caption: string): void {
    const c = this.canvas.getContext('2d')!;
    c.clearRect(0, 0, W, H);
    rounded(c, 0, 0, W, H, 30);
    c.fillStyle = 'rgba(16, 18, 22, 0.86)';
    c.fill();

    c.fillStyle = INK;
    c.font = '600 34px system-ui, sans-serif';
    c.fillText(this.title, 40, 62, VIEW.left - 60); // clear of the View button
    c.fillStyle = MUTED;
    c.font = '22px system-ui, sans-serif';
    c.fillText(this.density !== null ? this.legend : this.subtitle, 40, 100, W - 80);

    if (this.viewing) this.drawOptions(c);
    else this.drawPlot(c);
    if (caption) {
      c.fillStyle = INK;
      c.font = '22px system-ui, sans-serif';
      c.textBaseline = 'middle';
      const left = this.extras.length ? this.extraBox(this.extras.length - 1).right + EXTRA.gap : CAPTION.left;
      c.fillText(caption, left, CAPTION.middle, CAPTION.right - left);
      c.textBaseline = 'alphabetic';
    }

    button(c, BUTTONS.play, playing ? 'Pause' : 'Play', playing ? 'pause' : 'play');
    button(c, BUTTONS.speed, `${speed}×`);
    button(c, BUTTONS.recenter, 'Recenter');
    button(c, VIEW, this.viewing ? 'Plot' : 'View');
    this.extras.forEach((extra, k) => button(c, this.extraBox(k),
      extra === 'exercise' ? 'Exercise' : this.density ?? 'Density'));
  }

  /** Name the density view shown on the Density button, with its `legend` in the subtitle's place; null when there is none. */
  setDensity(name: string | null, legend = ''): void {
    if (name === this.density) return;
    this.density = name;
    this.legend = legend;
    this.shown = null; // redrawn by the next setState
  }

  /** The energy profile: each step's curve, its shaded segments, the TS and the intermediates between steps. */
  private drawPlot(c: CanvasRenderingContext2D): void {
    this.steps.forEach((step, index) => {
      const { s, energy, frames, manifest } = step;
      // approach and departure are relaxed scans, not the IRC, and a scan step has no TS: shaded and named;
      // so are interpolated frames, such as the bridge from the last step's end onto an IRC (R7b)
      c.font = '18px system-ui, sans-serif';
      const drawn = schematic(manifest); // no path was computed, so there is no curve: a dashed line to scrub along
      const shaded = manifest.kind === 'scan'
        ? [{ start: 0, end: frames - 1, label: 'scan · qualitative' }]
        : drawn ? [{ start: 0, end: frames - 1, label: 'schematic · no computed path' }]
        : manifest.segments.filter((piece) => piece.kind === 'approach' || piece.kind === 'departure' || piece.interpolated)
          .map((piece) => ({ start: piece.start, end: piece.end,
            label: piece.kind === 'path' ? 'interpolated' : piece.interpolated ? `${piece.kind} · interpolated` : piece.kind }));
      for (const segment of shaded) {
        const [x0] = this.toPlot(index, s[segment.start], 0);
        const [x1] = this.toPlot(index, s[segment.end], 0);
        c.fillStyle = 'rgba(240, 239, 236, 0.06)';
        c.fillRect(x0, PLOT.top - 20, x1 - x0, PLOT.bottom - PLOT.top + 26);
        c.fillStyle = MUTED;
        c.textAlign = 'center';
        c.fillText(segment.label, (x0 + x1) / 2, PLOT.top - 2);
      }
      c.textAlign = 'left';
      c.beginPath();
      for (let k = 0; k < frames; k++) {
        const [x, y] = this.toPlot(index, s[k], energy[k]);
        if (k === 0) c.moveTo(x, y);
        else c.lineTo(x, y);
      }
      c.strokeStyle = INK;
      c.lineWidth = drawn ? 3 : 5;
      c.lineJoin = 'round';
      if (drawn) c.setLineDash([4, 12]);
      c.stroke();
      c.setLineDash([]);

      if (manifest.ts_frame !== null) {
        const ts = manifest.ts_frame;
        const [tx, ty] = this.toPlot(index, s[ts], energy[ts]);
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
      }
      if (index > 0) { // the intermediate between this step and the one before: a minimum where playback holds
        const [ix, iy] = this.toPlot(index, s[0], energy[0]);
        c.fillStyle = INK;
        c.beginPath();
        c.arc(ix, iy, 7, 0, 2 * Math.PI);
        c.fill();
        c.fillStyle = MUTED;
        c.font = '600 22px system-ui, sans-serif';
        c.textAlign = 'center';
        c.fillText(this.labels.between[index - 1], ix, iy + 32);
        c.textAlign = 'left';
      }
    });
    const first = this.steps[0];
    const last = this.steps[this.steps.length - 1];
    c.fillStyle = MUTED;
    c.font = '20px system-ui, sans-serif';
    const [, ry] = this.toPlot(0, first.s[0], first.energy[0]);
    const [px, py] = this.toPlot(this.steps.length - 1, last.s[last.frames - 1], last.energy[last.frames - 1]);
    c.fillText(this.labels.start, PLOT.left, ry + 30);
    c.textAlign = 'right';
    // below the last point when it lies low, where the curve does not run (a conformer's name is longer than "products")
    c.fillText(this.labels.end, px, py > (PLOT.top + PLOT.bottom) / 2 ? py + 30 : py - 14);
    c.textAlign = 'left';
    c.fillText(this.steps.every((step) => schematic(step.manifest)) ? 'no energies were computed for this reaction'
      : 'reaction coordinate →', PLOT.left, PLOT.bottom + 30);
  }

  /** Show or hide the view options in the plot's place. */
  toggleView(): void {
    this.viewing = !this.viewing;
    this.dot.visible = !this.viewing;
    this.shown = null;
  }

  private optionBox(k: number) {
    const left = OPTION.left + (k % 3) * (OPTION.width + OPTION.gap);
    const top = OPTION.top + Math.floor(k / 3) * (OPTION.height + OPTION.gap);
    return { left, right: left + OPTION.width, top, bottom: top + OPTION.height };
  }

  /** The view options: each a button that reads on or off, the drawing style by name. */
  private drawOptions(c: CanvasRenderingContext2D): void {
    OPTIONS.forEach((name, k) => {
      const box = this.optionBox(k);
      const on = name === 'style' || display[name];
      if (on) {
        rounded(c, box.left, box.top, box.right - box.left, box.bottom - box.top, 16);
        c.fillStyle = 'rgba(230, 159, 0, 0.22)';
        c.fill();
      }
      button(c, box, name === 'style' ? STYLE_NAMES[display.style] : `${OPTION_NAMES[name]}: ${on ? 'on' : 'off'}`);
    });
    c.fillStyle = MUTED;
    c.font = '18px system-ui, sans-serif';
    c.fillText('On the desktop: H, A, L, C, F and S do the same.', OPTION.left, OPTION.top + 2 * (OPTION.height + OPTION.gap) + 16);
  }

  private extraBox(k: number) {
    const left = EXTRA.left + k * (EXTRA.width + EXTRA.gap);
    return { left, right: left + EXTRA.width, top: EXTRA.top, bottom: EXTRA.bottom };
  }
}

export function rounded(c: CanvasRenderingContext2D, x: number, y: number, w: number, h: number, r: number): void {
  c.beginPath();
  c.roundRect(x, y, w, h, r);
}

export function button(c: CanvasRenderingContext2D, box: { left: number; right: number; top: number; bottom: number },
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
