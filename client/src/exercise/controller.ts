// Runs a lesson's exercises in the scene (docs/plan/07-exercise-catalog.md): it takes over from playback,
// shows the step the exercise is set on, puts the exercise panel where the lesson's panel was, measures the
// student's answer from what is on screen, and hands back to playback when the exercise ends.
//
// - Orient (EX-S02): the molecule turns about its stereocentre, by hand or by mouse; the check measures the
//   angle between the bond to the lowest priority and the direction the student looks in.
// - Label (EX-S01): R and S buttons; afterwards the priorities are numbered by the atoms, with the label.
// - Rank (EX-S03): pick the four groups on the stereocentre in priority order, by hand or by mouse.
// - Set the conformation (EX-R3-ANTI, EX-C01, EX-C02): the dial (or ← →) turns the front carbon's atoms about
//   the C–C bond, from the start the compiler chose; Newman view looks down that bond. Once the E2's dihedral
//   passes, the atoms turn on to the step's first frame and the elimination plays from there.
// - Predict (EX-R1-PRODUCT, EX-R3-PRODUCT, EX-R5-REGIO, EX-R7-REGIO): R/S or E/Z buttons, or pick one of the
//   highlighted atoms; then the step plays, so the prediction meets the computed path.
// - Draw the arrows (EX-R1-ARROWS, EX-R3-ARROWS, EX-R6-ARROWS): pick where a pair starts (an atom for its lone
//   pair, or a bond), then where it goes (an atom or a bond); each pick pair draws an arrow. The check compares
//   the set with the textbook one and its accepted alternatives, and names the error when it is neither.
import {
  ConeGeometry, Group, Mesh, MeshBasicMaterial, MeshStandardMaterial, QuadraticBezierCurve3, Quaternion, SphereGeometry,
  TubeGeometry, Vector3, type Camera, type Object3D, type Raycaster,
} from 'three';
import type { ArrowSiteKey, Lesson, Step } from '../lesson/package';
import type { LessonTimeline } from '../lesson/timeline';
import { label } from '../render/labels';
import type { MoleculeView } from '../render/molecule';
import { ARROW, INK, atomRadius } from '../render/palette';
import type { ExerciseButton, Panel, PanelAction } from '../ui/energyPanel';
import { record } from './log';
import { ExercisePanel, type ExerciseView } from './panel';
import { Run, arrowError, exercisesOf, type Exercise, type Outcome, type Task } from './session';
import { arrow, choice, cip, dihedral, dihedralAngle, orient, rank, turn, type Move, type Verdict } from './validators';

export interface ExerciseScene {
  lesson: Lesson;
  views: { atoms: MoleculeView; arrows: { group: Object3D }; brackets: { group: Object3D } | null }[];
  molecule: Object3D; // the steps' atoms, in Å
  spin: Object3D; // the molecule's rotation
  holder: Object3D; // its position and scale
  labels: Object3D | null; // a stereochemistry lesson's labels
  panel: Panel; // the lesson's own panel
  timeline: LessonTimeline | null;
  camera: () => Camera; // the camera rendering now
  scale: number; // m per Å for an exercise
  setMouse: (exercise: boolean) => void; // the desktop's mouse: turn the molecule (true) or orbit (false)
  footer: HTMLElement | null; // the desktop's playback controls
  buzz?: (intensity: number, milliseconds: number) => void; // a haptic pulse, for a right answer
}

const SPIN_TIME = 0.6; // s, for the molecule to turn to a view
const TWIST_TIME = 0.6; // s, for the atoms to turn to the step's first frame
const PAUSE = 1.2; // s on the answer before the step plays
const STEP = 5; // degrees per arrow key
// Where an orient task turns the bond to the lowest priority at the start, in the camera's frame (+z towards
// the student): towards them and to one side, so it must be turned away. One per exercise, in turn.
const STARTS = [new Vector3(-0.55, 0.45, 0.7), new Vector3(0.6, -0.35, 0.7), new Vector3(0.25, 0.75, 0.6)];
const FAR_ENOUGH = 70; // degrees: a bond already this far from pointing away is left where it is
const SIDEWAYS = new Vector3(0.85, 0.35, 0.25); // in the camera's frame: where a rank task turns the lowest priority
const degrees = (radians: number): number => (radians * 180) / Math.PI;

