// The valence density as a cloud of Gaussian splats (O4, FR-D03): pipeline/orgoxr/splats.py fits them to each
// keyframe, and this draws them. Not the splats of radiance fields: the cloud is a medium of one colour that only gives
// off and absorbs light, so what a line of sight shows is 1 − exp(−κ ∫ρ), and the integral of a Gaussian along a line is
// known in closed form. Each splat is a flat patch facing the eye whose fragments cover 1 − exp(−κ × their own splat's
// integral), blended "over" in one colour. The transparencies multiply, so together they give exactly the exponential of the
// sum, whatever the order: nothing needs sorting (docs/build/03-visual-design.md §7). What costs time on the headset is the
// pixels covered, so a splat is drawn on an octagon that just holds the ellipse where the splat has faded to FAINT, and FAINT is
// taken off all over it so that no edge shows: a faint splat has a small octagon, and one too faint to see has none.
//
// A splat moves with the atom it belongs to. Between keyframes its offset from that atom, its weight and its covariance are
// interpolated linearly, and the covariance is factored (A Aᵀ) for the shader; that fills three small instance
// buffers a frame and makes no objects.
import {
  Color, CustomBlending, DynamicDrawUsage, InstancedBufferAttribute, InstancedBufferGeometry, BufferAttribute, Mesh, OneFactor,
  OneMinusSrcAlphaFactor, ShaderMaterial,
} from 'three';

export const CLOUD = '#B7A6F2'; // lavender: no element and no event has it
const OPACITY = 0.8; // κ, Å² per electron: how much of the light a column of density takes
const FAINT = 0.015; // the optical depth at which a splat's patch ends
const CUT = Math.tan(Math.PI / 8); // an octagon's corners, around a unit circle: (±1, ±CUT) and (±CUT, ±1)
export const NUMBERS = 10; // per splat and keyframe: weight, offset (3), covariance xx yy zz xy xz yz

/** A step's splats: the atom each belongs to, and their numbers, [keyframes, splats, NUMBERS]. */
export interface StepSplats {
  atoms: number[];
  values: Float32Array;
}

const VERTEX = /* glsl */ `
attribute vec4 splat;    // centre (Å, the molecule's frame) and weight (electrons)
attribute vec3 diagonal; // A's diagonal, where A Aᵀ is the covariance and A is lower triangular
attribute vec3 below;    // A's other entries: yx, zx, zy
uniform float opacity;
uniform float faint;
varying vec3 vOffset;
varying vec3 vRay;
varying vec4 vSplat; // A's diagonal, weight
varying vec3 vBelow;
vec3 spread(vec3 axis) { // Aᵀ axis: its length is the splat's standard deviation along a direction
  return vec3(diagonal.x * axis.x + below.x * axis.y + below.y * axis.z,
    diagonal.y * axis.y + below.z * axis.z, diagonal.z * axis.z);
}
void main() {
  mat4 back = inverse(modelViewMatrix);
  vec3 eye = back[3].xyz;
  vec3 ahead = normalize(splat.xyz - eye);
  vec3 right = normalize(cross(ahead, back[1].xyz));
  vec3 up = cross(right, ahead);
  vec3 across = spread(right);
  vec3 along = spread(up);
  float peak = opacity * splat.w / (6.2831853 * length(cross(across, along))); // the optical depth at the splat's middle
  float reach = sqrt(2.0 * max(log(peak / faint), 0.0)); // standard deviations
  // the splat's outline is an ellipse: its own two axes, rather than right and up
  float turn = 0.5 * atan(2.0 * dot(across, along), dot(across, across) - dot(along, along));
  vec3 one = cos(turn) * right + sin(turn) * up;
  vec3 other = cos(turn) * up - sin(turn) * right;
  vOffset = reach * (position.x * length(spread(one)) * one + position.y * length(spread(other)) * other);
  vRay = splat.xyz + vOffset - eye;
  vSplat = vec4(diagonal, splat.w);
  vBelow = below;
  gl_Position = projectionMatrix * modelViewMatrix * vec4(splat.xyz + vOffset, 1.0);
}`;

const FRAGMENT = /* glsl */ `
uniform vec3 colour;
uniform float opacity;
uniform float faint;
varying vec3 vOffset;
varying vec3 vRay;
varying vec4 vSplat;
varying vec3 vBelow;
vec3 whiten(vec3 v) { // A⁻¹ v, where the splat is a unit Gaussian
  float x = v.x / vSplat.x;
  float y = (v.y - vBelow.x * x) / vSplat.y;
  return vec3(x, y, (v.z - vBelow.y * x - vBelow.z * y) / vSplat.z);
}
void main() {
  vec3 at = whiten(vOffset);
  vec3 along = whiten(normalize(vRay));
  float pace = dot(along, along);
  float nearest = dot(at, at) - pow(dot(at, along), 2.0) / pace; // squared distance of the line from the centre
  float column = vSplat.w * exp(-0.5 * nearest) / (6.2831853 * vSplat.x * vSplat.y * vSplat.z * sqrt(pace)); // e/Å²
  float cover = 1.0 - exp(-max(opacity * column - faint, 0.0));
  gl_FragColor = vec4(colour, 1.0);
  #include <colorspace_fragment>
  gl_FragColor = vec4(gl_FragColor.rgb * cover, cover);
}`;

