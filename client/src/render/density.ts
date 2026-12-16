// The electron-density layer (O4, FR-D03/D04): ± isosurfaces of the deformation density Δρ that
// `orgoxr density` computes at keyframes along each step (pipeline/orgoxr/density.py). Blue where bonding
// gathers electrons (Δρ > 0), red where it takes them away, as proposal §2.1 colours them.
//
// The surfaces are polygonized once, when the layer is first shown (marching cubes on each keyframe's
// grid). Each vertex is tied to its two nearest atoms at that keyframe, and moves with them: between
// keyframes, the vertex shader shifts it by their displacement since the keyframe, weighted by nearness,
// so a hydroxide coming in carries its cloud along instead of leaving a ghost behind. Playback fades
// between the two keyframes around the frame shown, through four meshes whose geometry, opacity and atom
// shifts change; nothing is uploaded per frame but the shifts, one small uniform array.
import { BufferAttribute, BufferGeometry, DoubleSide, Group, Mesh, MeshStandardMaterial, Vector3 } from 'three';
import { MarchingCubes } from 'three/examples/jsm/objects/MarchingCubes.js';
import { fromBase64 } from '../lesson/package';

export interface DensityGrid {
  corner: [number, number, number]; // Å, the grid point with the lowest x, y and z
  spacing: number; // Å
  data: string; // base64 signed bytes of `scale`, x fastest, then y, then z
}

export interface DensityData {
  schema: string;
  field: 'deformation';
  isovalue: number; // e/Å³
  scale: number; // e/Å³ per stored unit
  points: number; // along each edge of a grid
  method: string;
  steps: { id: string; keyframes: number[]; grids: DensityGrid[]; checks: Record<string, number[]> }[];
}

const OPACITY = 0.55;
const GAIN = '#4C8DF6';
const LOSS = '#EF5350';
const MAX_TRIANGLES = 120000;

/** The lesson's density, from density.json beside its manifest; null when it has none. */
export async function loadDensity(folder: string): Promise<DensityData | null> {
  try {
    const response = await fetch(`${folder}/density.json`);
    if (!response.ok) return null;
    const data = (await response.json()) as DensityData;
    return data.schema?.startsWith('orgoxr.density/0.') ? data : null;
  } catch {
    return null; // missing, or a host that answers with a page
  }
}

interface Surfaces {
  plus: BufferGeometry;
  minus: BufferGeometry;
  scale: number; // Å per marching-cubes unit
  offset: [number, number, number];
  atoms: Float32Array; // where the atoms were at the keyframe, Å
}

/** What the layer needs of a step: its id, and its atoms' positions per frame. */
export interface DensityStep {
  manifest: { id: string };
  atoms: number;
  positions: Float32Array; // [frames, atoms, 3], Å
}

export class DensityView {
  readonly group = new Group();
  private surfaces: Surfaces[][] | null = null; // per step, per keyframe
  private readonly slots: { mesh: Mesh; material: MeshStandardMaterial; shifts: Vector3[] }[];
  private readonly count: number; // atoms

  constructor(private readonly data: DensityData, private readonly steps: DensityStep[]) {
    this.count = steps[0]?.atoms ?? 1;
    this.slots = [GAIN, LOSS, GAIN, LOSS].map((colour) => {
      const material = new MeshStandardMaterial({ color: colour, transparent: true, opacity: OPACITY, side: DoubleSide,
        depthWrite: false, roughness: 0.55, metalness: 0 });
      const shifts = Array.from({ length: this.count }, () => new Vector3());
      material.onBeforeCompile = (shader) => {
        shader.uniforms.shifts = { value: shifts };
        shader.vertexShader = shader.vertexShader
          .replace('#include <common>', `#include <common>
attribute vec2 near;
attribute float nearness;
uniform vec3 shifts[${this.count}];`)
          .replace('#include <begin_vertex>', `#include <begin_vertex>
transformed += nearness * shifts[int(near.x)] + (1.0 - nearness) * shifts[int(near.y)];`);
      };
      const mesh = new Mesh(new BufferGeometry(), material);
      mesh.renderOrder = 2;
      mesh.frustumCulled = false;
      this.group.add(mesh);
      return { mesh, material, shifts };
    });
    this.group.visible = false;
  }

  get shown(): boolean {
    return this.group.visible;
  }

  /** Show or hide the layer; the first show polygonizes every keyframe. */
  show(on: boolean): void {
    if (on && !this.surfaces) this.surfaces = this.polygonize();
    this.group.visible = on;
  }