type Animation = { kind: 'spin'; from: Quaternion; to: Quaternion; t: number }
  | { kind: 'twist'; from: number; to: number; t: number; then: Animation | null }
  | { kind: 'pause'; t: number; then: () => void };

export class ExerciseController {
  readonly panel = new ExercisePanel();
  readonly exercises: Exercise[];
  private run: Run | null = null;
  private current = -1; // the exercise, in `exercises`
  private step = 0; // its step, in the lesson
  private base = new Float32Array(0); // the step's first frame
  private positions = new Float32Array(0); // what is shown
  private twist = 0; // degrees turned from the compiler's start, in a conformation task
  private frame = 0; // the step's frame the exercise shows
  private animation: Animation | null = null;
  private started = 0; // ms, when the task began
  private readonly marks = new Group(); // highlights, priority numbers, the R/S badge
  private readonly saved = { scale: 1, position: new Vector3() };

  constructor(private readonly scene: ExerciseScene) {
    this.exercises = exercisesOf(scene.lesson);
    this.panel.mesh.visible = false;
    this.panel.mesh.position.copy(scene.panel.mesh.position);
    this.panel.mesh.rotation.copy(scene.panel.mesh.rotation);
    scene.panel.mesh.parent!.add(this.panel.mesh);
    scene.molecule.add(this.marks);
    window.addEventListener('keydown', (event) => this.key(event));
  }

  get active(): boolean {
    return this.run !== null;
  }

  /** Handle a panel action; false when it is not the exercises' (playback takes it). */
  onAction(action: PanelAction, held: boolean): boolean {
    if (action.kind === 'exercise') {
      this.begin((this.current + 1) % this.exercises.length);
      return true;
    }
    if (!this.run) return false;
    if (action.kind === 'turn') {
      if (this.run.outcome === 'open' && this.run.task.kind === 'twist' && !this.animation) this.setTwist((action.value - 0.5) * 360);
      return true;
    }
    if (action.kind === 'ex' && !held) this.press(action.name);
    return action.kind === 'ex';
  }

  /** Pick an atom (a pick or rank task) where the ray meets the molecule; false when nothing was to pick, so
   * the press goes on to grab the molecule. */
  pick(ray: Raycaster): boolean {
    const run = this.run;
    if (!run || run.outcome !== 'open' || this.animation) return false;
    const task = run.task;
    if (task.kind === 'arrows') return this.drawAt(ray);
    if (task.kind !== 'pick' && task.kind !== 'rank') return false;
    const atom = this.scene.views[this.step].atoms.atomAt(ray);
    if (atom === null) return false;
    if (task.kind === 'pick') {
      if (task.key.options.includes(atom)) this.answer(choice(atom, task.key.answer));
      return true;
    }
    if (!task.key.answer.includes(atom) || run.picked.includes(atom)) return true;
    run.picked.push(atom);
    if (run.picked.length === task.key.answer.length) {
      this.answer(rank(run.picked, task.key.answer));
      if (run.outcome === 'open') run.picked = [];
    }
    this.marksFor();
    this.refresh();
    return true;
  }

  /** An arrow task's pick: the first site starts an arrow, the second ends it. A pick on the starting site again
   * lets it go. False when the ray meets neither an atom nor a bond. */
  private drawAt(ray: Raycaster): boolean {
    const run = this.run!;
    const view = this.scene.views[this.step].atoms;
    const bond = view.bondAt(ray);
    const atom = bond ? null : view.atomAt(ray);
    if (!bond && atom === null) return false;
    const site: ArrowSiteKey = bond ? ['bond', Math.min(...bond), Math.max(...bond)] : ['lp', atom!];
    const start = run.pending;
    if (!start) run.pending = site;
    else if (JSON.stringify(start) === JSON.stringify(site)) run.pending = null;
    else {
      run.drawn.push([start, this.sink(start, site)]);
      run.pending = null;
    }
    this.marksFor();
    this.refresh();
    return true;
  }

