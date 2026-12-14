// Input for both modes, through one set of rules:
// - point at the panel and press (trigger, pinch or mouse click) to press a button or scrub the
//   energy profile; hold and drag to keep scrubbing;
// - press on the molecule, or squeeze the grip anywhere, to grab it: it turns with the hand and
//   follows it; grab with both hands to scale it;
// - press on a panel where it has no button, or squeeze the grip pointing at it, to carry the panel: it follows the
//   hand and stays where it is let go (FR-U04). On the desktop, drag a panel where it has no button.
// Controllers and tracked hands both arrive as WebXR input sources, so hands work by pinching.
// Several panels may exist (the energy panel, the exercise panel); only the visible ones take presses.
// On the desktop, an exercise turns the molecule itself under the mouse (`MouseTurner`), as a hand does,
// instead of orbiting the camera.
// With Touch controllers, a grab and a press on the panel give a short haptic pulse (FR-I05); `buzz` gives one
// on every controller, for an exercise answered right. Tracked hands have no actuator and feel nothing.
import {
  BufferGeometry, Float32BufferAttribute, Line, LineBasicMaterial, Matrix4, Mesh, MeshBasicMaterial, Object3D,
  Plane, Quaternion, Raycaster, SphereGeometry, Vector2, Vector3, type Camera, type Sphere, type WebGLRenderer,
  type XRTargetRaySpace,
} from 'three';
import { dragging, type Panel, type PanelAction } from '../ui/energyPanel';
import { INK } from '../render/palette';

export interface Targets {
  panels: () => Panel[]; // those that can be pressed now
  reach: () => Sphere; // around the molecule, in world space
  holder: Object3D; // carries the molecule's position and scale
  spin: Object3D; // carries its rotation
  hover?: (raycaster: Raycaster | null) => boolean; // point at an atom, to link the 3D view and the 2D panel
  pick?: (raycaster: Raycaster) => boolean; // press on an atom an exercise asks for; true when it took the press
  drop?: (raycaster: Raycaster) => void; // the release of a press pick took: the atom is picked, the arrow ends, there
  aim?: (raycaster: Raycaster) => void; // each frame while that press is held
  place?: (source: XRInputSource | null) => boolean; // a press nothing else took: set the stage down where it points
  twist?: { // a dihedral task's bond, held by a press on it and turned by rolling the hand about its ray
    hold: (raycaster: Raycaster, degrees: number) => boolean;
    to: (degrees: number) => void;
    release: () => void;
  };
  movable?: () => Object3D[]; // the panels that can be carried
  lift?: (level: number) => void; // brighten the molecule: HOVER while a ray could grab it, HELD while it is held
}

export const HOVER = 0.035; // the molecule's added light while a hand points at it, free to grab it
export const HELD = 0.08; // and while it is held

type Press = 'scrub' | 'grab' | 'carry' | 'pick' | 'twist' | null;
type Carry = { mesh: Object3D; offset: Matrix4 }; // a panel carried by a hand: its pose in the hand's frame

interface Grab {
  position: Vector3; // hand, world, at the start
  rotation: Quaternion;
  holder: Vector3; // holder position in its parent at the start
  spin: Quaternion; // spin rotation in world at the start
}

const MIN_SCALE = 0.012;
const MAX_SCALE = 0.15;
const raycaster = new Raycaster();
const world = new Vector3();
const rotation = new Quaternion();
const inverse = new Quaternion();
const parentInverse = new Matrix4();
const carried = new Matrix4();
const plane = new Plane();
const point = new Vector3();

/** How far, in degrees, `controller` has rolled about its ray since `from` (the twist part of the turn since then). */
function rollOf(controller: XRTargetRaySpace, { from, forward }: { from: Quaternion; forward: Vector3 }): number {
  controller.getWorldQuaternion(rotation);
  const change = rotation.multiply(inverse.copy(from).invert()); // world turn since the hold began
  const along = change.x * forward.x + change.y * forward.y + change.z * forward.z;
  return (-2 * Math.atan2(along, change.w) * 180) / Math.PI; // clockwise as the hand sees it is positive
}

/** The nearest visible panel of `meshes` under the raycaster's ray, if any. */
function panelUnder(meshes: Object3D[]): ReturnType<Raycaster['intersectObject']>[number] | undefined {
  return raycaster.intersectObjects(meshes.filter((mesh) => mesh.visible), false)[0];
}

export class Pointers {
  private readonly hands: { controller: XRTargetRaySpace; ray: Line; cursor: Mesh; press: Press; grab: Grab | null;
    carry: Carry | null; source: XRInputSource | null; rolled?: { from: Quaternion; forward: Vector3 } }[] = [];
  private pair: { distance: number; scale: number; middle: Vector3; holder: Vector3 } | null = null;
  private lifted = 0; // the light last added to the molecule

