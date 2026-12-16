// Curved arrows (docs/build/04-animation.md §5): opaque orange tubes with cone heads that draw on
// as their anchor bond progresses, g = smoothstep((p − 0.1) / 0.8). A faint ghost shows the whole
// arrow 0.8 s before it starts; once complete it holds 0.4 s and fades to a 30% trail. An x-ray
// copy drawn only where something is in front (GreaterDepth) keeps the arrow from getting lost.
// The tube and head geometry is updated in place, never rebuilt.
import {
  BufferAttribute, BufferGeometry, ConeGeometry, Group, GreaterDepth, Mesh, MeshBasicMaterial, MeshStandardMaterial,
  Quaternion, Vector3,
} from 'three';
import type { Arrow, Step } from '../lesson/package';
import { sampleSeries } from '../lesson/timeline';
import { arrowCurve, pointOn, type Curve, type V } from './curves';
import { ARROW } from './palette';

const DENSE = 64; // points along the visible curve, to measure it
const RINGS = 40; // rings along the tube
const SIDES = 10;
const RADIUS = 0.06; // Å
const HEAD_LENGTH = 0.3;
const HEAD_RADIUS = 0.15;
const GHOST_LEAD = 0.8; // s before the arrow starts
const HOLD = 0.4; // s complete, before fading to the trail
const FADE = 0.3;
const TRAIL = 0.3;

const Y = new Vector3(0, 1, 0);
const tangent = new Vector3();
const normal = new Vector3();
const binormal = new Vector3();
const turn = new Quaternion();

const smoothstep = (x: number) => {
  const c = Math.min(Math.max(x, 0), 1);
  return c * c * (3 - 2 * c);
};

/** When an arrow draws on: its anchor bond's progress from its first order to its last, per frame, and the
 * path times where that progress first reaches 0.1 (the arrow starts) and 0.9 (it is complete). The 3D arrows
 * and the 2D panel's follow the same timing. */
export function arrowTiming(arrow: Arrow, step: Step): { progress: Float32Array; starts: number; completes: number } {
  const bonds = step.manifest.bonds.length;
  const first = step.bondOrders[arrow.anchor_bond];
  const last = step.bondOrders[(step.frames - 1) * bonds + arrow.anchor_bond];
  const progress = new Float32Array(step.frames);
  for (let k = 0; k < step.frames; k++) {
    const p = (step.bondOrders[k * bonds + arrow.anchor_bond] - first) / (last - first);
    progress[k] = Math.min(Math.max(p, 0), 1);
  }
  const when = (level: number) => {
    const k = progress.findIndex((p) => p >= level);
    return step.t[k < 0 ? step.frames - 1 : k];
  };
  return { progress, starts: when(0.1), completes: when(0.9) };
}

/** How far an arrow has drawn on, 0–1, at the anchor bond's progress `p`. */
export const grownAt = (p: number): number => smoothstep((p - 0.1) / 0.8);

/** The opacity of a drawn arrow at path time `time`: full, then down to the trail once it has held. */
export const trailAt = (time: number, completes: number): number =>
  1 - (1 - TRAIL) * Math.min(Math.max((time - completes - HOLD) / FADE, 0), 1);

class Tube {
  readonly geometry = new BufferGeometry();
  private readonly positions = new Float32Array(RINGS * SIDES * 3);
  private readonly normals = new Float32Array(RINGS * SIDES * 3);

  constructor() {
    const index: number[] = [];
    for (let r = 0; r < RINGS - 1; r++) {
      for (let s = 0; s < SIDES; s++) {
        const a = r * SIDES + s;
        const b = r * SIDES + ((s + 1) % SIDES);
        index.push(a, a + SIDES, b, b, a + SIDES, b + SIDES);
      }
    }
    this.geometry.setIndex(index);
    this.geometry.setAttribute('position', new BufferAttribute(this.positions, 3));
    this.geometry.setAttribute('normal', new BufferAttribute(this.normals, 3));
  }

  /** A tube through `points` (RINGS of them), framed by parallel transport so it never twists. */
  update(points: V[]): void {
    for (let r = 0; r < RINGS; r++) {
      const next = points[Math.min(r + 1, RINGS - 1)];
      const previous = points[Math.max(r - 1, 0)];
      tangent.set(next[0] - previous[0], next[1] - previous[1], next[2] - previous[2]).normalize();
      if (r === 0) {
        normal.set(0, 0, 1).cross(tangent);
        if (normal.lengthSq() < 1e-6) normal.set(1, 0, 0).cross(tangent);
        normal.normalize();
      } else {
        normal.addScaledVector(tangent, -normal.dot(tangent)).normalize();
      }
      binormal.crossVectors(tangent, normal);
      for (let s = 0; s < SIDES; s++) {
        const angle = (2 * Math.PI * s) / SIDES;
        const c = Math.cos(angle);
        const n = Math.sin(angle);
        const k = 3 * (r * SIDES + s);
        const nx = c * normal.x + n * binormal.x;
        const ny = c * normal.y + n * binormal.y;
        const nz = c * normal.z + n * binormal.z;
        this.normals[k] = nx;
        this.normals[k + 1] = ny;
        this.normals[k + 2] = nz;
        this.positions[k] = points[r][0] + RADIUS * nx;
        this.positions[k + 1] = points[r][1] + RADIUS * ny;
        this.positions[k + 2] = points[r][2] + RADIUS * nz;
      }
    }
    this.geometry.attributes.position.needsUpdate = true;
    this.geometry.attributes.normal.needsUpdate = true;
    this.geometry.computeBoundingSphere();
  }
}

interface Shape {
  tube: Tube;
  head: Mesh;
  meshes: Mesh[];
}

