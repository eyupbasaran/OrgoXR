// Passthrough mixed reality on Meta Quest 3: an immersive-ar WebXR session with the floor as the
// reference, hands as input where available, and a locked 72 Hz frame rate, which Meta recommends
// in passthrough (ADR-17 tunes it in S09).
import { Quaternion, Vector3, type Object3D, type WebGLRenderer } from 'three';

const AHEAD = 0.65; // m in front of the eyes
const BELOW = 0.12; // m below eye height
const FRAME_RATE = 72;

export async function arSupported(): Promise<boolean> {
  if (!navigator.xr) return false;
  try { // a frame without the xr-spatial-tracking permission refuses (a page hosted inside another site)
    return await navigator.xr.isSessionSupported('immersive-ar');
  } catch {
    return false;
  }
}

export async function startAR(renderer: WebGLRenderer, onEnd: () => void): Promise<XRSession> {
  const session = await navigator.xr!.requestSession('immersive-ar', {
    requiredFeatures: ['local-floor'],
    optionalFeatures: ['hand-tracking', 'hit-test'], // hit testing sets the stage on the desk (xr/desk.ts)
  });
  renderer.xr.setReferenceSpaceType('local-floor');
  renderer.xr.setFoveation(0.4); // three.js defaults to the maximum, which blurs the panel
  await renderer.xr.setSession(session);
  const rated = session as XRSession & { updateTargetFrameRate?: (rate: number) => Promise<void> };
  await rated.updateTargetFrameRate?.(FRAME_RATE).catch(() => undefined);
  session.addEventListener('end', onEnd, { once: true });
  return session;
}

/** Put the stage in front of the viewer, a little below the eyes, facing them. False until tracked. */
export function placeInFront(stage: Object3D, frame: XRFrame, space: XRReferenceSpace): boolean {
  const pose = frame.getViewerPose(space);
  if (!pose) return false;
  const { position, orientation } = pose.transform;
  const eye = new Vector3(position.x, position.y, position.z);
  const forward = new Vector3(0, 0, -1).applyQuaternion(new Quaternion(orientation.x, orientation.y, orientation.z, orientation.w));
  forward.y = 0;
  if (forward.lengthSq() < 1e-6) forward.set(0, 0, -1);
  forward.normalize();
  stage.position.copy(eye).addScaledVector(forward, AHEAD);
  stage.position.y = eye.y - BELOW;
  stage.lookAt(eye.x, stage.position.y, eye.z); // the stage's +z faces the viewer, as the view frame expects
  return true;
}
