// Ball-and-stick atoms and bonds (docs/build/03-visual-design.md, 04-animation.md §4).
//
// - Atoms: instanced spheres with an inverted-hull outline.
// - Bonds that stay the same: split cylinders, each half in its atom's colour, never driven by
//   the bond order, so they cannot flicker. A double or triple bond adds thinner sticks beside the
//   first, on the side of a neighbouring atom, as a skeletal formula draws it.
// - Bonds that change: floor(b) solid cylinders plus one dashed cylinder for the fraction
//   f = b − floor(b). The dashes fill as f grows (duty (f − 0.1)/0.8) and grow from nothing in
//   radius between f = 0.1 and 0.2. Forming and breaking bonds lean 40% towards the arrow colour.
import {
  BackSide, Color, CylinderGeometry, Group, InstancedMesh, Matrix4, MeshBasicMaterial, MeshStandardMaterial,
  Quaternion, SphereGeometry, Vector3, type Raycaster,
} from 'three';
import type { Step } from '../lesson/package';
import { sampleSeries } from '../lesson/timeline';
import { ARROW, BOND_RADIUS, ELEMENT_COLOURS, OUTLINE, atomRadius } from './palette';

const DASHES = 6;
const OUTLINE_WIDTH = 0.035; // Å
const TINT = 0.4;
const BESIDE = 0.3; // Å between the sticks of a double or triple bond
const THIN = 0.6; // of the bond radius, for the extra sticks

const Y = new Vector3(0, 1, 0);
const UPRIGHT = new Quaternion();
const matrix = new Matrix4();
const hidden = new Matrix4().makeScale(0, 0, 0);
// Scratch vectors. cylinder() owns centre, axis, turn and size; update() never passes them in.
const centre = new Vector3();
const axis = new Vector3();
const turn = new Quaternion();
const size = new Vector3();
const a = new Vector3();
const b = new Vector3();
const mid = new Vector3();
const along = new Vector3();
const side = new Vector3();
const start = new Vector3();
const end = new Vector3();
const FRONT = new Vector3(0, 0, 1);
const across = new Vector3();
const shift = new Vector3();

export class MoleculeView {
  readonly group = new Group();
  private readonly atoms: InstancedMesh;
  private readonly outlines: InstancedMesh;
  private readonly sticks: InstancedMesh;
  private readonly radii: number[];
  private readonly slots: number[]; // first stick instance of each bond
  private readonly beside: number[]; // a spectator bond's neighbouring atom, which sets the side its extra sticks go, or -1

  constructor(private readonly step: Step, elements: string[]) {
    const sphere = new SphereGeometry(1, 40, 28);
    const n = elements.length;
    this.radii = elements.map(atomRadius);
    this.atoms = new InstancedMesh(sphere, new MeshStandardMaterial({ roughness: 0.38, metalness: 0 }), n);
    this.outlines = new InstancedMesh(sphere, new MeshBasicMaterial({ color: OUTLINE, side: BackSide }), n);
    const colours = elements.map((e) => new Color(ELEMENT_COLOURS[e] ?? '#FF00FF'));
    colours.forEach((colour, i) => this.atoms.setColorAt(i, colour));

    const bonds = step.manifest.bonds;
    this.slots = [];
    let capacity = 0;
    for (const bond of bonds) {
      this.slots.push(capacity);
      capacity += bond.role === 'spectator' ? 2 * Math.max(bond.order_start, 1) : 2 + DASHES;
    }
    this.beside = bonds.map((bond) => {
      if (bond.role !== 'spectator' || bond.order_start < 2) return -1;
      const [i, j] = bond.atoms;
      const next = bonds.find((other) => other !== bond && (other.atoms.includes(i) || other.atoms.includes(j)));
      return next ? next.atoms.find((atom) => atom !== i && atom !== j) ?? -1 : -1;
    });
    this.sticks = new InstancedMesh(new CylinderGeometry(1, 1, 1, 20, 1, true),
      new MeshStandardMaterial({ roughness: 0.45, metalness: 0 }), capacity);
    const arrow = new Color(ARROW);
    bonds.forEach((bond, k) => {
      const [i, j] = bond.atoms;
      const slot = this.slots[k];
      this.sticks.setColorAt(slot, colours[i]);
      this.sticks.setColorAt(slot + 1, colours[j]);
      if (bond.role === 'spectator') {
        for (let extra = 1; extra < bond.order_start; extra++) {
          this.sticks.setColorAt(slot + 2 * extra, colours[i]);
          this.sticks.setColorAt(slot + 2 * extra + 1, colours[j]);
        }
        return;
      }
      for (let d = 0; d < DASHES; d++) {
        const base = d < DASHES / 2 ? colours[i] : colours[j];
        this.sticks.setColorAt(slot + 2 + d, base.clone().lerp(arrow, TINT));
      }
    });
    for (const mesh of [this.atoms, this.outlines, this.sticks]) {
      mesh.frustumCulled = false; // instances move every frame; the bounding sphere would go stale
      this.group.add(mesh);
    }
  }

