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
//   EX-D-COMPARE is the same task with the density change shown (main.ts draws it, from `mapped`), part way through the step.
// - Predict (EX-R6-ENDO, EX-R2-FACES, EX-R4-PRODUCT): word buttons, with the atoms that decide it highlighted; then the step plays.
// - Choose the approach (EX-R1-APPROACH, EX-R4-APPROACH, EX-R8-APPROACH): the nucleophile is held still on the student's left, in
//   the world, while the student turns the substrate about the carbon it attacks; the check measures the angle
//   Nu–C–reference (and, for a carbonyl, how far the attack leans off the carbonyl's normal). Then the substrate
//   turns the last bit, so the step's own first frame lines up with where the nucleophile was, and the step plays.
// - Along the lesson (EX-C03, EX-C06, EX-R1-PROFILE on the energy profile; EX-C05, the ring flip; EX-C07, ranking
//   conformations): the dial (or ← →) moves through every frame of every step in turn, the panel drawing the
//   profile over the dial for a profile task; the check measures the frame shown. In EX-C07 each word button
//   shows its conformation as it is pressed.
// - Stereochemistry, one task per isomer or pair (EX-S04 to S09): label both centres at once; swap two groups (pick
//   one atom bonded to the centre, then another: both groups turn half a turn about the line between their bonds);
//   superimpose the left molecule, turned by hand, on a turned copy of itself or on its enantiomer, held still on
//   the right (the check measures the RMSD), or say it cannot be done; say how two isomers relate (a meso isomer
//   against its own mirror image, drawn beside it); call an alkene E or Z.
import {
  ConeGeometry, CylinderGeometry, Group, Matrix4, Mesh, MeshBasicMaterial, MeshStandardMaterial, QuadraticBezierCurve3,
  Quaternion, SphereGeometry, TubeGeometry, Vector3, type Camera, type Object3D, type Raycaster,
} from 'three';
import { schematic, type ArrowSiteKey, type Lesson, type Step } from '../lesson/package';
import type { LessonTimeline } from '../lesson/timeline';
import { label } from '../render/labels';
import { MoleculeView } from '../render/molecule';
import { ARROW, INK, atomRadius } from '../render/palette';
import type { ExerciseButton, Panel, PanelAction } from '../ui/energyPanel';
import { record } from './log';
import { ExercisePanel, type Dial, type ExerciseView } from './panel';
import {
  ALONG, Run, arrowError, energiesOf, exercisesOf, frameOf, mapError, settled, type CompareKey, type Exercise, type Outcome,
  type Task,
} from './session';
import {
  approach, arrow, axeq, choice, cip, configuration, dihedral, dihedralAngle, ez, orient, pose, profile, rank, rmsd, turn, type Move,
  type Verdict,
} from './validators';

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
  headset?: () => boolean; // whether the student is in the headset now (hands turn the molecule there)
  showDrawing?: (step: number | null) => void; // show a stereoisomer's 2D drawing beside the panel, or hide it
}

const SPIN_TIME = 0.6; // s, for the molecule to turn to a view
const TWIST_TIME = 0.6; // s, for the atoms to turn to the step's first frame
const PAUSE = 1.2; // s on the answer before the step plays
const READING = 7; // s, where the answer gives numbers to read against the map (EX-D-COMPARE)
const STEP = 5; // degrees per arrow key
// Where an orient task turns the bond to the lowest priority at the start, in the camera's frame (+z towards
// the student): towards them and to one side, so it must be turned away. One per exercise, in turn.
const STARTS = [new Vector3(-0.55, 0.45, 0.7), new Vector3(0.6, -0.35, 0.7), new Vector3(0.25, 0.75, 0.6)];
const FAR_ENOUGH = 70; // degrees: a bond already this far from pointing away is left where it is
const SIDEWAYS = new Vector3(0.85, 0.35, 0.25); // in the camera's frame: where a rank task turns the lowest priority
const LEFT = new Vector3(-1, 0, 0); // in the camera's frame: where an approach task holds the nucleophile
// In the camera's frame, where an approach task turns the substrate at the start, so the attack fails: an SN2's leaving
// group towards the nucleophile's side (60° from it, a front-side attack); a carbonyl's C=O up, its plane facing the
// student, so the nucleophile would come in along the plane.
const FRONT_SIDE = new Vector3(-0.5, 0.6, 0.62);
const [UP, TOWARDS] = [new Vector3(0, 1, 0), new Vector3(0, 0, 1)];
const SWAP_TIME = 0.7; // s, for two groups to swap places
const ROLL = (70 * Math.PI) / 180; // EX-C04 starts turned this far in the screen's plane
const APART = 1.0; // Å between two molecules shown side by side, beyond their own size
const MIRROR_GAP = 1.4; // Å from a meso isomer's farthest atom to the mirror its image is drawn in
const degrees = (radians: number): number => (radians * 180) / Math.PI;

type Animation = { kind: 'spin'; from: Quaternion; to: Quaternion; t: number; then?: Animation | null }
  | { kind: 'twist'; from: number; to: number; t: number; then: Animation | null }
  | { kind: 'pause'; t: number; then: () => void; for?: number }
  | { kind: 'swap'; groups: number[]; centre: number; axis: Vector3; from: Float32Array; t: number };

export class ExerciseController {
  readonly panel = new ExercisePanel();
  readonly exercises: Exercise[];
  private run: Run | null = null;
  private dragFrom: ArrowSiteKey | null = null; // the site an arrow press started on, until its release
  private target: ArrowSiteKey | null = null; // while an arrow press is held, the site it would end on now
  private current = -1; // the exercise, in `exercises`
  private step = 0; // its step, in the lesson
  private base = new Float32Array(0); // the step's first frame
  private positions = new Float32Array(0); // what is shown
  private twist = 0; // degrees turned from the compiler's start, in a conformation task
  private twisting: { from: number; at: number } | null = null; // a hold on the turning bond: the twist and the measure then
  private frame = 0; // the step's frame the exercise shows
  private through = 0; // the frame shown, counted through the lesson's steps, in a task along the lesson
  private readonly total: number; // frames in the whole lesson
  // an approach task's nucleophile, held in the world: its atoms, where each sits from the carbon (Å, world axes)
  private held: { rows: number[]; offsets: Vector3[] } | null = null;
  private guide: Mesh | null = null; // the line of attack, in an approach task
  // a second molecule beside the first: a meso isomer's mirror image (in the molecule's frame), or the target of a
  // superimposition task (in the holder's, so it holds still as the student turns the first)
  private second: { view: MoleculeView; positions: Float32Array; parent: Object3D } | null = null;
  private swaps = 0; // swaps made so far, in a swap task
  private animation: Animation | null = null;
  private started = 0; // ms, when the task began
  private readonly marks = new Group(); // highlights, priority numbers, the R/S badge
  private readonly saved = { scale: 1, position: new Vector3() };

