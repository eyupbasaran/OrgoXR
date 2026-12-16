// The electron-density layer (O4, FR-D03/D04), from what `orgoxr density` computes at keyframes along each step
// (pipeline/orgoxr/density.py). Three views, proposal §2.1's:
//
// - total: the valence density, a cloud of Gaussian splats (cloud.ts);
// - deformation: ± isosurfaces of Δρ, the density less the free atoms'. Blue where bonding gathers electrons, red where it
//   takes them away;
// - change: ± isosurfaces of what has changed since the step's first frame, in a frame that moves with the atoms. Blue where
//   electrons have gathered, red where they have left.
//
// The surfaces come as triangle meshes, made on the field itself by the pipeline (orgoxr/surfaces.py), and are used where they
// lie in the file. Each vertex is tied to its two nearest atoms at its keyframe, and moves with them:
// between keyframes, the vertex shader shifts it by their displacement since the keyframe, weighted by nearness,
// so a hydroxide coming in carries its cloud along instead of leaving a ghost behind. Playback fades
// between the two keyframes around the frame shown, through four meshes whose geometry, opacity and atom
// shifts change; nothing is uploaded per frame but the shifts, one small uniform array.
//
// density.json comes with the lesson; density.bin, a few MB, is fetched when the layer is first shown.
import { BufferAttribute, BufferGeometry, DoubleSide, Group, Mesh, MeshStandardMaterial, Vector3 } from 'three';
import { binary, type ExerciseKey } from '../lesson/package';
import { SplatCloud, type StepSplats } from './cloud';

export type DensityMode = 'total' | 'deformation' | 'change';
export const MODES: DensityMode[] = ['total', 'deformation', 'change']; // in the order the Density button shows them
type Field = Exclude<DensityMode, 'total'>;

interface ArrayView {
  offset: number;
  shape: number[];
}

/** A signed field's meshes: each keyframe's gain, then its loss, in shared arrays (schema/density.schema.json). */
interface Meshes {
  parts: [number, number, number, number][]; // the first vertex, the vertices, the first index, the indices
  places: ArrayView; // u16 ×4: x, y, z in the keyframe's cube, and the nearer atom's weight, as shares of one
  normals: ArrayView; // i8 ×4
  atoms: ArrayView; // u8 ×4: the two nearest atoms
  indices: ArrayView; // u16 ×3
}

export interface DensityData {
  schema: string;
  method: string;
  isovalues: Record<Field, number>; // e/Å³
  binary: { uri: string; byte_length: number };
  steps: ({ id: string; keyframes: number[]; cubes: { corner: [number, number, number]; edge: number }[]; // Å
    splats: ArrayView & { atoms: number[] }; checks: Record<string, unknown> } & Record<Field, Meshes>)[];
  exercises?: ExerciseKey[]; // those that need the density: they join the lesson's own
}

const OPACITY = 0.55;
const GAIN = '#4C8DF6';
const LOSS = '#EF5350';

const CALLED: Record<DensityMode, string> = { total: 'Total', deformation: 'Bonding', change: 'Change' };

/** What the panel calls a view on its Density button, and the line that explains it. */
export function describeDensity(data: DensityData, mode: DensityMode): { name: string; legend: string } {
  const level = data.method.split(',')[0];
  const legend = {
    total: `Valence electron density, as a cloud of Gaussian splats (${level})`,
    deformation: `Deformation density Δρ at ±${data.isovalues.deformation} e/Å³ (${level}): blue gains electrons, red loses them`,
    change: `Change since the step began, at ±${data.isovalues.change} e/Å³ (${level}): blue has gained electrons, red has lost them`,
  }[mode];
  return { name: CALLED[mode], legend };
}

/** The lesson's density, from density.json beside its manifest; null when it has none. */
export async function loadDensity(folder: string): Promise<DensityData | null> {
  try {
    const response = await fetch(`${folder}/density.json`);
    if (!response.ok) return null;
    const data = (await response.json()) as DensityData;
    return data.schema?.startsWith('orgoxr.density/0.2.') ? data : null;
  } catch {
    return null; // missing, or a host that answers with a page
  }
}