  /** The bond (its two atoms) whose stick the ray meets first, if any and nearer than any atom it meets. */
  bondAt(raycaster: Raycaster): [number, number] | null {
    if (!this.group.visible) return null;
    this.sticks.computeBoundingSphere();
    this.atoms.computeBoundingSphere();
    const stick = raycaster.intersectObject(this.sticks, false)[0];
    const atom = raycaster.intersectObject(this.atoms, false)[0];
    if (stick?.instanceId === undefined || (atom && atom.distance < stick.distance)) return null;
    let bond = 0;
    while (bond + 1 < this.slots.length && this.slots[bond + 1] <= stick.instanceId) bond++;
    return this.step.manifest.bonds[bond].atoms;
  }

  /** The atom the ray meets first, if any. */
  atomAt(raycaster: Raycaster): number | null {
    if (!this.group.visible) return null;
    this.atoms.computeBoundingSphere(); // the atoms move, so the bounds from the last frame may miss
    return raycaster.intersectObject(this.atoms, false)[0]?.instanceId ?? null;
  }

  update(positions: Float32Array, frame: number): void {
    for (let i = 0; i < this.radii.length; i++) {
      a.fromArray(positions, 3 * i);
      const r = this.radii[i];
      this.atoms.setMatrixAt(i, matrix.compose(a, UPRIGHT, size.setScalar(r)));
      this.outlines.setMatrixAt(i, matrix.compose(a, UPRIGHT, size.setScalar(r + OUTLINE_WIDTH)));
    }
    const bonds = this.step.manifest.bonds;
    bonds.forEach((bond, k) => {
      const [i, j] = bond.atoms;
      const slot = this.slots[k];
      a.fromArray(positions, 3 * i);
      b.fromArray(positions, 3 * j);
      mid.addVectors(a, b).multiplyScalar(0.5);
      if (bond.role === 'spectator') {
        this.cylinder(slot, a, mid, BOND_RADIUS);
        this.cylinder(slot + 1, mid, b, BOND_RADIUS);
        if (bond.order_start >= 2) this.extraSticks(slot, k, bond.order_start, positions);
        return;
      }
      const order = sampleSeries(this.step.bondOrders, bonds.length, k, frame);
      const whole = Math.floor(order + 0.02);
      const fraction = Math.max(order - whole, 0);
      if (whole >= 1) {
        this.cylinder(slot, a, mid, BOND_RADIUS);
        this.cylinder(slot + 1, mid, b, BOND_RADIUS);
      } else {
        this.sticks.setMatrixAt(slot, hidden);
        this.sticks.setMatrixAt(slot + 1, hidden);
      }
      const duty = Math.min(Math.max((fraction - 0.1) / 0.8, 0), 1);
      const grow = Math.min(Math.max((fraction - 0.1) / 0.1, 0), 1);
      along.subVectors(b, a);
      // a partial second bond sits beside the solid one
      side.copy(FRONT).cross(along).normalize().multiplyScalar(whole >= 1 ? 0.22 : 0);
      for (let d = 0; d < DASHES; d++) {
        if (duty <= 0 || grow <= 0) {
          this.sticks.setMatrixAt(slot + 2 + d, hidden);
          continue;
        }
        const centreAt = (d + 0.5) / DASHES;
        const half = duty / DASHES / 2;
        start.copy(a).addScaledVector(along, centreAt - half).add(side);
        end.copy(a).addScaledVector(along, centreAt + half).add(side);
        this.cylinder(slot + 2 + d, start, end, BOND_RADIUS * 0.85 * grow);
      }
    });
    this.atoms.instanceMatrix.needsUpdate = true;
    this.outlines.instanceMatrix.needsUpdate = true;
    this.sticks.instanceMatrix.needsUpdate = true;
  }

  /** The second and third sticks of a double or triple bond (a, b and mid set by `update`): beside the
   * first, towards a neighbouring atom's side (a skeletal formula's inner line), or across the view. */
  private extraSticks(slot: number, k: number, order: number, positions: Float32Array): void {
    along.subVectors(b, a).normalize();
    if (this.beside[k] >= 0) across.fromArray(positions, 3 * this.beside[k]).sub(mid);
    else across.copy(FRONT).cross(along);
    across.addScaledVector(along, -across.dot(along));
    if (across.lengthSq() < 1e-8) across.copy(FRONT).cross(along);
    across.normalize();
    for (let extra = 1; extra < order; extra++) {
      const sign = order === 3 ? (extra === 1 ? 1 : -1) : 1;
      shift.copy(across).multiplyScalar(sign * BESIDE * (order === 3 ? 1.1 : 1));
      start.copy(a).add(shift).addScaledVector(along, 0.18);
      end.copy(b).add(shift).addScaledVector(along, -0.18);
      centre.addVectors(start, end).multiplyScalar(0.5); // cylinder() reuses centre: copy the midpoint first
      side.copy(centre);
      this.cylinder(slot + 2 * extra, start, side, BOND_RADIUS * THIN);
      this.cylinder(slot + 2 * extra + 1, side, end, BOND_RADIUS * THIN);
    }
  }

  private cylinder(slot: number, from: Vector3, to: Vector3, radius: number): void {
    axis.subVectors(to, from);
    const length = axis.length();
    if (length < 1e-6 || radius <= 0) {
      this.sticks.setMatrixAt(slot, hidden);
      return;
    }
    turn.setFromUnitVectors(Y, axis.divideScalar(length));
    centre.addVectors(from, to).multiplyScalar(0.5);
    this.sticks.setMatrixAt(slot, matrix.compose(centre, turn, size.set(radius, length, radius)));
  }
}
