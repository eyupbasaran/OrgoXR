// The exercise flow, without the scene: which exercises a lesson offers, the tasks of each, and the loop
// every task follows on both devices (docs/plan/07-exercise-catalog.md §2, FR-X04): the student commits an
// answer and checks it; a wrong answer may ask for a hint, in two levels; after three wrong attempts the
// answer is shown. The words a student reads are here too, so the headset and the desktop say the same.
//
// - A stereochemistry lesson offers one exercise per isomer: for each stereocentre, turn the molecule so the
//   lowest-priority group points away (EX-S02), pick the four groups in priority order (EX-S03), then call
//   the centre R or S (EX-S01).
// - A reaction or conformation lesson offers one exercise per key: predict the product (R/S, E/Z), pick the
//   atom the reagent bonds to, or turn a bond into a conformation. A key with `then: 'play'` plays its step
//   once answered, so the student sees the prediction checked against the computed path.
import type { ArrowSiteKey, ExerciseKey, Lesson, Step } from '../lesson/package';
import type { Move, Verdict } from './validators';

export type OrientKey = Extract<ExerciseKey, { validator: 'VAL-ORIENT' }>;
export type LabelKey = Extract<ExerciseKey, { validator: 'VAL-CIP' }>;
export type TwistKey = Extract<ExerciseKey, { validator: 'VAL-DIHEDRAL' }>;
export type RankKey = Extract<ExerciseKey, { validator: 'VAL-RANK' }>;
export type ChoiceKey = Extract<ExerciseKey, { validator: 'VAL-CHOICE' }>;
export type ArrowKey = Extract<ExerciseKey, { validator: 'VAL-ARROW' }>;
export type Task = { kind: 'orient'; key: OrientKey } | { kind: 'label'; key: LabelKey } | { kind: 'twist'; key: TwistKey }
  | { kind: 'rank'; key: RankKey } | { kind: 'choice'; key: ChoiceKey } | { kind: 'pick'; key: ChoiceKey }
  | { kind: 'arrows'; key: ArrowKey };

/** One exercise: the step it is set on (an isomer, or the reaction step) and its tasks in order. */
export interface Exercise {
  step: string;
  tasks: Task[];
}

export const ATTEMPTS = 3; // wrong answers before the answer is shown

function taskOf(key: ExerciseKey): Task {
  switch (key.validator) {
    case 'VAL-ORIENT': return { kind: 'orient', key };
    case 'VAL-CIP': return { kind: 'label', key };
    case 'VAL-DIHEDRAL': return { kind: 'twist', key };
    case 'VAL-RANK': return { kind: 'rank', key };
    case 'VAL-ARROW': return { kind: 'arrows', key };
    default: return key.options.every((option) => typeof option === 'number') ? { kind: 'pick', key } : { kind: 'choice', key };
  }
}

/** The exercises of a lesson, from its answer keys: an isomer's keys make one exercise; any other key makes
 * one of its own. */
