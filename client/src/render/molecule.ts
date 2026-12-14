// Ball-and-stick atoms and bonds (docs/build/03-visual-design.md, 04-animation.md §4).
//
// - Atoms: instanced spheres with an inverted-hull outline.
// - Bonds that stay the same: split cylinders, each half in its atom's colour, never driven by
//   the bond order, so they cannot flicker. A double or triple bond adds thinner sticks beside the
//   first, on the side of a neighbouring atom, as a skeletal formula draws it.
// - Bonds that change: floor(b) solid cylinders plus one dashed cylinder for the fraction
//   f = b − floor(b). The dashes fill as f grows (duty (f − 0.1)/0.8) and grow from nothing in
//   radius between f = 0.1 and 0.2. Forming and breaking bonds lean 40% towards the arrow colour.
// - Ambient occlusion, worked out each frame: an atom with many atoms close round it is drawn darker, so the
//   buried middle of a molecule recedes and its rim stands out (FR-L03's depth cue, without a baking pass).
// - What the view shows (render/display.ts): the drawing style sets the atoms' and bonds' radii; hidden hydrogens
//   (those that take no part) and their bonds shrink to nothing; focus dims the atoms that take no part.
import {
  BackSide, Color, CylinderGeometry, Group, InstancedMesh, Matrix4, MeshBasicMaterial, MeshStandardMaterial,
  Quaternion, SphereGeometry, Vector3, type Raycaster,
} from 'three';
import type { Step } from '../lesson/package';
import { sampleSeries } from '../lesson/timeline';
import { display } from './display';
import { ARROW, BOND_RADIUS, ELEMENT_COLOURS, OUTLINE, VAN_DER_WAALS } from './palette';

const DASHES = 6;
const BOND = BOND_RADIUS; // Å, in ball-and-stick and stick styles
const OUTLINE_WIDTH = 0.035; // Å
const TINT = 0.4;
const BESIDE = 0.3; // Å between the sticks of a double or triple bond
const THIN = 0.6; // of the bond radius, for the extra sticks
const DIM = new Color('#2B2E34'); // what focus dims the atoms that take no part towards
const DIMMING = 0.72; // how far, for an atom with focus 0
const FOCUS_SIZE = 0.65; // and how small it draws, of its size
const CROWD = 3.2; // Å: atoms this close count towards an atom's occlusion
const SHADE = 0.32; // how much darker the most crowded atom draws
const CROWDED = 9; // neighbours within CROWD that make an atom the most crowded
const shaded = new Color();

