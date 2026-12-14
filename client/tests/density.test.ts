import { describe, expect, it } from 'vitest';
import { DensityView, type DensityData } from '../src/render/density';

/** A density of one blob of +Δρ at `at` and one of −Δρ at `away`, on a cube of n points from `corner`. */
function blobs(n: number, corner: [number, number, number], spacing: number, at: number[], away: number[]): string {
  const bytes = new Int8Array(n ** 3);
  for (let z = 0; z < n; z++) for (let y = 0; y < n; y++) for (let x = 0; x < n; x++) {
    const p = [corner[0] + x * spacing, corner[1] + y * spacing, corner[2] + z * spacing];
    const d2 = (c: number[]) => (p[0] - c[0]) ** 2 + (p[1] - c[1]) ** 2 + (p[2] - c[2]) ** 2;
    bytes[x + n * (y + n * z)] = Math.round((0.3 * Math.exp(-d2(at) / 0.5) - 0.3 * Math.exp(-d2(away) / 0.5)) / 0.004);
  }
  let text = '';
  for (const byte of new Uint8Array(bytes.buffer)) text += String.fromCharCode(byte);
  return btoa(text);
}

describe('density layer', () => {
  const n = 24;
  const corner: [number, number, number] = [-3, -3, -3];
  const spacing = 6 / (n - 1);
  const data: DensityData = {
    schema: 'orgoxr.density/0.1.0', field: 'deformation', isovalue: 0.05, scale: 0.004, points: n, method: 'test',
    steps: [{ id: 's1', keyframes: [0, 10], checks: {}, grids: [
      { corner, spacing, data: blobs(n, corner, spacing, [1, 0, 0], [-1, 0, 0]) },
      { corner, spacing, data: blobs(n, corner, spacing, [0, 1, 0], [0, -1, 0]) },
    ] }],
  };

  const atoms = new Float32Array([1, 0, 0, -1, 0, 0]); // two atoms, at the blobs of the first keyframe
  const steps = [{ manifest: { id: 's1' }, atoms: 2, positions: new Float32Array(Array.from({ length: 11 }, () => [...atoms]).flat()) }];

  it('draws the gain around the positive blob and the loss around the negative one, in Å', () => {
    const view = new DensityView(data, steps);
    view.show(true);
    view.update(0, 0, atoms);
    const [plus, minus] = view.group.children as import('three').Mesh[];
    const centre = (mesh: import('three').Mesh) => {
      mesh.updateMatrixWorld(true);
      mesh.geometry.computeBoundingBox();
      return mesh.geometry.boundingBox!.getCenter(new (mesh.position.constructor as any)()).applyMatrix4(mesh.matrixWorld);
    };
    expect(plus.geometry.getAttribute('position').count).toBeGreaterThan(30);
    expect(centre(plus).x).toBeCloseTo(1, 0);
    expect(centre(minus).x).toBeCloseTo(-1, 0);
  });

  it('fades from one keyframe to the next', () => {
    const view = new DensityView(data, steps);
    view.show(true);
    view.update(0, 2.5, atoms);
    const opacities = (view.group.children as import('three').Mesh[]).map((mesh) => (mesh.material as any).opacity);
    expect(opacities[0]).toBeCloseTo(0.55 * 0.75, 5);
    expect(opacities[2]).toBeCloseTo(0.55 * 0.25, 5);
  });
});

describe('density moving with the atoms', () => {
  it('ties each vertex to the atom nearest it at the keyframe', () => {
    const n = 24;
    const corner: [number, number, number] = [-3, -3, -3];
    const spacing = 6 / (n - 1);
    const data: DensityData = {
      schema: 'orgoxr.density/0.1.0', field: 'deformation', isovalue: 0.05, scale: 0.004, points: n, method: 'test',
      steps: [{ id: 's1', keyframes: [0, 1], checks: {}, grids: [0, 1].map(() => ({ corner, spacing, data: blobs(n, corner, spacing, [1, 0, 0], [-1, 0, 0]) })) }],
    };
    const atoms = new Float32Array([1, 0, 0, -1, 0, 0]);
    const view = new DensityView(data, [{ manifest: { id: 's1' }, atoms: 2, positions: new Float32Array([...atoms, ...atoms]) }]);
    view.show(true);
    view.update(0, 0, atoms);
    const [plus, minus] = view.group.children as import('three').Mesh[];
    const near = (mesh: import('three').Mesh) => Array.from(mesh.geometry.getAttribute('near').array as Float32Array).filter((_, k) => k % 2 === 0);
    expect(new Set(near(plus))).toEqual(new Set([0])); // the gain sits on atom 0, at +x
    expect(new Set(near(minus))).toEqual(new Set([1]));
  });
});
