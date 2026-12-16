// The 2D panel (FR-U02, ADR-14): the lesson's skeletal formula beside the energy panel, changing in step with
// the 3D view. The pipeline's base SVG of each step holds the atoms and the bonds that stay the same; the
// panel adds the rest at the same coordinates:
// - the wedges and the formal charges, of the step's start until its TS and of its end after it, drawn with
//   the base into one texture per step and phase, all made and uploaded when the lesson loads, so playback
//   only swaps textures (no uploads mid-frame, which hitch on the Quest);
// - the bonds that change, as the 3D view draws them: solid lines for the whole bond order, dashes for the
//   fraction, filling as it grows (render/molecule.ts), as instanced quads moved every frame;
// - the curved arrows, drawing on with the same timing as the 3D ones (render/arrows.ts), as flat ribbons.
// An atom can be highlighted, to link it to the 3D view.
import {
  BufferAttribute, BufferGeometry, CanvasTexture, Color, Group, InstancedMesh, Matrix4, Mesh, MeshBasicMaterial,
  PlaneGeometry, Quaternion, RingGeometry, SRGBColorSpace, Vector3, type Texture, type Vector2, type WebGLRenderer,
} from 'three';
import type { Lesson, Step } from '../lesson/package';
import { sampleSeries } from '../lesson/timeline';
import { arrowTiming, grownAt, trailAt } from '../render/arrows';
import { ARROW, INK } from '../render/palette';
import {
  SIDE, arrowPath, bezier, bondEnds, bondStyle, centreOf, coordsOf, neighboursOf, plainBonds, sideOf, switchFrame, type P,
} from './skeletal';

const PX = 640; // canvas pixels across the panel
const PAD = 0.08; // of the panel's width, around the drawing
const MAX_HEIGHT = 0.28; // m: a tall drawing makes the panel narrower instead
const LINE = 2.2; // SVG units: the thickness of a drawn bond
const DASHES = 6;
const TINT = 0.4; // forming and breaking bonds lean this far towards the arrow colour, as in 3D
const RIBBON = 2.3; // SVG units: an arrow's width
const HEAD = { length: 8, width: 7.5 };
const SAMPLES = 32;
const LIFT = 0.0008; // m in front of the texture, per layer

interface ArrowShape {
  path: [P, P, P];
  progress: Float32Array;
  completes: number;
  ribbon: BufferGeometry;
  head: BufferGeometry;
  material: MeshBasicMaterial;
  group: Group;
}

interface StepLayer {
  group: Group;
  quads: InstancedMesh;
  bonds: { index: number; ends: [P, P]; inward: P }[];
  arrows: ArrowShape[];
  switchAt: number;
}

export class SkeletalPanel {
  readonly mesh: Mesh;
  readonly width: number;
  readonly height: number;
  private readonly material: MeshBasicMaterial;
  private readonly textures: Texture[][] = []; // per step: its start's wedges and charges, then its end's
  private readonly layers: StepLayer[];
  private readonly size: [number, number];
  private readonly coords: (P | null)[];
  private readonly k: number; // m per SVG unit
  private readonly ring: Mesh;
  private shown = -1;

  constructor(private readonly lesson: Lesson, width = 0.24) {
    const depiction = lesson.manifest.depiction_2d!;
    this.size = depiction.size;
    this.coords = coordsOf(depiction);
    const aspect = this.size[1] / this.size[0];
    const fit = MAX_HEIGHT / (aspect * (1 - 2 * PAD) + 2 * PAD);
    this.width = Math.min(width, fit);
    this.k = (this.width * (1 - 2 * PAD)) / this.size[0];
    this.height = this.size[1] * this.k + 2 * PAD * this.width;
    this.material = new MeshBasicMaterial({ transparent: true, toneMapped: false, depthWrite: false });
    this.mesh = new Mesh(new PlaneGeometry(this.width, this.height), this.material);
    this.mesh.renderOrder = 3;
    this.mesh.visible = false; // until the textures are drawn
    const centre = centreOf(this.coords);
    this.layers = lesson.steps.map((step) => this.layer(step, centre));
    this.ring = new Mesh(new RingGeometry(8 * this.k, 10.5 * this.k, 32),
      new MeshBasicMaterial({ color: INK, transparent: true, opacity: 0.9, depthWrite: false, toneMapped: false }));
    this.ring.position.z = 3 * LIFT;
    this.ring.visible = false;
    this.ring.renderOrder = 4;
    this.mesh.add(this.ring);
  }

