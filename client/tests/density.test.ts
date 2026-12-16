import { existsSync, readFileSync } from 'node:fs';
import { join } from 'node:path';
import { Vector3, type BufferAttribute, type Mesh, type MeshStandardMaterial } from 'three';
import { describe, expect, it } from 'vitest';
import { NUMBERS, SplatCloud } from '../src/render/cloud';
import { DensityView, MODES, describeDensity, type DensityData } from '../src/render/density';

const CUBE = { corner: [-3, -3, -3] as [number, number, number], edge: 6 }; // Å

/** A field's meshes in density.bin's form, after `offset` bytes: one triangle around each of `middles`, or none for null. */
function triangles(middles: (number[] | null)[], offset: number): { bytes: Uint8Array; meshes: DensityData['steps'][0]['change'] } {
  const [places, normals, atoms, indices, parts]: number[][] = [[], [], [], [], []];
  const found: [number, number, number, number][] = [];
  for (const middle of middles) {
    const at = places.length / 4;
    if (middle) {
      for (const [x, y] of [[0.3, 0], [-0.15, 0.26], [-0.15, -0.26]]) {
        const place = [middle[0] + x, middle[1] + y, middle[2]].map((v, k) => Math.round(((v - CUBE.corner[k]) / CUBE.edge) * 65535));
        places.push(...place, Math.round(0.8 * 65535));
        normals.push(0, 0, 127, 0);
        atoms.push(...(middle[0] >= 0 ? [0, 1] : [1, 0]), 0, 0);
      }
      indices.push(0, 1, 2);
    }
    found.push([at, middle ? 3 : 0, parts.length, middle ? 3 : 0]);
    if (middle) parts.push(0, 0, 0);
  }
  const arrays = [new Uint16Array(places), new Int8Array(normals), new Uint8Array(atoms), new Uint16Array(indices)];
  const sizes = arrays.map((array) => 4 * Math.ceil(array.byteLength / 4));
  const bytes = new Uint8Array(sizes.reduce((sum, size) => sum + size, 0));
  const views = arrays.map((array, k) => {
    const start = sizes.slice(0, k).reduce((sum, size) => sum + size, 0);
    bytes.set(new Uint8Array(array.buffer), start);
    return { offset: offset + start, shape: [array.length / (k === 3 ? 3 : 4), k === 3 ? 3 : 4] };
  });
  return { bytes, meshes: { parts: found, places: views[0], normals: views[1], atoms: views[2], indices: views[3] } };
}

/** One splat a keyframe: `weight` electrons at `offset` from its atom, with the covariance xx yy zz xy xz yz. */
const splat = (weight: number, offset: number[], covariance: number[]) => [weight, ...offset, ...covariance];

const ATOMS = new Float32Array([1, 0, 0, -1, 0, 0]); // two atoms, at the blobs of the first keyframe's deformation
const STEPS = [{ manifest: { id: 's1' }, atoms: 2, positions: new Float32Array(Array.from({ length: 11 }, () => [...ATOMS]).flat()) }];

/** A density of two keyframes, 0 and 10: the deformation lies along x and then y, the change along z, with none at first. */
function density(): { data: DensityData; buffer: ArrayBuffer } {
  const splats = new Float32Array([...splat(2, [0.5, 0, 0], [0.25, 0.25, 0.25, 0, 0, 0]), ...splat(1, [0, 0.5, 0], [0.5, 0.25, 0.25, 0.1, 0, 0])]);
  const deformation = triangles([[1, 0, 0], [-1, 0, 0], [0, 1, 0], [0, -1, 0]], splats.byteLength);
  const change = triangles([null, null, [0, 0, 1], [0, 0, -1]], splats.byteLength + deformation.bytes.length);
  const bytes = new Uint8Array(splats.byteLength + deformation.bytes.length + change.bytes.length);
  bytes.set(new Uint8Array(splats.buffer));
  bytes.set(deformation.bytes, splats.byteLength);
  bytes.set(change.bytes, splats.byteLength + deformation.bytes.length);
  return {
    buffer: bytes.buffer,
    data: {
      schema: 'orgoxr.density/0.2.0', method: 'B3LYP/def2-SVP, test', isovalues: { deformation: 0.1, change: 0.05 },
      binary: { uri: 'density.bin', byte_length: bytes.length },
      steps: [{ id: 's1', keyframes: [0, 10], cubes: [CUBE, CUBE], checks: {}, deformation: deformation.meshes, change: change.meshes,
        splats: { atoms: [0], offset: 0, shape: [2, 1, NUMBERS] } }],
    },
  };
}

