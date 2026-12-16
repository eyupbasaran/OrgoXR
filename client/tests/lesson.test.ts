import { readFileSync } from 'node:fs';
import { join } from 'node:path';
import { fileURLToPath } from 'node:url';
import { describe, expect, it } from 'vitest';
import { decode, fromBase64, schematic, type Lesson, type Manifest } from '../src/lesson/package';
import { INTERMEDIATE_HOLD, LessonTimeline, Timeline, samplePositions, sampleSeries } from '../src/lesson/timeline';
import { bracketWindow } from '../src/render/brackets';
import { descriptor } from '../src/render/labels';
import { arrowCurve, length, type V } from '../src/render/curves';

const FIXTURES = fileURLToPath(new URL('./fixtures', import.meta.url));
const FIXTURE = join(FIXTURES, 'r1-sn2');

function fixture(name: string): Lesson {
  const manifest = JSON.parse(readFileSync(join(FIXTURES, name, 'manifest.json'), 'utf8')) as Manifest;
  const bytes = readFileSync(join(FIXTURES, name, 'lesson.bin'));
  return decode(manifest, bytes.buffer.slice(bytes.byteOffset, bytes.byteOffset + bytes.byteLength));
}

const sn2 = () => fixture('r1-sn2');
const e2 = () => fixture('r3-e2');
const da = () => fixture('r6-diels-alder');
const r8 = () => fixture('r8-cyanohydrin');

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

  it('decodes the E2 package: the path, then ethanol and bromide leaving together', () => {
    const [step] = e2().steps;
    expect([step.frames, step.atoms]).toEqual([180, 22]);
    expect(step.manifest.segments.map((piece) => [piece.kind, piece.start, piece.end])).toEqual([
      ['path', 0, 149], ['departure', 150, 179]]);
  });

  it('decodes the Diels–Alder package: the path from the stacked complex, two C–C bonds forming', () => {
    const [step] = da().steps;
    expect([step.frames, step.atoms]).toEqual([150, 20]);
    expect(step.manifest.segments.map((piece) => [piece.kind, piece.start, piece.end])).toEqual([['path', 0, 149]]);
    expect(step.manifest.ts_frame).toBe(46);
    const forming = step.manifest.bonds.filter((bond) => bond.role === 'forming').map((bond) => bond.atoms);
    expect(forming).toEqual([[0, 5], [3, 6]]); // C1–C6 and C4–C7
    const bonds = step.manifest.bonds.map((bond) => bond.atoms.join('-'));
    const order = (pair: string, frame: number) => step.bondOrders[frame * bonds.length + bonds.indexOf(pair)];
    expect(order('0-5', 0)).toBeLessThan(0.15);
    expect(order('0-5', 149)).toBeGreaterThan(0.9);
    expect(order('1-2', 149) - order('1-2', 0)).toBeGreaterThan(0.5); // C2–C3 becomes the new double bond
  });

  it('decodes the hydroboration: one four-centre step, B to C2 and H to C1 while B–H breaks', () => {
    const lesson = fixture('r5-hydroboration');
    const [step] = lesson.steps;
    expect([lesson.steps.length, step.frames, step.atoms]).toEqual([1, 150, 20]);
    expect(lesson.manifest.atoms[6].element).toBe('B');
    const roles = step.manifest.bonds.filter((bond) => bond.role !== 'spectator').map((bond) => [bond.atoms, bond.role]);
    expect(roles).toEqual([[[0, 1], 'changing'], [[0, 7], 'forming'], [[1, 6], 'forming'], [[6, 7], 'breaking']]);
    expect(step.manifest.segments.map((piece) => piece.kind)).toEqual(['path']);
  });

  it('decodes the two scan steps of the carbonyl addition, the second starting where the first ends', () => {
    const lesson = r8();
    expect(lesson.steps.map((step) => [step.manifest.kind, step.manifest.ts_frame, step.frames, step.manifest.qualitative]))
      .toEqual([['scan', null, 150, true], ['scan', null, 150, true]]);
    expect(lesson.steps.map((step) => [step.manifest.from, step.manifest.to])).toEqual([['I0', 'I1'], ['I1', 'I2']]);
    const [first, second] = lesson.steps;
    const size = first.atoms * 3;
    expect(Array.from(second.positions.subarray(0, size))).toEqual(Array.from(first.positions.subarray(149 * size)));
    expect(second.energy[0]).toBe(first.energy[149]); // one energy scale: the lesson's first frame
  });

  it('decodes the three scan steps of SN1: ionization, capture, proton transfer, each from where the last ends', () => {
    const lesson = fixture('r2-sn1');
    expect(lesson.steps.map((step) => [step.manifest.kind, step.manifest.ts_frame, step.frames, step.atoms]))
      .toEqual([['scan', null, 150, 20], ['scan', null, 150, 20], ['scan', null, 150, 20]]);
    const roles = lesson.steps.map((step) =>
      step.manifest.bonds.filter((bond) => bond.role !== 'spectator').map((bond) => [bond.atoms, bond.role]));
    expect(roles).toEqual([
      [[[0, 4], 'breaking']], // C1–Br5 ionizes
      [[[0, 5], 'forming']], // the first water's O6 captures the cation
      [[[5, 6], 'breaking'], [[6, 7], 'forming']]]); // H7 moves from O6 to the second water's O8
    const size = 20 * 3;
    lesson.steps.slice(1).forEach((step, k) => {
      const before = lesson.steps[k];
      expect(Array.from(step.positions.subarray(0, size))).toEqual(Array.from(before.positions.subarray(149 * size)));
      // one energy scale; each step's single points run on their own, so the join agrees to the SCF tolerance
      expect(step.energy[0]).toBeCloseTo(before.energy[149], 4);
    });
    const [ionization] = lesson.steps;
    expect(ionization.energy[149]).toBeGreaterThan(15); // uphill: the rate-determining step
  });

  it('decodes the epoxide opening under base: the irc step with its approach, then the proton transfer', () => {
    const lesson = fixture('r7a-epoxide-base');
    expect(lesson.steps.map((step) => [step.manifest.kind, step.frames, step.atoms]))
      .toEqual([['irc', 180, 24], ['scan', 150, 24]]);
    const [opening, transfer] = lesson.steps;
    expect(opening.manifest.segments.map((piece) => [piece.kind, piece.start, piece.end])).toEqual([
      ['approach', 0, 29], ['path', 30, 179]]);
    expect(opening.manifest.ts_frame).toBe(149);
    const roles = lesson.steps.map((step) =>
      step.manifest.bonds.filter((bond) => bond.role !== 'spectator').map((bond) => [bond.atoms, bond.role]));
    expect(roles).toEqual([
      [[[0, 2], 'breaking'], [[2, 5], 'forming']], // the ring's C3–O1 opens as methoxide's O6 bonds to C3, the CH2
      [[[0, 9], 'forming'], [[7, 9], 'breaking']]]); // H10 moves from the methanol's O8 to the alkoxide's O1
    const size = 24 * 3;
    expect(Array.from(transfer.positions.subarray(0, size))).toEqual(Array.from(opening.positions.subarray(179 * size)));
    expect(transfer.energy[0]).toBeCloseTo(opening.energy[179], 4);
  });

  it('decodes the epoxide opening under acid: a scan, an irc step that starts where it ends, and a scan', () => {
    const lesson = fixture('r7b-epoxide-acid');
    expect(lesson.steps.map((step) => [step.manifest.kind, step.frames, step.atoms]))
      .toEqual([['scan', 150, 32], ['irc', 150, 32], ['scan', 150, 32]]);
    const [, opening] = lesson.steps;
    expect(opening.manifest.segments.map((piece) => [piece.kind, piece.start, piece.end, piece.interpolated]))
      .toEqual([['path', 0, 64, true], ['path', 65, 149, false]]); // the bridge from the protonation's end
    const roles = lesson.steps.map((step) =>
      step.manifest.bonds.filter((bond) => bond.role !== 'spectator').map((bond) => [bond.atoms, bond.role]));
    expect(roles).toEqual([
      [[[0, 7], 'forming'], [[5, 7], 'breaking']], // H8 from the acid's O6 to the epoxide's O1
      [[[0, 1], 'breaking'], [[1, 8], 'forming']], // C2–O1 opens as methanol's O9 bonds to C2, the tertiary carbon
      [[[8, 10], 'breaking'], [[10, 11], 'forming']]]); // H11 from the oxonium's O9 to the second methanol's O12
    const size = 32 * 3;
    lesson.steps.slice(1).forEach((step, k) => {
      const before = lesson.steps[k];
      expect(Array.from(step.positions.subarray(0, size))).toEqual(Array.from(before.positions.subarray(149 * size)));
    });
  });

  it('decodes the schematic bromine addition: no energies, only interpolated frames, the bromide round to the back', () => {
    const { steps } = fixture('r4-br2-addition');
    expect(steps.map((step) => schematic(step.manifest))).toEqual([true, true]);
    for (const step of steps) {
      expect(step.manifest.frames).not.toHaveProperty('energy');
      expect(new Set(step.energy)).toEqual(new Set([0])); // a level line to draw along, not a value to show
      expect(step.energy.length).toBe(step.frames);
      expect(step.manifest.segments.every((segment) => segment.interpolated)).toBe(true);
    }
    expect(steps[1].manifest.segments.map((segment) => segment.kind)).toEqual(['approach', 'path']);
    const last = (steps[0].frames - 1) * steps[0].atoms * 3;
    steps[0].positions.subarray(last).forEach((x, i) => expect(x).toBeCloseTo(steps[1].positions[i], 4));
    expect(steps[1].manifest.view).toEqual(steps[0].manifest.view); // one view serves the lesson
  });

  it('still refuses a computed step without energies', () => {
    const { manifest } = fixture('r1-sn2');
    const bare = structuredClone(manifest);
    delete (bare.steps[0].frames as Record<string, unknown>).energy;
    expect(() => decode(bare, new ArrayBuffer(8))).toThrow('no energy array');
  });

  it('decodes the butane rotation: three irc steps that turn C1–C2–C3–C4, joined end to start', () => {
    const lesson = fixture('c1-butane');
    expect(lesson.steps.map((step) => [step.manifest.kind, step.frames, step.atoms, step.manifest.dihedral]))
      .toEqual([['irc', 150, 14, [0, 1, 2, 3]], ['irc', 150, 14, [0, 1, 2, 3]], ['irc', 150, 14, [0, 1, 2, 3]]]);
    expect(lesson.steps.every((step) => step.manifest.bonds.every((bond) => bond.role === 'spectator'))).toBe(true);
    expect(lesson.steps.map((step) => step.manifest.arrows.length)).toEqual([0, 0, 0]);
    expect(lesson.manifest.intermediates.map((inter) => inter.name)).toEqual(['anti', 'gauche', 'gauche', 'anti']);
    const size = 14 * 3;
    lesson.steps.slice(1).forEach((step, k) => {
      expect(Array.from(step.positions.subarray(0, size))).toEqual(Array.from(lesson.steps[k].positions.subarray(149 * size)));
    });
    const [, syn] = lesson.steps;
    expect(syn.energy[syn.manifest.ts_frame!]).toBeGreaterThan(4); // both methyls eclipsed
  });

  it('decodes the chair flip: two irc steps through a twist-boat', () => {
    const lesson = fixture('c2-chair-flip');
    expect(lesson.steps.map((step) => [step.manifest.kind, step.frames, step.atoms, step.manifest.dihedral]))
      .toEqual([['irc', 150, 21, [5, 0, 1, 2]], ['irc', 150, 21, [2, 3, 4, 5]]]);
    expect(lesson.manifest.intermediates.map((inter) => inter.name))
      .toEqual(['chair, methyl axial', 'twist-boat', 'chair, methyl equatorial']);
    const [first, second] = lesson.steps;
    expect(second.manifest.segments.map((piece) => [piece.start, piece.end, piece.interpolated]))
      .toEqual([[0, 4, true], [5, 149, false]]); // a short bridge from the first step's end onto the second IRC
    expect(second.energy[149]).toBeLessThan(first.energy[0]); // the equatorial chair lies lower
  });

  it('decodes a stereochemistry lesson: three isomers of one frame each, and how they relate', () => {
    const lesson = fixture('s6-dibromobutane');
    expect(lesson.steps.map((step) => [step.manifest.kind, step.frames, step.manifest.from]))
      .toEqual([['static', 1, 'I0'], ['static', 1, 'I1'], ['static', 1, 'I2']]);
    expect(lesson.steps.map((step) => descriptor(lesson, step.manifest.from))).toEqual(['(2R,3R)', '(2S,3S)', 'meso (2R,3S)']);
    expect(lesson.manifest.stereo!.relations.map((pair) => pair.relation)).toEqual(['enantiomers', 'diastereomers', 'diastereomers']);
    const [mirror] = lesson.manifest.stereo!.mirrors;
    const [rr, ss] = lesson.steps;
    for (let i = 0; i < rr.atoms; i++) expect(ss.positions[3 * i]).toBeCloseTo(2 * mirror.x - rr.positions[3 * i], 3);
    const butene = fixture('s9-butene');
    expect(butene.steps.map((step) => descriptor(butene, step.manifest.from))).toEqual(['(E)', '(Z)']);
    expect(butene.steps[0].manifest.bonds.find((bond) => bond.atoms.join() === '1,2')?.order_start).toBe(2);
  });

  it('reads the same arrays from base64 text, for a host that serves no binary files', () => {
    const bytes = readFileSync(join(FIXTURE, 'lesson.bin'));
    const text = fromBase64(bytes.toString('base64'));
    expect(new Uint8Array(text)).toEqual(new Uint8Array(bytes.buffer.slice(bytes.byteOffset, bytes.byteOffset + bytes.byteLength)));
    const manifest = JSON.parse(readFileSync(join(FIXTURE, 'manifest.json'), 'utf8')) as Manifest;
    expect(Array.from(decode(manifest, text).steps[0].energy)).toEqual(Array.from(sn2().steps[0].energy));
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

describe('lesson timeline', () => {
  it('plays a one-step lesson as its step', () => {
    const [step] = sn2().steps;
    const timeline = new LessonTimeline([step]);
    expect(timeline.duration).toBeCloseTo(step.t[step.frames - 1], 6);
    const ts = step.manifest.ts_frame!;
    expect(timeline.place(step.t[ts])).toEqual({ index: 0, frame: expect.closeTo(ts, 6), hold: false });
  });

  it('plays the steps in turn, holding on the intermediate between them', () => {
    const steps = r8().steps;
    const timeline = new LessonTimeline(steps);
    const [first, second] = steps.map((step) => step.t[step.frames - 1]);
    expect(timeline.starts).toEqual([0, first + INTERMEDIATE_HOLD]);
    expect(timeline.duration).toBeCloseTo(first + INTERMEDIATE_HOLD + second, 6);
    expect(timeline.place(first / 2).index).toBe(0);
    expect(timeline.place(first + INTERMEDIATE_HOLD / 2)).toEqual({ index: 0, frame: 149, hold: true });
    expect(timeline.place(timeline.starts[1] + 0.01)).toMatchObject({ index: 1, hold: false });
    expect(timeline.timeAt(1, 0)).toBe(timeline.starts[1]);
  });

  it('steps one frame at a time across the join', () => {
    const timeline = new LessonTimeline(r8().steps);
    timeline.seek(timeline.timeAt(0, 149));
    timeline.nudge(1);
    expect(timeline.place(timeline.time)).toMatchObject({ index: 1, frame: expect.closeTo(1, 6) });
    timeline.nudge(-1);
    timeline.nudge(-1);
    expect(timeline.place(timeline.time)).toMatchObject({ index: 0, frame: expect.closeTo(148, 6) });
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

  // the same numbers from orgoxr.animation.curves for the E2 package; arrow 2 ends in a bond, the new π bond
  it('rebuilds the E2 arrows as the pipeline does, the one into the new π bond included', () => {
    const [step] = e2().steps;
    const pairs = step.manifest.bonds.map((bond) => bond.atoms);
    const size = step.atoms * 3;
    const chord = (arrow: number, frame: number) => {
      const entry = step.manifest.arrows[arrow];
      const [start, , , end] = arrowCurve(step.positions.subarray(frame * size, (frame + 1) * size), entry,
        pairs[entry.anchor_bond]);
      return length([end[0] - start[0], end[1] - start[1], end[2] - start[2]] as V);
    };
    const frames = [0, step.manifest.ts_frame!, 179]; // first, TS, last
    const expected = [[1.089, 0.873, 0.741], [1.044, 1.067, 3.13], [1.501, 1.707, 3.755]];
    expect(step.manifest.arrows[1].to).toEqual({ bond: [1, 2] });
    expected.forEach((chords, arrow) =>
      frames.forEach((frame, k) => expect(chord(arrow, frame)).toBeCloseTo(chords[k], 2)));
  });

  // the same numbers from orgoxr.animation.curves for the Diels–Alder package: one cyclic set of three
  it('rebuilds the cyclic Diels–Alder arrows as the pipeline does', () => {
    const [step] = da().steps;
    const pairs = step.manifest.bonds.map((bond) => bond.atoms);
    const size = step.atoms * 3;
    const chord = (arrow: number, frame: number) => {
      const entry = step.manifest.arrows[arrow];
      const [start, , , end] = arrowCurve(step.positions.subarray(frame * size, (frame + 1) * size), entry,
        pairs[entry.anchor_bond]);
      return length([end[0] - start[0], end[1] - start[1], end[2] - start[2]] as V);
    };
    const frames = [0, step.manifest.ts_frame!, 149];
    const expected = [[1.404, 1.328, 1.162], [1.515, 1.382, 1.146], [1.155, 1.151, 1.158]];
    expect(step.manifest.arrows.map((arrow) => [arrow.from, arrow.to])).toEqual([
      [{ bond: [0, 1] }, { atom: 5 }], [{ bond: [5, 6] }, { atom: 3 }], [{ bond: [2, 3] }, { bond: [1, 2] }]]);
    expected.forEach((chords, arrow) =>
      frames.forEach((frame, k) => expect(chord(arrow, frame)).toBeCloseTo(chords[k], 2)));
  });
});

describe('transition-state brackets', () => {
  it('show within 1 kcal/mol of the TS, or within a quarter of a smaller barrier', () => {
    expect(bracketWindow(sn2().steps[0])).toBe(1);
    expect(bracketWindow(e2().steps[0])).toBe(1);
    expect(bracketWindow(da().steps[0])).toBeCloseTo(0.244, 3); // a barrier of 0.97 kcal/mol at GFN2-xTB
  });
});
