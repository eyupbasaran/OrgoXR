// First-run hints in the headset (FR-I08): a small card beside the energy panel lists what to try first. Each line is
// struck through once done, and the browser remembers it; when all are done the card goes for good. It shows only in
// mixed reality: the desktop has its own card (ui/onboarding.ts).
import { CanvasTexture, Mesh, MeshBasicMaterial, PlaneGeometry, SRGBColorSpace } from 'three';
import { INK } from '../render/palette';

const KEY = 'orgoxr-xr-hints-done';
const W = 640;
const LINE = 64;
const WIDTH = 0.22; // m: its text about 1 cm tall, read at arm's length

export type XrHint = 'desk' | 'grab' | 'scrub';
const TEXT: Record<XrHint, string> = {
  desk: 'Trigger on your desk: the lesson moves there',
  grab: 'Squeeze the grip to hold the molecule',
  scrub: 'Hold the trigger on the curve to scrub',
};

export class XrHints {
  readonly mesh: Mesh;
  private readonly done: Set<XrHint>;
  private readonly canvas = document.createElement('canvas');
  private readonly texture: CanvasTexture;

  constructor(private readonly hints: XrHint[]) {
    this.done = new Set(JSON.parse(localStorage.getItem(KEY) ?? '[]') as XrHint[]);
    this.canvas.width = W;
    this.canvas.height = 40 + LINE * hints.length;
    this.texture = new CanvasTexture(this.canvas);
    this.texture.colorSpace = SRGBColorSpace;
    this.mesh = new Mesh(new PlaneGeometry(WIDTH, (WIDTH * this.canvas.height) / W),
      new MeshBasicMaterial({ map: this.texture, transparent: true, depthWrite: false }));
    this.mesh.renderOrder = 5;
    this.draw();
  }

  /** Whether every hint has been done: the card no longer shows. */
  get finished(): boolean {
    return this.hints.every((hint) => this.done.has(hint));
  }

  /** The student has done `hint`'s action: strike it through, remembered. */
  mark(hint: XrHint): void {
    if (this.done.has(hint) || !this.hints.includes(hint)) return;
    this.done.add(hint);
    localStorage.setItem(KEY, JSON.stringify([...this.done]));
    this.draw();
  }

  private draw(): void {
    const c = this.canvas.getContext('2d')!;
    c.clearRect(0, 0, W, this.canvas.height);
    c.fillStyle = 'rgba(20, 22, 26, 0.82)';
    c.beginPath();
    c.roundRect(0, 0, W, this.canvas.height, 28);
    c.fill();
    c.font = '600 32px system-ui, sans-serif';
    c.textBaseline = 'middle';
    this.hints.forEach((hint, k) => {
      const y = 20 + LINE * (k + 0.5);
      const gone = this.done.has(hint);
      c.globalAlpha = gone ? 0.35 : 1;
      c.fillStyle = INK;
      c.fillText(`${gone ? '✓' : '•'}  ${TEXT[hint]}`, 28, y, W - 56);
      if (gone) c.fillRect(64, y, Math.min(c.measureText(TEXT[hint]).width, W - 92), 2);
    });
    c.globalAlpha = 1;
    this.texture.needsUpdate = true;
  }
}