  /** Where an arrow from `start` to the picked `site` takes its pair: a bond picked is that bond; an atom picked
   * is a lone pair on it when the arrow leaves one of its bonds, else the bond it forms with the start (with the
   * start's atom that bonds to it in this step, for an arrow from a bond). */
  private sink(start: ArrowSiteKey, site: ArrowSiteKey): ArrowSiteKey {
    if (site[0] === 'bond') return site;
    const atom = site[1];
    if (start[0] === 'bond' && (start[1] === atom || start[2] === atom)) return ['lp', atom];
    const ends = start[0] === 'lp' ? [start[1]] : [start[1], start[2]];
    const bonds = this.scene.lesson.steps[this.step].manifest.bonds;
    const forms = (end: number) => bonds.some((b) => b.atoms.includes(end) && b.atoms.includes(atom) && b.order_end > b.order_start);
    const end = ends.find(forms) ?? ends[0];
    return ['bond', Math.min(end, atom), Math.max(end, atom)];
  }

  /** Per frame; false when no exercise runs. */
  update(seconds: number): boolean {
    if (!this.run) return false;
    const animation = this.animation;
    if (animation) {
      animation.t += seconds;
      if (animation.kind === 'spin') {
        const k = smooth(animation.t / SPIN_TIME);
        this.scene.spin.quaternion.slerpQuaternions(animation.from, animation.to, k);
        if (k >= 1) this.animation = null;
      } else if (animation.kind === 'twist') {
        const k = smooth(animation.t / TWIST_TIME);
        this.setTwist(animation.from + (animation.to - animation.from) * k);
        if (k >= 1) this.animation = animation.then;
      } else if (animation.t >= PAUSE) {
        this.animation = null;
        animation.then();
        return this.run !== null;
      }
    }
    this.scene.views[this.step].atoms.update(this.positions, this.frame);
    this.place();
    return true;
  }

  private begin(index: number): void {
    const { scene } = this;
    if (!this.exercises.length) return;
    if (!this.run) {
      this.saved.scale = scene.holder.scale.x;
      this.saved.position.copy(scene.molecule.position);
    }
    this.current = index;
    const exercise = this.exercises[index];
    this.step = scene.lesson.steps.findIndex((step) => step.manifest.id === exercise.step);
    const step: Step = scene.lesson.steps[this.step];
    // a conformation task's key is worked out on the step's first frame; any other task starts where the path
    // does, after an approach (SN2's hydroxide is 6.5 Å away at the first frame)
    const path = step.manifest.segments.find((segment) => segment.kind === 'path');
    const frame = exercise.tasks[0].kind === 'twist' ? 0 : path?.start ?? 0;
    this.base = step.positions.slice(frame * step.atoms * 3, (frame + 1) * step.atoms * 3);
    this.frame = frame;
    this.positions = this.base.slice();
    this.run = new Run(exercise, scene.lesson);
    this.animation = null;
    if (scene.timeline) scene.timeline.playing = false;
    scene.views.forEach((view, k) => {
      view.atoms.group.visible = k === this.step;
      view.arrows.group.visible = false;
      if (view.brackets) view.brackets.group.visible = false;
    });
    if (scene.labels) scene.labels.visible = false;
    scene.panel.mesh.visible = false;
    this.panel.mesh.visible = true;
    if (scene.footer) scene.footer.hidden = true;
    scene.setMouse(true);
    scene.holder.scale.setScalar(scene.scale);
    this.startTask();
  }

  private end(play: boolean): void {
    const { scene } = this;
    if (!this.run) return;
    this.run = null;
    this.animation = null;
    this.clearMarks();
    scene.holder.scale.setScalar(this.saved.scale);
    scene.molecule.position.copy(this.saved.position);
    scene.views.forEach((view, k) => {
      view.atoms.group.visible = scene.timeline ? k === this.step : true;
      view.arrows.group.visible = scene.timeline ? k === this.step : true;
      if (!scene.timeline) view.atoms.update(scene.lesson.steps[k].positions, 0);
    });
    if (scene.labels) scene.labels.visible = true;
    scene.panel.mesh.visible = true;
    this.panel.mesh.visible = false;
    if (scene.footer) scene.footer.hidden = false;
    scene.setMouse(false);
    if (scene.timeline) {
      scene.timeline.seek(scene.timeline.starts[this.step]);
      scene.timeline.playing = play;
    }
  }