/** density.bin, of the lesson in `folder`. */
export const loadArrays = (folder: string, data: DensityData): Promise<ArrayBuffer> =>
  binary(folder, data.binary.uri, data.binary.byte_length);

interface Surfaces {
  plus: BufferGeometry;
  minus: BufferGeometry;
  corner: [number, number, number]; // of the cube the vertices' places are shares of, Å
  edge: number; // Å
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
  mode: DensityMode | null = null; // the view shown
  private arrays: ArrayBuffer | null = null;
  private fetching: Promise<void> | null = null;
  private readonly surfaces: Record<Field, (Surfaces | undefined)[][]>; // per step of the data, per keyframe
  private readonly splats: (StepSplats | null)[] = []; // per step of the data
  private readonly cloud: SplatCloud;
  private readonly slots: { mesh: Mesh; material: MeshStandardMaterial; shifts: Vector3[] }[];
  private readonly count: number; // atoms

  /** The density `data` of the lesson's `steps`; `fetchArrays` gets density.bin, when the layer is first shown. */
  constructor(private readonly data: DensityData, private readonly steps: DensityStep[],
    private readonly fetchArrays: () => Promise<ArrayBuffer>) {
    this.count = steps[0]?.atoms ?? 1;
    this.surfaces = { deformation: data.steps.map(() => []), change: data.steps.map(() => []) };
    this.slots = [GAIN, LOSS, GAIN, LOSS].map((colour) => {
      const material = new MeshStandardMaterial({ color: colour, transparent: true, opacity: OPACITY, side: DoubleSide,
        depthWrite: false, roughness: 0.45, metalness: 0 });
      const shifts = Array.from({ length: this.count }, () => new Vector3());
      material.onBeforeCompile = (shader) => {
        shader.uniforms.shifts = { value: shifts };
        shader.vertexShader = shader.vertexShader
          .replace('#include <common>', `#include <common>
attribute vec4 place; // the position again, with the nearer atom's weight
attribute vec4 near;
uniform vec3 shifts[${this.count}];`)
          .replace('#include <begin_vertex>', `#include <begin_vertex>
transformed += place.w * shifts[int(near.x)] + (1.0 - place.w) * shifts[int(near.y)];`);
        // both sides of a surface are seen: its normal is turned to the eye, whichever way its triangle faces
        shader.fragmentShader = shader.fragmentShader.replace('#include <normal_fragment_begin>', `
vec3 normal = normalize(vNormal);
if (dot(normal, vViewPosition) < 0.0) normal = -normal;
vec3 nonPerturbedNormal = normal;`);
      };
      const mesh = new Mesh(new BufferGeometry(), material);
      mesh.renderOrder = 2;
      mesh.frustumCulled = false;
      mesh.visible = false;
      this.group.add(mesh);
      return { mesh, material, shifts };
    });
    this.cloud = new SplatCloud(Math.max(1, ...data.steps.map((step) => step.splats.atoms.length)));
    this.cloud.mesh.visible = false;
    this.group.add(this.cloud.mesh);
    this.group.visible = false;
  }

  /** Show a view, or none. The first one shown fetches density.bin; until it is here, nothing is drawn. */
  async show(mode: DensityMode | null): Promise<void> {
    this.mode = mode;
    this.group.visible = mode !== null;
    for (const slot of this.slots) slot.mesh.visible = false;
    this.cloud.mesh.visible = false;
    if (mode === null || this.arrays) return;
    this.fetching ??= this.fetchArrays().then((buffer) => {
      this.arrays = buffer;
    }, () => {
      this.fetching = null; // the next press tries again
    });
    await this.fetching;
  }

  /** The view after the one shown, and none after the last. */
  get next(): DensityMode | null {
    return MODES[this.mode === null ? 0 : MODES.indexOf(this.mode) + 1] ?? null;
  }