  constructor(private readonly scene: ExerciseScene) {
    this.exercises = exercisesOf(scene.lesson);
    this.total = scene.lesson.steps.reduce((sum, step) => sum + step.frames, 0);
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

  /** The step the running exercise is set on. */
  get shownStep(): number {
    return this.step;
  }

  /** The step, the frame and the atoms that an exercise shows the density change at; null when it shows none. */
  get mapped(): { step: number; frame: number; positions: Float32Array } | null {
    const task = this.run?.task;
    return task?.kind === 'arrows' && task.key.regions ? { step: this.step, frame: this.frame, positions: this.positions } : null;
  }

  /** Handle a panel action; false when it is not the exercises' (playback takes it). */
  onAction(action: PanelAction, held: boolean): boolean {
    if (action.kind === 'exercise') {
      this.begin((this.current + 1) % this.exercises.length);
      return true;
    }
    if (!this.run) return false;
    if (action.kind === 'turn') {
      const { kind } = this.run.task;
      if (this.run.outcome !== 'open' || this.animation) return true;
      if (kind === 'twist' || kind === 'newman') this.setTwist((action.value - 0.5) * 360);
      else if (kind === 'profile' || kind === 'chair') this.setThrough(action.value * (this.total - 1));
      return true;
    }
    if (action.kind === 'ex' && !held) this.press(action.name);
    return action.kind === 'ex';
  }

  /** Pick an atom (a pick or rank task) where the ray meets the molecule; false when nothing was to pick, so
   * the press goes on to grab the molecule. With `commit` false (a hand's press in the headset) it only takes the
   * press: the atom is picked where the ray is at the release, in `drop`, so the aim can still move (FR-I07). */
  pick(ray: Raycaster, commit = true): boolean {
    const run = this.run;
    if (!run || run.outcome !== 'open' || this.animation) return false;
    const task = run.task;
    if (task.kind === 'arrows') return this.startArrow(ray);
    if (task.kind !== 'pick' && task.kind !== 'rank' && task.kind !== 'swap') return false;
    const atom = this.scene.views[this.step].atoms.atomNear(ray);
    if (atom === null) return false;
    if (!commit) return true;
    if (task.kind === 'swap') {
      const { groups, centre } = task.key;
      const group = groups.findIndex((members) => members.includes(atom) && atom !== centre);
      if (group < 0) return true;
      const first = run.picked[0];
      if (first === undefined) run.picked = [group];
      else if (first === group) run.picked = [];
      else {
        run.picked = [];
        this.swapGroups(task, first, group);
      }
      this.marksFor();
      this.refresh();
      return true;
    }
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
  /** The press of an arrow (FR-I06): on a site, with no arrow waiting, the arrow starts there. The release, in
   * `endArrow`, ends it: dragged to another site, or pressed there next, it is drawn. True if the press met a site. */
  private startArrow(ray: Raycaster): boolean {
    const run = this.run!;
    const site = this.siteAt(ray);
    if (!site) return false;
    this.dragFrom = null;
    if (!run.pending) {
      run.pending = site;
      this.dragFrom = site;
      this.marksFor();
      this.refresh();
    }
    return true;
  }

  /** The release of a press `pick` took, by mouse or hand. In an arrow exercise: on another site than the start, the
   * arrow is drawn (a drag, or the second of two clicks); on the start itself it waits (a click), unless it was
   * waiting already (a second click there takes it back); dragged off every site, it is dropped. */
  drop(ray: Raycaster): void {
    if (this.run?.task.kind !== 'arrows') { // a pick, rank or swap pressed in the headset: picked here
      this.pick(ray, true);
      return;
    }
    const run = this.run;
    const from = this.dragFrom;
    this.dragFrom = null;
    this.target = null;
    if (!run || run.outcome !== 'open' || run.task.kind !== 'arrows' || !run.pending) return;
    const site = this.siteAt(ray);
    const start = run.pending;
    const same = site !== null && JSON.stringify(site) === JSON.stringify(start);
    if (site && !same) {
      run.drawn = settled([...run.drawn, [start, this.sink(start, site)]], (a, b) => this.formsBond(a, b));
      run.pending = null;
    } else if (same && !from) run.pending = null;
    else if (!site && from) run.pending = null;
    else return;
    this.marksFor();
    this.refresh();
  }

  /** While an arrow press is held, the ray moving: the site it would end on snaps a faint arrow there (FR-I06). */
  aim(ray: Raycaster): void {
    const run = this.run;
    if (!run || run.outcome !== 'open' || run.task.kind !== 'arrows' || !run.pending) return;
    const site = this.siteAt(ray);
    const at = site && JSON.stringify(site) !== JSON.stringify(run.pending) ? site : null;
    if (JSON.stringify(at) === JSON.stringify(this.target)) return; // the marks are redrawn only on a change
    this.target = at;
    this.marksFor();
  }

  /** A press on the bond a dihedral task turns, or on an atom that turns with it, holds the bond (FR-I07): then
   * `turnHeld` turns it as the hand rolls about its ray, or the mouse moves across. `measure` is that roll, or the mouse's
   * x, in degrees, now; the turn follows its change. True if the press took the bond. */
  holdTwist(ray: Raycaster, measure: number): boolean {
    const run = this.run;
    const spec = run && run.outcome === 'open' && !this.animation ? twistOf(run.task) : null;
    if (!spec) return false;
    const view = this.scene.views[this.step].atoms;
    const { axis, atoms } = spec.turn;
    const bond = view.bondAt(ray);
    const atom = bond ? null : view.atomNear(ray);
    const onAxis = bond !== null && axis.includes(bond[0]) && axis.includes(bond[1]);
    const turning = atom !== null && (atoms.includes(atom) || axis.includes(atom));
    if (!onAxis && !turning) return false;
    this.twisting = { from: this.twist, at: measure };
    return true;
  }

  /** The held bond turns by the change in `measure` since `holdTwist`. */
  turnHeld(measure: number): void {
    if (!this.twisting || this.run?.outcome !== 'open') return;
    this.setTwist(this.twisting.from + (measure - this.twisting.at));
  }

  /** The bond is let go. */
  releaseTwist(): void {
    this.twisting = null;
  }

  /** Whether an arrow exercise is open for drawing. */
  get drawingArrows(): boolean {
    return this.run?.outcome === 'open' && !this.animation && this.run.task.kind === 'arrows';
  }

  /** The electron site under the ray: a bond, or an atom for its lone pair. */
  private siteAt(ray: Raycaster): ArrowSiteKey | null {
    const view = this.scene.views[this.step].atoms;
    const bond = view.bondAt(ray);
    const atom = bond ? null : view.atomNear(ray);
    if (!bond && atom === null) return null;
    return bond ? ['bond', Math.min(...bond), Math.max(...bond)] : ['lp', atom!];
  }

  /** Where an arrow from `start` to the picked `site` takes its pair: a bond picked is that bond; an atom picked
   * is a lone pair on it when the arrow leaves one of its bonds, else the bond it forms with the start (with the
   * start's atom that bonds to it in this step, for an arrow from a bond). */
  private sink(start: ArrowSiteKey, site: ArrowSiteKey): ArrowSiteKey {
    if (site[0] === 'bond') return site;
    const atom = site[1];
    if (start[0] === 'bond' && (start[1] === atom || start[2] === atom)) return ['lp', atom];
    const ends = start[0] === 'lp' ? [start[1]] : [start[1], start[2]];
    const end = ends.find((row) => this.formsBond(row, atom)) ?? ends[0];
    return ['bond', Math.min(end, atom), Math.max(end, atom)];
  }

  /** Whether the step forms, or strengthens, a bond between two atoms. */
  private formsBond(a: number, b: number): boolean {
    return this.scene.lesson.steps[this.step].manifest.bonds
      .some((bond) => bond.atoms.includes(a) && bond.atoms.includes(b) && bond.order_end > bond.order_start);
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
        if (k >= 1) this.animation = animation.then ?? null;
      } else if (animation.kind === 'swap') {
        const k = smooth(animation.t / SWAP_TIME);
        this.turnGroups(animation, 180 * k);
        if (k >= 1) this.animation = null;
      } else if (animation.kind === 'twist') {
        const k = smooth(animation.t / TWIST_TIME);
        this.setTwist(animation.from + (animation.to - animation.from) * k);
        if (k >= 1) this.animation = animation.then;
      } else if (animation.t >= (animation.for ?? PAUSE)) {
        this.animation = null;
        animation.then();
        return this.run !== null;
      }
    }
    if (this.held) this.hold();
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
    const first = exercise.tasks[0].kind;
    // In a schematic step the bromide first swings round to the face it attacks: an approach starts with it there, and
    // any other task before it moves, since where it goes is the answer
    const regions = exercise.tasks[0].kind === 'arrows' ? exercise.tasks[0].key.regions : undefined;
    const frame = regions ? regions.frame : schematic(step.manifest) ? (first === 'approach' ? path?.start ?? 0 : 0)
      : first === 'twist' || first === 'newman' || first === 'approach' || ALONG.has(first) ? 0 : path?.start ?? 0;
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
    // the exercise panel takes the energy panel's place, wherever it was moved to (FR-U04), and gives it back
    this.panel.mesh.position.copy(scene.panel.mesh.position);
    this.panel.mesh.quaternion.copy(scene.panel.mesh.quaternion);
    if (scene.footer) scene.footer.hidden = true;
    scene.setMouse(true);
    scene.holder.scale.setScalar(scene.scale);
    this.startTask();
  }