class ArrowSlot {
  private readonly drawn: Shape;
  private readonly ghost: Shape;
  private readonly solid: MeshStandardMaterial;
  private readonly progress: Float32Array; // normalized anchor-bond progress per frame
  private readonly starts: number; // path time where p first reaches 0.1
  private readonly completes: number; // path time where p first reaches 0.9
  private readonly dense: V[] = Array.from({ length: DENSE }, () => [0, 0, 0] as V);
  private readonly lengths = new Float32Array(DENSE);
  private readonly rings: V[] = Array.from({ length: RINGS }, () => [0, 0, 0] as V);
  private readonly curve: Curve = [[0, 0, 0], [0, 0, 0], [0, 0, 0], [0, 0, 0]]; // rewritten each frame

  constructor(readonly arrow: Arrow, private readonly anchor: [number, number], step: Step, group: Group) {
    ({ progress: this.progress, starts: this.starts, completes: this.completes } = arrowTiming(arrow, step));

    this.solid = new MeshStandardMaterial({ color: ARROW, emissive: ARROW, emissiveIntensity: 0.25, roughness: 0.45,
      transparent: true });
    const xray = new MeshBasicMaterial({ color: ARROW, transparent: true, opacity: 0.3, depthFunc: GreaterDepth,
      depthWrite: false });
    const faint = new MeshBasicMaterial({ color: ARROW, transparent: true, opacity: 0.2, depthWrite: false });
    this.drawn = this.shape([this.solid, xray], group);
    this.ghost = this.shape([faint], group);
  }

  update(positions: Float32Array, frame: number, time: number): void {
    const p = this.progressAt(frame);
    const grown = grownAt(p);
    const curve = arrowCurve(positions, this.arrow, this.anchor, this.curve);
    const showGhost = grown < 1 && time >= this.starts - GHOST_LEAD;
    this.set(this.ghost, showGhost ? this.place(this.ghost, curve, 1) : false);
    this.set(this.drawn, grown > 0.02 ? this.place(this.drawn, curve, grown) : false);
    this.solid.opacity = trailAt(time, this.completes);
  }

  private progressAt(frame: number): number {
    return sampleSeries(this.progress, 1, 0, frame);
  }

  /** Lay the tube and head along the curve from 0 to `fraction`; false if it is too short to draw. */
  private place(shape: Shape, curve: Curve, fraction: number): boolean {
    let total = 0;
    const lengths = this.lengths;
    for (let i = 0; i < DENSE; i++) {
      const point = pointOn(curve, (fraction * i) / (DENSE - 1), this.dense[i]);
      if (i > 0) {
        const [x, y, z] = this.dense[i - 1];
        total += Math.hypot(point[0] - x, point[1] - y, point[2] - z);
      }
      lengths[i] = total;
    }
    if (total < HEAD_LENGTH * 1.2) return false;
    const tubeLength = total - HEAD_LENGTH * 0.9; // the head overlaps the tube a little
    for (let r = 0; r < RINGS; r++) this.at((tubeLength * r) / (RINGS - 1), lengths, this.rings[r]);
    shape.tube.update(this.rings);
    const tip = this.dense[DENSE - 1];
    const base = this.rings[RINGS - 1];
    tangent.set(tip[0] - base[0], tip[1] - base[1], tip[2] - base[2]).normalize();
    shape.head.quaternion.copy(turn.setFromUnitVectors(Y, tangent));
    shape.head.position.set(tip[0], tip[1], tip[2]).addScaledVector(tangent, -HEAD_LENGTH / 2);
    for (const mesh of shape.meshes) {
      if (mesh === shape.head || mesh.geometry !== shape.head.geometry) continue;
      mesh.position.copy(shape.head.position);
      mesh.quaternion.copy(shape.head.quaternion);
    }
    return true;
  }

  /** The point at arc length `distance` along the dense samples. */
  private at(distance: number, lengths: Float32Array, out: V): void {
    let i = 1;
    while (i < DENSE - 1 && lengths[i] < distance) i++;
    const span = lengths[i] - lengths[i - 1] || 1;
    const u = Math.min(Math.max((distance - lengths[i - 1]) / span, 0), 1);
    for (let c = 0; c < 3; c++) out[c] = this.dense[i - 1][c] * (1 - u) + this.dense[i][c] * u;
  }

  private shape(materials: (MeshStandardMaterial | MeshBasicMaterial)[], group: Group): Shape {
    const tube = new Tube();
    const cone = new ConeGeometry(HEAD_RADIUS, HEAD_LENGTH, 18);
    const meshes: Mesh[] = [];
    let head: Mesh | undefined;
    for (const material of materials) {
      const body = new Mesh(tube.geometry, material);
      const tip = new Mesh(cone, material);
      head ??= tip;
      for (const mesh of [body, tip]) {
        mesh.frustumCulled = false;
        mesh.renderOrder = material.depthFunc === GreaterDepth ? 2 : 1;
        group.add(mesh);
        meshes.push(mesh);
      }
    }
    return { tube, head: head!, meshes };
  }

  private set(shape: Shape, visible: boolean): void {
    for (const mesh of shape.meshes) mesh.visible = visible;
  }
}

export class ArrowView {
  readonly group = new Group();
  private readonly slots: ArrowSlot[];

  constructor(step: Step) {
    const pairs = step.manifest.bonds.map((bond) => bond.atoms);
    this.slots = step.manifest.arrows.map((arrow) => new ArrowSlot(arrow, pairs[arrow.anchor_bond], step, this.group));
  }

  update(positions: Float32Array, frame: number, time: number): void {
    for (const slot of this.slots) slot.update(positions, frame, time);
  }
}
