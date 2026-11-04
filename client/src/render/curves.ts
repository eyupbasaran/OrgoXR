// The curved-arrow geometry of docs/build/04-animation.md §5, rebuilt on every frame from the
// atom positions. The same rules as the pipeline's reference, orgoxr.animation.curves.
import type { Arrow, Vec3 } from '../lesson/package';

const LONE_PAIR_OUT = 0.6; // Å out from the atom, along the bulge
const BOND_OUT = 0.2; // Å from the bond midpoint, towards the bulge
const FORMING_AT = 0.45; // of the way from the source atom to the target
const FORMED_OUT = 0.5; // Å beyond the atom that receives a lone pair

export type V = [number, number, number];

const sub = (a: V, b: V): V => [a[0] - b[0], a[1] - b[1], a[2] - b[2]];
const add = (a: V, b: V): V => [a[0] + b[0], a[1] + b[1], a[2] + b[2]];
const scale = (a: V, k: number): V => [a[0] * k, a[1] * k, a[2] * k];
const dot = (a: V, b: V) => a[0] * b[0] + a[1] * b[1] + a[2] * b[2];
const cross = (a: V, b: V): V => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]];
export const length = (a: V) => Math.sqrt(dot(a, a));
const unit = (a: V): V => scale(a, 1 / length(a));

export const atom = (positions: Float32Array, i: number): V => [positions[3 * i], positions[3 * i + 1], positions[3 * i + 2]];
const midpoint = (positions: Float32Array, [i, j]: [number, number]): V => scale(add(atom(positions, i), atom(positions, j)), 0.5);

/** The bulge direction now: the stored components along the frame of three atoms. */
export function bulge(positions: Float32Array, frame: [number, number, number], direction: Vec3): V {
  const [a, b, c] = frame.map((i) => atom(positions, i));
  const e1 = unit(sub(b, a));
  const e3 = unit(cross(e1, sub(c, a)));
  const e2 = cross(e3, e1);
  return add(add(scale(e1, direction[0]), scale(e2, direction[1])), scale(e3, direction[2]));
}

/** Start and end of an arrow, from the anchor rules. */
export function ends(positions: Float32Array, arrow: Arrow, anchor: [number, number], n: V): [V, V] {
  const source = arrow.from;
  const sink = arrow.to;
  let start: V;
  if ('lone_pair' in source) start = add(atom(positions, source.lone_pair), scale(n, LONE_PAIR_OUT));
  else if ('bond' in source) start = add(midpoint(positions, source.bond), scale(n, BOND_OUT));
  else start = atom(positions, source.atom);
  if ('bond' in sink) return [start, midpoint(positions, sink.bond)];
  const target = 'atom' in sink ? sink.atom : sink.lone_pair;
  const partner = anchor[1] === target ? anchor[0] : anchor[1];
  const goal = atom(positions, target);
  const from = atom(positions, partner);
  if ('bond' in source && source.bond.includes(target)) {
    return [start, add(goal, scale(unit(sub(goal, from)), FORMED_OUT))];
  }
  return [start, add(from, scale(sub(goal, from), FORMING_AT))];
}

/** The four Bézier control points: height clamp(0.35 L, 0.3, 1.0) Å along the bulge. */
export function controlPoints(start: V, end: V, n: V, fromLonePair: boolean): [V, V, V, V] {
  const chord = sub(end, start);
  const l = length(chord);
  const h = Math.min(Math.max(0.35 * l, 0.3), 1.0);
  const first = fromLonePair ? add(start, scale(n, 0.4 * l)) : add(add(start, scale(chord, 0.33)), scale(n, h));
  return [start, first, add(add(start, scale(chord, 0.67)), scale(n, h)), end];
}

/** The point at parameter `t`, written into `out`. */
export function pointOn([p0, p1, p2, p3]: [V, V, V, V], t: number, out: V = [0, 0, 0]): V {
  const s = 1 - t;
  const a = s * s * s;
  const b = 3 * s * s * t;
  const c = 3 * s * t * t;
  const d = t * t * t;
  for (let i = 0; i < 3; i++) out[i] = a * p0[i] + b * p1[i] + c * p2[i] + d * p3[i];
  return out;
}

/** The arrow's control points at these positions. */
export function arrowCurve(positions: Float32Array, arrow: Arrow, anchor: [number, number]): [V, V, V, V] {
  const n = bulge(positions, arrow.bulge.frame_atoms, arrow.bulge.direction);
  const [start, end] = ends(positions, arrow, anchor, n);
  return controlPoints(start, end, n, 'lone_pair' in arrow.from);
}
