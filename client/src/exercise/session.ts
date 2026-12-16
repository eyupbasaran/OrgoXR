// The exercise flow, without the scene: which exercises a lesson offers, the tasks of each, and the loop
// every task follows on both devices (docs/plan/07-exercise-catalog.md §2, FR-X04): the student commits an
// answer and checks it; a wrong answer may ask for a hint, in two levels; after three wrong attempts the
// answer is shown. The words a student reads are here too, so the headset and the desktop say the same.
//
// - A stereochemistry lesson offers one exercise per isomer: for each stereocentre, turn the molecule so the
//   lowest-priority group points away (EX-S02), pick the four groups in priority order (EX-S03), then call
//   the centre R or S (EX-S01).
// - A reaction or conformation lesson offers one exercise per key: predict the product (R/S, E/Z, endo or exo,
//   what each face gives), pick the atom the reagent bonds to, turn a bond into a conformation, draw the arrows,
//   bring the nucleophile in, find a point on the energy profile, run a ring flip to the right chair, or rank
//   conformations by energy, or draw the arrows that account for the density change. A key with `then: 'play'` plays its step once answered, so the student sees the
//   prediction checked against the computed path.
import type { ArrowSiteKey, ExerciseKey, Lesson, Regions, Step } from '../lesson/package';
import type { Move, Verdict } from './validators';

export type OrientKey = Extract<ExerciseKey, { validator: 'VAL-ORIENT' }>;
export type LabelKey = Extract<ExerciseKey, { validator: 'VAL-CIP'; centre: number }>;
export type BothKey = Extract<ExerciseKey, { validator: 'VAL-CIP'; centres: [number, number] }>;
export type SwapKey = LabelKey & { groups: number[][] };
export type SuperposeKey = Extract<ExerciseKey, { validator: 'VAL-RMSD' }>;
export type PoseKey = Extract<ExerciseKey, { validator: 'VAL-POSE' }>;
export type NewmanKey = PoseKey & Required<Pick<PoseKey, 'conformation' | 'newman'>>;
export type TwistKey = Extract<ExerciseKey, { validator: 'VAL-DIHEDRAL' }>;
export type RankKey = Extract<ExerciseKey, { validator: 'VAL-RANK' }> & { centre: number; answer: number[] };
export type OrderKey = Extract<ExerciseKey, { validator: 'VAL-RANK' }> & { items: Record<string, number>; answer: string[] };
export type ChoiceKey = Extract<ExerciseKey, { validator: 'VAL-CHOICE' }>;
export type RelationKey = ChoiceKey & { other: string; options: string[]; answer: string };
export type ArrowKey = Extract<ExerciseKey, { validator: 'VAL-ARROW' }>;
export type EzKey = Extract<ExerciseKey, { validator: 'VAL-EZ' }>;
export type ProfileKey = Extract<ExerciseKey, { validator: 'VAL-PROFILE' }>;
export type ApproachKey = Extract<ExerciseKey, { validator: 'VAL-APPROACH' }>;
export type ChairKey = Extract<ExerciseKey, { validator: 'VAL-AXEQ' }>;
export type Task = { kind: 'orient'; key: OrientKey } | { kind: 'label'; key: LabelKey } | { kind: 'twist'; key: TwistKey }
  | { kind: 'rank'; key: RankKey } | { kind: 'choice'; key: ChoiceKey } | { kind: 'pick'; key: ChoiceKey }
  | { kind: 'arrows'; key: ArrowKey } | { kind: 'order'; key: OrderKey } | { kind: 'ez'; key: EzKey }
  | { kind: 'profile'; key: ProfileKey } | { kind: 'approach'; key: ApproachKey } | { kind: 'chair'; key: ChairKey }
  | { kind: 'both'; key: BothKey } | { kind: 'swap'; key: SwapKey } | { kind: 'superpose'; key: SuperposeKey }
  | { kind: 'relation'; key: RelationKey } | { kind: 'pose'; key: PoseKey } | { kind: 'newman'; key: NewmanKey };