  private end(play: boolean): void {
    const { scene } = this;
    if (!this.run) return;
    const from = this.run.task.kind === 'approach' ? this.frame : 0; // an approach plays on from where it left the atoms
    this.run = null;
    this.animation = null;
    this.held = null;
    this.dropSecond();
    this.scene.showDrawing?.(null);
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
    scene.panel.mesh.position.copy(this.panel.mesh.position);
    scene.panel.mesh.quaternion.copy(this.panel.mesh.quaternion);
    if (scene.footer) scene.footer.hidden = false;
    scene.setMouse(false);
    if (scene.timeline) {
      scene.timeline.seek(play && from ? scene.timeline.timeAt(this.step, from) : scene.timeline.starts[this.step]);
      scene.timeline.playing = play;
    }
  }

  private startTask(): void {
    const run = this.run!;
    const task = run.task;
    this.started = performance.now();
    this.twist = 0;
    this.held = null;
    this.swaps = 0;
    this.dropSecond();
    this.showStep(task);
    this.positions = this.base.slice();
    const pair = task.kind === 'relation' || task.kind === 'superpose';
    this.scene.holder.scale.setScalar(pair ? this.saved.scale : this.scene.scale); // two molecules: the lesson's scale
    if (pair) this.scene.spin.quaternion.identity();
    if (task.kind === 'twist' || task.kind === 'newman') this.setTwist(0);
    if (ALONG.has(task.kind)) this.setThrough(0);
    this.pivot(task);
    if (task.kind === 'approach') this.startApproach(task);
    if (task.kind === 'relation') this.startRelation(task);
    this.scene.showDrawing?.(task.kind === 'pose' ? this.step : null);
    if ((task.kind === 'pose' || task.kind === 'newman') && pose(this.heldAs(), task.key.pose, 45).passed) {
      // already held close to the drawing's view: start a quarter turn away, so the view is part of the task
      this.spinTo(new Vector3(1, 0, 0).applyQuaternion(this.cameraTurn()), new Vector3(0, 0, 1).applyQuaternion(this.cameraTurn()), true);
    }
    if (task.kind === 'newman') { // turned in the screen's plane too, so Newman view lines the bond up but leaves the roll
      const right = new Vector3(1, 0, 0).applyQuaternion(this.cameraTurn());
      this.spinTo(right, right.clone().applyAxisAngle(new Vector3(0, 0, 1).applyQuaternion(this.cameraTurn()), ROLL), true);
    }
    if (task.kind === 'superpose') this.startSuperpose(task);
    if (task.kind === 'choice' && task.key.id === 'EX-R6-ENDO' && task.key.atoms?.length === 2) {
      // look along the dienophile's C=C (its two substituents lie along it): the diene's middle and its bridge then
      // show on either side, and the substituents lean over one of them
      const [a, b] = task.key.atoms;
      this.spinTo(this.towards(a, b), this.look(a), true);
    }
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
      if (run.hints === 2 && (task.kind === 'twist' || task.kind === 'newman')) this.newman();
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
    if (name === 'clear' && task.kind === 'order') {
      run.chosen = [];
      return this.refresh();
    }
    if (name === 'clear' && task.kind === 'swap' && !this.animation) {
      this.positions = this.base.slice();
      this.swaps = 0;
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
    if (task.kind === 'ez' && (name === 'E' || name === 'Z')) return this.answer(ez(name, task.key.answer));
    if (task.kind === 'profile' && name === 'check') return this.answer(profile(this.through, task.key.targets, task.key.k));
    if (task.kind === 'chair' && name === 'check') {
      const { ring, atom, substituent, answer, tolerance } = task.key;
      return this.answer(axeq(this.positions, ring, atom, substituent, answer, tolerance));
    }
    if (task.kind === 'approach' && name === 'check') return this.answer(this.measureApproach(task));
    if (task.kind === 'both' && /^[RS],[RS]$/.test(name)) return this.answer(cip(name, task.key.answer));
    if (task.kind === 'relation' && task.key.options.includes(name)) return this.answer(choice(name, task.key.answer));
    if (task.kind === 'swap' && name === 'check') {
      return this.answer(cip(configuration(this.positions, task.key.centre, task.key.priorities), task.key.answer));
    }
    if (task.kind === 'superpose' && name === 'check') return this.answer(this.measureSuperpose(task));
    if (task.kind === 'pose' && name === 'check') return this.answer(pose(this.heldAs(), task.key.pose, task.key.tolerance));
    if (task.kind === 'newman' && name === 'check') {
      const { dihedral: quad, target, tolerance } = task.key.conformation;
      const set = dihedral(this.positions, quad, target, tolerance);
      const seen = pose(this.heldAs(), task.key.pose, task.key.tolerance);
      this.answer({ passed: set.passed && seen.passed, measured: set.passed ? seen.measured : set.measured });
      if (run.outcome === 'open') {
        // which way round the drawing has it: the front methyl anticlockwise of the back one, or clockwise
        const methyl = (groups: [number, string][]) => groups.find(([, text]) => text !== 'H')?.[0] ?? 0;
        const way = shortest(0, methyl(task.key.newman.front) - methyl(task.key.newman.back)) > 0 ? 'anticlockwise' : 'clockwise';
        const apart = Math.round(Math.abs(set.measured ?? 0));
        run.feedback = set.passed
          ? `The conformation matches. Now the view: ${Math.round(seen.measured ?? 0)}° off; ${this.turnHint(task.key.pose)}.`
          : Math.abs(apart - Math.abs(target)) <= tolerance
            ? `Not yet: ${apart}° apart, but the other way round. In the drawing the front group is ${way} of the back one.`
            : `Not yet: the two groups are ${apart}° apart, as you look down the bond; the drawing has ${Math.abs(target)}°.`;
        this.refresh();
      }
      return;
    }
    if (task.kind === 'superpose' && name === 'impossible') return this.answer(choice('impossible', task.key.answer));
    if (task.kind === 'order' && name in task.key.items && !run.chosen.includes(name)) {
      run.chosen.push(name);
      this.setThrough(task.key.items[name]);
      if (run.chosen.length === task.key.answer.length) {
        this.answer(rank(run.chosen, task.key.answer));
        if (run.outcome === 'open') run.chosen = [];
      }
      return this.refresh();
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
      run.feedback = (task.key.id === 'EX-R4-ARROWS' ? 'Right: the same bridge, drawn with the two carbons the other way round.'
        : 'Right: an accepted alternative, the same pairs going the other way round the ring.')
        + (task.key.then === 'play' ? ' Watch it happen.' : '');
    }
    if (task.kind === 'arrows' && outcome === 'open') {
      const step = this.scene.lesson.steps[this.step];
      const start = this.scene.lesson.manifest.intermediates.find((inter) => inter.id === step.manifest.from);
      run.feedback = (task.key.regions && mapError(run.drawn, task.key as CompareKey, step, this.scene.lesson.elements))
        || arrowError(run.drawn, task.key, step, start?.lone_pairs ?? []);
    }
    if (task.kind === 'pose' && outcome === 'open') {
      run.feedback = `${run.feedback.replace(/\.$/, '')}: ${this.turnHint(task.key.pose)}.`;
    }
    if (task.kind === 'approach' && outcome === 'open' && task.key.plane) {
      const { low, high } = task.key;
      const measured = verdict.measured ?? 0;
      if (measured >= low && measured <= high) {
        run.feedback = `The angle is right, ${Math.round(measured)}°, but the attack comes in along the carbonyl's plane: `
          + 'aim at one of its faces.';
      }
    } else if (task.kind === 'approach' && outcome === 'open') {
      // which way the leaving group must still turn, in the student's own terms: depth is hard to judge on a screen
      const element = this.scene.lesson.manifest.atoms[task.key.reference].element;
      const way = this.towards(task.key.centre, task.key.reference).normalize().applyQuaternion(this.cameraTurn().invert());
      const turns = [...(way.z > 0.2 ? ['away from you'] : way.z < -0.2 ? ['towards you'] : []),
        ...(way.y > 0.2 ? ['down'] : way.y < -0.2 ? ['up'] : []), ...(way.x < 0.3 ? ['to the right'] : [])];
      if (turns.length) run.feedback = `${run.feedback.replace(/\.$/, '')}: turn the ${element} ${turns.join(' and ')}.`;
    }
    if (outcome === 'shown') {
      this.log('shown', null, null);
      if (task.kind === 'orient') this.spinTo(this.bond(task), this.viewDirection(task));
      if (task.kind === 'twist' && task.key.then !== 'play') this.twistTo(task.key);
      if (task.kind === 'newman') {
        this.twistTo(task.key.conformation);
        (this.animation as Extract<Animation, { kind: 'twist' }>).then = this.poseSpin(task.key.pose);
      }
      if (task.kind === 'pose') this.animation = this.poseSpin(task.key.pose);
      if (task.kind === 'profile') {
        const nearest = task.key.targets.reduce((best, target) => (Math.abs(target - this.through) < Math.abs(best - this.through)
          ? target : best));
        this.setThrough(nearest);
      }
      if (task.kind === 'chair') this.setThrough(this.total - 1);
      if (task.kind === 'swap' && configuration(this.positions, task.key.centre, task.key.priorities) !== task.key.answer) {
        this.swapGroups(task, 0, 1);
      }
      if (task.kind === 'superpose' && task.key.answer === 'superimposable') this.spinToTarget(task);
    }
    if (outcome !== 'open' && task.key.then === 'play') {
      if (task.kind === 'twist') this.solveTwist();
      else if (task.kind === 'approach') this.solveApproach(task);
      else this.animation = { kind: 'pause', t: 0, then: () => this.end(true), for: this.mapped ? READING : PAUSE };
    }
    this.marksFor();
    this.refresh();
  }

  /** Turn the atoms until the dihedral meets the task's target (the nearest ± target when either way round). */
  private twistTo(spec: Twist): void {
    const { dihedral: quad, target, absolute, turn: { axis, atoms, start } } = spec;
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
      else if (task.kind === 'ez') buttons.push({ name: 'E', label: 'E' }, { name: 'Z', label: 'Z' });
      else if (task.kind === 'both') {
        const names = task.key.centres.map((row) => this.atomName(row));
        buttons.push(...['R,R', 'R,S', 'S,R', 'S,S'].map((pair) => {
          const [a, b] = pair.split(',');
          return { name: pair, label: `${names[0]} ${a} · ${names[1]} ${b}` };
        }));
      } else if (task.kind === 'relation') {
        buttons.push(...(task.key.options as string[]).map((option) => ({ name: option, label: option[0].toUpperCase() + option.slice(1) })));
      } else if (task.kind === 'superpose') {
        buttons.push({ name: 'check', label: 'Check' }, { name: 'impossible', label: 'Cannot be done' });
      } else if (task.kind === 'swap') {
        buttons.push({ name: 'check', label: 'Check' });
        if (this.swaps) buttons.push({ name: 'clear', label: 'Start again' });
      }
      else if (task.kind === 'choice') buttons.push(...task.key.options.map((option) => ({ name: String(option), label: String(option) })));
      else if (task.kind === 'order') {
        buttons.push(...Object.keys(task.key.items).map((item) => {
          const place = run.chosen.indexOf(item);
          return { name: item, label: place >= 0 ? `${place + 1} · ${item}` : item };
        }));
        if (run.chosen.length) buttons.push({ name: 'clear', label: 'Again' });
      } else if (task.kind === 'rank') {
        if (run.picked.length) buttons.push({ name: 'clear', label: 'Start again' });
      } else if (task.kind !== 'pick') buttons.push({ name: 'check', label: 'Check' });
      if (run.hints < 2) buttons.push({ name: 'hint', label: run.hints ? 'Another hint' : 'Hint' });
      if (task.kind === 'twist' || task.kind === 'newman') buttons.push({ name: 'newman', label: 'Newman view' });
    } else if (task.key.then !== 'play') {
      const more = !run.last || this.exercises.length > 1;
      if (more) buttons.push({ name: 'next', label: run.last ? 'Next exercise' : 'Next' });
    }
    buttons.push({ name: 'exit', label: run.outcome !== 'open' && run.last ? 'Done' : 'Exit' });
    this.panel.show({
      heading, prompt: words.prompt, hint: run.hints ? words.hints[run.hints - 1] : '',
      feedback: run.feedback, tone: run.tone, buttons, dial: this.dial(task, run.outcome),
      newman: task.kind === 'newman' ? task.key.newman : undefined,
      controls: run.outcome === 'open' && !this.scene.headset?.() ? 'Drag to turn the molecule · Shift-drag to turn it in the screen\'s plane' : '',
    });
  }

