// Placing the stage on the real desk (FR-I04): each controller's ray is hit-tested against the surfaces the headset
// has found (WebXR hit test). A small ring shows where a level surface meets the ray; a press that nothing else takes
// (not on a panel, the molecule or an exercise's atom) sets the stage down there, facing the viewer, with the panel
// just above the desk and the molecule over it. Without hit testing, or before a surface is found, nothing shows and
// the stage stays where it was placed, in front of the viewer.
import { Matrix4, Mesh, MeshBasicMaterial, Quaternion, RingGeometry, Vector3, type Object3D, type Scene } from 'three';
import { INK } from '../render/palette';

const LIFT = 0.24; // m from the desk up to the stage's origin: the panel (0.2 m below it) then stands just above the desk
const LEVEL = 0.8; // a surface counts as level when its normal's upward part is at least this

const pose = new Matrix4();
const normal = new Vector3();
const point = new Vector3();
const turn = new Quaternion();

export class DeskFinder {
  private readonly sources = new Map<XRInputSource, XRHitTestSource>();
  private readonly hits = new Map<XRInputSource, Vector3>(); // where each ray meets a level surface, this frame
  private readonly ring: Mesh;

  constructor(session: XRSession, scene: Scene) {
    this.ring = new Mesh(new RingGeometry(0.03, 0.04, 32).rotateX(-Math.PI / 2),
      new MeshBasicMaterial({ color: INK, transparent: true, opacity: 0.7, depthWrite: false }));
    this.ring.visible = false;
    scene.add(this.ring);
    const add = (source: XRInputSource) => {
      if (source.targetRayMode !== 'tracked-pointer' || !session.requestHitTestSource) return;
      void session.requestHitTestSource({ space: source.targetRaySpace })?.then((hitSource) => {
        this.sources.set(source, hitSource);
      }).catch(() => undefined); // no hit testing here: the stage stays in front of the viewer
    };
    for (const source of session.inputSources) add(source);
    session.addEventListener('inputsourceschange', (event) => {
      for (const source of event.added) add(source);
      for (const source of event.removed) {
        this.sources.get(source)?.cancel();
        this.sources.delete(source);
        this.hits.delete(source);
      }
    });
    session.addEventListener('end', () => {
      this.ring.removeFromParent();
      this.sources.clear();
      this.hits.clear();
    }, { once: true });
  }

  /** Per XR frame: where each ray meets a level surface; the ring on the first. */
  update(frame: XRFrame, space: XRReferenceSpace): void {
    this.ring.visible = false;
    for (const [source, hitSource] of this.sources) {
      const result = frame.getHitTestResults(hitSource)[0];
      const at = result?.getPose(space);
      if (!at) {
        this.hits.delete(source);
        continue;
      }
      pose.fromArray(at.transform.matrix);
      normal.set(0, 1, 0).applyQuaternion(turn.setFromRotationMatrix(pose));
      if (normal.y < LEVEL) {
        this.hits.delete(source);
        continue;
      }
      const hit = this.hits.get(source) ?? new Vector3();
      this.hits.set(source, hit.setFromMatrixPosition(pose));
      if (!this.ring.visible) {
        this.ring.position.copy(hit);
        this.ring.visible = true;
      }
    }
  }

  /** Set the stage down where `source`'s ray meets the desk, facing `eye`; false if it meets no level surface. */
  place(source: XRInputSource | null, stage: Object3D, eye: Vector3): boolean {
    const hit = source ? this.hits.get(source) : undefined;
    if (!hit) return false;
    stage.position.copy(point.copy(hit)).y += LIFT;
    stage.lookAt(eye.x, stage.position.y, eye.z); // +z towards the viewer, as placeInFront does
    return true;
  }
}
