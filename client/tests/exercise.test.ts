import { readFileSync } from 'node:fs';
import { join } from 'node:path';
import { fileURLToPath } from 'node:url';
import { describe, expect, it } from 'vitest';
import { read, record } from '../src/exercise/log';
import {
  ATTEMPTS, Run, agreement, arrowError, energiesOf, exercisesOf, frameOf, mapError, settled, type CompareKey, type Task,
} from '../src/exercise/session';
import {
  approach, arrow, axeq, configuration, dihedral, off, profile, rmsd, turn, type Move,
} from '../src/exercise/validators';
import { decode, type Lesson, type Manifest } from '../src/lesson/package';
import { Quaternion, Vector3 } from 'three';

const FIXTURES = fileURLToPath(new URL('./fixtures', import.meta.url));

function fixture(name: string): Lesson {
  const manifest = JSON.parse(readFileSync(join(FIXTURES, name, 'manifest.json'), 'utf8')) as Manifest;
  const bytes = readFileSync(join(FIXTURES, name, 'lesson.bin'));
  return decode(manifest, bytes.buffer.slice(bytes.byteOffset, bytes.byteOffset + bytes.byteLength));
}

describe('the bromine addition\'s exercises', () => {
  const lesson = fixture('r4-br2-addition');

  it('asks for the arrows, the product and then the approach, each in its own words', () => {
    const found = exercisesOf(lesson);
    expect(found.map((exercise) => exercise.tasks.map((task) => [task.key.id, task.kind, exercise.step])))
      .toEqual([[['EX-R4-ARROWS', 'arrows', 's1']], [['EX-R4-PRODUCT', 'choice', 's2']], [['EX-R4-APPROACH', 'approach', 's2']]]);
    expect(new Run(found[1], lesson).words.prompt).toContain('cis or trans');
    expect(new Run(found[2], lesson).words.prompt).toContain('bromonium');
  });

  it('settles which carbon the double bond\'s arrow goes with by the other arrow', () => {
    const [arrows] = exercisesOf(lesson);
    const { sets } = arrows.tasks[0].key as { sets: Move[][] };
    const forms = (a: number, b: number) => Math.max(a, b) === 5 && Math.min(a, b) < 2; // C1 and C2 to the bromine
    const drawn = (carbon: number): Move[] => [[['bond', 5, 6], ['lp', 6]], [['bond', 0, 1], ['bond', 0, 5]],
      [['lp', 5], ['bond', carbon, 5]]];
    for (const carbon of [0, 1]) expect(arrow(settled(drawn(carbon), forms), sets).passed).toBe(true);
    expect(arrow(drawn(0), sets).passed).toBe(false); // as drawn, both would make the same bond
    // an arrow with nowhere else to go stays, so a wrong set stays wrong
    const twice: Move[] = [...drawn(1), [['lp', 5], ['bond', 0, 5]]];
    expect(settled(twice, forms)).toEqual(twice);
  });
});