  /** Draw every step's two textures and upload them, then show the panel. */
  async load(renderer: WebGLRenderer): Promise<void> {
    const depiction = this.lesson.manifest.depiction_2d!;
    for (const step of this.lesson.steps) {
      const image = await svgImage(depiction.base_svg[step.manifest.id]);
      this.textures.push([step.manifest.from, step.manifest.to].map((id) => {
        const texture = new CanvasTexture(this.draw(image, id, step));
        texture.colorSpace = SRGBColorSpace;
        texture.anisotropy = 4;
        renderer.initTexture(texture);
        return texture;
      }));
    }
    this.mesh.visible = true;
  }

  /** Show step `index` at `frame`, `time` s into it at 1×. */
  update(index: number, frame: number, time: number): void {
    if (!this.textures.length) return;
    const layer = this.layers[index];
    const map = this.textures[index][frame < layer.switchAt ? 0 : 1];
    if (this.material.map !== map) {
      this.material.map = map;
      this.material.needsUpdate = true;
    }
    if (this.shown !== index) {
      this.layers.forEach((other, k) => (other.group.visible = k === index));
      this.shown = index;
    }
    this.bonds(layer, this.lesson.steps[index], frame);
    for (const arrow of layer.arrows) this.arrow(arrow, frame, time);
  }

  /** The drawn atom under `uv` on the panel, if any. */
  atomAt(uv: Vector2): number | null {
    const x = ((uv.x - 0.5) * this.width + (this.size[0] * this.k) / 2) / this.k;
    const y = ((this.size[1] * this.k) / 2 - (uv.y - 0.5) * this.height) / this.k;
    let best: number | null = null;
    let distance = 11; // SVG units
    this.coords.forEach((c, i) => {
      if (!c) return;
      const d = Math.hypot(c[0] - x, c[1] - y);
      if (d < distance) [best, distance] = [i, d];
    });
    return best;
  }

  /** Ring atom `atom` on the drawing, or none. */
  highlight(atom: number | null): void {
    const at = atom === null ? null : this.coords[atom];
    this.ring.visible = Boolean(at);
    if (at) this.ring.position.set(...this.local(at), 3 * LIFT);
  }

  private local([x, y]: P): [number, number] {
    return [-(this.size[0] * this.k) / 2 + x * this.k, (this.size[1] * this.k) / 2 - y * this.k];
  }

  private layer(step: Step, centre: P): StepLayer {
    const { elements } = this.lesson;
    const group = new Group();
    group.visible = false;
    this.mesh.add(group);
    const bonds = step.manifest.bonds.flatMap((bond, index) => {
      if (bond.role === 'spectator') return [];
      const ends = bondEnds(this.coords, elements, ...bond.atoms);
      return ends ? [{ index, ends, inward: sideOf(ends[0], ends[1], centre) }] : [];
    });
    const quads = new InstancedMesh(new PlaneGeometry(1, 1),
      new MeshBasicMaterial({ transparent: true, depthWrite: false, toneMapped: false }), Math.max(bonds.length * (3 + DASHES), 1));
    for (let slot = 0; slot < quads.count; slot++) quads.setMatrixAt(slot, HIDDEN); // nothing shows until drawn
    quads.visible = bonds.length > 0;
    quads.position.z = LIFT;
    quads.renderOrder = 4;
    quads.frustumCulled = false;
    const plain = new Color(INK);
    const leaning = plain.clone().lerp(new Color(ARROW), TINT);
    bonds.forEach(({ index }, b) => {
      const role = step.manifest.bonds[index].role;
      for (let q = 0; q < 3 + DASHES; q++) quads.setColorAt(b * (3 + DASHES) + q, role === 'changing' ? plain : leaning);
    });
    group.add(quads);
    const neighbours = neighboursOf(step, this.coords.length);
    const arrows = step.manifest.arrows.flatMap((arrow) => {
      const path = arrowPath(arrow, this.coords, neighbours);
      if (!path) return [];
      const { progress, completes } = arrowTiming(arrow, step);
      const ribbon = new BufferGeometry();
      ribbon.setAttribute('position', new BufferAttribute(new Float32Array(SAMPLES * 2 * 3), 3));
      const index: number[] = [];
      for (let i = 0; i < SAMPLES - 1; i++) index.push(2 * i, 2 * i + 1, 2 * i + 2, 2 * i + 1, 2 * i + 3, 2 * i + 2);
      ribbon.setIndex(index);
      const head = new BufferGeometry();
      head.setAttribute('position', new BufferAttribute(new Float32Array(9), 3));
      const material = new MeshBasicMaterial({ color: ARROW, transparent: true, depthWrite: false, toneMapped: false });
      const shape = new Group();
      shape.position.z = 2 * LIFT;
      for (const geometry of [ribbon, head]) {
        const mesh = new Mesh(geometry, material);
        mesh.frustumCulled = false;
        mesh.renderOrder = 5;
        shape.add(mesh);
      }
      group.add(shape);
      return [{ path, progress, completes, ribbon, head, material, group: shape }];
    });
    return { group, quads, bonds, arrows, switchAt: switchFrame(step) };
  }

