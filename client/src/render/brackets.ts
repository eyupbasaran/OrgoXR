// Square brackets with ‡ around the molecule on the frames within 1 kcal/mol of the TS energy, as
// in a textbook (docs/build/04-animation.md §4). No glow, no colour change: they fade in and out.
import {
  BoxGeometry, CanvasTexture, Group, Mesh, MeshBasicMaterial, SRGBColorSpace, Sprite, SpriteMaterial, Vector3, type Quaternion,
} from 'three';
import type { Step } from '../lesson/package';
import { INK, atomRadius } from './palette';

const WITHIN = 1.0; // kcal/mol of the TS energy
const BAR = 0.07; // Å
const SERIF = 0.55; // Å
const FADE = 0.15; // s

export class TransitionBrackets {
  readonly group = new Group();
  private readonly material = new MeshBasicMaterial({ color: INK, transparent: true, opacity: 0, depthWrite: false });
  private readonly label: SpriteMaterial;
  private shown = 0;

  /** Brackets around [left, right] × [bottom, top] (Å, in the default view's frame). */
  constructor(left: number, right: number, bottom: number, top: number, private readonly tsEnergy: number) {
    const bar = (width: number, height: number, x: number, y: number) => {
      const mesh = new Mesh(new BoxGeometry(width, height, BAR), this.material);
      mesh.position.set(x, y, 0);
      this.group.add(mesh);
    };
    for (const [x, inward] of [[left, 1], [right, -1]]) {
      bar(BAR, top - bottom, x, (top + bottom) / 2);
      bar(SERIF, BAR, x + (inward * SERIF) / 2, top);
      bar(SERIF, BAR, x + (inward * SERIF) / 2, bottom);
    }
    const canvas = document.createElement('canvas');
    canvas.width = canvas.height = 128;
    const context = canvas.getContext('2d')!;
    context.fillStyle = INK;
    context.font = 'bold 104px system-ui, sans-serif';
    context.textAlign = 'center';
    context.textBaseline = 'middle';
    context.fillText('‡', 64, 68);
    const texture = new CanvasTexture(canvas);
    texture.colorSpace = SRGBColorSpace;
    this.label = new SpriteMaterial({ map: texture, transparent: true, opacity: 0, depthWrite: false });
    const sprite = new Sprite(this.label);
    sprite.scale.setScalar(1.1);
    sprite.position.set(right + 0.7, top, 0);
    this.group.add(sprite);
    this.group.visible = false;
  }

  update(energy: number, seconds: number): void {
    const target = Math.abs(energy - this.tsEnergy) <= WITHIN ? 1 : 0;
    const step = Math.min(Math.abs(target - this.shown), seconds / FADE);
    this.shown += Math.sign(target - this.shown) * step;
    this.material.opacity = this.shown;
    this.label.opacity = this.shown;
    this.group.visible = this.shown > 0.01;
  }
}

/** Brackets just outside the molecule, as the default view shows it on the frames that show them. */
export function bracketsFor(step: Step, elements: string[], view: Quaternion): TransitionBrackets {
  const ts = step.energy[step.manifest.ts_frame ?? 0];
  const point = new Vector3();
  let [left, right, bottom, top] = [Infinity, -Infinity, Infinity, -Infinity];
  for (let k = 0; k < step.frames; k++) {
    if (Math.abs(step.energy[k] - ts) > WITHIN) continue;
    for (let i = 0; i < step.atoms; i++) {
      point.fromArray(step.positions, 3 * (k * step.atoms + i)).applyQuaternion(view);
      const r = atomRadius(elements[i]);
      left = Math.min(left, point.x - r);
      right = Math.max(right, point.x + r);
      bottom = Math.min(bottom, point.y - r);
      top = Math.max(top, point.y + r);
    }
  }
  return new TransitionBrackets(left - 0.35, right + 0.35, bottom - 0.25, top + 0.25, ts);
}