  /** The surfaces for step `index` at fractional `frame`, with its atoms at `positions` (Å): the keyframes on
   * either side, moved with the atoms and faded. */
  update(index: number, frame: number, positions: Float32Array): void {
    if (!this.group.visible || !this.surfaces) return;
    const step = this.data.steps.find((item) => item.id === this.steps[index]?.manifest.id);
    const surfaces = step ? this.surfaces[this.data.steps.indexOf(step)] : null;
    if (!step || !surfaces) {
      for (const slot of this.slots) slot.mesh.visible = false;
      return;
    }
    const { keyframes } = step;
    let k = 0;
    while (k < keyframes.length - 2 && frame > keyframes[k + 1]) k++;
    const span = keyframes[k + 1] - keyframes[k] || 1;
    const u = Math.min(Math.max((frame - keyframes[k]) / span, 0), 1);
    this.place(0, surfaces[k], 'plus', (1 - u) * OPACITY, positions);
    this.place(1, surfaces[k], 'minus', (1 - u) * OPACITY, positions);
    this.place(2, surfaces[k + 1], 'plus', u * OPACITY, positions);
    this.place(3, surfaces[k + 1], 'minus', u * OPACITY, positions);
  }

  private place(slot: number, surfaces: Surfaces, sign: 'plus' | 'minus', opacity: number, positions: Float32Array): void {
    const { mesh, material, shifts } = this.slots[slot];
    mesh.geometry = surfaces[sign];
    mesh.scale.setScalar(surfaces.scale);
    mesh.position.set(...surfaces.offset);
    for (let i = 0; i < this.count; i++) { // in marching-cubes units, as the mesh is scaled
      shifts[i].set(positions[3 * i] - surfaces.atoms[3 * i], positions[3 * i + 1] - surfaces.atoms[3 * i + 1],
        positions[3 * i + 2] - surfaces.atoms[3 * i + 2]).divideScalar(surfaces.scale);
    }
    material.opacity = opacity;
    mesh.visible = opacity > 0.01;
  }

  private polygonize(): Surfaces[][] {
    const n = this.data.points;
    const cubes = new MarchingCubes(n, new MeshStandardMaterial(), false, false, MAX_TRIANGLES); // smooth normals
    cubes.isolation = this.data.isovalue / this.data.scale;
    return this.data.steps.map((step) => {
      const frames = this.steps.find((item) => item.manifest.id === step.id);
      return step.grids.map((grid, g) => {
        const values = new Int8Array(fromBase64(grid.data));
        // marching-cubes units: grid index i sits at (i − n/2) / (n/2)
        const scale = (grid.spacing * n) / 2;
        const offset = grid.corner.map((corner) => corner + scale) as [number, number, number];
        const atoms = frames ? frames.positions.slice(3 * frames.atoms * step.keyframes[g], 3 * frames.atoms * (step.keyframes[g] + 1))
          : new Float32Array(3 * this.count);
        const surface = (sign: 1 | -1): BufferGeometry => {
          for (let i = 0; i < values.length; i++) cubes.field[i] = sign * values[i];
          cubes.update();
          const geometry = new BufferGeometry();
          const position = cubes.positionArray.slice(0, cubes.count * 3);
          geometry.setAttribute('position', new BufferAttribute(position, 3));
          geometry.setAttribute('normal', new BufferAttribute(cubes.normalArray.slice(0, cubes.count * 3), 3));
          const [near, nearness] = nearest(position, scale, offset, atoms, this.count);
          geometry.setAttribute('near', new BufferAttribute(near, 2));
          geometry.setAttribute('nearness', new BufferAttribute(nearness, 1));
          return geometry;
        };
        return { plus: surface(1), minus: surface(-1), scale, offset, atoms };
      });
    });
  }
}

/** Each vertex's two nearest atoms (indices) and how much the nearer one counts, 0.5–1, from their distances:
 * the vertices, in marching-cubes units of `scale` Å about `offset`, and the atoms at the keyframe, in Å. */
function nearest(vertices: Float32Array, scale: number, offset: [number, number, number], atoms: Float32Array,
  count: number): [Float32Array, Float32Array] {
  const vertexCount = vertices.length / 3;
  const near = new Float32Array(2 * vertexCount);
  const nearness = new Float32Array(vertexCount);
  for (let v = 0; v < vertexCount; v++) {
    const x = vertices[3 * v] * scale + offset[0];
    const y = vertices[3 * v + 1] * scale + offset[1];
    const z = vertices[3 * v + 2] * scale + offset[2];
    let [a, b, da, db] = [0, 0, Infinity, Infinity];
    for (let i = 0; i < count; i++) {
      const d = Math.hypot(x - atoms[3 * i], y - atoms[3 * i + 1], z - atoms[3 * i + 2]);
      if (d < da) [b, db, a, da] = [a, da, i, d];
      else if (d < db) [b, db] = [i, d];
    }
    near[2 * v] = a;
    near[2 * v + 1] = b;
    nearness[v] = Number.isFinite(db) ? db / (da + db) : 1;
  }
  return [near, nearness];
}
