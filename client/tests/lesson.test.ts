import { readFileSync } from 'node:fs';
import { join } from 'node:path';
import { fileURLToPath } from 'node:url';
import { describe, expect, it } from 'vitest';
import { decode, type Lesson, type Manifest } from '../src/lesson/package';
import { Timeline, samplePositions, sampleSeries } from '../src/lesson/timeline';
import { arrowCurve, length, type V } from '../src/render/curves';

const FIXTURE = fileURLToPath(new URL('./fixtures/r1-sn2', import.meta.url));

function sn2(): Lesson {
  const manifest = JSON.parse(readFileSync(join(FIXTURE, 'manifest.json'), 'utf8')) as Manifest;
  const bytes = readFileSync(join(FIXTURE, 'lesson.bin'));
  return decode(manifest, bytes.buffer.slice(bytes.byteOffset, bytes.byteOffset + bytes.byteLength));
}

describe('lesson package', () => {
  it('decodes the SN2 package into frame arrays of the right sizes', () => {
    const [step] = sn2().steps;
    expect([step.frames, step.atoms]).toEqual([210, 16]);
    expect(step.positions.length).toBe(210 * 16 * 3);
    expect(step.bondOrders.length).toBe(210 * step.manifest.bonds.length);
    expect(step.t[0]).toBe(0);
    expect(step.t[209]).toBeGreaterThan(5);
    expect(step.manifest.segments.map((piece) => [piece.kind, piece.start, piece.end])).toEqual([
      ['approach', 0, 29], ['path', 30, 179], ['departure', 180, 209]]);
  });

  it('widens the f16 bond orders: C–O forms while C–Br breaks', () => {
    const [step] = sn2().steps;
    const bonds = step.manifest.bonds.map((bond) => bond.atoms.join('-'));
    const order = (pair: string, frame: number) => step.bondOrders[frame * bonds.length + bonds.indexOf(pair)];
    expect(order('1-5', 0)).toBeLessThan(0.02);
    expect(order('1-5', 209)).toBeCloseTo(0.98, 2);
    expect(order('1-2', 0)).toBeCloseTo(0.89, 1);
    expect(order('1-2', 209)).toBeLessThan(0.02);
  });

  it('refuses another major schema version', () => {
    const manifest = JSON.parse(readFileSync(join(FIXTURE, 'manifest.json'), 'utf8')) as Manifest;
    expect(() => decode({ ...manifest, schema: 'orgoxr.lesson/0.1.0' }, new ArrayBuffer(0))).toThrow(/unsupported/);
  });
});

describe('timeline', () => {
  it('finds the frame shown at a time, and the time of a frame', () => {
    const [step] = sn2().steps;
    const timeline = new Timeline(step);
    const ts = step.manifest.ts_frame!;
    expect(timeline.frameAt(step.t[ts])).toBeCloseTo(ts, 6);
    expect(timeline.timeOf(ts + 0.5)).toBeCloseTo((step.t[ts] + step.t[ts + 1]) / 2, 6);
    expect(timeline.frameAt(-1)).toBe(0);
    expect(timeline.frameAt(99)).toBe(209);
  });

  it('holds, plays and loops', () => {
    const [step] = sn2().steps;
    const timeline = new Timeline(step);
    timeline.speed = 1;
    timeline.advance(0.3);
    expect(timeline.time).toBe(0); // still on the reactant
    timeline.advance(1.0);
    expect(timeline.time).toBeCloseTo(0.7, 6);
    timeline.advance(timeline.loop);
    expect(timeline.time).toBeCloseTo(0.7, 6); // once round the loop
  });

  it('passes through the stored frames and interpolates between them', () => {
    const [step] = sn2().steps;
    const out = new Float32Array(step.atoms * 3);
    samplePositions(step, 89, out);
    expect(Array.from(out)).toEqual(Array.from(step.positions.subarray(89 * 48, 90 * 48)));
    samplePositions(step, 89.5, out);
    const between = out[15];
    const [a, b] = [step.positions[89 * 48 + 15], step.positions[90 * 48 + 15]];
    expect(between).toBeGreaterThanOrEqual(Math.min(a, b) - 0.01);
    expect(between).toBeLessThanOrEqual(Math.max(a, b) + 0.01);
    expect(sampleSeries(step.energy, 1, 0, 89)).toBe(step.energy[89]);
  });
});

describe('arrows', () => {
  // the chord lengths that pipeline/spikes/b23_shapes.py prints for this package (orgoxr.animation.curves)
  it('rebuilds the SN2 arrows as the pipeline does', () => {
    const [step] = sn2().steps;
    const pairs = step.manifest.bonds.map((bond) => bond.atoms);
    const chord = (arrow: number, frame: number) => {
      const positions = step.positions.subarray(frame * 48, (frame + 1) * 48);
      const entry = step.manifest.arrows[arrow];
      const [start, , , end] = arrowCurve(positions, entry, pairs[entry.anchor_bond]);
      return length([end[0] - start[0], end[1] - start[1], end[2] - start[2]] as V);
    };
    const ts = step.manifest.ts_frame!;
    expect(chord(0, 0)).toBeCloseTo(2.99, 2);
    expect(chord(0, ts)).toBeCloseTo(1.2, 1);
    expect(chord(0, 209)).toBeCloseTo(0.88, 2);
    expect(chord(1, 0)).toBeCloseTo(1.5, 2);
    expect(chord(1, ts)).toBeCloseTo(1.65, 2);
    expect(chord(1, 209)).toBeCloseTo(3.76, 2);
  });
});