  /** The dial a task shows: for turning a bond while it is open, or for moving along the lesson (a profile task
   * keeps its profile once answered, to read the answer on). */
  private dial(task: Task, outcome: Outcome): Dial | null {
    if (task.kind === 'twist' || task.kind === 'newman') return outcome === 'open' ? { label: '◀ turn the front carbon ▶' } : null;
    if (task.kind === 'chair') return outcome === 'open' ? { label: '◀ flip the ring ▶' } : null;
    if (task.kind !== 'profile') return null;
    let joins = 0;
    return { label: '◀ move along the profile ▶', curve: energiesOf(this.scene.lesson),
      joins: this.scene.lesson.steps.slice(0, -1).map((step) => (joins += step.frames)) };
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
    const spec = twistOf(this.run!.task);
    if (!spec) return;
    this.twist = degrees;
    turn(this.base, spec.turn.axis, spec.turn.atoms, spec.turn.start + this.twist, this.positions);
    this.panel.setDial(0.5 + shortest(0, this.twist) / 360);
  }

  /** How the student holds the molecule now: the turn from its frame to the viewer's (x right, y up, z towards them),
   * as x, y, z, w. */
  private heldAs(): number[] {
    const turnBy = this.cameraTurn().invert().multiply(this.scene.molecule.getWorldQuaternion(new Quaternion()));
    return [turnBy.x, turnBy.y, turnBy.z, turnBy.w];
  }