export class SplatCloud {
  readonly mesh: Mesh<InstancedBufferGeometry, ShaderMaterial>;
  private readonly splat: InstancedBufferAttribute;
  private readonly diagonal: InstancedBufferAttribute;
  private readonly below: InstancedBufferAttribute;

  /** A cloud of at most `most` splats. */
  constructor(most: number) {
    const geometry = new InstancedBufferGeometry();
    const corners = [[1, -CUT], [1, CUT], [CUT, 1], [-CUT, 1], [-1, CUT], [-1, -CUT], [-CUT, -1], [CUT, -1]];
    geometry.setAttribute('position', new BufferAttribute(new Float32Array(corners.flatMap(([x, y]) => [x, y, 0])), 3));
    geometry.setIndex([0, 1, 2, 0, 2, 3, 0, 3, 4, 0, 4, 5, 0, 5, 6, 0, 6, 7]);
    this.splat = new InstancedBufferAttribute(new Float32Array(4 * most), 4).setUsage(DynamicDrawUsage);
    this.diagonal = new InstancedBufferAttribute(new Float32Array(3 * most), 3).setUsage(DynamicDrawUsage);
    this.below = new InstancedBufferAttribute(new Float32Array(3 * most), 3).setUsage(DynamicDrawUsage);
    geometry.setAttribute('splat', this.splat);
    geometry.setAttribute('diagonal', this.diagonal);
    geometry.setAttribute('below', this.below);
    this.mesh = new Mesh(geometry, new ShaderMaterial({
      uniforms: { colour: { value: new Color(CLOUD) }, opacity: { value: OPACITY }, faint: { value: FAINT } },
      vertexShader: VERTEX, fragmentShader: FRAGMENT, transparent: true, depthWrite: false, blending: CustomBlending,
      blendSrc: OneFactor, blendDst: OneMinusSrcAlphaFactor, blendSrcAlpha: OneFactor, blendDstAlpha: OneMinusSrcAlphaFactor,
    }));
    this.mesh.frustumCulled = false;
    this.mesh.renderOrder = 2;
  }

  /** Show `step`'s splats a share `u` of the way from keyframe `k` to the next, with the atoms at `positions` (Å). */
  update(step: StepSplats, k: number, u: number, positions: Float32Array): void {
    const { atoms, values } = step;
    const count = atoms.length;
    const from = k * count * NUMBERS;
    const to = u > 0 ? from + count * NUMBERS : from;
    const splat = this.splat.array as Float32Array;
    const diagonal = this.diagonal.array as Float32Array;
    const below = this.below.array as Float32Array;
    for (let i = 0; i < count; i++) {
      const a = from + i * NUMBERS;
      const b = to + i * NUMBERS;
      const atom = 3 * atoms[i];
      for (let c = 0; c < 3; c++) splat[4 * i + c] = positions[atom + c] + mix(values, a + 1 + c, b + 1 + c, u);
      splat[4 * i + 3] = mix(values, a, b, u);
      // the covariance's Cholesky factor
      const xx = Math.sqrt(mix(values, a + 4, b + 4, u));
      const yx = mix(values, a + 7, b + 7, u) / xx;
      const zx = mix(values, a + 8, b + 8, u) / xx;
      const yy = Math.sqrt(Math.max(mix(values, a + 5, b + 5, u) - yx * yx, 1e-6));
      const zy = (mix(values, a + 9, b + 9, u) - zx * yx) / yy;
      const zz = Math.sqrt(Math.max(mix(values, a + 6, b + 6, u) - zx * zx - zy * zy, 1e-6));
      diagonal[3 * i] = xx;
      diagonal[3 * i + 1] = yy;
      diagonal[3 * i + 2] = zz;
      below[3 * i] = yx;
      below[3 * i + 1] = zx;
      below[3 * i + 2] = zy;
    }
    this.splat.needsUpdate = this.diagonal.needsUpdate = this.below.needsUpdate = true;
    this.mesh.geometry.instanceCount = count;
  }
}

const mix = (values: Float32Array, a: number, b: number, u: number): number => values[a] * (1 - u) + values[b] * u;
