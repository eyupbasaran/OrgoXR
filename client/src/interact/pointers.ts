// Input for both modes, through one set of rules:
// - point at the panel and press (trigger, pinch or mouse click) to press a button or scrub the
//   energy profile; hold and drag to keep scrubbing;
// - press on the molecule, or squeeze the grip anywhere, to grab it: it turns with the hand and
//   follows it; grab with both hands to scale it.
// Controllers and tracked hands both arrive as WebXR input sources, so hands work by pinching.
import {
  BufferGeometry, Float32BufferAttribute, Line, LineBasicMaterial, Matrix4, Mesh, MeshBasicMaterial, Object3D,
  Quaternion, Raycaster, SphereGeometry, Vector2, Vector3, type Camera, type Sphere, type WebGLRenderer,
  type XRTargetRaySpace,
} from 'three';
import type { EnergyPanel, PanelAction } from '../ui/energyPanel';
import { INK } from '../render/palette';

export interface Targets {
  panel: EnergyPanel;
  reach: () => Sphere; // around the molecule, in world space
  holder: Object3D; // carries the molecule's position and scale
  spin: Object3D; // carries its rotation
}

type Press = 'scrub' | 'grab' | null;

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

export class Pointers {
  private readonly hands: { controller: XRTargetRaySpace; ray: Line; cursor: Mesh; press: Press; grab: Grab | null }[] = [];
  private pair: { distance: number; scale: number; middle: Vector3; holder: Vector3 } | null = null;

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
      const hand = { controller, ray, cursor, press: null as Press, grab: null as Grab | null };
      this.hands.push(hand);
      controller.addEventListener('selectstart', () => this.press(hand));
      controller.addEventListener('selectend', () => this.release(hand));
      controller.addEventListener('squeezestart', () => this.startGrab(hand));
      controller.addEventListener('squeezeend', () => this.release(hand));
    }
  }

  /** Call once per XR frame. */
  update(): void {
    for (const hand of this.hands) {
      raycaster.setFromXRController(hand.controller);
      const hit = raycaster.intersectObject(this.targets.panel.mesh, false)[0];
      const length = hit ? hit.distance : 0.35;
      hand.ray.scale.z = length;
      hand.cursor.visible = Boolean(hit);
      hand.cursor.position.set(0, 0, -length);
      if (hand.press === 'scrub' && hit?.uv) {
        const action = this.targets.panel.hit(hit.uv);
        if (action?.kind === 'scrub') this.onPanel(action, true);
      }
    }
    const holding = this.hands.filter((hand) => hand.grab);
    if (holding.length === 2) this.scale(holding[0].controller, holding[1].controller);
    else if (holding.length === 1) this.follow(holding[0].controller, holding[0].grab!);
  }

  private press(hand: (typeof this.hands)[number]): void {
    raycaster.setFromXRController(hand.controller);
    const hit = raycaster.intersectObject(this.targets.panel.mesh, false)[0];
    const action = hit?.uv ? this.targets.panel.hit(hit.uv) : null;
    if (action) {
      hand.press = action.kind === 'scrub' ? 'scrub' : null;
      this.onPanel(action, action.kind === 'scrub');
      return;
    }
    if (raycaster.ray.intersectsSphere(this.targets.reach())) this.startGrab(hand);
  }

  private release(hand: (typeof this.hands)[number]): void {
    hand.press = null;
    hand.grab = null;
    this.pair = null;
    for (const other of this.hands) if (other.grab) this.startGrab(other); // the remaining hand takes over
  }

  private startGrab(hand: (typeof this.hands)[number]): void {
    const { holder, spin } = this.targets;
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

  /** Create it before the orbit controls, so a press on the panel can be kept from them. */
  constructor(private readonly element: HTMLElement, private readonly camera: Camera, private readonly panel: EnergyPanel,
    private readonly onPanel: (action: PanelAction, held: boolean) => void,
    private readonly setOrbit: (enabled: boolean) => void) {
    element.addEventListener('pointerdown', (event) => this.down(event));
    element.addEventListener('pointermove', (event) => this.move(event));
    window.addEventListener('pointerup', () => this.up());
  }

  private hit(event: PointerEvent): PanelAction | null {
    const box = this.element.getBoundingClientRect();
    this.pointer.set(((event.clientX - box.left) / box.width) * 2 - 1, -((event.clientY - box.top) / box.height) * 2 + 1);
    raycaster.setFromCamera(this.pointer, this.camera);
    const hit = raycaster.intersectObject(this.panel.mesh, false)[0];
    return hit?.uv ? this.panel.hit(hit.uv) : null;
  }

  private down(event: PointerEvent): void {
    const action = this.hit(event);
    if (!action) return;
    event.stopImmediatePropagation();
    this.setOrbit(false);
    this.scrubbing = action.kind === 'scrub';
    this.onPanel(action, this.scrubbing);
  }

  private move(event: PointerEvent): void {
    if (!this.scrubbing) return;
    const action = this.hit(event);
    if (action?.kind === 'scrub') this.onPanel(action, true);
  }

  private up(): void {
    this.scrubbing = false;
    this.setOrbit(true);
  }
}
