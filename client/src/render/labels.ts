// Text in the scene for the stereochemistry lessons: an R/S badge by each stereocentre, E/Z by each
// stereogenic double bond, a caption under each isomer, and the mirror between an enantiomer pair.
// Labels are sprites, so they always face the viewer, and they draw over the atoms: a badge must stay
// readable however the molecules are turned.
import {
  BoxGeometry, CanvasTexture, Group, Mesh, MeshBasicMaterial, SRGBColorSpace, Sprite, SpriteMaterial, Vector3,
} from 'three';
import type { Lesson } from '../lesson/package';
import { INK, atomRadius } from './palette';

const BADGE = 0.62; // Å, the height of an R/S or E/Z badge
const CAPTION = 0.5; // Å, the height of an isomer's caption
const OUT = 0.95; // Å a badge sits out from its atom's centre, away from the molecule's middle
const BADGE_FILL = 'rgba(16, 18, 22, 0.82)';

/** A sprite of `text`, `height` Å tall, drawn over everything. */
export function label(text: string, height: number, options: { badge?: boolean; weight?: number } = {}): Sprite {
  const canvas = document.createElement('canvas');
  const context = canvas.getContext('2d')!;
  const size = 96; // px of the font on the canvas
  const font = `${options.weight ?? 600} ${size}px system-ui, sans-serif`;
  context.font = font;
  const pad = options.badge ? size * 0.34 : size * 0.12;
  canvas.width = Math.ceil(Math.max(context.measureText(text).width + 2 * pad, options.badge ? size * 1.36 : 0));
  canvas.height = Math.ceil(size * 1.36);
  context.font = font;
  if (options.badge) {
    const r = canvas.height / 2;
    context.fillStyle = BADGE_FILL;
    context.beginPath();
    context.roundRect(2, 2, canvas.width - 4, canvas.height - 4, r - 2);
    context.fill();
    context.strokeStyle = INK;
    context.lineWidth = 5;
    context.stroke();
  }
  context.fillStyle = INK;
  context.textAlign = 'center';
  context.textBaseline = 'middle';
  context.fillText(text, canvas.width / 2, canvas.height / 2 + size * 0.04);
  const texture = new CanvasTexture(canvas);
  texture.colorSpace = SRGBColorSpace;
  texture.anisotropy = 4;
  const sprite = new Sprite(new SpriteMaterial({ map: texture, depthTest: false, depthWrite: false, toneMapped: false }));
  sprite.scale.set((height * canvas.width) / canvas.height, height, 1);
  sprite.renderOrder = 5;
  return sprite;
}

/** The short name of an isomer from its labels: "(R)", "(2R,3R)", "meso (2R,3S)", "(E)". */
export function descriptor(lesson: Lesson, id: string): string {
  const { manifest } = lesson;
  const inter = manifest.intermediates.find((item) => item.id === id)!;
  const centres = inter.cip.flatMap((cip, i) => (cip ? [`${manifest.atoms[i].map}${cip}`] : []));
  const double = (manifest.stereo?.double_bonds[id] ?? []).map((bond) => bond.label);
  const parts = centres.length === 1 ? [centres[0].replace(/^\d+/, '')] : centres;
  const named = `(${[...parts, ...double].join(',')})`;
  const meso = centres.length > 0 && manifest.stereo?.chiral[id] === false;
  return meso ? `meso ${named}` : named;
}

/** Every label of a stereochemistry lesson, in package coordinates (the row of isomers). */
export function stereoLabels(lesson: Lesson): Group {
  const group = new Group();
  const { manifest, steps, elements } = lesson;
  const point = (step: (typeof steps)[number], i: number) => new Vector3().fromArray(step.positions, 3 * i);
  let bottom = Infinity;
  let top = -Infinity;
  for (const step of steps) {
    for (let i = 0; i < step.atoms; i++) {
      const y = step.positions[3 * i + 1];
      bottom = Math.min(bottom, y - atomRadius(elements[i]));
      top = Math.max(top, y + atomRadius(elements[i]));
    }
  }
  for (const step of steps) {
    const id = step.manifest.from;
    const inter = manifest.intermediates.find((item) => item.id === id)!;
    const middle = new Vector3();
    elements.forEach((element, i) => element !== 'H' && middle.add(point(step, i)));
    middle.divideScalar(elements.filter((element) => element !== 'H').length);
    const away = (at: Vector3) => {
      const out = at.clone().sub(middle);
      out.z = 0;
      if (out.length() < 0.3) out.set(0, 1, 0);
      return out.normalize().multiplyScalar(OUT).add(new Vector3(0, 0, 0.6));
    };
    inter.cip.forEach((cip, i) => {
      if (!cip) return;
      const badge = label(cip, BADGE, { badge: true, weight: 700 });
      badge.position.copy(point(step, i)).add(away(point(step, i)));
      group.add(badge);
    });
    for (const bond of manifest.stereo?.double_bonds[id] ?? []) {
      const at = point(step, bond.atoms[0]).add(point(step, bond.atoms[1])).multiplyScalar(0.5);
      const badge = label(bond.label, BADGE, { badge: true, weight: 700 });
      badge.position.copy(at).add(away(at));
      group.add(badge);
    }
    const caption = label(descriptor(lesson, id), CAPTION);
    caption.position.set(middle.x, bottom - 0.75, 0);
    group.add(caption);
  }
  for (const mirror of manifest.stereo?.mirrors ?? []) {
    const height = top - bottom + 0.8;
    const plane = new Mesh(new BoxGeometry(0.06, height, 0.06),
      new MeshBasicMaterial({ color: INK, transparent: true, opacity: 0.35, depthWrite: false }));
    plane.position.set(mirror.x, (top + bottom) / 2, 0);
    group.add(plane);
    const sheet = new Mesh(new BoxGeometry(0.02, height, 3.2),
      new MeshBasicMaterial({ color: INK, transparent: true, opacity: 0.07, depthWrite: false }));
    sheet.position.copy(plane.position);
    group.add(sheet);
    const word = label('mirror', CAPTION * 0.8, { weight: 500 });
    word.position.set(mirror.x, top + 0.75, 0);
    group.add(word);
  }
  return group;
}