/** Types whose keys, one after another, make one exercise of several tasks, each on its own isomer or pair. */
const JOINED = new Set(['EX-S04', 'EX-S05', 'EX-S06', 'EX-S07', 'EX-S08', 'EX-S09']);
/** The tasks that move along the lesson's frames, by the dial, rather than show one frame. */
export const ALONG = new Set<Task['kind']>(['profile', 'chair', 'order']);

/** One exercise: the step it is set on (an isomer, or the reaction step) and its tasks in order. */
export interface Exercise {
  step: string;
  tasks: Task[];
}

export const ATTEMPTS = 3; // wrong answers before the answer is shown

function taskOf(key: ExerciseKey): Task {
  switch (key.validator) {
    case 'VAL-ORIENT': return { kind: 'orient', key };
    case 'VAL-CIP':
      if ('centres' in key) return { kind: 'both', key };
      return key.groups ? { kind: 'swap', key: key as SwapKey } : { kind: 'label', key };
    case 'VAL-RMSD': return { kind: 'superpose', key };
    case 'VAL-POSE': return key.conformation && key.newman ? { kind: 'newman', key: key as NewmanKey } : { kind: 'pose', key };
    case 'VAL-DIHEDRAL': return { kind: 'twist', key };
    case 'VAL-RANK': return key.items ? { kind: 'order', key: key as OrderKey } : { kind: 'rank', key: key as RankKey };
    case 'VAL-ARROW': return { kind: 'arrows', key };
    case 'VAL-EZ': return { kind: 'ez', key };
    case 'VAL-PROFILE': return { kind: 'profile', key };
    case 'VAL-APPROACH': return { kind: 'approach', key };
    case 'VAL-AXEQ': return { kind: 'chair', key };
    case 'VAL-CHOICE':
      if (key.other) return { kind: 'relation', key: key as RelationKey };
      return key.options.every((option) => typeof option === 'number') ? { kind: 'pick', key } : { kind: 'choice', key };
  }
}

/** Every frame's energy (kcal/mol), counted through the lesson's steps in order, as the profile tasks count them. */
export function energiesOf(lesson: Lesson): number[] {
  return lesson.steps.flatMap((step) => Array.from(step.energy));
}

/** The step and its frame that a frame counted through the lesson falls on. */
export function frameOf(lesson: Lesson, through: number): { step: number; frame: number } {
  let frame = Math.max(Math.round(through), 0);
  let step = 0;
  while (step < lesson.steps.length - 1 && frame >= lesson.steps[step].frames) {
    frame -= lesson.steps[step].frames;
    step++;
  }
  return { step, frame: Math.min(frame, lesson.steps[step].frames - 1) };
}

/** Whether atom `row` is a methyl carbon: a carbon with three hydrogens, by the lesson's first step's bonds. */
function methyl(lesson: Lesson, row: number): boolean {
  const { atoms } = lesson.manifest;
  const hydrogens = lesson.steps[0].manifest.bonds
    .filter((bond) => bond.atoms.includes(row) && atoms[bond.atoms[0] === row ? bond.atoms[1] : bond.atoms[0]].element === 'H');
  return atoms[row].element === 'C' && hydrogens.length === 3;
}

/** The name a student reads for a nucleophile, from its atoms. */
function nucleophileName(elements: string[]): string {
  const formula = [...elements].sort().join('');
  return ({ HO: 'hydroxide', CN: 'cyanide', Cl: 'chloride', Br: 'bromide', I: 'iodide' } as Record<string, string>)[formula]
    ?? 'nucleophile';
}

const kcal = (value: number) => value.toFixed(1);

/** The arrows drawn, with a double bond's arrow to a bridging atom (Br₂ on an alkene) settled: both its carbons bond to
 * that atom, so where it was drawn does not say which bond it makes. When another arrow makes the same one, this one
 * makes the other, if that forms too (`forms`) and nothing else makes it. */
