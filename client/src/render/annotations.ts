// Labels and charges on the atoms of the step playing (FR-L07, L09; render/display.ts says which show):
// - each atom's name, its element and map number as the exercises and the 2D panel name it (C2, Br3), up and to the
//   right of the atom; hydrogens only where they take part;
// - a partial charge, from the step's per-frame charges (GFN2-xTB): δ+ or δ− below and to the right of the atom once
//   it reaches DELTA, fading in from there, and a full + or − from FULL. Negative is blue and positive red, as the
//   electron density draws gains and losses.
//   Behind the glyph, a soft halo of the same colour round the atom, added as light (render/light.ts), as wide and as
//   bright as the charge is large (docs/build/03-visual-design.md §6). The colours follow the density map's, not the
//   design's table (red δ−), so the two views agree.
// Sprites face the viewer and draw over the atoms, like the stereochemistry badges.
import { CanvasTexture, Group, SRGBColorSpace, Sprite, SpriteMaterial } from 'three';
import type { Lesson, Step } from '../lesson/package';
import { sampleSeries } from '../lesson/timeline';
import { display } from './display';
import { addsLight } from './light';
import { INK, atomRadius } from './palette';

const NAME = 0.46; // Å, a name's height
const SIGN = 0.62; // Å, a charge's height
const DELTA = 0.25; // e: a charge this large shows as δ
const FULL = 0.7; // e: this large, as a whole charge
const NEGATIVE = '#6FB3FF';
const POSITIVE = '#FF7B6E';

/** A sprite of `text` in `colour`, `height` Å tall, drawn over everything. */
function glyph(text: string, height: number, colour: string, weight = 700): Sprite {
  const canvas = document.createElement('canvas');
  const context = canvas.getContext('2d')!;
  const font = `${weight} 88px system-ui, sans-serif`;
  context.font = font;
  canvas.width = Math.ceil(context.measureText(text).width + 24);
  canvas.height = 120;
  context.font = font;
  context.lineWidth = 12;
  context.strokeStyle = 'rgba(16, 18, 22, 0.85)'; // a dark rim keeps it readable over any atom
  context.textAlign = 'center';
  context.textBaseline = 'middle';
  context.strokeText(text, canvas.width / 2, canvas.height / 2);
  context.fillStyle = colour;
  context.fillText(text, canvas.width / 2, canvas.height / 2);
  const texture = new CanvasTexture(canvas);
  texture.colorSpace = SRGBColorSpace;
  const sprite = new Sprite(new SpriteMaterial({ map: texture, depthTest: false, depthWrite: false, toneMapped: false,
    transparent: true }));
  sprite.scale.set((height * canvas.width) / canvas.height, height, 1);
  sprite.renderOrder = 5;
  return sprite;
}

/** A soft round glow, white in the middle and clear at the rim, for a charge's halo. */
function glow(): CanvasTexture {
  const canvas = document.createElement('canvas');
  canvas.width = canvas.height = 128;
  const context = canvas.getContext('2d')!;
  const gradient = context.createRadialGradient(64, 64, 0, 64, 64, 64);
  gradient.addColorStop(0, 'rgba(255, 255, 255, 0.9)');
  gradient.addColorStop(0.45, 'rgba(255, 255, 255, 0.35)');
  gradient.addColorStop(1, 'rgba(255, 255, 255, 0)');
  context.fillStyle = gradient;
  context.fillRect(0, 0, 128, 128);
  return new CanvasTexture(canvas);
}

export class Annotations {
  readonly group = new Group();
  private readonly names: (Sprite | null)[];
  private readonly halos: Sprite[];
  private readonly signs: Record<'δ+' | 'δ−' | '+' | '−', Sprite>[];

  constructor(private readonly lesson: Lesson) {
    const { atoms } = lesson.manifest;
    this.names = atoms.map((atom) => {
      const sprite = glyph(atom.element === 'H' ? 'H' : `${atom.element}${atom.map}`, NAME, INK, 600);
      sprite.center.set(-0.25, -0.35);
      this.group.add(sprite);
      return sprite;
    });
    const light = glow();
    this.halos = atoms.map(() => {
      const sprite = new Sprite(addsLight(new SpriteMaterial({ map: light, transparent: true, depthWrite: false,
        toneMapped: false })));
      sprite.renderOrder = 4;
      this.group.add(sprite);
      return sprite;
    });
    this.signs = atoms.map(() => {
      const make = (text: string, colour: string) => {
        const sprite = glyph(text, SIGN, colour);
        sprite.center.set(-0.35, 1.25);
        this.group.add(sprite);
        return sprite;
      };
      return { 'δ+': make('δ+', POSITIVE), 'δ−': make('δ−', NEGATIVE), '+': make('+', POSITIVE), '−': make('−', NEGATIVE) };
    });
  }

  /** Put the names and charges on the atoms of `step` at `frame`, as the display asks. */
  update(step: Step, positions: Float32Array, frame: number): void {
    const focus = step.manifest.focus;
    const n = this.names.length;
    for (let i = 0; i < n; i++) {
      const element = this.lesson.elements[i];
      const hidden = element === 'H' && (focus[i] ?? 0) < 1; // a spectator hydrogen gets no name or sign
      const name = this.names[i]!;
      name.visible = display.labels && !hidden;
      if (name.visible) name.position.fromArray(positions, 3 * i);
      const charge = display.charges && !hidden ? sampleSeries(step.charges, n, i, frame) : 0;
      const size = Math.abs(charge);
      const which = size >= FULL ? (charge > 0 ? '+' : '−') : charge > 0 ? 'δ+' : 'δ−';
      const halo = this.halos[i];
      halo.visible = size >= DELTA;
      if (halo.visible) {
        const strength = Math.min(1, (size - DELTA) / (FULL - DELTA));
        halo.position.fromArray(positions, 3 * i);
        halo.scale.setScalar(atomRadius(element) * (3.2 + 1.6 * strength));
        const material = halo.material as SpriteMaterial;
        material.color.set(charge > 0 ? POSITIVE : NEGATIVE);
        material.opacity = 0.25 + 0.45 * strength;
      }
      for (const [key, sprite] of Object.entries(this.signs[i])) {
        sprite.visible = size >= DELTA && key === which;
        if (!sprite.visible) continue;
        sprite.position.fromArray(positions, 3 * i);
        (sprite.material as SpriteMaterial).opacity = Math.min(1, 0.35 + (size - DELTA) / (FULL - DELTA));
      }
    }
  }
}
