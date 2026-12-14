import { readFileSync } from 'node:fs';
import { join } from 'node:path';
import { fileURLToPath } from 'node:url';
import { describe, expect, it } from 'vitest';
import { read, record } from '../src/exercise/log';
import { ATTEMPTS, Run, arrowError, exercisesOf, type Task } from '../src/exercise/session';
import { arrow, dihedral, off, turn, type Move } from '../src/exercise/validators';
import { decode, type Lesson, type Manifest } from '../src/lesson/package';

const FIXTURES = fileURLToPath(new URL('./fixtures', import.meta.url));

function fixture(name: string): Lesson {
  const manifest = JSON.parse(readFileSync(join(FIXTURES, name, 'manifest.json'), 'utf8')) as Manifest;
  const bytes = readFileSync(join(FIXTURES, name, 'lesson.bin'));
  return decode(manifest, bytes.buffer.slice(bytes.byteOffset, bytes.byteOffset + bytes.byteLength));
}

describe('exercises of a lesson', () => {
  it('gives each isomer an exercise: orient, rank, then label, for every stereocentre', () => {
    const found = exercisesOf(fixture('s6-dibromobutane'));
    expect(found.map((exercise) => exercise.step)).toEqual(['s1', 's2', 's3']);
    for (const exercise of found) {
      expect(exercise.tasks.map((task) => task.kind)).toEqual(['orient', 'rank', 'label', 'orient', 'rank', 'label']);
    }
  });

  it('gives a reaction lesson one exercise per key, and a lesson without keys none', () => {
    expect(exercisesOf(fixture('r3-e2')).map((exercise) => exercise.tasks.map((task) => [task.key.id, task.kind])))
      .toEqual([[['EX-R3-ANTI', 'twist']], [['EX-R3-PRODUCT', 'choice']], [['EX-R3-ARROWS', 'arrows']]]);
    expect(exercisesOf(fixture('r1-sn2')).map((exercise) => exercise.tasks[0].kind)).toEqual(['arrows', 'label']);
    expect(exercisesOf(fixture('r7a-epoxide-base')).map((exercise) => exercise.tasks[0].kind)).toEqual(['pick']);
    expect(exercisesOf(fixture('r9-claisen'))).toEqual([]);
  });

  it('turns butane from syn to anti, and from anti to gauche either way round', () => {
    const lesson = fixture('c1-butane');
    const base = lesson.steps[0].positions.slice(0, lesson.steps[0].atoms * 3);
    const [c01, c02] = exercisesOf(lesson).map((exercise) => exercise.tasks[0]);
    for (const [task, from] of [[c01, 0], [c02, 180]] as const) {
      if (task.kind !== 'twist') throw new Error('expected a conformation task');
      const { dihedral: quad, target, tolerance, absolute, turn: { axis, atoms, start } } = task.key;
      const begun = dihedral(turn(base, axis, atoms, start), quad, target, tolerance, absolute);
      expect(begun.passed).toBe(false);
      expect(off(begun.measured!, from)).toBeLessThan(0.5);
    }
    if (c02.kind !== 'twist') throw new Error('expected a conformation task');
    const { dihedral: quad, target, tolerance, turn: { axis, atoms, start } } = c02.key;
    const either = [120, -120].map((by) => dihedral(turn(base, axis, atoms, start + by), quad, target, tolerance, true));
    expect(either.map((verdict) => verdict.passed)).toEqual([true, true]); // +60 and −60 both pass
  });

  it('asks which carbon the nucleophile attacks, under base and under acid', () => {
    const base = fixture('r7a-epoxide-base');
    const acid = fixture('r7b-epoxide-acid');
    const [onBase] = exercisesOf(base);
    const [onAcid] = exercisesOf(acid);
    expect(new Run(onBase, base).words.prompt).toContain('Under base');
    expect(new Run(onAcid, acid).words.prompt).toContain('Under acid');
    const atom = (lesson: Lesson, task: Task) => lesson.manifest.atoms[(task.key as { answer: number }).answer];
    expect(atom(base, onBase.tasks[0]).map).toBe(3); // the CH2
    expect(atom(acid, onAcid.tasks[0]).map).toBe(2); // the tertiary carbon
  });

  it('starts the E2 conformation gauche, and the step\'s first frame passes', () => {
    const lesson = fixture('r3-e2');
    const [{ tasks: [task] }] = exercisesOf(lesson);
    if (task.kind !== 'twist') throw new Error('expected a conformation task');
    const { key } = task;
    const base = lesson.steps[0].positions.slice(0, lesson.steps[0].atoms * 3);
    const start = dihedral(turn(base, key.turn.axis, key.turn.atoms, key.turn.start), key.dihedral, key.target, key.tolerance);
    expect(start.passed).toBe(false);
    expect(Math.min(off(start.measured!, 60), off(start.measured!, -60))).toBeLessThan(0.1);
    expect(dihedral(base, key.dihedral, key.target, key.tolerance).passed).toBe(true);
    expect(dihedral(turn(base, key.turn.axis, key.turn.atoms, 0), key.dihedral, key.target, key.tolerance).passed).toBe(true);
  });
});