describe('exercises of a lesson', () => {
  it('gives each isomer an exercise: orient, rank, then label, for every stereocentre; then one per stereo type', () => {
    const found = exercisesOf(fixture('s6-dibromobutane'));
    expect(found.map((exercise) => exercise.step)).toEqual(['s1', 's2', 's3', 's1', 's1', 's1']);
    for (const exercise of found.slice(0, 3)) {
      expect(exercise.tasks.map((task) => task.kind)).toEqual(['orient', 'rank', 'label', 'orient', 'rank', 'label']);
    }
    expect(found.slice(3).map((exercise) => exercise.tasks.map((task) => `${task.key.id} ${task.kind} ${task.key.step}`))).toEqual([
      ['EX-S04 both s1', 'EX-S04 both s2', 'EX-S04 both s3'],
      ['EX-S05 superpose s1', 'EX-S05 superpose s1'],
      ['EX-S06 relation s1', 'EX-S06 relation s1', 'EX-S06 relation s2', 'EX-S06 relation s3'],
    ]);
    expect(exercisesOf(fixture('s1-bromobutane')).map((exercise) => exercise.tasks[0].kind))
      .toEqual(['orient', 'orient', 'pose', 'swap', 'superpose', 'relation']);
    expect(exercisesOf(fixture('s9-butene')).map((exercise) => exercise.tasks.map((task) => task.kind)))
      .toEqual([['ez', 'ez'], ['relation']]);
  });

  it('gives a reaction lesson one exercise per key, and a lesson without keys none', () => {
    expect(exercisesOf(fixture('r3-e2')).map((exercise) => exercise.tasks.map((task) => [task.key.id, task.kind])))
      .toEqual([[['EX-R3-ANTI', 'twist']], [['EX-R3-PRODUCT', 'ez']], [['EX-R3-ARROWS', 'arrows']]]);
    expect(exercisesOf(fixture('r1-sn2')).map((exercise) => exercise.tasks[0].kind))
      .toEqual(['approach', 'arrows', 'label', 'profile']);
    expect(exercisesOf(fixture('r7a-epoxide-base')).map((exercise) => exercise.tasks[0].kind)).toEqual(['pick', 'arrows']);
    expect(exercisesOf(fixture('c1-butane')).map((exercise) => exercise.tasks[0].kind))
      .toEqual(['twist', 'twist', 'order', 'profile', 'newman']);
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

const taskOf = <K extends Task['kind']>(lesson: Lesson, kind: K): Extract<Task, { kind: K }> => {
  const found = exercisesOf(lesson).flatMap((exercise) => exercise.tasks).find((task) => task.kind === kind);
  if (!found) throw new Error(`no ${kind} task`);
  return found as Extract<Task, { kind: K }>;
};

describe('tasks along the lesson', () => {
  it('counts frames through the steps in turn', () => {
    const lesson = fixture('c1-butane');
    expect(lesson.steps.map((step) => step.frames)).toEqual([150, 150, 150]);
    expect(frameOf(lesson, 0)).toEqual({ step: 0, frame: 0 });
    expect(frameOf(lesson, 229)).toEqual({ step: 1, frame: 79 });
    expect(frameOf(lesson, 449)).toEqual({ step: 2, frame: 149 });
    expect(frameOf(lesson, 999)).toEqual({ step: 2, frame: 149 });
    expect(energiesOf(lesson)).toHaveLength(450);
  });

  it('puts the profile targets on the highest point, or on each TS', () => {
    const butane = fixture('c1-butane');
    const syn = taskOf(butane, 'profile');
    const energy = energiesOf(butane);
    expect(syn.key.targets).toEqual([energy.indexOf(Math.max(...energy))]);
    expect(profile(syn.key.targets[0] + 3, syn.key.targets, syn.key.k).passed).toBe(true);
    expect(profile(0, syn.key.targets, syn.key.k).passed).toBe(false);
    const sn2 = fixture('r1-sn2');
    expect(taskOf(sn2, 'profile').key.targets).toEqual([sn2.steps[0].manifest.ts_frame]);
    const chair = fixture('c2-chair-flip');
    const halfChairs = exercisesOf(chair).map((exercise) => exercise.tasks[0]).find((task) => task.key.id === 'EX-C06')!;
    expect((halfChairs.key as { targets: number[] }).targets).toEqual([76, 150 + 63]);
  });

  it('starts the ring flip axial and ends it equatorial, and the twist-boat between is no chair', () => {
    const lesson = fixture('c2-chair-flip');
    const { key } = taskOf(lesson, 'chair');
    const at = (through: number) => {
      const { step, frame } = frameOf(lesson, through);
      const size = lesson.steps[step].atoms * 3;
      return axeq(lesson.steps[step].positions.slice(frame * size, (frame + 1) * size), key.ring, key.atom, key.substituent,
        key.answer, key.tolerance);
    };
    expect(at(0)).toMatchObject({ passed: false });
    expect(at(0).measured!).toBeLessThanOrEqual(key.tolerance); // axial
    expect(at(149).passed).toBe(false); // the twist-boat
    expect(at(299).passed).toBe(true);
  });

  it('ranks butane\'s conformations by the energies the lesson computed', () => {
    const lesson = fixture('c1-butane');
    const { key } = taskOf(lesson, 'order');
    const energy = energiesOf(lesson);
    expect(key.answer).toEqual(['anti', 'gauche', 'syn']);
    const levels = key.answer.map((item) => energy[key.items[item]]);
    expect([...levels].sort((a, b) => a - b)).toEqual(levels);
    expect(new Run({ step: 's1', tasks: [taskOf(lesson, 'order')] }, lesson).words.passed).toContain('anti 0.0 < gauche 0.6 < syn 4.9');
  });
});

describe('stereochemistry types', () => {
  it('labels both centres of each isomer, the meso one R,S', () => {
    const lesson = fixture('s6-dibromobutane');
    const both = exercisesOf(lesson).flatMap((exercise) => exercise.tasks).filter((task) => task.kind === 'both');
    expect(both.map((task) => task.key.answer)).toEqual(['R,R', 'S,S', 'R,S']);
    expect(new Run({ step: 's3', tasks: [both[2]] }, lesson).words.passed).toContain('meso');
    for (const task of both) {
      if (task.kind !== 'both') continue;
      const step = lesson.steps.find((s) => s.manifest.id === task.key.step)!;
      const labels = task.key.centres.map((centre, k) => configuration(step.positions, centre, task.key.priorities[k]));
      expect(labels.join(',')).toBe(task.key.answer);
    }
  });

  it('swaps two groups to turn the centre over, as the compiler checked', () => {
    const lesson = fixture('s1-bromobutane');
    const { key } = taskOf(lesson, 'swap');
    const step = lesson.steps.find((s) => s.manifest.id === key.step)!;
    const before = configuration(step.positions, key.centre, key.priorities);
    expect(before).not.toBe(key.answer);
    // half a turn about the line bisecting the two bonds, as the controller turns them
    const p = Array.from(step.positions);
    const at = (row: number) => [p[3 * row], p[3 * row + 1], p[3 * row + 2]];
    const c = at(key.centre);
    const unit = (v: number[]) => v.map((x) => x / Math.hypot(...v));
    const [u, v] = [key.groups[2][0], key.groups[3][0]].map((row) => unit(at(row).map((x, j) => x - c[j])));
    const axis = unit(u.map((x, j) => x + v[j]));
    for (const row of [...key.groups[2], ...key.groups[3]]) { // 180° about axis: 2(r·a)a − r
      const r = at(row).map((x, j) => x - c[j]);
      const along = r.reduce((sum, x, j) => sum + x * axis[j], 0);
      r.forEach((x, j) => (p[3 * row + j] = 2 * along * axis[j] - x + c[j]));
    }
    expect(configuration(p, key.centre, key.priorities)).toBe(key.answer);
  });

  it('superimposes a turned copy exactly, and never the enantiomer', () => {
    const lesson = fixture('s3-alanine');
    const [copy, mirror] = exercisesOf(lesson).flatMap((exercise) => exercise.tasks).filter((task) => task.kind === 'superpose');
    if (copy.kind !== 'superpose' || mirror.kind !== 'superpose') throw new Error('expected superimposition tasks');
    expect([copy.key.answer, mirror.key.answer]).toEqual(['superimposable', 'impossible']);
    const first = lesson.steps[0].positions;
    const other = lesson.steps[1].positions;
    expect(rmsd(first, first, copy.key.tolerance).passed).toBe(true);
    expect(rmsd(first, other, mirror.key.tolerance).passed).toBe(false);
    expect(mirror.key.closest!).toBeGreaterThan(mirror.key.tolerance);
  });

  it('relates each pair, and a meso isomer to its own mirror image', () => {
    const lesson = fixture('s7-tartaric-acid');
    const pairs = exercisesOf(lesson).flatMap((exercise) => exercise.tasks).filter((task) => task.kind === 'relation');
    expect(pairs.map((task) => `${task.key.step}-${(task.key as { other: string }).other} ${task.key.answer}`))
      .toEqual(['s1-s2 enantiomers', 's1-s3 diastereomers', 's2-s3 diastereomers', 's3-s3 identical']);
    const relations = lesson.manifest.stereo!.relations.map((relation) => relation.relation);
    expect(pairs.slice(0, 3).map((task) => task.key.answer)).toEqual(relations);
  });
});

describe('matching a drawing', () => {
  const seen = (q: number[], v: Vector3) => v.clone().applyQuaternion(new Quaternion(q[0], q[1], q[2], q[3]));

  it('holds each isomer so its wedges point at the viewer and its dashes away', () => {
    for (const name of ['s1-bromobutane', 's3-alanine', 's7-tartaric-acid', 's8-dimethylcyclohexane', 'v-rs-02']) {
      const lesson = fixture(name);
      const tasks = exercisesOf(lesson).flatMap((exercise) => exercise.tasks).filter((task) => task.kind === 'pose');
      expect(tasks.length).toBe(lesson.steps.length);
      for (const task of tasks) {
        if (task.kind !== 'pose') continue;
        const step = lesson.steps.find((s) => s.manifest.id === task.key.step)!;
        const at = (row: number) => new Vector3().fromArray(step.positions, 3 * row);
        for (const { atoms: [a, b], style } of lesson.manifest.depiction_2d!.stereo[step.manifest.from]) {
          const out = seen(task.key.pose, at(b).sub(at(a))).z; // towards the viewer
          expect(style === 'wedge' ? out : -out).toBeGreaterThan(0);
        }
      }
    }
  });

  it('draws butane\'s Newman projection as the key\'s view shows the gauche conformation', () => {
    const lesson = fixture('c1-butane');
    const { key } = taskOf(lesson, 'newman');
    const { dihedral: quad, target, turn: { axis, atoms } } = key.conformation;
    const base = lesson.steps[0].positions.slice(0, lesson.steps[0].atoms * 3);
    // turn until the dihedral is the target, then look at it as the key's view holds it
    const { start } = key.conformation.turn; // where the dihedral is anti; a turn changes it by as much, one way or the other
    const p = [start + (target - 180), start - (target - 180)].map((by) => turn(base, axis, atoms, by))
      .find((q) => off(dihedral(q, quad, target, 1).measured!, target) < 1)!;
    expect(dihedral(p, quad, target, key.conformation.tolerance).passed).toBe(true);
    const page = (centre: number, row: number) => {
      const v = seen(key.pose, new Vector3().fromArray(p, 3 * row).sub(new Vector3().fromArray(p, 3 * centre)));
      return (Math.atan2(v.y, v.x) * 180) / Math.PI;
    };
    const [front, back] = axis;
    expect(off(page(front, quad[0]), key.newman.front.find(([, text]) => text === 'CH₃')![0])).toBeLessThan(1);
    expect(off(page(back, quad[3]), key.newman.back.find(([, text]) => text === 'CH₃')![0])).toBeLessThan(1);
    expect(key.newman.back.find(([, text]) => text === 'CH₃')![0]).toBe(-90); // the back methyl straight down
    expect(seen(key.pose, new Vector3().fromArray(p, 3 * front).sub(new Vector3().fromArray(p, 3 * back))).z).toBeGreaterThan(0);
  });
});

describe('practice variants', () => {
  it('gives every Newman practice lesson anti, gauche and a Newman projection to match', () => {
    for (let k = 1; k <= 20; k++) {
      const lesson = fixture(`v-nm-${String(k).padStart(2, '0')}`);
      expect(exercisesOf(lesson).map((exercise) => exercise.tasks[0].kind)).toEqual(['twist', 'twist', 'newman']);
      const newman = taskOf(lesson, 'newman').key.newman;
      expect(newman.front.map(([, text]) => text).filter((text) => text !== 'H')).toHaveLength(1);
      expect(newman.back.find(([, text]) => text !== 'H')![0]).toBe(-90); // the back group straight down
    }
  });

  it('gives every generated lesson the stereochemistry exercises of an authored one', () => {
    for (let k = 1; k <= 20; k++) {
      const lesson = fixture(`v-rs-${String(k).padStart(2, '0')}`);
      expect(lesson.manifest.module).toBe('P');
      expect(exercisesOf(lesson).map((exercise) => exercise.tasks.map((task) => task.kind).join(' '))).toEqual([
        'orient rank label', 'orient rank label', 'pose pose', 'swap swap', 'superpose superpose', 'relation',
      ]);
    }
  });
});

describe('approach, endo or exo, and faces', () => {
  it('lets the step\'s own path pass where the new bond is 2.5 Å long', () => {
    for (const name of ['r1-sn2', 'r8-cyanohydrin']) {
      const lesson = fixture(name);
      const { key } = taskOf(lesson, 'approach');
      const step = lesson.steps[0];
      const size = step.atoms * 3;
      const frames = Array.from({ length: step.frames }, (_, f) => step.positions.slice(f * size, (f + 1) * size));
      const reach = frames.map((p) => Math.hypot(...[0, 1, 2].map((j) => p[3 * key.nucleophile + j] - p[3 * key.centre + j])));
      const here = reach.reduce((best, r, f) => (Math.abs(r - 2.5) < Math.abs(reach[best] - 2.5) ? f : best), 0);
      const at = (p: Float32Array) => approach(p, key.nucleophile, key.centre, key.reference, key.low, key.high, key.plane, key.normal);
      expect(at(frames[here]).passed).toBe(true);
      // the SN2 comes in from the back all the way; the carbonyl scan, pulled out of the product along the new bond,
      // starts 36° off the carbonyl's normal, so only its near end is inside the window
      expect(at(frames[0]).passed).toBe(name === 'r1-sn2');
      expect(lesson.manifest.atoms[key.nucleophile].element).toBe(name === 'r1-sn2' ? 'O' : 'C');
      expect(key.fragment).toContain(key.nucleophile);
      expect(key.fragment).not.toContain(key.centre);
    }
    expect(new Run(exercisesOf(fixture('r1-sn2'))[0], fixture('r1-sn2')).words.prompt).toContain('hydroxide');
    expect(new Run(exercisesOf(fixture('r8-cyanohydrin'))[0], fixture('r8-cyanohydrin')).words.prompt).toContain('cyanide');
  });

  it('calls each Diels–Alder lesson endo or exo as its title does', () => {
    for (const name of ['r6-diels-alder', 'r6b-diels-alder-exo', 'r6h-diels-alder-furan-endo', 'r6i-diels-alder-furan-exo']) {
      const lesson = fixture(name);
      const { key } = taskOf(lesson, 'choice');
      expect(lesson.manifest.title.includes('exo') ? 'exo' : 'endo').toBe(key.answer);
    }
  });

  it('gives the same product from either face of the tert-butyl cation', () => {
    const lesson = fixture('r2-sn1');
    const { key } = taskOf(lesson, 'choice');
    expect([key.id, key.answer, key.step]).toEqual(['EX-R2-FACES', 'The same product', 's2']);
  });
});

/** A lesson with the exercises of its density.json, as the app joins them. */
function withDensity(name: string): Lesson {
  const lesson = fixture(name);
  const density = JSON.parse(readFileSync(join(FIXTURES, name, 'density.json'), 'utf8'));
  lesson.manifest.exercises = [...lesson.manifest.exercises!, ...density.exercises];
  return lesson;
}

describe('arrows against the density change', () => {
  const compared = (lesson: Lesson) => exercisesOf(lesson).at(-1)!;
  const keyOf = (lesson: Lesson) => compared(lesson).tasks[0].key as CompareKey;

  it('comes last, shows a frame on the path, and keeps the arrow exercise\'s sets', () => {
    for (const name of ['r1-sn2', 'r6-diels-alder']) {
      const lesson = withDensity(name);
      const key = keyOf(lesson);
      const path = lesson.steps[0].manifest.segments.find((segment) => segment.kind === 'path')!;
      expect(key.id).toBe('EX-D-COMPARE');
      expect(key.regions.frame).toBeGreaterThan(path.start);
      expect(key.regions.frame).toBeLessThan(path.end);
      const drawn = exercisesOf(lesson).find(({ tasks }) => /EX-R\d-ARROWS/.test(tasks[0].key.id))!.tasks[0].key as CompareKey;
      expect(key.sets).toEqual(drawn.sets);
      expect(new Run(compared(lesson), lesson).words.prompt).toContain('blue');
    }
  });

  it('reads the SN2 as electrons going from the oxygen to the bromine', () => {
    const lesson = withDensity('r1-sn2');
    const key = keyOf(lesson);
    const [step] = lesson.steps;
    expect(agreement(key, step, lesson.elements)).toMatch(/start, by this frame: O −0\.\d\d.*end: Br \+0\.\d\d.*not blue/);
    const [breaking, attack] = key.sets[0] as Move[];
    expect(mapError([breaking, attack], key, step, lesson.elements)).toBeNull();
    // the arrows drawn backwards: from the bromine, and onto the oxygen
    expect(mapError([[['lp', 2], ['bond', 1, 2]]], key, step, lesson.elements)).toContain('starts at Br, where electrons have gathered');
    expect(mapError([[['bond', 1, 5], ['lp', 5]]], key, step, lesson.elements)).toContain('ends on O, which has lost');
  });

  it('reads the Diels-Alder as three double bonds lost and three bonds gained, whichever way round the ring', () => {
    const lesson = withDensity('r6-diels-alder');
    const key = keyOf(lesson);
    const [step] = lesson.steps;
    const words = agreement(key, step, lesson.elements);
    expect(words.match(/C=C −0\.\d\d/g)).toHaveLength(3);
    expect(words.match(/C[–=]C \+0\.\d\d/g)).toHaveLength(3);
    for (const set of key.sets as Move[][]) expect(mapError(set, key, step, lesson.elements)).toBeNull();
    expect(mapError([[['bond', 1, 2], ['bond', 0, 1]]], key, step, lesson.elements)).toContain('where electrons have gathered');
  });
});

describe('drawing arrows', () => {
  const lesson = fixture('r1-sn2');
  const task = taskOf(lesson, 'arrows');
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
    const ring = taskOf(da, 'arrows');
    expect(ring.key.sets).toHaveLength(2);
    expect(arrow(ring.key.sets[1] as Move[], ring.key.sets as Move[][]).measured).toBe(1);
  });
});

describe('storyboard', () => {
  it('shows each step at its approach, 25 %, TS, 75 % and departure, on the computed path', async () => {
    const { keyframes } = await import('../src/storyboard');
    const sn2 = fixture('r1-sn2').steps[0];
    expect(keyframes(sn2).map((pick) => pick.name)).toEqual(['approach', '25 %', 'TS', '75 %', 'departure']);
    expect(keyframes(sn2).find((pick) => pick.name === 'TS')!.frame).toBe(sn2.manifest.ts_frame);
    const bridged = fixture('r7b-epoxide-acid').steps[1]; // an interpolated bridge, then the IRC
    const frames = keyframes(bridged).map((pick) => pick.frame);
    expect(frames).toEqual([...frames].sort((a, b) => a - b));
    expect(frames[1]).toBeGreaterThanOrEqual(65);
  });
});