  private startTask(): void {
    const run = this.run!;
    const task = run.task;
    this.started = performance.now();
    this.twist = 0;
    this.positions = this.base.slice();
    if (task.kind === 'twist') this.setTwist(0);
    this.pivot(task);
    if (task.kind === 'orient' && this.awayAngle(task) < FAR_ENOUGH) this.spinTo(this.bond(task), this.startDirection(), true);
    if (task.kind === 'rank') { // every group in sight, the lowest priority off to one side
      const lowest = this.towards(task.key.centre, task.key.answer[task.key.answer.length - 1]);
      const angle = degrees(lowest.angleTo(this.look(task.key.centre)));
      if (angle < 60 || angle > 150) this.spinTo(lowest, SIDEWAYS.clone().normalize().applyQuaternion(this.cameraTurn()));
    }
    if (task.kind === 'label' && this.scene.timeline === null) { // read with the lowest priority away, as the orient task left it
      const lowest = this.towards(task.key.centre, task.key.priorities[3]);
      if (degrees(lowest.angleTo(this.look(task.key.centre))) > 25) this.spinTo(lowest, this.look(task.key.centre));
    }
    this.marksFor();
    this.refresh();
  }

  private press(name: ExerciseButton): void {
    const run = this.run!;
    const task = run.task;
    if (name === 'exit') return this.end(false);
    if (this.animation?.kind === 'spin') { // a view still turning: finish it, so the press counts
      this.scene.spin.quaternion.copy(this.animation.to);
      this.animation = null;
    }
    if (name === 'hint') {
      run.hint();
      this.log('hint', null, null);
      if (run.hints === 2 && task.kind === 'twist') this.newman();
      this.marksFor();
      return this.refresh();
    }
    if (name === 'newman') return this.newman();
    if (name === 'next') {
      if (run.next()) this.startTask();
      else this.begin((this.current + 1) % this.exercises.length);
      return;
    }
    if (name === 'clear' && task.kind === 'rank') {
      run.picked = [];
      this.marksFor();
      return this.refresh();
    }
    if ((name === 'clear' || name === 'undo') && task.kind === 'arrows' && run.outcome === 'open') {
      if (name === 'clear') run.drawn = [];
      else run.drawn.pop();
      run.pending = null;
      this.marksFor();
      return this.refresh();
    }
    if (task.kind === 'arrows' && name === 'check' && !this.animation && run.outcome === 'open') {
      return this.answer(arrow(run.drawn, task.key.sets as Move[][]));
    }
    if (this.animation || run.outcome !== 'open') return;
    if (task.kind === 'label' && (name === 'R' || name === 'S')) return this.answer(cip(name, task.key.answer));
    if (task.kind === 'choice' && task.key.options.includes(name)) return this.answer(choice(name, task.key.answer));
    if (task.kind === 'orient' && name === 'check') return this.answer(this.measureOrient(task));
    if (task.kind === 'twist' && name === 'check') {
      return this.answer(dihedral(this.positions, task.key.dihedral, task.key.target, task.key.tolerance, task.key.absolute));
    }
  }

  /** Record a checked answer, and show or play what follows it. */
  private answer(verdict: Verdict): void {
    const run = this.run!;
    const task = run.task;
    run.check(verdict);
    this.log('check', verdict.passed, verdict.measured);
    if (verdict.passed) this.scene.buzz?.(0.6, 80);
    const outcome = run.outcome as Outcome; // check() has moved it on from open
    if (task.kind === 'arrows' && outcome === 'passed' && (verdict.measured ?? 0) >= 1) {
      run.feedback = 'Right: an accepted alternative, the same pairs going the other way round the ring.'
        + (task.key.then === 'play' ? ' Watch it happen.' : '');
    }
    if (task.kind === 'arrows' && outcome === 'open') {
      const step = this.scene.lesson.steps[this.step];
      const start = this.scene.lesson.manifest.intermediates.find((inter) => inter.id === step.manifest.from);
      run.feedback = arrowError(run.drawn, task.key, step, start?.lone_pairs ?? []);
    }
    if (outcome === 'shown') {
      this.log('shown', null, null);
      if (task.kind === 'orient') this.spinTo(this.bond(task), this.viewDirection(task));
      if (task.kind === 'twist' && task.key.then !== 'play') this.twistTo(task);
    }
    if (outcome !== 'open' && task.key.then === 'play') {
      if (task.kind === 'twist') this.solveTwist();
      else this.animation = { kind: 'pause', t: 0, then: () => this.end(true) };
    }
    this.marksFor();
    this.refresh();
  }