  /** The changing bonds at `frame`: whole lines solid, the fraction dashed, beside them on the inside. */
  private bonds(layer: StepLayer, step: Step, frame: number): void {
    const count = step.manifest.bonds.length;
    layer.bonds.forEach(({ index, ends: [a, b], inward }, n) => {
      const { whole, duty } = bondStyle(sampleSeries(step.bondOrders, count, index, frame));
      const offsets = [0, SIDE, -SIDE];
      const first = n * (3 + DASHES);
      for (let line = 0; line < 3; line++) {
        if (line < whole) this.quad(layer.quads, first + line, shift(a, inward, offsets[line]), shift(b, inward, offsets[line]));
        else layer.quads.setMatrixAt(first + line, HIDDEN);
      }
      const offset = offsets[Math.min(whole, 2)];
      const [s, e] = [shift(a, inward, offset), shift(b, inward, offset)];
      for (let d = 0; d < DASHES; d++) {
        if (duty <= 0 || whole > 2) {
          layer.quads.setMatrixAt(first + 3 + d, HIDDEN);
          continue;
        }
        const centreAt = (d + 0.5) / DASHES;
        const half = duty / DASHES / 2;
        this.quad(layer.quads, first + 3 + d, lerp(s, e, centreAt - half), lerp(s, e, centreAt + half));
      }
    });
    layer.quads.instanceMatrix.needsUpdate = true;
  }

  private quad(quads: InstancedMesh, slot: number, from: P, to: P): void {
    const [x0, y0] = this.local(from);
    const [x1, y1] = this.local(to);
    const length = Math.hypot(x1 - x0, y1 - y0);
    position.set((x0 + x1) / 2, (y0 + y1) / 2, 0);
    turn.setFromAxisAngle(Z, Math.atan2(y1 - y0, x1 - x0));
    quads.setMatrixAt(slot, matrix.compose(position, turn, scaleBy.set(Math.max(length, 1e-6), LINE * this.k, 1)));
  }

  /** Lay the arrow's ribbon and head along its path as far as it has drawn on. */
  private arrow(shape: ArrowShape, frame: number, time: number): void {
    const grown = grownAt(sampleSeries(shape.progress, 1, 0, frame));
    const points = Array.from({ length: SAMPLES + 1 }, (_, i) => this.local(bezier(shape.path, (grown * i) / SAMPLES)));
    let total = 0;
    for (let i = 1; i < points.length; i++) total += Math.hypot(points[i][0] - points[i - 1][0], points[i][1] - points[i - 1][1]);
    const headLength = Math.min(HEAD.length * this.k, total * 0.6); // a head that fits a short arrow
    shape.group.visible = grown > 0.02 && total > 1e-4;
    if (!shape.group.visible) return;
    shape.material.opacity = trailAt(time, shape.completes);
    const tip = points[SAMPLES];
    const back = points[SAMPLES - 2];
    const along = unit2([tip[0] - back[0], tip[1] - back[1]]);
    const base: [number, number] = [tip[0] - along[0] * headLength, tip[1] - along[1] * headLength];
    // the ribbon runs to the head's base: the samples are spread over the curve up to there
    const reach = (total - headLength * 0.85) / total;
    const ribbon = shape.ribbon.getAttribute('position') as BufferAttribute;
    const half = (RIBBON * this.k) / 2;
    for (let i = 0; i < SAMPLES; i++) {
      const t = (grown * reach * i) / (SAMPLES - 1);
      const [x, y] = this.local(bezier(shape.path, t));
      const [nx, ny] = this.local(bezier(shape.path, Math.min(t + 0.01, 1)));
      const [px, py] = this.local(bezier(shape.path, Math.max(t - 0.01, 0)));
      const d = unit2([nx - px, ny - py]);
      ribbon.setXYZ(2 * i, x - d[1] * half, y + d[0] * half, 0);
      ribbon.setXYZ(2 * i + 1, x + d[1] * half, y - d[0] * half, 0);
    }
    ribbon.needsUpdate = true;
    const width = ((HEAD.width * this.k) / 2) * (headLength / (HEAD.length * this.k));
    const head = shape.head.getAttribute('position') as BufferAttribute;
    head.setXYZ(0, tip[0], tip[1], 0);
    head.setXYZ(1, base[0] - along[1] * width, base[1] + along[0] * width, 0);
    head.setXYZ(2, base[0] + along[1] * width, base[1] - along[0] * width, 0);
    head.needsUpdate = true;
  }