  /** Which way the molecule must still turn to be held as `target`, in the student's terms: the larger part of the turn
   * left, about the screen's horizontal, its vertical, or the line of sight. */
  private turnHint(target: readonly number[]): string {
    const [x, y, z, w] = this.heldAs();
    const left = new Quaternion(target[0], target[1], target[2], target[3]).multiply(new Quaternion(x, y, z, w).invert());
    if (left.w < 0) left.set(-left.x, -left.y, -left.z, -left.w);
    const parts = [Math.abs(left.x), Math.abs(left.y), Math.abs(left.z)];
    const most = parts.indexOf(Math.max(...parts));
    if (most === 0) return left.x > 0 ? 'tip its top towards you' : 'tip its top away from you';
    if (most === 1) return left.y > 0 ? 'turn its front to the right' : 'turn its front to the left';
    return left.z > 0 ? 'turn it anticlockwise in the screen\'s plane' : 'turn it clockwise in the screen\'s plane';
  }

  /** An animation that turns the molecule until it is held as `target`. */
  private poseSpin(target: readonly number[]): Animation {
    const { spin, holder, molecule } = this.scene;
    const want = this.cameraTurn().multiply(new Quaternion(target[0], target[1], target[2], target[3]));
    const to = holder.getWorldQuaternion(new Quaternion()).invert().multiply(want).multiply(molecule.quaternion.clone().invert());
    return { kind: 'spin', from: spin.quaternion.clone(), to, t: 0 };
  }

  /** The name a student reads for atom `row`: its element and map number. */
  private atomName(row: number): string {
    const atom = this.scene.lesson.manifest.atoms[row];
    return atom.element === 'H' ? 'H' : `${atom.element}${atom.map}`;
  }