  /** Turn the atoms until the dihedral meets the task's target (the nearest ± target when either way round). */
  private twistTo(task: Extract<Task, { kind: 'twist' }>): void {
    const { dihedral: quad, target, absolute, turn: { axis, atoms, start } } = task.key;
    const now = dihedralAngle(this.positions, ...quad);
    const ahead = dihedralAngle(turn(this.base, axis, atoms, start + this.twist + 1), ...quad);
    const sense = Math.sign(shortest(0, ahead - now)) || 1;
    const goal = absolute && now < 0 ? -target : target;
    this.animation = { kind: 'twist', from: this.twist, to: this.twist + shortest(0, goal - now) * sense, t: 0, then: null };
  }

  /** Turn on to the step's first frame, hold a moment, then play the step. */
  private solveTwist(): void {
    const task = this.run!.task;
    if (task.kind !== 'twist') return;
    this.animation = { kind: 'twist', from: this.twist, to: shortest(this.twist, -task.key.turn.start), t: 0,
      then: { kind: 'pause', t: 0, then: () => this.end(true) } };
  }

  private refresh(): void {
    const run = this.run!;
    const { words } = run;
    const task = run.task;
    const tasks = run.exercise.tasks.length;
    const heading = [`Exercise ${this.current + 1} of ${this.exercises.length}`, `${task.key.id} ${words.title}`,
      ...(tasks > 1 ? [`task ${run.index + 1} of ${tasks}`] : [])].join(' · ');
    const buttons: ExerciseView['buttons'] = [];
    if (run.outcome === 'open' && task.kind === 'arrows') {
      buttons.push({ name: 'check', label: 'Check' });
      if (run.drawn.length) buttons.push({ name: 'undo', label: 'Undo' }, { name: 'clear', label: 'Clear' });
      if (run.hints < 2) buttons.push({ name: 'hint', label: run.hints ? 'Another hint' : 'Hint' });
    } else if (run.outcome === 'open') {
      if (task.kind === 'label') buttons.push({ name: 'R', label: 'R' }, { name: 'S', label: 'S' });
      else if (task.kind === 'choice') buttons.push(...task.key.options.map((option) => ({ name: String(option), label: String(option) })));
      else if (task.kind === 'rank') {
        if (run.picked.length) buttons.push({ name: 'clear', label: 'Start again' });
      } else if (task.kind !== 'pick') buttons.push({ name: 'check', label: 'Check' });
      if (run.hints < 2) buttons.push({ name: 'hint', label: run.hints ? 'Another hint' : 'Hint' });
      if (task.kind === 'twist') buttons.push({ name: 'newman', label: 'Newman view' });
    } else if (task.key.then !== 'play') {
      const more = !run.last || this.exercises.length > 1;
      if (more) buttons.push({ name: 'next', label: run.last ? 'Next exercise' : 'Next' });
    }
    buttons.push({ name: 'exit', label: run.outcome !== 'open' && run.last ? 'Done' : 'Exit' });
    this.panel.show({
      heading, prompt: words.prompt, hint: run.hints ? words.hints[run.hints - 1] : '',
      feedback: run.feedback, tone: run.tone, buttons, dial: task.kind === 'twist' && run.outcome === 'open',
    });
  }