  /** The layer for step `index` at fractional `frame`, with its atoms at `positions` (Å): the keyframes on
   * either side, moved with the atoms, and faded or (the cloud) interpolated. */
  update(index: number, frame: number, positions: Float32Array): void {
    if (this.mode === null || !this.arrays) return;
    const at = this.data.steps.findIndex((item) => item.id === this.steps[index]?.manifest.id);
    const total = this.mode === 'total';
    this.cloud.mesh.visible = total && at >= 0;
    if (total || at < 0) for (const slot of this.slots) slot.mesh.visible = false;
    if (at < 0) return;
    const { keyframes } = this.data.steps[at];
    let k = 0;
    while (k < keyframes.length - 2 && frame > keyframes[k + 1]) k++;
    const span = keyframes[k + 1] - keyframes[k] || 1;
    const u = Math.min(Math.max((frame - keyframes[k]) / span, 0), 1);
    if (this.mode === 'total') {
      this.cloud.update(this.splatsOf(at), k, u, positions);
      return;
    }
    const before = this.surfacesOf(this.mode, at, k);
    const after = this.surfacesOf(this.mode, at, k + 1);
    this.place(0, before, 'plus', (1 - u) * OPACITY, positions);
    this.place(1, before, 'minus', (1 - u) * OPACITY, positions);
    this.place(2, after, 'plus', u * OPACITY, positions);
    this.place(3, after, 'minus', u * OPACITY, positions);
  }

  private place(slot: number, surfaces: Surfaces, sign: 'plus' | 'minus', opacity: number, positions: Float32Array): void {
    const { mesh, material, shifts } = this.slots[slot];
    mesh.geometry = surfaces[sign];
    mesh.scale.setScalar(surfaces.edge);
    mesh.position.fromArray(surfaces.corner);
    for (let i = 0; i < this.count; i++) { // in the cube's units, as the mesh is scaled
      shifts[i].set(positions[3 * i] - surfaces.atoms[3 * i], positions[3 * i + 1] - surfaces.atoms[3 * i + 1],
        positions[3 * i + 2] - surfaces.atoms[3 * i + 2]).divideScalar(surfaces.edge);
    }
    material.opacity = opacity;
    mesh.visible = opacity > 0.01 && (mesh.geometry.index?.count ?? 0) > 0;
  }

  private splatsOf(at: number): StepSplats {
    const { splats } = this.data.steps[at];
    return (this.splats[at] ??= { atoms: splats.atoms,
      values: new Float32Array(this.arrays!, splats.offset, splats.shape.reduce((a, b) => a * b, 1)) });
  }

  /** A field's ± surfaces at keyframe `k` of the data's step `at`, as geometries over density.bin, made the first time. */
  private surfacesOf(field: Field, at: number, k: number): Surfaces {
    const known = this.surfaces[field][at][k];
    if (known) return known;
    const step = this.data.steps[at];
    const meshes = step[field];
    const surface = ([vertex, vertices, index, indices]: [number, number, number, number]): BufferGeometry => {
      const geometry = new BufferGeometry();
      const place = new BufferAttribute(new Uint16Array(this.arrays!, meshes.places.offset + 8 * vertex, 4 * vertices), 4, true);
      geometry.setAttribute('position', place); // three components of the four
      geometry.setAttribute('place', place);
      geometry.setAttribute('normal', new BufferAttribute(new Int8Array(this.arrays!, meshes.normals.offset + 4 * vertex, 4 * vertices), 4, true));
      geometry.setAttribute('near', new BufferAttribute(new Uint8Array(this.arrays!, meshes.atoms.offset + 4 * vertex, 4 * vertices), 4));
      geometry.setIndex(new BufferAttribute(new Uint16Array(this.arrays!, meshes.indices.offset + 2 * index, indices), 1));
      return geometry;
    };
    const { atoms, positions } = this.steps.find((item) => item.manifest.id === step.id)!;
    const first = 3 * atoms * step.keyframes[k];
    return (this.surfaces[field][at][k] = { plus: surface(meshes.parts[2 * k]), minus: surface(meshes.parts[2 * k + 1]),
      ...step.cubes[k], atoms: positions.subarray(first, first + 3 * atoms) });
  }
}