export function settled(drawn: readonly Move[], forms: (a: number, b: number) => boolean): Move[] {
  const bond = (a: number, b: number): ArrowSiteKey => ['bond', Math.min(a, b), Math.max(a, b)];
  const same = (a: ArrowSiteKey, b: ArrowSiteKey) => JSON.stringify(a) === JSON.stringify(b);
  const moves = drawn.map((move): Move => [...move]);
  moves.forEach((move, k) => {
    const [source, sink] = move as [ArrowSiteKey, ArrowSiteKey];
    if (source[0] !== 'bond' || sink[0] !== 'bond') return;
    const ends = [source[1], source[2]];
    const atom = [sink[1], sink[2]].find((row) => !ends.includes(row));
    const end = ends.find((row) => sink.includes(row));
    if (atom === undefined || end === undefined) return;
    const free = ends[0] === end ? ends[1] : ends[0];
    const taken = (site: ArrowSiteKey) => moves.some((other, n) => n !== k && same(other[1] as ArrowSiteKey, site));
    if (taken(sink) && forms(free, atom) && !taken(bond(free, atom))) moves[k] = [source, bond(free, atom)];
  });
  return moves;
}

/** The exercises of a lesson, from its answer keys: an isomer's orient, rank and label keys make one exercise; the keys
 * of one stereochemistry type in a row (EX-S04 to S09: each isomer, or pair) make another; any other key makes one of
 * its own. */