  private log(event: 'check' | 'hint' | 'shown', passed: boolean | null, measured: number | null): void {
    const run = this.run!;
    record({
      lesson: this.scene.lesson.manifest.id, exercise: run.task.key.id, step: run.exercise.step, event,
      attempt: run.attempts, passed, measured, hints: run.hints, seconds: Math.round((performance.now() - this.started) / 100) / 10,
    });
  }

  // --- geometry -------------------------------------------------------------------------------------------

  /** Turn the front carbon's atoms `degrees` from the compiler's start; the dial shows it within a turn. */
  private setTwist(degrees: number): void {
    const task = this.run!.task;
    if (task.kind !== 'twist') return;
    this.twist = degrees;
    turn(this.base, task.key.turn.axis, task.key.turn.atoms, task.key.turn.start + this.twist, this.positions);
    this.panel.setDial(0.5 + shortest(0, this.twist) / 360);
  }

  /** What an exercise turns about sits at the spin's centre: the stereocentre, the middle of the bond, or the
   * middle of the atoms to pick among. */
  private pivot(task: Task): void {
    const middle = (rows: number[]) => rows.reduce((sum, row) => sum.add(this.local(row)), new Vector3())
      .multiplyScalar(1 / rows.length);
    const local = task.kind === 'twist' ? middle(task.key.turn.axis)
      : task.kind === 'pick' ? middle(task.key.options as number[])
        : task.kind === 'choice' ? middle(task.key.atoms ?? [0])
          : task.kind === 'arrows' ? middle([...new Set(task.key.sets[0].flat().flatMap((site) => site.slice(1) as number[]))])
            : this.local(task.key.centre);
    this.scene.molecule.position.copy(local.applyQuaternion(this.scene.molecule.quaternion).negate());
  }

  private local(row: number): Vector3 {
    return new Vector3().fromArray(this.positions, 3 * row);
  }

  private world(row: number): Vector3 {
    this.scene.molecule.updateWorldMatrix(true, false);
    return this.scene.molecule.localToWorld(this.local(row));
  }

  private eye(): Vector3 {
    return this.scene.camera().getWorldPosition(new Vector3());
  }

  /** The bond to the lowest priority, in the world, from the centre. */
  private bond(task: Task): Vector3 {
    if (task.kind !== 'orient') throw new Error('only an orient task turns a bond away');
    return this.world(task.key.away).sub(this.world(task.key.centre));
  }

  private viewDirection(task: Task): Vector3 {
    if (task.kind !== 'orient') throw new Error('only an orient task looks along a bond');
    return this.look(task.key.centre);
  }

  /** The direction from the eye to atom `row`, in the world. */
  private look(row: number): Vector3 {
    return this.world(row).sub(this.eye());
  }

  /** The bond from atom `from` to atom `to`, in the world. */
  private towards(from: number, to: number): Vector3 {
    return this.world(to).sub(this.world(from));
  }

  private cameraTurn(): Quaternion {
    return this.scene.camera().getWorldQuaternion(new Quaternion());
  }

  private awayAngle(task: Task): number {
    return (this.bond(task).angleTo(this.viewDirection(task)) * 180) / Math.PI;
  }

  private startDirection(): Vector3 {
    const camera = this.scene.camera();
    return STARTS[this.current % STARTS.length].clone().normalize().applyQuaternion(camera.getWorldQuaternion(new Quaternion()));
  }

  private measureOrient(task: Task) {
    if (task.kind !== 'orient') throw new Error('not an orient task');
    const [centre, away] = [this.world(task.key.centre), this.world(task.key.away)];
    const view = this.viewDirection(task);
    return orient([...centre.toArray(), ...away.toArray()], 0, 1, [view.x, view.y, view.z], task.key.tolerance);
  }

  /** Turn the molecule so the world direction `from` comes to point along `to`; at once, or animated. */
  private spinTo(from: Vector3, to: Vector3, now = false): void {
    const { spin } = this.scene;
    const turnBy = new Quaternion().setFromUnitVectors(from.clone().normalize(), to.clone().normalize());
    const target = turnBy.multiply(spin.getWorldQuaternion(new Quaternion()));
    const parent = spin.parent!.getWorldQuaternion(new Quaternion()).invert();
    const local = parent.multiply(target);
    if (now) spin.quaternion.copy(local);
    else this.animation = { kind: 'spin', from: spin.quaternion.clone(), to: local, t: 0 };
  }

