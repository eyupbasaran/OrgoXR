// Lone-pair lobes (FR-L07; docs/build/03-visual-design.md §6): on the lone pairs that take part in the step, the
// sources of its curved arrows, at most eight. Each lobe stands out of its atom towards where its arrow sends the
// pair, translucent and Fresnel-weighted (brighter at the rim), front faces only, no depth write; it fades as its
// arrow draws on and the pair becomes a bond. They show with the arrows (render/display.ts).
import {
  Color, FrontSide, Group, Mesh, Quaternion, ShaderMaterial, SphereGeometry, Vector3,
} from 'three';
import type { Step } from '../lesson/package';
import { arrowTiming, grownAt } from './arrows';
import { sampleSeries } from '../lesson/timeline';
import { addsLight } from './light';
import { ARROW, atomRadius } from './palette';

const MOST = 8;
const LOBE = { across: 0.3, along: 0.52 }; // Å, the lobe's half-widths
const OUT = 0.95; // of the atom's radius: where the lobe's middle sits, out from the atom's centre
const Y = new Vector3(0, 1, 0);
const at = new Vector3(); // working values, reused each frame
const towards = new Vector3();
const turn = new Quaternion();

const vertexShader = /* glsl */ `
  varying vec3 vNormal;
  varying vec3 vView;
  void main() {
    vec4 world = modelViewMatrix * vec4(position, 1.0);
    vNormal = normalize(normalMatrix * normal);
    vView = normalize(-world.xyz);
    gl_Position = projectionMatrix * world;
  }`;
const fragmentShader = /* glsl */ `
  uniform vec3 colour;
  uniform float opacity;
  varying vec3 vNormal;
  varying vec3 vView;
  void main() {
    float rim = pow(1.0 - abs(dot(normalize(vNormal), normalize(vView))), 1.6);
    gl_FragColor = vec4(colour, opacity * (0.22 + 0.78 * rim));
  }`;

interface Lobe {
  atom: number;
  towards: number; // the atom the pair goes to
  progress: Float32Array; // its arrow's progress per frame
  mesh: Mesh;
  material: ShaderMaterial;
}

export class LonePairs {
  readonly group = new Group();
  private readonly lobes: Lobe[] = [];

  constructor(step: Step, elements: string[]) {
    const geometry = new SphereGeometry(1, 24, 16);
    for (const arrow of step.manifest.arrows) {
      if (!('lone_pair' in arrow.from) || this.lobes.length >= MOST) continue;
      const atom = arrow.from.lone_pair;
      const sink = arrow.to as { atom?: number; lone_pair?: number; bond?: [number, number] };
      const to = sink.atom ?? sink.lone_pair ?? sink.bond?.find((other) => other !== atom) ?? atom;
      const material = addsLight(new ShaderMaterial({
        uniforms: { colour: { value: new Color(ARROW) }, opacity: { value: 0 } },
        vertexShader, fragmentShader, transparent: true, depthWrite: false, side: FrontSide,
      }));
      const mesh = new Mesh(geometry, material);
      mesh.renderOrder = 4;
      mesh.userData.radius = atomRadius(elements[atom]);
      this.group.add(mesh);
      this.lobes.push({ atom, towards: to, progress: arrowTiming(arrow, step).progress, mesh, material });
    }
  }

  /** Place each lobe on its atom at `frame`, pointing at where its pair goes, fading as its arrow draws on. */
  update(positions: Float32Array, frame: number): void {
    for (const lobe of this.lobes) {
      at.fromArray(positions, 3 * lobe.atom);
      towards.fromArray(positions, 3 * lobe.towards).sub(at);
      if (towards.lengthSq() < 1e-8) towards.set(0, 1, 0);
      towards.normalize();
      const radius = lobe.mesh.userData.radius as number;
      lobe.mesh.position.copy(at).addScaledVector(towards, radius * OUT + LOBE.along * 0.6);
      lobe.mesh.quaternion.copy(turn.setFromUnitVectors(Y, towards));
      lobe.mesh.scale.set(LOBE.across, LOBE.along, LOBE.across);
      const drawn = grownAt(sampleSeries(lobe.progress, 1, 0, frame));
      lobe.material.uniforms.opacity.value = 0.85 * (1 - drawn);
      lobe.mesh.visible = drawn < 0.98;
    }
  }
}
