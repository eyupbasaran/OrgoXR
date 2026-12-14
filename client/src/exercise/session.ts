// The exercise flow, without the scene: which exercises a lesson offers, the tasks of each, and the loop
// every task follows on both devices (docs/plan/07-exercise-catalog.md §2, FR-X04): the student commits an
// answer and checks it; a wrong answer may ask for a hint, in two levels; after three wrong attempts the
// answer is shown. The words a student reads are here too, so the headset and the desktop say the same.
//
// - A stereochemistry lesson offers one exercise per isomer: for each stereocentre, turn the molecule so the
//   lowest-priority group points away (EX-S02), then call the centre R or S (EX-S01).
// - An E2 lesson offers the anti-periplanar exercise (EX-R3-ANTI): turn the front carbon until the C–H the
//   base pulls on and the C–leaving group bond are anti-periplanar; the elimination plays only then.
import type { ExerciseKey, Lesson } from '../lesson/package';
import type { Verdict } from './validators';

export type OrientKey = Extract<ExerciseKey, { validator: 'VAL-ORIENT' }>;
export type LabelKey = Extract<ExerciseKey, { validator: 'VAL-CIP' }>;
export type TwistKey = Extract<ExerciseKey, { validator: 'VAL-DIHEDRAL' }>;
export type Task = { kind: 'orient'; key: OrientKey } | { kind: 'label'; key: LabelKey } | { kind: 'twist'; key: TwistKey };

/** One exercise: the step it is set on (an isomer, or the reaction step) and its tasks in order. */
export interface Exercise {
  step: string;
  tasks: Task[];
}

export const ATTEMPTS = 3; // wrong answers before the answer is shown

/** The exercises of a lesson, from its answer keys: one per step, its tasks in the keys' order. */
export function exercisesOf(lesson: Lesson): Exercise[] {
  const found: Exercise[] = [];
  for (const key of lesson.manifest.exercises ?? []) {
    const task: Task = key.validator === 'VAL-ORIENT' ? { kind: 'orient', key }
      : key.validator === 'VAL-CIP' ? { kind: 'label', key } : { kind: 'twist', key };
    const last = found[found.length - 1];
    if (last?.step === key.step) last.tasks.push(task);
    else found.push({ step: key.step, tasks: [task] });
  }
  return found;
}

export type Tone = 'plain' | 'good' | 'bad';
export type Outcome = 'open' | 'passed' | 'shown';

/** What the student reads for a task. */
export interface Words {
  title: string; // the template, as the panel heads the task
  prompt: string;
  hints: [string, string];
  passed: string;
  failed: (measured: number | null) => string;
  shown: string;
}

/** The words of a task in `lesson`. */
export function wordsFor(task: Task, lesson: Lesson, centres: number): Words {
  const { atoms } = lesson.manifest;
  const name = (row: number) => (atoms[row].element === 'H' ? 'H' : `${atoms[row].element}${atoms[row].map}`);
  if (task.kind === 'orient') {
    const where = centres > 1 ? `on ${name(task.key.centre)}` : 'on the highlighted carbon';
    return {
      title: 'Orient',
      prompt: `Turn the molecule so the lowest-priority group ${where} points straight away from you.`,
      hints: ['Lowest priority means the lowest atomic number on the atoms bonded to the centre: here, the hydrogen.',
        'The hydrogen is highlighted. Turn until it sits right behind the carbon.'],
      passed: 'The lowest-priority group points away. Now read the other three.',
      failed: (measured) => `Not yet: that bond is ${Math.round(measured ?? 0)}° from pointing straight away `
        + `(${Math.round(task.key.tolerance)}° or less passes).`,
      shown: 'Like this: the hydrogen straight behind the carbon, pointing away from you.',
    };
  }
  if (task.kind === 'label') {
    const turn = task.key.answer === 'R' ? 'clockwise' : 'anticlockwise';
    return {
      title: 'Label',
      prompt: `With the lowest priority away from you, follow priorities 1 → 2 → 3 around ${name(task.key.centre)}. `
        + 'Is the centre R or S?',
      hints: ['Rank the atoms bonded to the centre by atomic number. For a tie, compare the atoms one bond further out.',
        'The priorities are numbered. 1 → 2 → 3 clockwise is R; anticlockwise is S.'],
      passed: `Right: 1 → 2 → 3 runs ${turn}, so it is ${task.key.answer}.`,
      failed: () => 'Not quite. Trace 1 → 2 → 3 again with the lowest priority pointing away.',
      shown: `It is ${task.key.answer}: 1 → 2 → 3 runs ${turn}.`,
    };
  }
  const [h, , , leaving] = task.key.dihedral;
  const bond = `C–${atoms[leaving].element}`;
  return {
    title: 'Set the conformation',
    prompt: `The base pulls on the highlighted ${name(h)}. Turn the front carbon until its ${bond} bond is `
      + `anti-periplanar to that C–H bond. The elimination plays only then.`,
    hints: [`Anti-periplanar: the H and the ${atoms[leaving].element} lie in one plane, on opposite sides of the C–C bond.`,
      `Look down the C–C bond (Newman view): the H and the ${atoms[leaving].element} must point in opposite `
        + 'directions, 180° apart.'],
    passed: `Anti-periplanar: the C–H and ${bond} bonds line up, so the elimination can run.`,
    failed: (measured) => `Not yet: H–C–C–${atoms[leaving].element} is ${Math.round(Math.abs(measured ?? 0))}°; `
      + 'anti-periplanar is 180°.',
    shown: 'This is the anti-periplanar conformation.',
  };
}

/** A student's way through one exercise: the task they are on, and how it has gone. */
export class Run {
  index = 0;
  attempts = 0;
  hints = 0;
  outcome: Outcome = 'open';
  feedback = '';
  tone: Tone = 'plain';
  private readonly centres: number;

  constructor(readonly exercise: Exercise, private readonly lesson: Lesson) {
    this.centres = new Set(exercise.tasks.map((task) => ('centre' in task.key ? task.key.centre : -1))).size;
  }

  get task(): Task {
    return this.exercise.tasks[this.index];
  }

  get words(): Words {
    return wordsFor(this.task, this.lesson, this.centres);
  }

  get last(): boolean {
    return this.index === this.exercise.tasks.length - 1;
  }

  /** Record a checked answer. After the last allowed wrong one, the answer is shown. */
  check(verdict: Verdict): void {
    if (this.outcome !== 'open') return;
    this.attempts++;
    if (verdict.passed) {
      this.outcome = 'passed';
      [this.feedback, this.tone] = [this.words.passed, 'good'];
    } else if (this.attempts >= ATTEMPTS) {
      this.show();
    } else {
      [this.feedback, this.tone] = [this.words.failed(verdict.measured), 'bad'];
    }
  }

  /** The next hint level, up to two. */
  hint(): void {
    if (this.outcome === 'open') this.hints = Math.min(this.hints + 1, 2);
  }

  show(): void {
    this.outcome = 'shown';
    [this.feedback, this.tone] = [this.words.shown, 'plain'];
  }

  /** On to the next task; false when the exercise is over. */
  next(): boolean {
    if (this.last) return false;
    this.index++;
    this.attempts = 0;
    this.hints = 0;
    this.outcome = 'open';
    [this.feedback, this.tone] = ['', 'plain'];
    return true;
  }
}