  /** Look down the turning bond, the front carbon nearest. */
  private newman(): void {
    const task = this.run!.task;
    if (task.kind !== 'twist' || this.animation) return;
    const [front, back] = task.key.turn.axis;
    const middle = this.world(front).add(this.world(back)).multiplyScalar(0.5);
    this.spinTo(this.world(front).sub(this.world(back)), this.eye().sub(middle));
  }

  // --- marks --------------------------------------------------------------------------------------------

  private clearMarks(): void {
    for (const child of [...this.marks.children]) {
      this.marks.remove(child);
      child.traverse((item) => {
        const mesh = item as Mesh;
        mesh.geometry?.dispose();
        (mesh.material as MeshBasicMaterial | undefined)?.map?.dispose();
        (mesh.material as MeshBasicMaterial | undefined)?.dispose();
      });
    }
  }

  /** Highlights, numbers and the badge the task shows now. */
  private marksFor(): void {
    this.clearMarks();
    const run = this.run!;
    const task = run.task;
    const elements = this.scene.lesson.elements;
    const halo = (row: number) => {
      const mesh = new Mesh(new SphereGeometry(atomRadius(elements[row]) * 1.9, 24, 16),
        new MeshBasicMaterial({ color: INK, transparent: true, opacity: 0.22, depthWrite: false }));
      mesh.userData.row = row;
      this.marks.add(mesh);
    };
    const tag = (row: number, text: string, height: number) => {
      const sprite = label(text, height, { badge: true, weight: 700 });
      sprite.center.set(-0.15, -0.15); // up and to the right of the atom, on screen
      sprite.userData.row = row;
      this.marks.add(sprite);
      return sprite;
    };
    const still = this.scene.timeline === null; // a stereochemistry lesson: the priorities are of what is shown
    if (task.kind === 'twist') {
      halo(task.key.dihedral[0]);
      halo(task.key.dihedral[3]);
    } else if (task.kind === 'pick') {
      for (const option of task.key.options as number[]) halo(option);
      if (run.outcome !== 'open') tag(task.key.answer as number, '✓', 0.5);
    } else if (task.kind === 'choice') {
      for (const atom of task.key.atoms ?? []) halo(atom);
    } else if (task.kind === 'arrows') {
      if (run.pending?.[0] === 'lp') halo(run.pending[1]);
      if (run.pending?.[0] === 'bond') this.bondMark(run.pending[1], run.pending[2]);
      if (run.hints >= 2) { // the bonds that form and break
        const bonds = this.scene.lesson.steps[this.step].manifest.bonds;
        for (const bond of bonds) if (bond.role === 'forming' || bond.role === 'breaking') this.bondMark(...bond.atoms);
      }
      const shown = run.outcome === 'shown' ? (task.key.sets[0] as Move[]) : run.drawn;
      for (const move of shown) this.marks.add(this.curvedArrow(move));
    } else {
      halo(task.key.centre);
      if (task.kind === 'orient' && run.hints >= 2) halo(task.key.away);
      if (task.kind === 'rank') {
        const shown = run.outcome !== 'open' ? task.key.answer : run.picked;
        shown.forEach((row, k) => tag(row, String(k + 1), 0.46));
      }
      if (task.kind === 'label' && still && (run.hints >= 2 || run.outcome !== 'open')) {
        task.key.priorities.forEach((row, k) => tag(row, String(k + 1), 0.46));
      }
      if (task.kind === 'label' && still && run.outcome !== 'open') {
        tag(task.key.centre, task.key.answer, 0.62).center.set(1.15, -0.15); // up and to the left, clear of 4
      }
    }
    this.place();
  }

  /** Keep the marks on their atoms (arrows and bond marks are drawn where the atoms are, and stay). */
  private place(): void {
    for (const child of this.marks.children) {
      if (child.userData.row !== undefined) child.position.fromArray(this.positions, 3 * child.userData.row);
    }
  }