const meshes = (view: DensityView) => view.group.children as Mesh[];
/** The middle of a mesh as it is drawn, in Å. */
const centre = (mesh: Mesh): Vector3 => {
  mesh.updateMatrixWorld(true);
  const place = mesh.geometry.getAttribute('position');
  const sum = new Vector3();
  for (let i = 0; i < place.count; i++) sum.add(new Vector3().fromBufferAttribute(place as BufferAttribute, i));
  return sum.divideScalar(place.count).applyMatrix4(mesh.matrixWorld);
};

describe('density layer', () => {
  const { data, buffer } = density();
  const shown = async (mode: 'total' | 'deformation' | 'change') => {
    const view = new DensityView(data, STEPS, async () => buffer);
    await view.show(mode);
    return view;
  };

  it('goes round total, bonding and change, then off', async () => {
    const view = new DensityView(data, STEPS, async () => buffer);
    const seen = [];
    for (let k = 0; k < 4; k++) {
      await view.show(view.next);
      seen.push(view.mode);
    }
    expect(seen).toEqual([...MODES, null]);
    expect(view.group.visible).toBe(false);
  });

  it('fetches its arrays once, when a view is first shown, and draws nothing before', async () => {
    let fetched = 0;
    const view = new DensityView(data, STEPS, async () => {
      fetched++;
      return buffer;
    });
    expect(fetched).toBe(0);
    const ready = view.show('deformation');
    view.update(0, 0, ATOMS);
    expect(meshes(view).every((mesh) => !mesh.visible)).toBe(true);
    await ready;
    await view.show('total');
    expect(fetched).toBe(1);
  });

  it('tries again after a fetch that failed', async () => {
    let calls = 0;
    const view = new DensityView(data, STEPS, async () => {
      if (++calls === 1) throw new Error('offline');
      return buffer;
    });
    await view.show('change');
    await view.show('change');
    view.update(0, 10, ATOMS);
    expect(calls).toBe(2);
    expect(meshes(view)[2].visible).toBe(true);
  });

  it('draws the gain and the loss where they lie, in Å', async () => {
    const view = await shown('deformation');
    view.update(0, 0, ATOMS);
    const [plus, minus] = meshes(view);
    expect(centre(plus).toArray().map((v) => Math.round(100 * v) / 100 + 0)).toEqual([1, 0, 0]);
    expect(centre(minus).toArray().map((v) => Math.round(100 * v) / 100 + 0)).toEqual([-1, 0, 0]);
  });

  it('fades from one keyframe to the next', async () => {
    const view = await shown('deformation');
    view.update(0, 2.5, ATOMS);
    const opacities = meshes(view).slice(0, 4).map((mesh) => (mesh.material as MeshStandardMaterial).opacity);
    expect(opacities[0]).toBeCloseTo(0.55 * 0.75, 5);
    expect(opacities[2]).toBeCloseTo(0.55 * 0.25, 5);
  });

  it('shows no change at the start, and the change field, not the deformation, later', async () => {
    const view = await shown('change');
    view.update(0, 0, ATOMS);
    expect(meshes(view).some((mesh) => mesh.visible)).toBe(false);
    view.update(0, 10, ATOMS);
    expect(centre(meshes(view)[2]).z).toBeCloseTo(1, 3);
    expect(centre(meshes(view)[3]).z).toBeCloseTo(-1, 3);
  });

  it('gives the shader each vertex\'s two nearest atoms and the nearer one\'s weight', async () => {
    const view = await shown('deformation');
    view.update(0, 0, ATOMS);
    const [plus, minus] = meshes(view).map((mesh) => mesh.geometry);
    expect([plus.getAttribute('near').getX(0), plus.getAttribute('near').getY(0)]).toEqual([0, 1]); // the gain is by atom 0
    expect([minus.getAttribute('near').getX(0), minus.getAttribute('near').getY(0)]).toEqual([1, 0]);
    expect(plus.getAttribute('place').getW(0)).toBeCloseTo(0.8, 4);
  });

  it('shows the cloud alone in the total view', async () => {
    const view = await shown('total');
    view.update(0, 0, ATOMS);
    expect(meshes(view).map((mesh) => mesh.visible)).toEqual([false, false, false, false, true]);
    await view.show('change');
    view.update(0, 5, ATOMS);
    expect(meshes(view)[4].visible).toBe(false);
  });

  it('names each view and gives its level', () => {
    expect(MODES.map((mode) => describeDensity(data, mode).name)).toEqual(['Total', 'Bonding', 'Change']);
    for (const mode of MODES) expect(describeDensity(data, mode).legend).toContain('B3LYP/def2-SVP');
  });
});

