// The curved-arrow geometry of docs/build/04-animation.md §5, rebuilt on every frame from the
// atom positions. The same rules as the pipeline's reference, orgoxr.animation.curves.
// The working vectors are kept here and the control points written into the caller's, so a frame allocates
// nothing (NFR-04); the arithmetic is done in the same order as before, so the curves are the same to the bit.
import type { Arrow, Vec3 } from '../lesson/package';

const LONE_PAIR_OUT = 0.6; // Å out from the atom, along the bulge
const BOND_OUT = 0.2; // Å from the bond midpoint, towards the bulge
const FORMING_AT = 0.45; // of the way from the source atom to the target
const FORMED_OUT = 0.5; // Å beyond the atom that receives a lone pair

export type V = [number, number, number];
export type Curve = [V, V, V, V];

const vector = (): V => [0, 0, 0];
const set = (out: V, x: number, y: number, z: number): V => {
  out[0] = x;
  out[1] = y;
  out[2] = z;
  return out;
};
const copy = (out: V, a: V): V => set(out, a[0], a[1], a[2]);
const sub = (out: V, a: V, b: V): V => set(out, a[0] - b[0], a[1] - b[1], a[2] - b[2]);
/** a + k b */
const addScaled = (out: V, a: V, b: V, k: number): V => set(out, a[0] + b[0] * k, a[1] + b[1] * k, a[2] + b[2] * k);
const dot = (a: V, b: V) => a[0] * b[0] + a[1] * b[1] + a[2] * b[2];
const cross = (out: V, a: V, b: V): V =>
  set(out, a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]);
export const length = (a: V) => Math.sqrt(dot(a, a));
const unit = (out: V, a: V): V => {
  const k = 1 / length(a);
  return set(out, a[0] * k, a[1] * k, a[2] * k);
};

export const atom = (positions: Float32Array, i: number, out: V = vector()): V =>
  set(out, positions[3 * i], positions[3 * i + 1], positions[3 * i + 2]);
const midpoint = (positions: Float32Array, [i, j]: [number, number], out: V): V => set(out,
  (positions[3 * i] + positions[3 * j]) * 0.5, (positions[3 * i + 1] + positions[3 * j + 1]) * 0.5,
  (positions[3 * i + 2] + positions[3 * j + 2]) * 0.5);

// working vectors, reused on every call
const A = vector();
const B = vector();
const C = vector();
const E1 = vector();
const E2 = vector();
const E3 = vector();
const N = vector();
const START = vector();
const END = vector();
const GOAL = vector();
const FROM = vector();
const SPAN = vector();

/** The bulge direction now: the stored components along the frame of three atoms. */
function bulge(positions: Float32Array, frame: [number, number, number], direction: Vec3, out: V): V {
  const a = atom(positions, frame[0], A);
  const b = atom(positions, frame[1], B);
  const c = atom(positions, frame[2], C);
  unit(E1, sub(E1, b, a));
  unit(E3, cross(E3, E1, sub(SPAN, c, a)));
  cross(E2, E3, E1);
  return set(out,
    E1[0] * direction[0] + E2[0] * direction[1] + E3[0] * direction[2],
    E1[1] * direction[0] + E2[1] * direction[1] + E3[1] * direction[2],
    E1[2] * direction[0] + E2[2] * direction[1] + E3[2] * direction[2]);
}

/** Start and end of an arrow, from the anchor rules, written into `start` and `end`. */
function ends(positions: Float32Array, arrow: Arrow, anchor: [number, number], n: V, start: V, end: V): void {
  const source = arrow.from;
  const sink = arrow.to;
  if ('lone_pair' in source) addScaled(start, atom(positions, source.lone_pair, start), n, LONE_PAIR_OUT);
  else if ('bond' in source) addScaled(start, midpoint(positions, source.bond, start), n, BOND_OUT);
  else atom(positions, source.atom, start);
  if ('bond' in sink) {
    midpoint(positions, sink.bond, end);
    return;
  }
  const target = 'atom' in sink ? sink.atom : sink.lone_pair;
  const partner = anchor[1] === target ? anchor[0] : anchor[1];
  const goal = atom(positions, target, GOAL);
  const from = atom(positions, partner, FROM);
  if ('bond' in source && source.bond.includes(target)) {
    addScaled(end, goal, unit(SPAN, sub(SPAN, goal, from)), FORMED_OUT);
    return;
  }
  addScaled(end, from, sub(SPAN, goal, from), FORMING_AT);
}

/** The four Bézier control points: height clamp(0.35 L, 0.3, 1.0) Å along the bulge. */
function controlPoints(start: V, end: V, n: V, fromLonePair: boolean, out: Curve): Curve {
  const chord = sub(SPAN, end, start);
  const l = length(chord);
  const h = Math.min(Math.max(0.35 * l, 0.3), 1.0);
  copy(out[0], start);
  if (fromLonePair) addScaled(out[1], start, n, 0.4 * l);
  else addScaled(out[1], addScaled(out[1], start, chord, 0.33), n, h);
  addScaled(out[2], addScaled(out[2], start, chord, 0.67), n, h);
  copy(out[3], end);
  return out;
}

/** The point at parameter `t`, written into `out`. */
export function pointOn([p0, p1, p2, p3]: Curve, t: number, out: V = [0, 0, 0]): V {
  const s = 1 - t;
  const a = s * s * s;
  const b = 3 * s * s * t;
  const c = 3 * s * t * t;
  const d = t * t * t;
  for (let i = 0; i < 3; i++) out[i] = a * p0[i] + b * p1[i] + c * p2[i] + d * p3[i];
  return out;
}

/** The arrow's control points at these positions, written into `out` (a new curve if none is given). */
export function arrowCurve(positions: Float32Array, arrow: Arrow, anchor: [number, number],
  out: Curve = [vector(), vector(), vector(), vector()]): Curve {
  bulge(positions, arrow.bulge.frame_atoms, arrow.bulge.direction, N);
  ends(positions, arrow, anchor, N, START, END);
  return controlPoints(START, END, N, 'lone_pair' in arrow.from, out);
}
