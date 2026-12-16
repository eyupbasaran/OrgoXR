import { readFileSync } from 'node:fs';
import { join } from 'node:path';
import { fileURLToPath } from 'node:url';
import { describe, expect, it } from 'vitest';
import { decode, type Lesson, type Manifest } from '../src/lesson/package';
import {
  arrowPath, bezier, bondEnds, bondStyle, coordsOf, neighboursOf, plainBonds, switchFrame, type P,
} from '../src/ui/skeletal';

const FIXTURES = fileURLToPath(new URL('./fixtures', import.meta.url));

function fixture(name: string): Lesson {
  const manifest = JSON.parse(readFileSync(join(FIXTURES, name, 'manifest.json'), 'utf8')) as Manifest;
  const bytes = readFileSync(join(FIXTURES, name, 'lesson.bin'));
  return decode(manifest, bytes.buffer.slice(bytes.byteOffset, bytes.byteOffset + bytes.byteLength));
}

const clearance = (coords: (P | null)[], p: P) =>
  Math.min(...coords.filter((c): c is P => c !== null).map((c) => Math.hypot(c[0] - p[0], c[1] - p[1])));

describe('2D panel geometry', () => {
  it('draws a changing bond as the 3D view does: whole lines solid, the fraction dashed', () => {
    expect(bondStyle(0.05)).toEqual({ whole: 0, duty: 0 });
    expect(bondStyle(0.5)).toEqual({ whole: 0, duty: 0.5 });
    expect(bondStyle(1.5)).toEqual({ whole: 1, duty: 0.5 });
    expect(bondStyle(1.99)).toEqual({ whole: 2, duty: 0 });
  });

  it('switches from the start\'s wedges and charges to the end\'s at the TS, or half way through a scan', () => {
    const sn2 = fixture('r1-sn2').steps[0];
    expect(switchFrame(sn2)).toBe(sn2.manifest.ts_frame);
    const scan = fixture('r8-cyanohydrin').steps[0];
    expect(scan.manifest.ts_frame).toBeNull();
    const at = switchFrame(scan);
    expect(at).toBeGreaterThan(0);
    expect(at).toBeLessThan(scan.frames - 1);
  });

  it('draws a bond plainly where only the step\'s other end wedges it, since the base drawing leaves it out', () => {
    const { manifest } = fixture('r4-br2-addition');
    const depiction = manifest.depiction_2d!;
    const [first, second] = manifest.steps;
    const hydrogens = [[0, 7], [1, 8]]; // on the two carbons that become stereocentres
    expect(plainBonds(depiction, first, 'I0')).toEqual(hydrogens);
    expect(plainBonds(depiction, first, 'I1')).toEqual([]);
    expect(plainBonds(depiction, second, 'I2')).toEqual([]);
  });

  it('stops a bond short of an atom drawn as a label, but not of a carbon', () => {
    const lesson = fixture('r1-sn2');
    const coords = coordsOf(lesson.manifest.depiction_2d!);
    const [a, b] = bondEnds(coords, lesson.elements, 1, 2)!; // C–Br
    expect(a).toEqual(coords[1]);
    expect(Math.hypot(b[0] - coords[2]![0], b[1] - coords[2]![1])).toBeCloseTo(8, 5);
    expect(bondEnds(coords, lesson.elements, 1, 6)).toBeNull(); // a hydrogen left implicit
  });

  it('starts an arrow from a lone pair off its atom and bows every arrow to the roomier side', () => {
    const lesson = fixture('r1-sn2');
    const step = lesson.steps[0];
    const coords = coordsOf(lesson.manifest.depiction_2d!);
    const neighbours = neighboursOf(step, coords.length);
    expect(neighbours[5]).not.toContain(1); // the O–C bond forms in this step
    for (const arrow of step.manifest.arrows) {
      const [start, control, end] = arrowPath(arrow, coords, neighbours)!;
      const target = 'atom' in arrow.to ? coords[arrow.to.atom]! : end; // the curve is bowed before its end is cut short
      const middle: P = [(start[0] + target[0]) / 2, (start[1] + target[1]) / 2];
      const mirrored: P = [2 * middle[0] - control[0], 2 * middle[1] - control[1]];
      expect(clearance(coords, control)).toBeGreaterThanOrEqual(clearance(coords, mirrored));
      expect(Math.hypot(control[0] - middle[0], control[1] - middle[1])).toBeGreaterThanOrEqual(11 - 1e-9);
      expect(bezier([start, control, end], 0)).toEqual(start);
    }
  });

  it('gives each of the Diels–Alder\'s three arrows a path', () => {
    const lesson = fixture('r6-diels-alder');
    const step = lesson.steps[0];
    const coords = coordsOf(lesson.manifest.depiction_2d!);
    const paths = step.manifest.arrows.map((arrow) => arrowPath(arrow, coords, neighboursOf(step, coords.length)));
    expect(paths).toHaveLength(3);
    expect(paths.every((path) => path !== null)).toBe(true);
  });
});