  /** The panel's texture for intermediate `id`: background, base SVG, wedges and charges. */
  private draw(image: HTMLImageElement, id: string, step: Step): HTMLCanvasElement {
    const canvas = document.createElement('canvas');
    canvas.width = PX;
    canvas.height = Math.round((PX * this.height) / this.width);
    const c = canvas.getContext('2d')!;
    const px = PX / this.width; // canvas px per m
    const unitPx = this.k * px; // canvas px per SVG unit
    const pad = PAD * this.width * px;
    c.beginPath();
    c.roundRect(0, 0, canvas.width, canvas.height, 26);
    c.fillStyle = 'rgba(16, 18, 22, 0.86)';
    c.fill();
    c.drawImage(image, pad, pad, this.size[0] * unitPx, this.size[1] * unitPx);
    const at = ([x, y]: P): P => [pad + x * unitPx, pad + y * unitPx];
    const { manifest, elements } = this.lesson;
    c.strokeStyle = INK;
    c.lineWidth = LINE * unitPx;
    for (const [i, j] of plainBonds(manifest.depiction_2d!, step.manifest, id)) {
      const ends = bondEnds(this.coords, elements, i, j)?.map(at);
      if (!ends) continue;
      c.beginPath();
      c.moveTo(...(ends[0] as P));
      c.lineTo(...(ends[1] as P));
      c.stroke();
    }
    for (const { atoms: [i, j], style } of manifest.depiction_2d!.stereo[id] ?? []) {
      const ends = bondEnds(this.coords, elements, i, j);
      if (!ends) continue;
      const [a, b] = ends.map(at);
      const along = unit2([b[0] - a[0], b[1] - a[1]]);
      const normal: P = [-along[1], along[0]];
      const wide = 3.2 * unitPx;
      c.fillStyle = INK;
      c.strokeStyle = INK;
      if (style === 'wedge') {
        c.beginPath();
        c.moveTo(a[0], a[1]);
        c.lineTo(b[0] + normal[0] * wide, b[1] + normal[1] * wide);
        c.lineTo(b[0] - normal[0] * wide, b[1] - normal[1] * wide);
        c.fill();
      } else {
        c.lineWidth = 1.6 * unitPx;
        for (let n = 1; n <= 6; n++) {
          const t = n / 6;
          const m: P = [a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t];
          const w = wide * t;
          c.beginPath();
          c.moveTo(m[0] + normal[0] * w, m[1] + normal[1] * w);
          c.lineTo(m[0] - normal[0] * w, m[1] - normal[1] * w);
          c.stroke();
        }
      }
    }
    const inter = manifest.intermediates.find((item) => item.id === id);
    inter?.formal_charges.forEach((charge, i) => {
      const where = this.coords[i];
      if (!charge || !where) return;
      const [x, y] = at([where[0] + 8.5, where[1] - 8.5]);
      const r = 5.2 * unitPx;
      c.strokeStyle = INK;
      c.lineWidth = 1.1 * unitPx;
      c.beginPath();
      c.arc(x, y, r, 0, 2 * Math.PI);
      c.stroke();
      c.fillStyle = INK;
      c.font = `600 ${Math.round(8.5 * unitPx)}px system-ui, sans-serif`;
      c.textAlign = 'center';
      c.textBaseline = 'middle';
      const sign = charge > 0 ? '+' : '−';
      c.fillText(Math.abs(charge) > 1 ? `${Math.abs(charge)}${sign}` : sign, x, y + 0.5 * unitPx);
    });
    return canvas;
  }
}

/** An SVG drawn by RDKit in black, as an image in the panel's ink. */
async function svgImage(svg: string): Promise<HTMLImageElement> {
  const image = new Image();
  image.src = `data:image/svg+xml;charset=utf-8,${encodeURIComponent(svg.replaceAll('#000000', INK))}`;
  await image.decode();
  return image;
}

const HIDDEN = new Matrix4().makeScale(0, 0, 0);
const Z = new Vector3(0, 0, 1);
const matrix = new Matrix4();
const position = new Vector3();
const turn = new Quaternion();
const scaleBy = new Vector3();
const unit2 = ([x, y]: [number, number]): [number, number] => {
  const length = Math.hypot(x, y) || 1;
  return [x / length, y / length];
};
const shift = (p: P, by: P, amount: number): P => [p[0] + by[0] * amount, p[1] + by[1] * amount];
const lerp = (a: P, b: P, t: number): P => [a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t];