  /** Show the step a task is set on, when it is not the one shown (each isomer of a stereochemistry exercise). */
  private showStep(task: Task): void {
    if (ALONG.has(task.kind)) return;
    const { lesson, views } = this.scene;
    const index = lesson.steps.findIndex((step) => step.manifest.id === task.key.step);
    const other = task.kind === 'relation' && task.key.other !== task.key.step
      ? lesson.steps.findIndex((step) => step.manifest.id === task.key.other) : -1;
    views.forEach((view, k) => (view.atoms.group.visible = k === index || k === other));
    if (other >= 0) views[other].atoms.update(lesson.steps[other].positions, 0);
    if (index === this.step || index < 0) return;
    this.step = index;
    const step = lesson.steps[index];
    this.frame = 0;
    this.base = step.positions.slice(0, step.atoms * 3);
  }

  /** Take away the second molecule, and put the first back where the spin turns it. */
  private dropSecond(): void {
    if (!this.second) return;
    const { view, parent } = this.second;
    parent.remove(view.group);
    view.group.traverse((item) => {
      const mesh = item as Mesh;
      mesh.geometry?.dispose();
      (mesh.material as MeshBasicMaterial | undefined)?.dispose();
    });
    this.second = null;
    this.scene.spin.position.set(0, 0, 0);
  }

  /** A molecule of step `index` with `positions`, drawn under `parent`. */
  private addSecond(index: number, positions: Float32Array, parent: Object3D): MoleculeView {
    const view = new MoleculeView(this.scene.lesson.steps[index], this.scene.lesson.elements);
    view.update(positions, 0);
    parent.add(view.group);
    this.second = { view, positions, parent };
    return view;
  }

  /** A relation task: the two isomers where the lesson lays them out, or a meso isomer and its mirror image beside it,
   * reflected in a plane past its farthest atom; turned together about their middle. */
  private startRelation(task: Extract<Task, { kind: 'relation' }>): void {
    const { lesson, molecule } = this.scene;
    const rows = lesson.elements.map((_, row) => row);
    let points = rows.map((row) => this.local(row));
    if (task.key.mirror) {
      const mirror = Math.max(...points.map((point) => point.x)) + MIRROR_GAP;
      const image = this.positions.slice();
      for (let i = 0; i < rows.length; i++) image[3 * i] = 2 * mirror - image[3 * i];
      this.addSecond(this.step, image, molecule);
      points = points.concat(rows.map((row) => new Vector3().fromArray(image, 3 * row)));
    } else {
      const other = lesson.steps.find((step) => step.manifest.id === task.key.other)!;
      points = points.concat(rows.map((row) => new Vector3().fromArray(other.positions, 3 * row)));
    }
    const middle = points.reduce((sum, point) => sum.add(point), new Vector3()).multiplyScalar(1 / points.length);
    molecule.position.copy(middle.applyQuaternion(molecule.quaternion).negate());
  }

  /** A superimposition task: the first isomer on the left, turned by the student about its middle; the target on the
   * right, held still: the other isomer, centred and turned by the key's turn from where the first starts. */
  private startSuperpose(task: Extract<Task, { kind: 'superpose' }>): void {
    const { lesson, holder, spin, molecule } = this.scene;
    const n = lesson.elements.length;
    const centre = (p: ArrayLike<number>) => {
      const sum = new Vector3();
      for (let i = 0; i < n; i++) sum.add(new Vector3(p[3 * i], p[3 * i + 1], p[3 * i + 2]));
      return sum.multiplyScalar(1 / n);
    };
    const reach = (p: ArrayLike<number>, middle: Vector3) => Math.max(...Array.from({ length: n },
      (_, i) => new Vector3(p[3 * i], p[3 * i + 1], p[3 * i + 2]).distanceTo(middle)));
    const own = centre(this.positions);
    molecule.position.copy(own.clone().applyQuaternion(molecule.quaternion).negate());
    const index = lesson.steps.findIndex((step) => step.manifest.id === task.key.other);
    const other = lesson.steps[index].positions.slice(0, n * 3);
    const theirs = centre(other);
    for (let i = 0; i < n; i++) for (let j = 0; j < 3; j++) other[3 * i + j] -= theirs.getComponent(j);
    const apart = reach(this.positions, own) + reach(other, new Vector3()) + APART;
    holder.updateWorldMatrix(true, false);
    const toHolder = holder.getWorldQuaternion(new Quaternion()).invert();
    const right = new Vector3(1, 0, 0).applyQuaternion(this.cameraTurn()).applyQuaternion(toHolder);
    spin.position.copy(right.clone().multiplyScalar(-apart / 2));
    const target = this.addSecond(index, other, holder);
    target.group.position.copy(right.multiplyScalar(apart / 2));
    const [x, y, z, w] = task.key.turn;
    target.group.quaternion.copy(toHolder.multiply(molecule.getWorldQuaternion(new Quaternion())).multiply(new Quaternion(x, y, z, w)));
  }

  /** The superimposition as it stands: every atom of the first and of the target, in the world, in Å. */
  private measureSuperpose(task: Extract<Task, { kind: 'superpose' }>): Verdict {
    const second = this.second!;
    const size = this.scene.holder.getWorldScale(new Vector3()).x;
    second.view.group.updateWorldMatrix(true, false);
    const n = this.scene.lesson.elements.length;
    const mine: number[] = [];
    const theirs: number[] = [];
    for (let i = 0; i < n; i++) {
      mine.push(...this.world(i).multiplyScalar(1 / size).toArray());
      theirs.push(...second.view.group.localToWorld(new Vector3().fromArray(second.positions, 3 * i)).multiplyScalar(1 / size).toArray());
    }
    return rmsd(mine, theirs, task.key.tolerance);
  }

  /** Turn the first molecule onto the target: its turn from the start is then the key's turn. */
  private spinToTarget(task: Extract<Task, { kind: 'superpose' }>): void {
    const { spin, molecule } = this.scene;
    const [x, y, z, w] = task.key.turn;
    const to = molecule.quaternion.clone().multiply(new Quaternion(x, y, z, w)).multiply(molecule.quaternion.clone().invert());
    this.animation = { kind: 'spin', from: spin.quaternion.clone(), to, t: 0 };
  }