describe('splat cloud', () => {
  const values = new Float32Array([...splat(2, [0.5, 0, 0], [0.25, 0.25, 0.25, 0, 0, 0]), ...splat(1, [0, 0.5, 0], [0.5, 0.25, 0.25, 0.1, 0, 0])]);
  const read = (cloud: SplatCloud, name: string) => Array.from((cloud.mesh.geometry.getAttribute(name).array as Float32Array));

  it('moves a splat with its atom, and interpolates its offset, weight and covariance', () => {
    const cloud = new SplatCloud(1);
    cloud.update({ atoms: [1], values }, 0, 0.5, new Float32Array([0, 0, 0, 3, 2, 1]));
    const [x, y, z, weight] = read(cloud, 'splat');
    expect([x, y, z, weight]).toEqual([3.25, 2.25, 1, 1.5]);
    const [a, b, c] = read(cloud, 'diagonal');
    const [yx, zx, zy] = read(cloud, 'below');
    expect(a * a).toBeCloseTo(0.375, 5); // A Aᵀ is the covariance half way
    expect(a * yx).toBeCloseTo(0.05, 5);
    expect(yx * yx + b * b).toBeCloseTo(0.25, 5);
    expect([zx, zy]).toEqual([0, 0]);
    expect(c * c).toBeCloseTo(0.25, 5);
    expect(cloud.mesh.geometry.instanceCount).toBe(1);
  });
});

describe.each(['r1-sn2', 'r6-diels-alder'])('the committed density of %s', (lesson) => {
  const folder = join(__dirname, 'fixtures', lesson);
  it.runIf(existsSync(join(folder, 'density.bin')))('holds as many electrons in its splats as the molecule has in its valence orbitals', () => {
    const data = JSON.parse(readFileSync(join(folder, 'density.json'), 'utf8'));
    const file = readFileSync(join(folder, data.binary.uri));
    const buffer = file.buffer.slice(file.byteOffset, file.byteOffset + file.byteLength);
    for (const step of data.steps) {
      const { shape, offset } = step.splats;
      const numbers = new Float32Array(buffer, offset, shape[0] * shape[1] * shape[2]);
      for (let k = 0; k < shape[0]; k++) {
        let held = 0;
        for (let i = 0; i < shape[1]; i++) held += numbers[(k * shape[1] + i) * shape[2]];
        expect(Math.abs(held / step.checks.total.electrons - 1)).toBeLessThan(0.01); // O4's target, nothing renormalized
      }
    }
  });
});