describe('the feedback loop', () => {
  const lesson = fixture('s1-bromobutane');
  const [exercise] = exercisesOf(lesson);

  it('passes a right answer and moves on to the next task', () => {
    const run = new Run(exercise, lesson);
    run.check({ passed: true, measured: 12 });
    expect([run.outcome, run.tone]).toEqual(['passed', 'good']);
    expect(run.next()).toBe(true);
    expect(run.task.kind).toBe('rank');
    expect([run.outcome, run.attempts, run.feedback]).toEqual(['open', 0, '']);
    expect(run.next()).toBe(true);
    expect(run.task.kind).toBe('label');
    expect(run.next()).toBe(false);
  });

  it('shows the answer after three wrong attempts, and says how far off the others were', () => {
    const run = new Run(exercise, lesson);
    run.check({ passed: false, measured: 68.4 });
    expect(run.feedback).toContain('68°');
    expect(run.outcome).toBe('open');
    for (let k = 1; k < ATTEMPTS; k++) run.check({ passed: false, measured: 50 });
    expect(run.outcome).toBe('shown');
    run.check({ passed: true, measured: 0 }); // nothing changes once shown
    expect([run.outcome, run.attempts]).toEqual(['shown', ATTEMPTS]);
  });

  it('gives two levels of hint, no more', () => {
    const run = new Run(exercise, lesson);
    run.hint();
    run.hint();
    run.hint();
    expect(run.hints).toBe(2);
  });

  it('words the conformation task by the leaving group, and the label by the answer', () => {
    const e2 = fixture('r3-e2');
    const [twist] = exercisesOf(e2);
    expect(new Run(twist, e2).words.prompt).toContain('C–Br');
    const run = new Run(exercise, lesson);
    run.next();
    run.next();
    const label = run.task as Extract<Task, { kind: 'label' }>;
    run.check({ passed: true, measured: null });
    expect(run.feedback).toContain(label.key.answer === 'R' ? 'clockwise, so it is R' : 'anticlockwise, so it is S');
  });
});

describe('attempt log', () => {
  it('keeps entries on the device, without personal data', () => {
    const items = new Map<string, string>();
    const storage = { getItem: (k: string) => items.get(k) ?? null, setItem: (k: string, v: string) => void items.set(k, v) } as unknown as Storage;
    record({ lesson: 's1', exercise: 'EX-S02', step: 's1', event: 'check', attempt: 1, passed: false, measured: 40, hints: 0, seconds: 3.2 }, storage);
    const [entry] = read(storage);
    expect(Object.keys(entry).sort()).toEqual(['at', 'attempt', 'event', 'exercise', 'hints', 'lesson', 'measured', 'passed', 'seconds', 'step']);
  });
});

describe('drawing arrows', () => {
  const lesson = fixture('r1-sn2');
  const [{ tasks: [task] }] = exercisesOf(lesson);
  if (task.kind !== 'arrows') throw new Error('expected the arrow task first');
  const step = lesson.steps[0];
  const pairs = lesson.manifest.intermediates.find((inter) => inter.id === step.manifest.from)!.lone_pairs!;
  const textbook = task.key.sets[0] as Move[];

  it('takes the textbook arrows in any order', () => {
    expect(arrow([...textbook].reverse(), task.key.sets as Move[][])).toEqual({ passed: true, measured: 0 });
  });

  it('names the error a wrong set makes', () => {
    const carbon = lesson.manifest.atoms.findIndex((atom) => atom.element === 'C' && pairs[lesson.manifest.atoms.indexOf(atom)] === 0);
    expect(arrowError([[['lp', carbon], ['bond', 1, 5]]], task.key, step, pairs)).toContain('no lone pair');
    expect(arrowError([[['bond', 1, 2], ['bond', 0, 3]]], task.key, step, pairs)).toContain('neighbouring');
    expect(arrowError([textbook[0]], task.key, step, pairs)).toContain('missing');
    expect(arrowError([[['bond', 1, 2], ['lp', 1]], textbook[1]], task.key, step, pairs)).toContain('do not turn');
  });

  it('accepts a Diels-Alder drawn either way round the ring, the other way as an alternative', () => {
    const da = fixture('r6-diels-alder');
    const [{ tasks: [ring] }] = exercisesOf(da);
    if (ring.kind !== 'arrows') throw new Error('expected an arrow task');
    expect(ring.key.sets).toHaveLength(2);
    expect(arrow(ring.key.sets[1] as Move[], ring.key.sets as Move[][]).measured).toBe(1);
  });
});