  constructor(renderer: WebGLRenderer, scene: Object3D, private readonly targets: Targets,
    private readonly onPanel: (action: PanelAction, held: boolean) => void) {
    for (const index of [0, 1]) {
      const controller = renderer.xr.getController(index);
      const ray = new Line(new BufferGeometry().setAttribute('position', new Float32BufferAttribute([0, 0, 0, 0, 0, -1], 3)),
        new LineBasicMaterial({ color: INK, transparent: true, opacity: 0.6 }));
      const cursor = new Mesh(new SphereGeometry(0.004, 12, 8), new MeshBasicMaterial({ color: INK }));
      controller.add(ray, cursor);
      cursor.visible = false;
      scene.add(controller);
      const hand = { controller, ray, cursor, press: null as Press, grab: null as Grab | null, carry: null as Carry | null,
        source: null as XRInputSource | null };
      this.hands.push(hand);
      controller.addEventListener('connected', (event) => (hand.source = (event as unknown as { data: XRInputSource }).data));
      controller.addEventListener('disconnected', () => {
        hand.source = null;
        this.lift(0); // the session ended, or the controller went: nothing points or holds
      });
      controller.addEventListener('selectstart', () => this.press(hand));
      controller.addEventListener('selectend', () => this.release(hand));
      controller.addEventListener('squeezestart', () => {
        raycaster.setFromXRController(controller);
        if (!this.startCarry(hand)) this.startGrab(hand);
      });
      controller.addEventListener('squeezeend', () => this.release(hand));
    }
  }

  /** Call once per XR frame. */
  update(): void {
    let hovering = false;
    for (const hand of this.hands) {
      raycaster.setFromXRController(hand.controller);
      if (!hovering && !hand.grab && this.targets.hover) hovering = this.targets.hover(raycaster);
      const [hit, panel] = hitPanel(this.targets.panels());
      const length = hit ? hit.distance : 0.35;
      hand.ray.scale.z = length;
      hand.cursor.visible = Boolean(hit);
      hand.cursor.position.set(0, 0, -length);
      if (hand.press === 'scrub' && hit?.uv && panel) {
        const action = panel.hit(hit.uv);
        if (dragging(action)) this.onPanel(action!, true);
      }
    }
    if (!hovering) this.targets.hover?.(null);
    // the molecule brightens a little while a free hand points at it, and more while it is held (FR-I05)
    let level = 0;
    for (const hand of this.hands) {
      if (hand.grab) level = HELD;
      else if (!level && !hand.press) {
        raycaster.setFromXRController(hand.controller);
        if (!hitPanel(this.targets.panels())[0] && raycaster.ray.intersectsSphere(this.targets.reach())) level = HOVER;
      }
    }
    this.lift(level);
    for (const hand of this.hands) {
      if (hand.carry) this.carry(hand.controller, hand.carry);
      if (hand.press === 'twist' && hand.rolled) this.targets.twist?.to(rollOf(hand.controller, hand.rolled));
      if (hand.press === 'pick' && this.targets.aim) {
        raycaster.setFromXRController(hand.controller);
        this.targets.aim(raycaster);
      }
    }
    const [one, two] = this.hands; // no array made each frame
    if (one.grab && two.grab) this.scale(one.controller, two.controller);
    else if (one.grab || two.grab) {
      const holding = one.grab ? one : two;
      this.follow(holding.controller, holding.grab!);
    }
  }

  private press(hand: (typeof this.hands)[number]): void {
    raycaster.setFromXRController(hand.controller);
    const [hit, panel] = hitPanel(this.targets.panels());
    const action = hit?.uv && panel ? panel.hit(hit.uv) : null;
    if (action) {
      hand.press = dragging(action) ? 'scrub' : null;
      pulse(hand.source, 0.2, 15);
      this.onPanel(action, dragging(action));
      return;
    }
    if (this.startCarry(hand)) return; // a panel, where it has no button
    if (this.targets.twist) {
      const from = hand.controller.getWorldQuaternion(new Quaternion());
      if (this.targets.twist.hold(raycaster, 0)) {
        hand.rolled = { from, forward: new Vector3(0, 0, -1).applyQuaternion(from) };
        hand.press = 'twist';
        pulse(hand.source, 0.25, 15);
        return;
      }
    }
    if (this.targets.pick?.(raycaster)) {
      hand.press = 'pick';
      return;
    }
    if (raycaster.ray.intersectsSphere(this.targets.reach())) this.startGrab(hand);
    else if (this.targets.place?.(hand.source)) pulse(hand.source, 0.4, 30); // on the desk (FR-I04)
  }

