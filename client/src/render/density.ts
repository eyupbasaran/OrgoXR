// The electron-density layer (O4, FR-D03/D04): ± isosurfaces of the deformation density Δρ that
// `orgoxr density` computes at keyframes along each step (pipeline/orgoxr/density.py). Blue where bonding
// gathers electrons (Δρ > 0), red where it takes them away, as proposal §2.1 colours them.
//
// The surfaces are polygonized once, when the layer is first shown (marching cubes on each keyframe's
// grid); playback only fades between the two keyframes around the frame shown, through four meshes whose
// geometry and opacity change, so nothing is uploaded or rebuilt per frame. The keyframes are a few
// frames apart, so the fade hides the atoms' motion between them.
import { BufferAttribute, BufferGeometry, DoubleSide, Group, Mesh, MeshStandardMaterial } from 'three';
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
}

export class DensityView {
  readonly group = new Group();
  private surfaces: Surfaces[][] | null = null; // per step, per keyframe
  private readonly slots: { mesh: Mesh; material: MeshStandardMaterial }[];

  constructor(private readonly data: DensityData, private readonly stepIds: string[]) {
    this.slots = [GAIN, LOSS, GAIN, LOSS].map((colour) => {
      const material = new MeshStandardMaterial({ color: colour, transparent: true, opacity: OPACITY, side: DoubleSide,
        depthWrite: false, roughness: 0.55, metalness: 0 });
      const mesh = new Mesh(new BufferGeometry(), material);
      mesh.renderOrder = 2;
      mesh.frustumCulled = false;
      this.group.add(mesh);
      return { mesh, material };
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

  /** The surfaces for step `index` at fractional `frame`: the keyframes on either side, faded. */
  update(index: number, frame: number): void {
    if (!this.group.visible || !this.surfaces) return;
    const step = this.data.steps.find((item) => item.id === this.stepIds[index]);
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
    this.place(0, surfaces[k], 'plus', (1 - u) * OPACITY);
    this.place(1, surfaces[k], 'minus', (1 - u) * OPACITY);
    this.place(2, surfaces[k + 1], 'plus', u * OPACITY);
    this.place(3, surfaces[k + 1], 'minus', u * OPACITY);
  }

  private place(slot: number, surfaces: Surfaces, sign: 'plus' | 'minus', opacity: number): void {
    const { mesh, material } = this.slots[slot];
    mesh.geometry = surfaces[sign];
    mesh.scale.setScalar(surfaces.scale);
    mesh.position.set(...surfaces.offset);
    material.opacity = opacity;
    mesh.visible = opacity > 0.01;
  }

  private polygonize(): Surfaces[][] {
    const n = this.data.points;
    const cubes = new MarchingCubes(n, new MeshStandardMaterial(), false, false, MAX_TRIANGLES); // smooth normals
    cubes.isolation = this.data.isovalue / this.data.scale;
    return this.data.steps.map((step) => step.grids.map((grid) => {
      const values = new Int8Array(fromBase64(grid.data));
      const surface = (sign: 1 | -1): BufferGeometry => {
        for (let i = 0; i < values.length; i++) cubes.field[i] = sign * values[i];
        cubes.update();
        const geometry = new BufferGeometry();
        geometry.setAttribute('position', new BufferAttribute(cubes.positionArray.slice(0, cubes.count * 3), 3));
        geometry.setAttribute('normal', new BufferAttribute(cubes.normalArray.slice(0, cubes.count * 3), 3));
        return geometry;
      };
      // marching-cubes units: grid index i sits at (i − n/2) / (n/2)
      const scale = (grid.spacing * n) / 2;
      return { plus: surface(1), minus: surface(-1), scale,
        offset: grid.corner.map((corner) => corner + scale) as [number, number, number] };
    }));
  }
}