export function exercisesOf(lesson: Lesson): Exercise[] {
  const still = new Set(lesson.steps.filter((step) => step.manifest.kind === 'static').map((step) => step.manifest.id));
  const found: Exercise[] = [];
  for (const key of lesson.manifest.exercises ?? []) {
    const last = found[found.length - 1];
    const before = last?.tasks[last.tasks.length - 1].key.id;
    const isomer = still.has(key.step) && last?.step === key.step && !JOINED.has(key.id) && !JOINED.has(before ?? '');
    if (isomer || (JOINED.has(key.id) && before === key.id)) last.tasks.push(taskOf(key));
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
  if (task.kind === 'both') {
    const [a, b] = task.key.centres.map(name);
    const [la, lb] = task.key.answer.split(',');
    const source = lesson.steps.find((step) => step.manifest.id === task.key.step)?.manifest.from ?? '';
    const meso = lesson.manifest.stereo?.chiral[source] === false ? ' Each half mirrors the other: a meso compound.' : '';
    return {
      title: 'Label',
      prompt: `Assign R or S to both stereocentres, ${a} and ${b}.`,
      hints: ['Label each centre on its own: its lowest priority away from you, then follow 1 → 2 → 3.',
        'Turn the molecule until the H on one centre points away, read it, then do the same for the other.'],
      passed: `Right: ${a} is ${la} and ${b} is ${lb}.${meso}`,
      failed: () => 'Not quite. Check each centre on its own.',
      shown: `${a} is ${la} and ${b} is ${lb}.${meso}`,
    };
  }
  if (task.kind === 'swap') {
    const target = task.key.answer;
    const now = target === 'R' ? 'S' : 'R';
    return {
      title: 'Modify',
      prompt: `This centre is ${now}. Swap two of its groups to make it ${target}: pick one group, then another. Then check.`,
      hints: ['Swapping any two groups on a stereocentre turns its configuration over.',
        'Any two will do: pick two of the atoms bonded to the highlighted centre.'],
      passed: `Right: it is ${target} now. Each swap of two groups turns R into S, or S into R.`,
      failed: () => `Not yet: it is still ${now}. An even number of swaps leaves it as it was.`,
      shown: `One swap does it: it is ${target} now.`,
    };
  }
  if (task.kind === 'superpose') {
    const can = task.key.answer === 'superimposable';
    return {
      title: 'Superimpose',
      prompt: 'Turn the left molecule until it lies exactly on the right one, then check; or say that it cannot be done.',
      hints: ['Match one group at a time: first the heaviest atom, then turn about that bond.',
        'A chiral molecule never lies on its mirror image, however it is turned.'],
      passed: can ? 'Right: they are the same molecule, turned.'
        : `Right: they are mirror images, enantiomers. The closest they come is ${task.key.closest ?? '?'} Å.`,
      failed: (measured) => (measured === null ? 'They can be superimposed: keep turning the left one.'
        : `Not yet: the atoms are ${measured.toFixed(2)} Å apart on average (${task.key.tolerance} or less passes).`),
      shown: can ? 'Like this: the same molecule, turned.'
        : `They cannot: they are mirror images, enantiomers. The closest they come is ${task.key.closest ?? '?'} Å.`,
    };
  }
  if (task.kind === 'relation') {
    const why: Record<string, string> = {
      identical: 'identical: it has stereocentres but is its own mirror image, a meso compound',
      enantiomers: 'enantiomers: mirror images that do not superimpose',
      diastereomers: 'diastereomers: stereoisomers that are not mirror images',
    };
    const said = why[task.key.answer] ?? task.key.answer;
    return {
      title: 'Compare',
      prompt: task.key.mirror ? 'The right molecule is the mirror image of the left. Are they identical, enantiomers or diastereomers?'
        : 'How are these two isomers related: identical, enantiomers or diastereomers?',
      hints: ['Compare the configuration at each stereocentre, or double bond, one by one.',
        'Every centre inverted: enantiomers. Some but not all: diastereomers. A molecule can be its own mirror image.'],
      passed: `Right: ${said}.`,
      failed: () => 'Not quite. Compare the centres one by one.',
      shown: `They are ${said}.`,
    };
  }
  if (task.kind === 'pose') {
    return {
      title: 'Orient',
      prompt: 'Turn the molecule until it looks like the drawing beside it: wedges towards you, dashes away, plain bonds flat.',
      hints: ['A wedge points towards you, a dashed wedge away from you; the plain bonds lie in the plane of the page.',
        'First turn the wedged group towards you, then turn the molecule in the screen\'s plane until the flat bonds match.'],
      passed: 'Right: this is the view the drawing shows.',
      failed: (measured) => `Not yet: ${Math.round(measured ?? 0)}° from the drawing's view (${task.key.tolerance}° or less passes).`,
      shown: 'This is the view the drawing shows.',
    };
  }
  if (task.kind === 'newman') {
    return {
      title: 'Set the conformation',
      prompt: 'Make the 3D model match the Newman projection: turn the front carbon, then look down the C–C bond as drawn.',
      hints: ['In the projection the front carbon is the point where three bonds meet; the back carbon is the circle.',
        'Set the angle between the two groups first, then Newman view, then turn in the screen\'s plane until the back one points as drawn.'],
      passed: 'Right: the conformation and the view both match the drawing.',
      failed: () => 'Not yet.',
      shown: 'This is the conformation and the view the drawing shows.',
    };
  }
  if (task.kind === 'ez' && task.key.id === 'EX-S09') {
    return {
      title: 'Label',
      prompt: 'Is this alkene E or Z?',
      hints: ['On each carbon of the C=C, find the group of higher CIP priority.',
        'Both higher groups on the same side: Z (zusammen). On opposite sides: E (entgegen).'],
      passed: `Right: ${task.key.answer}.`,
      failed: () => 'Not quite. Compare the higher-priority groups on the two carbons.',
      shown: `It is ${task.key.answer}.`,
    };
  }
  if (task.kind === 'arrows' && task.key.regions) {
    const count = task.key.sets[0].length;
    const step = lesson.steps.find((item) => item.manifest.id === task.key.step)!;
    const agrees = agreement(task.key as CompareKey, step, atoms.map((atom) => atom.element));
    return {
      title: 'Follow the electrons',
      prompt: 'The colours compare the density here with the start of the step: electrons have gathered where it is blue and left '
        + 'where it is red. Draw the curved arrows that account for it.',
      hints: ['Arrows start where electrons leave, so look for red; they end where electrons go.',
        `This step needs ${count} arrow${count > 1 ? 's' : ''}. The bonds that form and break are highlighted.`],
      passed: `Right. ${agrees}${watch}`,
      failed: () => 'Not quite.',
      shown: `These are the arrows. ${agrees}${watch}`,
    };
  }
  if (task.kind === 'arrows') {
    const count = task.key.sets[0].length;
    return {
      title: 'Draw the arrows',
      prompt: 'Draw the curved arrows of this step: drag from where each electron pair starts (an atom, for its lone '
        + 'pair, or a bond) to where it goes (an atom, or a bond), or pick the two in turn.',
      hints: ['Arrows start at electrons, a lone pair or a bond, and end where they go: a new bond, or a lone pair.',
        `This step needs ${count} arrow${count > 1 ? 's' : ''}. The bonds that form and break are highlighted.`],
      passed: `Right: these are the textbook arrows.${watch}`,
      failed: () => 'Not quite.',
      shown: `These are the arrows.${watch}`,
    };
  }
  if (task.kind === 'ez') {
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
  if (task.kind === 'choice' && task.key.id === 'EX-R2-FACES') {
    const same = task.key.answer === 'The same product';
    const why = same ? 'the new carbon is no stereocentre, so both faces give the same product'
      : 'the two faces give mirror images, a racemic mixture';
    return {
      title: 'Predict',
      prompt: 'Water can attack the flat carbocation from either face. What do the two faces give?',
      hints: ['Top and bottom attack give different products only if the carbon becomes a stereocentre.',
        'Count the different groups on that carbon once water has bonded to it.'],
      passed: `Right: ${why}.${watch}`,
      failed: () => 'Not quite: is the carbon a stereocentre once water has bonded?',
      shown: `${why[0].toUpperCase()}${why.slice(1)}.${watch}`,
    };
  }
  if (task.kind === 'choice' && task.key.id === 'EX-R4-PRODUCT') {
    return {
      title: 'Predict the product',
      prompt: 'The bromide now opens the bromonium ion. Will the two C–Br bonds of the product be cis or trans?',
      hints: ['The first bromine covers one face of the ring, so the bromide cannot come in on that side.',
        'The bromide attacks a highlighted carbon from the back of its C–Br bond: the face opposite the first bromine.'],
      passed: `Right: ${task.key.answer}, an anti addition.${watch}`,
      failed: () => 'Not quite. Which face is still open, with the first bromine bridging the two carbons?',
      shown: `The ${task.key.answer} dibromide forms: an anti addition.${watch}`,
    };
  }
  if (task.kind === 'choice') { // EX-R6-ENDO
    return {
      title: 'Predict the product',
      prompt: 'The dienophile is stacked over the diene. Will this approach give the endo or the exo adduct?',
      hints: ['Endo: the dienophile\'s substituents tuck in under the diene\'s middle two carbons. Exo: they point away.',
        'Look at the highlighted carbonyl carbons: under the diene\'s middle, or out towards its bridge?'],
      passed: `Right: the ${task.key.answer} adduct.${watch}`,
      failed: () => 'Not quite. Look at the highlighted carbonyl carbons: which way do they point?',
      shown: `The ${task.key.answer} adduct forms.${watch}`,
    };
  }
  if (task.kind === 'profile') {
    const energy = energiesOf(lesson);
    const at = task.key.targets.map((target) => kcal(energy[target] - energy[0])).join(' and ');
    if (task.key.id === 'EX-C03') {
      return {
        title: 'Read the profile',
        prompt: 'Turn butane through its conformations and stop at the highest-energy one, then check.',
        hints: ['Energy rises where groups eclipse, most where the two methyls meet.', 'Syn: the methyls eclipsed, at 0°.'],
        passed: `Right: syn, the methyls eclipsed, ${at} kcal/mol above anti.`,
        failed: () => 'Not the highest point: look where the methyls eclipse.',
        shown: `This is syn, the methyls eclipsed: ${at} kcal/mol above anti.`,
      };
    }
    if (task.key.id === 'EX-C06') {
      return {
        title: 'Read the profile',
        prompt: 'Follow the ring flip and stop at a transition state, then check.',
        hints: ['A transition state is a highest point between two minima.', 'A half-chair: five ring atoms nearly flat.'],
        passed: `Right: a half-chair TS (the two lie ${at} kcal/mol above the start).`,
        failed: () => 'Not a transition state: find a highest point between two minima.',
        shown: `This is a half-chair TS (the two lie ${at} kcal/mol above the start).`,
      };
    }
    return {
      title: 'Read the profile',
      prompt: 'Move along the reaction and stop at its transition state, then check.',
      hints: ['The transition state is the highest point between reactants and products.',
        'At the TS the new bond is half made and the old one half broken.'],
      passed: `Right: the TS, ${at} kcal/mol above the start.`,
      failed: () => 'Not the TS: is this the highest point on the path?',
      shown: `This is the TS, ${at} kcal/mol above the start.`,
    };
  }
  if (task.kind === 'chair') {
    const energy = energiesOf(lesson);
    const gain = kcal(energy[0] - energy[energy.length - 1]);
    const group = atoms[task.key.substituent].element === 'C' ? 'methyl group' : 'substituent';
    return {
      title: 'Set the conformation',
      prompt: `Flip the ring until the ${group} is equatorial on a chair, then check.`,
      hints: ['Axial bonds point straight up or down, along the ring\'s axis; equatorial ones point out round its edge.',
        'The flip ends on the other chair: an axial group there is equatorial.'],
      passed: `Equatorial, on a chair: ${gain} kcal/mol below the axial chair (experiment, for methyl: 1.7).`,
      failed: (measured) => ((measured ?? 0) <= task.key.tolerance ? `Not yet: the ${group} is still axial.`
        : 'Not yet: the ring is not a chair here.'),
      shown: `This is the chair with the ${group} equatorial, ${gain} kcal/mol below the axial one.`,
    };
  }
  if (task.kind === 'order') {
    const { energies } = task.key;
    const ladder = task.key.answer.map((item) => `${item} ${kcal(energies?.[item] ?? 0)}`).join(' < ');
    return {
      title: 'Rank',
      prompt: 'Press anti, gauche and syn in order of energy, the most stable first. Each shows its conformation.',
      hints: ['Groups that eclipse or crowd each other raise the energy.', 'Anti keeps the methyls farthest apart; syn eclipses them.'],
      passed: `Right: ${ladder} kcal/mol.`,
      failed: (measured) => `${measured ?? 0} of ${task.key.answer.length} in their place. Press them all again.`,
      shown: `In order: ${ladder} kcal/mol.`,
    };
  }
  if (task.kind === 'approach') {
    const nucleophile = nucleophileName(task.key.fragment.map((row) => atoms[row].element));
    const bond = `C–${atoms[task.key.reference].element}`;
    if (task.key.plane) {
      return {
        title: 'Choose the approach',
        prompt: `The ${nucleophile} waits on the left. Turn the aldehyde so it can add to the carbonyl carbon, then check.`,
        hints: ['Nucleophiles attack a C=O carbon from above a face of the carbonyl, not along its plane.',
          'The Bürgi–Dunitz angle: about 107° to the C=O bond, a little behind the carbon.'],
        passed: `Right: onto a face, at the Bürgi–Dunitz angle.${watch}`,
        failed: (measured) => `Not yet: the ${nucleophile} meets the C=O bond at ${Math.round(measured ?? 0)}°; `
          + `the Bürgi–Dunitz angle is ${task.key.low}–${task.key.high}°.`,
        shown: `Like this: onto a face, about 107° to the C=O bond.${watch}`,
      };
    }
    if (task.key.id === 'EX-R4-APPROACH') {
      return {
        title: 'Choose the approach',
        prompt: 'The bromide waits on the left. Turn the bromonium ion so it can open the ring at the highlighted carbon, then check.',
        hints: ['The bromide opens the three-membered ring as in an SN2: from the back of the C–Br bond it breaks.',
          `Turn the ${bond} bond of the highlighted carbon until it points straight away from the bromide.`],
        passed: `Right: from the face opposite the first bromine, an anti attack.${watch}`,
        failed: (measured) => `Not yet: ${Math.round(measured ?? 0)}° between the bromide and the ${bond} bond `
          + `(${task.key.low}° or more passes).`,
        shown: `From the back, opposite the bridging bromine.${watch}`,
      };
    }
    return {
      title: 'Choose the approach',
      prompt: `The ${nucleophile} waits on the left. Turn the substrate so it can attack the highlighted carbon, then check.`,
      hints: ['In an SN2 the nucleophile attacks the carbon from the side opposite the leaving group.',
        `Turn the ${bond} bond until it points straight away from the ${nucleophile}.`],
      passed: `Right: a backside attack, along the ${bond} axis.${watch}`,
      failed: (measured) => `Not yet: ${Math.round(measured ?? 0)}° between the ${nucleophile} and the ${bond} bond `
        + `(${task.key.low}° or more passes).`,
      shown: `From the back, opposite the leaving group.${watch}`,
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
    const [first, b, c, last] = task.key.dihedral;
    const methyls = methyl(lesson, first) && methyl(lesson, last);
    const ends = `the ${name(first)} and ${name(last)} ${methyls ? 'methyl groups' : 'groups'}`;
    // the first step turns anti to gauche: how far apart the two lie, as the lesson computed it
    const [start, end] = [lesson.steps[0].energy[0], lesson.steps[0].energy[lesson.steps[0].frames - 1]];
    const gap = kcal(Math.abs(end - start));
    const order = end >= start ? `anti lies ${gap} kcal/mol below gauche` : `anti lies ${gap} kcal/mol above gauche: this pair prefers gauche`;
    return {
      title: 'Set the conformation',
      prompt: anti ? `Turn the front carbon until ${ends} are anti (180° apart).`
        : `Turn the front carbon until ${ends} are gauche (about 60° apart).`,
      hints: [`Look down the ${name(b)}–${name(c)} bond (Newman view): the front carbon's three groups turn together.`,
        anti ? 'Anti: the two groups point in opposite directions.' : 'Gauche: the two groups are neighbours, one position apart.'],
      passed: `${anti ? 'Anti' : 'Gauche'}: here ${order} (GFN2-xTB).`,
      failed: (measured) => `Not yet: the ${name(first)}–${name(b)}–${name(c)}–${name(last)} dihedral is ${Math.round(Math.abs(measured ?? 0))}°.`,
      shown: anti ? 'This is anti.' : 'This is gauche.',
    };
  }
  if (task.key.id === 'EX-R6-SCIS') {
    const energy = energiesOf(lesson);
    const up = kcal(energy[energy.length - 1] - energy[0]);
    return {
      title: 'Set the conformation',
      prompt: 'Turn the front half of butadiene about its middle C–C bond until the two C=C bonds are s-cis, on the same side.',
      hints: ['s-cis: both double bonds point the same way, the shape a Diels–Alder diene must take.',
        'Look down the middle C–C bond (Newman view): the two CH₂ ends must come next to each other, near 0°.'],
      passed: `s-cis: the shape a Diels–Alder diene needs, ${up} kcal/mol above s-trans.`,
      failed: (measured) => `Not yet: C=C–C=C is ${Math.round(Math.abs(measured ?? 0))}°; s-cis is near 0°.`,
      shown: 'This is s-cis.',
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
  chosen: string[] = []; // words pressed so far, in an order task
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
    this.chosen = [];
    this.drawn = [];
    this.pending = null;
    this.outcome = 'open';
    [this.feedback, this.tone] = ['', 'plain'];
    return true;
  }
}

export type CompareKey = ArrowKey & { regions: Regions };

const TELLING = 0.02; // electrons: a gain or a loss smaller than this says nothing

/** What an arrow's site has gained since the step began, in electrons: an atom, for its lone pair, or a bond. */
function gained(site: ArrowSiteKey, { atoms, bonds }: Regions, step: Step): number {
  if (site[0] === 'lp') return atoms[site[1]] ?? 0;
  const at = step.manifest.bonds.findIndex(({ atoms: [a, b] }) => a === site[1] && b === site[2]);
  return bonds[at] ?? 0;
}

const signed = (electrons: number): string => `${electrons < 0 ? '−' : '+'}${Math.abs(electrons).toFixed(2)}`;

/** How the textbook arrows agree with the density change, with its numbers: what the sites they start at have lost, and
 * what those they end at have gained. A site whose number does not say so is left out, except that a lone pair's new
 * bond is explained: it shows no gain, because its electrons come with the atom that brings them. */
export function agreement(key: CompareKey, step: Step, elements: string[]): string {
  const named = (site: ArrowSiteKey, end: 'order_start' | 'order_end'): string => {
    if (site[0] === 'lp') return elements[site[1]];
    const bond = step.manifest.bonds.find(({ atoms: [a, b] }) => a === site[1] && b === site[2]);
    return `${elements[site[1]]}${['', '–', '=', '≡'][Math.round(bond?.[end] ?? 1)] || '–'}${elements[site[2]]}`;
  };
  const list = (sites: ArrowSiteKey[], end: 'order_start' | 'order_end') =>
    sites.map((site) => `${named(site, end)} ${signed(gained(site, key.regions, step))}`).join(', ');
  const moves = key.sets[0];
  const starts = moves.map(([source]) => source).filter((site) => gained(site, key.regions, step) <= -TELLING);
  const ends = moves.map(([, sink]) => sink).filter((site) => gained(site, key.regions, step) >= TELLING);
  const brought = moves.find(([source, sink]) => source[0] === 'lp' && sink[0] === 'bond'
    && gained(sink, key.regions, step) < TELLING);
  return `Electrons lost where the arrows start, by this frame: ${list(starts, 'order_start')}. Gained where they end: ${list(ends, 'order_end')}.`
    + (brought ? ` The new ${named(brought[1], 'order_end')} bond is not blue: ${named(brought[0], 'order_start')} brings its pair with it.` : '');
}

/** Why drawn arrows disagree with the density change: one starts where electrons have gathered, or ends on an atom that has
 * lost them. Null when none does. Sites that an accepted set uses the same way are never called wrong. */
export function mapError(drawn: Move[], key: CompareKey, step: Step, elements: string[]): string | null {
  const uses = (end: 0 | 1) => new Set(key.sets.flat().map((move) => JSON.stringify(move[end])));
  const [starts, ends] = [uses(0), uses(1)];
  const where = (site: ArrowSiteKey) => (site[0] === 'lp' ? elements[site[1]] : `a ${elements[site[1]]}–${elements[site[2]]} bond`);
  for (const [source, sink] of drawn) {
    const from = gained(source, key.regions, step);
    if (from >= TELLING && !starts.has(JSON.stringify(source))) {
      return `An arrow starts at ${where(source)}, where electrons have gathered (${signed(from)} e). Arrows start where they leave: look for red.`;
    }
    const to = gained(sink, key.regions, step);
    if (sink[0] === 'lp' && to <= -TELLING && !ends.has(JSON.stringify(sink))) {
      return `An arrow ends on ${where(sink)}, which has lost electrons (${signed(to)} e). Arrows end where they go: look for blue.`;
    }
  }
  return null;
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
  const moved = `${needed} electron pair${needed > 1 ? 's' : ''}`;
  if (drawn.length < needed) return `Some arrows are missing: this step moves ${moved}.`;
  if (drawn.length > needed) return `There are more arrows than electron pairs that move: this step moves ${moved}.`;
  return 'These arrows do not turn the reactants into the products. Look at which bonds form and which break.';
}
