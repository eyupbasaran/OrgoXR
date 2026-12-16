// Runs a lesson's exercises in the scene (docs/plan/07-exercise-catalog.md): it takes over from playback,
// shows the step the exercise is set on, puts the exercise panel where the lesson's panel was, measures the
// student's answer from what is on screen, and hands back to playback when the exercise ends.
//
// - Orient (EX-S02): the molecule turns about its stereocentre, by hand or by mouse; the check measures the
//   angle between the bond to the lowest priority and the direction the student looks in.
// - Label (EX-S01): R and S buttons; afterwards the priorities are numbered by the atoms, with the label.
// - Set the conformation (EX-R3-ANTI): the dial (or ← →) turns the front carbon's atoms about the C–C bond,
//   from the gauche start the compiler chose; Newman view looks down that bond. Once the dihedral passes,
//   the atoms turn on to the step's first frame and the elimination plays from there.
import {
  Group, Mesh, MeshBasicMaterial, Quaternion, SphereGeometry, Vector3, type Camera, type Object3D,
} from 'three';
import type { Lesson, Step } from '../lesson/package';
import type { LessonTimeline } from '../lesson/timeline';
import { label } from '../render/labels';
import type { MoleculeView } from '../render/molecule';
import { INK, atomRadius } from '../render/palette';
import type { ExerciseButton, Panel, PanelAction } from '../ui/energyPanel';
import { record } from './log';
import { ExercisePanel, type ExerciseView } from './panel';
import { Run, exercisesOf, type Exercise, type Outcome, type Task } from './session';
import { cip, dihedral, orient, turn } from './validators';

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
}

const SPIN_TIME = 0.6; // s, for the molecule to turn to a view
const TWIST_TIME = 0.6; // s, for the atoms to turn to the step's first frame
const PAUSE = 1.2; // s on the solved conformation before the elimination plays
const STEP = 5; // degrees per arrow key
// Where an orient task turns the bond to the lowest priority at the start, in the camera's frame (+z towards
// the student): towards them and to one side, so it must be turned away. One per exercise, in turn.
const STARTS = [new Vector3(-0.55, 0.45, 0.7), new Vector3(0.6, -0.35, 0.7), new Vector3(0.25, 0.75, 0.6)];
const FAR_ENOUGH = 70; // degrees: a bond already this far from pointing away is left where it is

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
    this.scene.views[this.step].atoms.update(this.positions, 0);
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
    this.base = step.positions.slice(0, step.atoms * 3);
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
    if (this.animation || run.outcome !== 'open') return;
    if (task.kind === 'label' ? name !== 'R' && name !== 'S' : name !== 'check') return;
    const verdict = task.kind === 'orient' ? this.measureOrient(task)
      : task.kind === 'label' ? cip(name, task.key.answer)
        : dihedral(this.positions, task.key.dihedral, task.key.target, task.key.tolerance);
    run.check(verdict);
    this.log('check', verdict.passed, verdict.measured);
    const outcome = run.outcome as Outcome; // check() has moved it on from open
    if (outcome === 'shown') {
      this.log('shown', null, null);
      if (task.kind === 'orient') this.spinTo(this.bond(task), this.viewDirection(task));
    }
    if (outcome !== 'open' && task.kind === 'twist') this.solveTwist();
    this.marksFor();
    this.refresh();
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
    if (run.outcome === 'open') {
      if (task.kind === 'label') buttons.push({ name: 'R', label: 'R' }, { name: 'S', label: 'S' });
      else buttons.push({ name: 'check', label: 'Check' });
      if (run.hints < 2) buttons.push({ name: 'hint', label: run.hints ? 'Another hint' : 'Hint' });
      if (task.kind === 'twist') buttons.push({ name: 'newman', label: 'Newman view' });
    } else if (task.kind !== 'twist') {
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

  /** The atom an exercise turns about sits at the spin's centre: the stereocentre, or the middle of the bond. */
  private pivot(task: Task): void {
    const local = task.kind === 'twist'
      ? this.local(task.key.turn.axis[0]).add(this.local(task.key.turn.axis[1])).multiplyScalar(0.5)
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
    if (task.kind === 'twist') throw new Error('no bond to turn');
    const key = task.key;
    const away = key.validator === 'VAL-ORIENT' ? key.away : key.validator === 'VAL-CIP' ? key.priorities[3] : 0;
    return this.world(away).sub(this.world(key.centre));
  }

  private viewDirection(task: Task): Vector3 {
    const centre = task.kind === 'twist' ? this.world(task.key.turn.axis[0]) : this.world(task.key.centre);
    return centre.sub(this.eye());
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
    if (task.kind === 'twist') {
      halo(task.key.dihedral[0]);
      halo(task.key.dihedral[3]);
    } else {
      halo(task.key.centre);
      if (task.kind === 'orient' && run.hints >= 2) halo(task.key.away);
      if (task.kind === 'label' && (run.hints >= 2 || run.outcome !== 'open')) {
        task.key.priorities.forEach((row, k) => tag(row, String(k + 1), 0.46));
      }
      if (task.kind === 'label' && run.outcome !== 'open') {
        tag(task.key.centre, task.key.answer, 0.62).center.set(1.15, -0.15); // up and to the left, clear of 4
      }
    }
    this.place();
  }

  /** Keep the marks on their atoms. */
  private place(): void {
    for (const child of this.marks.children) child.position.fromArray(this.positions, 3 * child.userData.row);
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