const Y = new Vector3(0, 1, 0);
const UPRIGHT = new Quaternion();
const matrix = new Matrix4();
const hidden = new Matrix4().makeScale(0, 0, 0);
const PICK_SLACK = 1.6; // an exercise's ray takes an atom it passes within this many radii of (FR-I07)
const near = new Vector3(); // atomNear's own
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
  private readonly vdw: number[]; // van der Waals radii, Å
  private readonly colours: Color[];
  private readonly spectatorH: boolean[]; // hydrogens that take no part in the step, which may be hidden
  private shownFocus = false;
  private readonly slots: number[]; // first stick instance of each bond
  private readonly beside: number[]; // a spectator bond's neighbouring atom, which sets the side its extra sticks go, or -1

  constructor(private readonly step: Step, elements: string[]) {
    const sphere = new SphereGeometry(1, 40, 28);
    const n = elements.length;
    this.vdw = elements.map((e) => VAN_DER_WAALS[e] ?? 1.7);
    this.spectatorH = elements.map((e, i) => e === 'H' && (step.manifest.focus[i] ?? 0) < 1);
    this.atoms = new InstancedMesh(sphere, new MeshStandardMaterial({ roughness: 0.38, metalness: 0 }), n);
    this.outlines = new InstancedMesh(sphere, new MeshBasicMaterial({ color: OUTLINE, side: BackSide }), n);
    const colours = elements.map((e) => new Color(ELEMENT_COLOURS[e] ?? '#FF00FF'));
    this.colours = colours;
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
    for (let k = 0; k < bonds.length; k++) { // a loop, not forEach, so a frame makes no closure
      const bond = bonds[k];
      const [i, j] = bond.atoms;
      const slot = this.slots[k];
      this.sticks.setColorAt(slot, colours[i]);
      this.sticks.setColorAt(slot + 1, colours[j]);
      if (bond.role === 'spectator') {
        for (let extra = 1; extra < bond.order_start; extra++) {
          this.sticks.setColorAt(slot + 2 * extra, colours[i]);
          this.sticks.setColorAt(slot + 2 * extra + 1, colours[j]);
        }
        continue;
      }
      for (let d = 0; d < DASHES; d++) {
        const base = d < DASHES / 2 ? colours[i] : colours[j];
        this.sticks.setColorAt(slot + 2 + d, base.clone().lerp(arrow, TINT));
      }
    }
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

  /** The atom an exercise's ray means: one it meets, or else the one whose sphere, grown PICK_SLACK times, it passes
   * nearest the middle of, so a small hydrogen is as easy to take as a carbon, for a mouse or a hand's ray (FR-I07). */
  atomNear(raycaster: Raycaster): number | null {
    const met = this.atomAt(raycaster);
    if (met !== null) return met;
    const world = this.atoms.matrixWorld.getMaxScaleOnAxis();
    let best: number | null = null;
    let closest = 1; // of the grown radius
    for (let i = 0; i < this.vdw.length; i++) {
      this.atoms.getMatrixAt(i, matrix);
      const e = matrix.elements;
      const radius = Math.hypot(e[0], e[1], e[2]) * world;
      if (radius < 1e-6) continue; // hidden
      near.setFromMatrixPosition(matrix).applyMatrix4(this.atoms.matrixWorld);
      const off = raycaster.ray.distanceToPoint(near) / (radius * PICK_SLACK);
      if (off < closest) {
        closest = off;
        best = i;
      }
    }
    return best;
  }

  update(positions: Float32Array, frame: number): void {
    if (display.focus !== this.shownFocus) this.recolour();
    this.occlude(positions);
    for (let i = 0; i < this.vdw.length; i++) {
      if (this.gone(i)) {
        this.atoms.setMatrixAt(i, hidden);
        this.outlines.setMatrixAt(i, hidden);
        continue;
      }
      a.fromArray(positions, 3 * i);
      // focus shrinks the atoms that take no part, as well as dimming them
      const shrink = display.focus ? FOCUS_SIZE + (1 - FOCUS_SIZE) * Math.min(this.step.manifest.focus[i] ?? 1, 1) : 1;
      const r = Math.max(display.vdw * this.vdw[i], display.floor) * shrink;
      this.atoms.setMatrixAt(i, matrix.compose(a, UPRIGHT, size.setScalar(r)));
      this.outlines.setMatrixAt(i, matrix.compose(a, UPRIGHT, size.setScalar(r + OUTLINE_WIDTH)));
    }
    const bonds = this.step.manifest.bonds;
    const BOND_RADIUS = BOND * display.sticks; // the style's bonds
    bonds.forEach((bond, k) => {
      const [i, j] = bond.atoms;
      const slot = this.slots[k];
      if (this.gone(i) || this.gone(j) || BOND_RADIUS <= 1e-4) {
        for (let s = slot; s < (this.slots[k + 1] ?? this.sticks.count); s++) this.sticks.setMatrixAt(s, hidden);
        return;
      }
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

  /** Brighten the atoms and bonds by `level` (0 to about 0.1), added as emitted light: a little while a hand could
   * grab the molecule, more while it is held (FR-I05). */
  lift(level: number): void {
    (this.atoms.material as MeshStandardMaterial).emissive.setScalar(level);
    (this.sticks.material as MeshStandardMaterial).emissive.setScalar(level);
  }

  /** Whether atom `i` is hidden: a spectator hydrogen, with the hydrogens off. */
  private gone(i: number): boolean {
    return !display.hydrogens && this.spectatorH[i];
  }

  /** Darken each atom by how crowded it is: the atoms within CROWD Å, the nearer the more. */
  private occlude(positions: Float32Array): void {
    const n = this.vdw.length;
    const focus = this.step.manifest.focus;
    for (let i = 0; i < n; i++) {
      let crowd = 0;
      for (let j = 0; j < n; j++) {
        if (j === i) continue;
        const dx = positions[3 * j] - positions[3 * i];
        const dy = positions[3 * j + 1] - positions[3 * i + 1];
        const dz = positions[3 * j + 2] - positions[3 * i + 2];
        const d = Math.sqrt(dx * dx + dy * dy + dz * dz);
        if (d < CROWD) crowd += 1 - d / CROWD;
      }
      shaded.copy(this.colours[i]);
      if (display.focus) shaded.lerp(DIM, DIMMING * (1 - (focus[i] ?? 1)));
      this.atoms.setColorAt(i, shaded.multiplyScalar(1 - SHADE * Math.min(crowd / (CROWDED * 0.5), 1)));
    }
    if (this.atoms.instanceColor) this.atoms.instanceColor.needsUpdate = true;
  }

  /** Colour the atoms and their half-bonds: each in its element's colour, dimmed towards DIM in focus mode by how little
   * it takes part. */
  private recolour(): void {
    this.shownFocus = display.focus;
    const focus = this.step.manifest.focus;
    const shade = (i: number) => (display.focus ? this.colours[i].clone().lerp(DIM, DIMMING * (1 - (focus[i] ?? 1))) : this.colours[i]);
    this.colours.forEach((_, i) => this.atoms.setColorAt(i, shade(i)));
    this.step.manifest.bonds.forEach((bond, k) => {
      if (bond.role !== 'spectator') return; // a bond that changes takes part, and keeps its tint
      const [i, j] = bond.atoms;
      for (let extra = 0; extra < Math.max(bond.order_start, 1); extra++) {
        this.sticks.setColorAt(this.slots[k] + 2 * extra, shade(i));
        this.sticks.setColorAt(this.slots[k] + 2 * extra + 1, shade(j));
      }
    });
    if (this.atoms.instanceColor) this.atoms.instanceColor.needsUpdate = true;
    if (this.sticks.instanceColor) this.sticks.instanceColor.needsUpdate = true;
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
      this.cylinder(slot + 2 * extra, start, side, BOND * display.sticks * THIN);
      this.cylinder(slot + 2 * extra + 1, side, end, BOND * display.sticks * THIN);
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