  /** Swap groups `a` and `b` of a swap task (by priority): both turn half a turn about the line through the centre
   * that bisects their bonds, as the compiler checked. */
  private swapGroups(task: Extract<Task, { kind: 'swap' }>, a: number, b: number): void {
    const { centre, groups } = task.key;
    const [u, v] = [groups[a][0], groups[b][0]].map((row) => this.local(row).sub(this.local(centre)).normalize());
    this.animation = { kind: 'swap', groups: [...groups[a], ...groups[b]], centre, axis: u.add(v).normalize(),
      from: this.positions.slice(), t: 0 };
    this.swaps++;
  }

  /** A swap animation's groups, `degrees` of the way round. */
  private turnGroups(animation: Extract<Animation, { kind: 'swap' }>, degrees: number): void {
    const origin = new Vector3().fromArray(animation.from, 3 * animation.centre);
    const point = new Vector3();
    this.positions.set(animation.from);
    for (const row of animation.groups) {
      point.fromArray(animation.from, 3 * row).sub(origin).applyAxisAngle(animation.axis, (degrees * Math.PI) / 180).add(origin);
      point.toArray(this.positions, 3 * row);
    }
  }

  /** Show the frame `through` frames into the lesson (counting every step's frames in turn): its step's atoms, at
   * that frame. The dial follows. */
  private setThrough(through: number): void {
    const { lesson, views } = this.scene;
    this.through = Math.min(Math.max(Math.round(through), 0), this.total - 1);
    const { step, frame } = frameOf(lesson, this.through);
    if (step !== this.step) {
      views[this.step].atoms.group.visible = false;
      views[step].atoms.group.visible = true;
      this.step = step;
    }
    const size = lesson.steps[step].atoms * 3;
    this.frame = frame;
    this.positions = lesson.steps[step].positions.slice(frame * size, (frame + 1) * size);
    this.panel.setDial(this.through / Math.max(this.total - 1, 1));
  }

  /** An approach task's start: the nucleophile held on the student's left at the key's distance, pointing its
   * attacking atom at the carbon; the substrate turned so the attack, as it stands, fails. */
  private startApproach(task: Extract<Task, { kind: 'approach' }>): void {
    const { nucleophile, centre, reference, fragment, plane } = task.key;
    const turnBy = this.cameraTurn();
    const left = LEFT.clone().applyQuaternion(turnBy);
    // the fragment's shape, from the step's first frame, in the world's axes, turned so its attacking atom leads
    const toWorld = this.scene.molecule.getWorldQuaternion(new Quaternion());
    const offsets = fragment.map((row) => this.local(row).sub(this.local(nucleophile)).applyQuaternion(toWorld));
    const tail = offsets.reduce((sum, offset) => sum.add(offset), new Vector3()).multiplyScalar(1 / offsets.length);
    const lead = tail.lengthSq() > 1e-6 ? new Quaternion().setFromUnitVectors(tail.normalize(), left) : new Quaternion();
    this.held = {
      rows: fragment,
      offsets: offsets.map((offset) => offset.applyQuaternion(lead).add(left.clone().multiplyScalar(task.key.distance))),
    };
    if (plane) { // the C=O up, the carbonyl's plane facing the student
      const [a, b, c] = plane.map((row) => this.world(row));
      const normal = b.clone().sub(a).cross(c.clone().sub(a));
      this.alignTo(this.towards(centre, reference), normal, UP.clone().applyQuaternion(turnBy),
        TOWARDS.clone().applyQuaternion(turnBy));
    } else {
      this.spinTo(this.towards(centre, reference), FRONT_SIDE.clone().normalize().applyQuaternion(turnBy), true);
    }
    this.hold();
  }

  /** Put the held nucleophile's atoms where the world holds them, in the molecule's frame. */
  private hold(): void {
    const held = this.held!;
    const task = this.run!.task;
    if (task.kind !== 'approach') return;
    const { molecule, holder } = this.scene;
    molecule.updateWorldMatrix(true, false);
    const carbon = this.world(task.key.centre);
    const size = holder.getWorldScale(new Vector3()).x; // m per Å
    held.rows.forEach((row, k) => {
      const point = molecule.worldToLocal(carbon.clone().addScaledVector(held.offsets[k], size));
      point.toArray(this.positions, 3 * row);
    });
  }

  /** The approach as it stands, measured in the world. */
  private measureApproach(task: Extract<Task, { kind: 'approach' }>): Verdict {
    const { nucleophile, centre, reference, low, high, plane, normal } = task.key;
    const rows = [nucleophile, centre, reference, ...(plane ?? [])];
    const positions = rows.flatMap((row) => this.world(row).toArray());
    return approach(positions, 0, 1, 2, low, high, plane ? [3, 4, 5] : null, normal ?? null);
  }

  /** After an approach task: let the nucleophile go, show the step's first frame, and turn the substrate the last
   * bit so the nucleophile there comes in from where it was held; then the step plays. */
  private solveApproach(task: Extract<Task, { kind: 'approach' }>): void {
    this.held = null;
    this.positions = this.base.slice();
    this.spinTo(this.towards(task.key.centre, task.key.nucleophile), LEFT.clone().applyQuaternion(this.cameraTurn()));
    (this.animation as Extract<Animation, { kind: 'spin' }>).then = { kind: 'pause', t: 0, then: () => this.end(true) };
  }

  /** Turn the molecule, at once, so the world directions `a` and `b` come to point along `toA` and (as near as it can
   * while `a` does) `toB`. */
  private alignTo(a: Vector3, b: Vector3, toA: Vector3, toB: Vector3): void {
    const basis = (x: Vector3, y: Vector3) => {
      const e1 = x.clone().normalize();
      const e3 = e1.clone().cross(y).normalize();
      const e2 = e3.clone().cross(e1);
      return new Matrix4().makeBasis(e1, e2, e3);
    };
    const turnBy = new Quaternion().setFromRotationMatrix(basis(toA, toB).multiply(basis(a, b).transpose()));
    const { spin } = this.scene;
    const target = turnBy.multiply(spin.getWorldQuaternion(new Quaternion()));
    spin.quaternion.copy(spin.parent!.getWorldQuaternion(new Quaternion()).invert().multiply(target));
  }