  /** A small ring at the middle of bond a–b. */
  private bondMark(a: number, b: number): void {
    const mesh = new Mesh(new SphereGeometry(0.28, 20, 14),
      new MeshBasicMaterial({ color: INK, transparent: true, opacity: 0.35, depthWrite: false }));
    mesh.position.copy(this.local(a).add(this.local(b)).multiplyScalar(0.5));
    this.marks.add(mesh);
  }

  /** Where an arrow meets a site: a bond's middle, or just off an atom for a lone pair, away from the middle of
   * the atoms the step changes. */
  private sitePoint(site: ArrowSiteKey, middle: Vector3): Vector3 {
    if (site[0] === 'bond') return this.local(site[1]).add(this.local(site[2])).multiplyScalar(0.5);
    const at = this.local(site[1]);
    const out = at.clone().sub(middle);
    if (out.lengthSq() < 1e-6) out.set(0, 1, 0);
    return at.add(out.normalize().multiplyScalar(0.45));
  }

  /** A drawn arrow: an orange tube bowing away from the reaction's middle, with a cone at its end. */
  private curvedArrow([source, sink]: Move): Group {
    const task = this.run!.task;
    const atoms = task.kind === 'arrows' ? [...new Set(task.key.sets[0].flat().flatMap((site) => site.slice(1) as number[]))] : [];
    const middle = atoms.reduce((sum, row) => sum.add(this.local(row)), new Vector3()).multiplyScalar(1 / Math.max(atoms.length, 1));
    const from = this.sitePoint(source, middle);
    let to = this.sitePoint(sink, middle);
    if (source[0] === 'lp' && sink[0] === 'bond' && sink.slice(1).includes(source[1])) { // a lone pair forming a bond:
      const target = this.local(sink[1] === source[1] ? sink[2] : sink[1]); // point at the atom it bonds to
      to = target.addScaledVector(target.clone().sub(from).normalize(), -0.4);
    }
    const chord = to.clone().sub(from);
    const centre = from.clone().add(to).multiplyScalar(0.5);
    // bow across the line of sight, so the curve shows on screen, and away from the reaction's middle
    const look = new Vector3(0, 0, -1).applyQuaternion(this.cameraTurn())
      .applyQuaternion(this.scene.molecule.getWorldQuaternion(new Quaternion()).invert());
    const side = chord.clone().cross(look);
    if (side.lengthSq() < 1e-6) side.set(0, 1, 0).cross(chord);
    if (side.dot(centre.clone().sub(middle)) < 0) side.negate();
    side.normalize().multiplyScalar(Math.max(0.35 * chord.length(), 0.6));
    const curve = new QuadraticBezierCurve3(from, centre.add(side), to);
    // drawn over the atoms: the student's own arrows must never hide behind them
    const material = new MeshStandardMaterial({ color: ARROW, emissive: ARROW, emissiveIntensity: 0.35, roughness: 0.45,
      depthTest: false, transparent: true });
    const group = new Group();
    group.renderOrder = 6;
    group.add(new Mesh(new TubeGeometry(curve, 32, 0.08, 10, false), material));
    const head = new Mesh(new ConeGeometry(0.18, 0.36, 18), material);
    const tangent = curve.getTangent(1).normalize();
    head.position.copy(to).addScaledVector(tangent, -0.1);
    head.quaternion.setFromUnitVectors(new Vector3(0, 1, 0), tangent);
    group.add(head);
    group.traverse((item) => (item.renderOrder = 6));
    return group;
  }

  private key(event: KeyboardEvent): void {
    const task = this.run?.task;
    if (!task || task.kind !== 'twist' || this.run!.outcome !== 'open' || this.animation) return;
    if (event.code !== 'ArrowLeft' && event.code !== 'ArrowRight') return;
    this.setTwist(shortest(0, this.twist + (event.code === 'ArrowRight' ? STEP : -STEP)));
    event.stopImmediatePropagation();
  }
}

const smooth = (t: number): number => {
  const k = Math.min(Math.max(t, 0), 1);
  return k * k * (3 - 2 * k);
};

/** `target`, moved by whole turns to lie within half a turn of `from`. */
const shortest = (from: number, target: number): number => from + ((((target - from + 180) % 360) + 360) % 360) - 180;