  /** Take up the panel under `hand`'s ray (the raycaster is set from it), if there is one; true if it did. */
  private startCarry(hand: (typeof this.hands)[number]): boolean {
    const hit = panelUnder(this.targets.movable?.() ?? []);
    if (!hit) return false;
    hand.controller.updateMatrixWorld();
    hit.object.updateMatrixWorld();
    hand.carry = { mesh: hit.object, offset: new Matrix4().copy(hand.controller.matrixWorld).invert().multiply(hit.object.matrixWorld) };
    hand.press = 'carry';
    pulse(hand.source, 0.3, 20);
    return true;
  }

  /** The carried panel keeps its pose in the hand's frame. */
  private carry(controller: XRTargetRaySpace, { mesh, offset }: Carry): void {
    carried.multiplyMatrices(controller.matrixWorld, offset);
    carried.premultiply(parentInverse.copy(mesh.parent!.matrixWorld).invert());
    carried.decompose(mesh.position, mesh.quaternion, mesh.scale);
  }

  private release(hand: (typeof this.hands)[number]): void {
    if (hand.press === 'pick') {
      raycaster.setFromXRController(hand.controller);
      this.targets.drop?.(raycaster);
    }
    if (hand.press === 'twist') this.targets.twist?.release();
    hand.press = null;
    hand.grab = null;
    hand.carry = null;
    hand.rolled = undefined;
    this.pair = null;
    for (const other of this.hands) if (other.grab) this.startGrab(other); // the remaining hand takes over
  }

  private lift(level: number): void {
    if (level === this.lifted) return;
    this.lifted = level;
    this.targets.lift?.(level);
  }

  /** A pulse on every controller that has an actuator. */
  buzz(intensity: number, milliseconds: number): void {
    for (const hand of this.hands) pulse(hand.source, intensity, milliseconds);
  }

  private startGrab(hand: (typeof this.hands)[number]): void {
    const { holder, spin } = this.targets;
    pulse(hand.source, 0.35, 25);
    hand.press = 'grab';
    hand.grab = {
      position: hand.controller.getWorldPosition(new Vector3()),
      rotation: hand.controller.getWorldQuaternion(new Quaternion()),
      holder: holder.position.clone(),
      spin: spin.getWorldQuaternion(new Quaternion()),
    };
    this.pair = null;
  }

  /** One hand: the molecule turns with the hand and moves with it. */
  private follow(controller: XRTargetRaySpace, grab: Grab): void {
    const { holder, spin } = this.targets;
    controller.getWorldQuaternion(rotation);
    const turn = rotation.clone().multiply(inverse.copy(grab.rotation).invert());
    const target = turn.multiply(grab.spin); // the spin's new world rotation
    spin.parent!.getWorldQuaternion(inverse).invert();
    spin.quaternion.copy(inverse.multiply(target));
    controller.getWorldPosition(world).sub(grab.position);
    holder.position.copy(grab.holder).add(this.toParent(holder, world));
  }

  /** Two hands: the distance between them scales the molecule, their midpoint moves it. */
  private scale(a: XRTargetRaySpace, b: XRTargetRaySpace): void {
    const { holder } = this.targets;
    const pa = a.getWorldPosition(new Vector3());
    const pb = b.getWorldPosition(new Vector3());
    const middle = pa.clone().add(pb).multiplyScalar(0.5);
    const distance = pa.distanceTo(pb);
    this.pair ??= { distance, scale: holder.scale.x, middle, holder: holder.position.clone() };
    const factor = Math.min(Math.max((this.pair.scale * distance) / Math.max(this.pair.distance, 1e-3), MIN_SCALE), MAX_SCALE);
    holder.scale.setScalar(factor);
    holder.position.copy(this.pair.holder).add(this.toParent(holder, middle.sub(this.pair.middle)));
  }

  /** A world-space offset in the frame of `object`'s parent. */
  private toParent(object: Object3D, offset: Vector3): Vector3 {
    parentInverse.copy(object.parent!.matrixWorld).invert();
    const origin = new Vector3().applyMatrix4(parentInverse);
    return offset.clone().applyMatrix4(parentInverse).sub(origin);
  }
}

/** Mouse on the desktop: clicks and drags on the panel; the orbit controls get everything else. */
export class MousePointer {
  private scrubbing = false;
  private readonly pointer = new Vector2();
  private carrying: { mesh: Object3D; offset: Vector3 } | null = null; // a panel dragged, and its centre from the grab point

  /** Create it before the orbit controls, so a press on the panel can be kept from them. */
  constructor(private readonly element: HTMLElement, private readonly camera: Camera, private readonly panels: () => Panel[],
    private readonly onPanel: (action: PanelAction, held: boolean) => void,
    private readonly setOrbit: (enabled: boolean) => void, private readonly movable: () => Object3D[] = () => []) {
    element.addEventListener('pointerdown', (event) => this.down(event));
    element.addEventListener('pointermove', (event) => this.move(event));
    window.addEventListener('pointerup', () => this.up());
  }