  /** What an exercise turns about sits at the spin's centre: the stereocentre, the middle of the bond, or the
   * middle of the atoms to pick among. */
  private pivot(task: Task): void {
    if (ALONG.has(task.kind)) { // the lesson's own framing, which holds still as the frames change
      this.scene.molecule.position.copy(this.saved.position);
      return;
    }
    const middle = (rows: number[]) => rows.reduce((sum, row) => sum.add(this.local(row)), new Vector3())
      .multiplyScalar(1 / rows.length);
    const local = twistOf(task) ? middle(twistOf(task)!.turn.axis)
      : task.kind === 'pick' ? middle(task.key.options as number[])
        : task.kind === 'choice' && task.key.id === 'EX-R6-ENDO' ? middle(this.scene.lesson.elements.map((_, row) => row))
          : task.kind === 'choice' ? middle(task.key.atoms ?? [0])
          : task.kind === 'arrows' ? middle([...new Set(task.key.sets[0].flat().flatMap((site) => site.slice(1) as number[]))])
            : task.kind === 'ez' ? middle(task.key.atoms)
              : task.kind === 'rank' || task.kind === 'orient' || task.kind === 'label' || task.kind === 'approach'
                || task.kind === 'swap' ? this.local(task.key.centre)
                : task.kind === 'both' ? middle(task.key.centres)
                  : middle(this.scene.lesson.elements.map((_, row) => row)); // a pair: see startRelation, startSuperpose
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
    const spec = twistOf(this.run!.task);
    if (!spec || this.animation) return;
    const [front, back] = spec.turn.axis;
    const middle = this.world(front).add(this.world(back)).multiplyScalar(0.5);
    this.spinTo(this.world(front).sub(this.world(back)), this.eye().sub(middle));
  }

  // --- marks --------------------------------------------------------------------------------------------

  private clearMarks(): void {
    this.guide = null;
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
    if (task.kind === 'twist' || task.kind === 'newman') {
      const { dihedral: quad } = twistOf(task)!;
      halo(quad[0]);
      halo(quad[3]);
    } else if (task.kind === 'pose') {
      // nothing to mark: the drawing beside is the target
    } else if (task.kind === 'pick') {
      for (const option of task.key.options as number[]) halo(option);
      if (run.outcome !== 'open') tag(task.key.answer as number, '✓', 0.5);
    } else if (task.kind === 'choice') {
      for (const atom of task.key.atoms ?? []) halo(atom);
    } else if (task.kind === 'ez') {
      for (const atom of task.key.atoms) halo(atom);
    } else if (task.kind === 'chair') {
      halo(task.key.atom);
      halo(task.key.substituent);
    } else if (task.kind === 'approach') {
      halo(task.key.centre);
      if (run.hints >= 2) halo(task.key.reference);
      if (this.held) { // the line of attack, from the nucleophile to the carbon
        this.guide = new Mesh(new CylinderGeometry(0.035, 0.035, 1, 10, 1, true),
          new MeshBasicMaterial({ color: ARROW, transparent: true, opacity: 0.45, depthWrite: false }));
        this.marks.add(this.guide);
      }
    } else if (task.kind === 'both') {
      task.key.centres.forEach((row, k) => {
        halo(row);
        tag(row, run.outcome === 'open' ? this.atomName(row) : task.key.answer.split(',')[k], 0.42);
      });
    } else if (task.kind === 'swap') {
      halo(task.key.centre);
      const picked = run.picked[0];
      if (picked !== undefined) halo(task.key.groups[picked][0]);
      if (run.hints >= 2 || run.outcome !== 'open') task.key.priorities.forEach((row, k) => tag(row, String(k + 1), 0.46));
      if (run.outcome !== 'open') tag(task.key.centre, task.key.answer, 0.62).center.set(1.15, -0.15);
    } else if (task.kind === 'profile' || task.kind === 'order' || task.kind === 'relation' || task.kind === 'superpose') {
      // nothing to mark: the structure itself is the answer
    } else if (task.kind === 'arrows') {
      if (run.pending?.[0] === 'lp') halo(run.pending[1]);
      if (run.pending?.[0] === 'bond') this.bondMark(run.pending[1], run.pending[2]);
      if (run.hints >= 2) { // the bonds that form and break
        const bonds = this.scene.lesson.steps[this.step].manifest.bonds;
        for (const bond of bonds) if (bond.role === 'forming' || bond.role === 'breaking') this.bondMark(...bond.atoms);
      }
      const shown = run.outcome === 'shown' ? (task.key.sets[0] as Move[]) : run.drawn;
      for (const move of shown) this.marks.add(this.curvedArrow(move));
      if (run.pending && this.target && run.outcome === 'open') { // the arrow a release here would draw, faint
        const target = this.target;
        if (target[0] === 'lp') halo(target[1]);
        else this.bondMark(target[1], target[2]);
        const preview = this.curvedArrow([run.pending, this.sink(run.pending, target)]);
        preview.traverse((item) => {
          const material = (item as Mesh).material as MeshStandardMaterial | undefined;
          if (material) material.opacity = 0.45;
        });
        this.marks.add(preview);
      }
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
    const task = this.run?.task;
    if (this.guide && task?.kind === 'approach') {
      const [from, to] = [this.local(task.key.nucleophile), this.local(task.key.centre)];
      const along = to.clone().sub(from);
      this.guide.position.copy(from).add(to).multiplyScalar(0.5);
      this.guide.quaternion.setFromUnitVectors(new Vector3(0, 1, 0), along.clone().normalize());
      this.guide.scale.set(1, Math.max(along.length() - 0.9, 0.01), 1); // short of both atoms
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
    if (!task || this.run!.outcome !== 'open' || this.animation) return;
    if (event.code !== 'ArrowLeft' && event.code !== 'ArrowRight') return;
    const sign = event.code === 'ArrowRight' ? 1 : -1;
    if (task.kind === 'twist' || task.kind === 'newman') this.setTwist(shortest(0, this.twist + sign * STEP));
    else if (task.kind === 'profile' || task.kind === 'chair') this.setThrough(this.through + sign * (event.shiftKey ? 10 : 2));
    else return;
    event.stopImmediatePropagation();
  }
}

const smooth = (t: number): number => {
  const k = Math.min(Math.max(t, 0), 1);
  return k * k * (3 - 2 * k);
};

/** `target`, moved by whole turns to lie within half a turn of `from`. */
const shortest = (from: number, target: number): number => from + ((((target - from + 180) % 360) + 360) % 360) - 180;

type Twist = { dihedral: [number, number, number, number]; target: number; tolerance: number; absolute?: boolean;
  turn: { axis: [number, number]; atoms: number[]; start: number } };

/** What a task turns about a bond, if it turns one: a conformation task's key, or EX-C04's conformation. */
const twistOf = (task: Task): Twist | null => (task.kind === 'twist' ? task.key : task.kind === 'newman' ? task.key.conformation : null);