export function exercisesOf(lesson: Lesson): Exercise[] {
  const still = new Set(lesson.steps.filter((step) => step.manifest.kind === 'static').map((step) => step.manifest.id));
  const found: Exercise[] = [];
  for (const key of lesson.manifest.exercises ?? []) {
    const last = found[found.length - 1];
    if (still.has(key.step) && last?.step === key.step) last.tasks.push(taskOf(key));
    else found.push({ step: key.step, tasks: [taskOf(key)] });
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
  const watch = task.key.then === 'play' ? ' Watch it happen.' : '';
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
  if (task.kind === 'rank') {
    return {
      title: 'Rank',
      prompt: `Pick the four groups on ${name(task.key.centre)}, from the highest CIP priority to the lowest.`,
      hints: ['Compare the atoms bonded to the centre by atomic number: the higher, the higher the priority.',
        'For a tie, list what each tied atom carries, highest first, and compare those lists.'],
      passed: 'Right: that is the CIP order.',
      failed: (measured) => `${measured ?? 0} of 4 in their place. Pick all four again.`,
      shown: 'The CIP order is numbered on the atoms.',
    };
  }
  if (task.kind === 'label') {
    const turn = task.key.answer === 'R' ? 'clockwise' : 'anticlockwise';
    if (task.key.id === 'EX-R1-PRODUCT') {
      return {
        title: 'Predict the product',
        prompt: `The nucleophile comes in behind ${name(task.key.centre)} as the leaving group goes. `
          + 'Will the product\'s stereocentre be R or S?',
        hints: ['Backside attack turns the carbon inside out, like an umbrella in the wind.',
          'The new group takes the leaving group\'s priority here, so inversion of the shape flips the label.'],
        passed: `Right: the product is ${task.key.answer}.${watch}`,
        failed: () => 'Not quite. Think about which side the nucleophile ends up on.',
        shown: `The product is ${task.key.answer}.${watch}`,
      };
    }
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
  if (task.kind === 'arrows') {
    const count = task.key.sets[0].length;
    return {
      title: 'Draw the arrows',
      prompt: 'Draw the curved arrows of this step: pick where each electron pair starts (an atom, for its lone pair, '
        + 'or a bond), then where it goes (an atom, or a bond).',
      hints: ['Arrows start at electrons, a lone pair or a bond, and end where they go: a new bond, or a lone pair.',
        `This step needs ${count} arrow${count > 1 ? 's' : ''}. The bonds that form and break are highlighted.`],
      passed: `Right: these are the textbook arrows.${watch}`,
      failed: () => 'Not quite.',
      shown: `These are the arrows.${watch}`,
    };
  }
  if (task.kind === 'choice') {
    return {
      title: 'Predict the product',
      prompt: 'The base takes the H anti to the leaving group, from this conformer. Will the alkene be E or Z?',
      hints: ['In an E2 the groups on the two carbons keep their sides: the alkene is this conformer, flattened.',
        'Look down the C–C bond: the groups on the same side now end up on the same side of the double bond.'],
      passed: `Right: the ${task.key.answer} alkene.${watch}`,
      failed: () => 'Not quite. Compare where the two methyl groups sit, looking down the C–C bond.',
      shown: `The ${task.key.answer} alkene forms.${watch}`,
    };
  }
  if (task.kind === 'pick') {
    const answer = name(task.key.answer as number);
    if (task.key.id === 'EX-R5-REGIO') {
      return {
        title: 'Predict',
        prompt: 'BH₃ adds across the C=C bond. Which carbon will boron bond to? Pick it.',
        hints: ['Boron goes where it is less crowded, and the other carbon carries the partial positive charge better.',
          'The less substituted carbon of the alkene (anti-Markovnikov).'],
        passed: `Right: boron bonds to ${answer}, the less substituted carbon.${watch}`,
        failed: () => 'Not quite: think about crowding, and where a partial positive charge is better supported.',
        shown: `Boron bonds to ${answer}, the less substituted carbon.${watch}`,
      };
    }
    const acid = task.key.condition === 'acid';
    return {
      title: 'Predict',
      prompt: acid ? 'Under acid, methanol opens the protonated epoxide. Which ring carbon will it attack? Pick it.'
        : 'Under base, the nucleophile opens the epoxide. Which ring carbon will it attack? Pick it.',
      hints: acid ? ['Under acid the C–O bond to the more substituted carbon is weaker: that carbon carries more positive charge.',
        'The more substituted carbon.']
        : ['Under base the nucleophile attacks as in an SN2, where it meets the least crowding.', 'The less substituted carbon.'],
      passed: `Right: it attacks ${answer}.${watch}`,
      failed: () => (acid ? 'Not quite: under acid, think charge rather than crowding.'
        : 'Not quite: under base, think crowding.'),
      shown: `It attacks ${answer}.${watch}`,
    };
  }
  if (task.key.id === 'EX-C01' || task.key.id === 'EX-C02') {
    const anti = task.key.id === 'EX-C01';
    const [first, , , last] = task.key.dihedral;
    const ends = `the ${name(first)} and ${name(last)} methyl groups`;
    return {
      title: 'Set the conformation',
      prompt: anti ? `Turn the front carbon until ${ends} are anti (180° apart).`
        : `Turn the front carbon until ${ends} are gauche (about 60° apart).`,
      hints: ['Look down the C2–C3 bond (Newman view): the front carbon\'s three groups turn together.',
        anti ? 'Anti: the two methyls point in opposite directions.' : 'Gauche: the two methyls are neighbours, one position apart.'],
      passed: anti ? 'Anti: the lowest-energy conformation.' : 'Gauche: about 0.9 kcal/mol above anti, by experiment.',
      failed: (measured) => `Not yet: the C–C–C–C dihedral is ${Math.round(Math.abs(measured ?? 0))}°.`,
      shown: anti ? 'This is anti.' : 'This is gauche.',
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
  picked: number[] = []; // atoms picked so far, in a rank task
  drawn: Move[] = []; // arrows drawn so far, in an arrow task
  pending: ArrowSiteKey | null = null; // where the arrow being drawn starts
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
    this.picked = [];
    this.drawn = [];
    this.pending = null;
    this.outcome = 'open';
    [this.feedback, this.tone] = ['', 'plain'];
    return true;
  }
}

/** Why a set of drawn arrows is wrong, in the error types students make most (catalog §2, VAL-ARROW): an arrow
 * from no electrons, electrons sent to an atom that is not a neighbour, arrows missing or too many; else the
 * set simply does not turn the reactants into the products. `step` is the step the arrows are drawn on, and
 * `pairs` the lone pairs of each atom at its start. */
export function arrowError(drawn: Move[], key: ArrowKey, step: Step, pairs: number[]): string {
  const present = new Set(step.manifest.bonds.filter((bond) => bond.order_start >= 0.5).map((bond) => bond.atoms.join('-')));
  const atomsOf = (site: ArrowSiteKey) => (site[0] === 'lp' ? [site[1]] : [site[1], site[2]]);
  for (const [source, sink] of drawn) {
    if (source[0] === 'lp' && (pairs[source[1]] ?? 0) < 1) {
      return 'An arrow starts at an atom with no lone pair. Arrows start at electrons: a lone pair or a bond.';
    }
    if (source[0] === 'bond' && !present.has(`${source[1]}-${source[2]}`)) {
      return 'An arrow starts at a bond that is not there yet. Arrows start at electrons the reactants have.';
    }
    if (!atomsOf(sink).some((atom) => atomsOf(source).includes(atom))) {
      return 'An arrow sends electrons to atoms its start is not part of: electrons move to a neighbouring atom or bond.';
    }
  }
  const needed = key.sets[0].length;
  if (drawn.length < needed) return `Some arrows are missing: this step moves ${needed} electron pairs.`;
  if (drawn.length > needed) return `There are more arrows than electron pairs that move: this step moves ${needed}.`;
  return 'These arrows do not turn the reactants into the products. Look at which bonds form and which break.';
}