  private hit(event: PointerEvent): PanelAction | null {
    const box = this.element.getBoundingClientRect();
    this.pointer.set(((event.clientX - box.left) / box.width) * 2 - 1, -((event.clientY - box.top) / box.height) * 2 + 1);
    raycaster.setFromCamera(this.pointer, this.camera);
    const [hit, panel] = hitPanel(this.panels());
    return hit?.uv && panel ? panel.hit(hit.uv) : null;
  }

  private down(event: PointerEvent): void {
    const action = this.hit(event);
    if (!action) {
      // a panel where it has no button: drag it, in the plane facing the camera through the point taken
      const hit = panelUnder(this.movable());
      if (!hit) return;
      event.stopImmediatePropagation();
      this.setOrbit(false);
      plane.setFromNormalAndCoplanarPoint(this.camera.getWorldDirection(new Vector3()), hit.point);
      this.carrying = { mesh: hit.object, offset: hit.object.getWorldPosition(new Vector3()).sub(hit.point) };
      return;
    }
    event.stopImmediatePropagation();
    this.setOrbit(false);
    this.scrubbing = dragging(action);
    this.onPanel(action, this.scrubbing);
  }

  private move(event: PointerEvent): void {
    if (this.carrying) {
      this.hit(event); // sets the ray
      const { mesh, offset } = this.carrying;
      if (raycaster.ray.intersectPlane(plane, point)) mesh.position.copy(mesh.parent!.worldToLocal(point.add(offset)));
      return;
    }
    if (!this.scrubbing) return;
    const action = this.hit(event);
    if (dragging(action)) this.onPanel(action!, true);
  }

  private up(): void {
    this.scrubbing = false;
    this.carrying = null;
    this.setOrbit(true);
  }
}

/** A haptic pulse on a controller, where the browser gives it an actuator (Quest Browser does, as `pulse`). */
function pulse(source: XRInputSource | null, intensity: number, milliseconds: number): void {
  const actuator = source?.gamepad?.hapticActuators?.[0] as { pulse?: (value: number, ms: number) => unknown } | undefined;
  void actuator?.pulse?.(intensity, milliseconds);
}

/** The nearest visible panel under the raycaster's ray, and where it was hit. */
function hitPanel(panels: Panel[]): [ReturnType<Raycaster['intersectObject']>[number] | undefined, Panel | undefined] {
  const shown = panels.filter((panel) => panel.mesh.visible);
  const hit = raycaster.intersectObjects(shown.map((panel) => panel.mesh), false)[0];
  return [hit, shown.find((panel) => panel.mesh === hit?.object)];
}

/** Desktop drag on the molecule during an exercise: turns the molecule about the view's axes, as a hand
 * turns it in the headset, so the camera stays where the student looks from. Create it after the
 * `MousePointer`, which keeps presses on a panel from reaching it. */
export class MouseTurner {
  enabled = false;
  private last: Vector2 | null = null;

  constructor(element: HTMLElement, private readonly camera: Camera, private readonly spin: Object3D,
    private readonly hold: (held: boolean) => void = () => {}) {
    element.addEventListener('pointerdown', (event) => {
      if (!this.enabled || event.button !== 0) return;
      this.last = new Vector2(event.clientX, event.clientY);
      this.hold(true); // the molecule brightens while held, as in the headset
    });
    element.addEventListener('pointermove', (event) => this.move(event));
    window.addEventListener('pointerup', () => {
      if (this.last) this.hold(false);
      this.last = null;
    });
  }

  private move(event: PointerEvent): void {
    if (!this.enabled || !this.last) return;
    const [dx, dy] = [event.clientX - this.last.x, event.clientY - this.last.y];
    this.last.set(event.clientX, event.clientY);
    const up = new Vector3(0, 1, 0).applyQuaternion(this.camera.quaternion);
    const right = new Vector3(1, 0, 0).applyQuaternion(this.camera.quaternion);
    const towards = new Vector3(0, 0, 1).applyQuaternion(this.camera.quaternion);
    // Shift turns it in the screen's plane instead, clockwise as the mouse goes right: the turn a trackball cannot give
    const turn = event.shiftKey ? new Quaternion().setFromAxisAngle(towards, -dx * TURN)
      : new Quaternion().setFromAxisAngle(right, dy * TURN).multiply(new Quaternion().setFromAxisAngle(up, dx * TURN));
    const target = turn.multiply(this.spin.getWorldQuaternion(new Quaternion()));
    this.spin.parent!.getWorldQuaternion(inverse).invert();
    this.spin.quaternion.copy(inverse.multiply(target));
  }
}

const TURN = 0.009; // rad per pixel dragged
