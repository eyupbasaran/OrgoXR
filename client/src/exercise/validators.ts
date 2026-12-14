// Exercise validators (docs/plan/07-exercise-catalog.md §2): a port of the Python reference,
// pipeline/orgoxr/validators.py. Both must give the verdicts of the shared golden vectors in
// validators/vectors/ (ADR-08), so this follows the reference line by line, rounding included.
// Positions are a flat array of x, y, z per atom, in Å; angles are in degrees.

export const DIGITS = 3; // a measured value is rounded to this many decimals, as in Python

export interface Verdict {
  passed: boolean;
  measured: number | null;
}

type V = [number, number, number];

const at = (positions: ArrayLike<number>, i: number): V => [positions[3 * i], positions[3 * i + 1], positions[3 * i + 2]];
const sub = (a: V, b: V): V => [a[0] - b[0], a[1] - b[1], a[2] - b[2]];
const dot = (a: V, b: V): number => a[0] * b[0] + a[1] * b[1] + a[2] * b[2];
const cross = (a: V, b: V): V => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]];
const scale = (a: V, k: number): V => [a[0] * k, a[1] * k, a[2] * k];
const norm = (a: V): number => Math.sqrt(dot(a, a));
const degrees = (radians: number): number => (radians * 180) / Math.PI;

/** Round half away from zero at `DIGITS` decimals, through the decimal string, as Python's round does for
 * every value that is not exactly half way (which no measured angle is in practice). */
export function rounded(value: number): number {
  const result = Number(value.toFixed(DIGITS));
  return Object.is(result, -0) ? 0 : result;
}

/** The angle between u and v, in [0, 180]. */
export function angle(u: V, v: V): number {
  const cos = dot(u, v) / (norm(u) * norm(v));
  return degrees(Math.acos(Math.min(1, Math.max(-1, cos))));
}

/** The a–b–c–d dihedral, in (−180, 180]. */
export function dihedralAngle(positions: ArrayLike<number>, a: number, b: number, c: number, d: number): number {
  const pb = at(positions, b);
  const pc = at(positions, c);
  const axis = scale(sub(pc, pb), 1 / norm(sub(pc, pb)));
  let v = sub(at(positions, a), pb);
  let w = sub(at(positions, d), pc);
  v = sub(v, scale(axis, dot(v, axis)));
  w = sub(w, scale(axis, dot(w, axis)));
  return degrees(Math.atan2(dot(cross(axis, v), w), dot(v, w)));
}

/** How far `value` is from `target`, the short way round, in [0, 180]. */
export function off(value: number, target: number): number {
  return Math.abs(mod(value - target + 180, 360) - 180);
}

const mod = (a: number, n: number): number => ((a % n) + n) % n; // Python's %, for a positive n

/** VAL-CIP: the chosen R or S is the label the compiler read from the 3D structure. */
export function cip(answer: string, key: string): Verdict {
  return { passed: answer === key, measured: null };
}

/** VAL-CHOICE: the chosen option (a word, or an atom's row) is the answer key. */
export function choice(answer: string | number, key: string | number): Verdict {
  return { passed: answer === key, measured: null };
}

/** VAL-ORIENT: the bond from the stereocentre to its lowest-priority neighbour points away from the viewer,
 * along `view` (the direction the viewer looks in), within `tolerance` degrees. */
export function orient(positions: ArrayLike<number>, centre: number, away: number, view: V, tolerance = 25): Verdict {
  const measured = rounded(angle(sub(at(positions, away), at(positions, centre)), view));
  return { passed: measured <= tolerance, measured };
}

/** VAL-DIHEDRAL: the dihedral `quad` lies within `tolerance` degrees of `target`, or when `absolute` of ±`target`
 * (gauche either way round); it measures the dihedral. */
export function dihedral(positions: ArrayLike<number>, quad: [number, number, number, number], target: number,
  tolerance: number, absolute = false): Verdict {
  const measured = rounded(dihedralAngle(positions, ...quad));
  return { passed: off(absolute ? Math.abs(measured) : measured, target) <= tolerance, measured };
}

/** A site an arrow starts or ends at: a lone pair on an atom, or the bond between two atoms (a < b). */
export type ArrowSite = ['lp', number] | ['bond', number, number];
export type Move = [ArrowSite, ArrowSite];

/** VAL-ARROW: the arrows drawn are one of the accepted sets, in any order. It measures which: 0 for the canonical
 * set, 1 or more for an accepted alternative, null for none. */
export function arrow(answer: readonly Move[], sets: readonly (readonly Move[])[]): Verdict {
  const key = (moves: readonly Move[]) => moves.map((move) => JSON.stringify(move)).sort().join('|');
  const drawn = key(answer);
  const match = sets.findIndex((moves) => key(moves) === drawn);
  return { passed: match >= 0, measured: match >= 0 ? match : null };
}

/** VAL-RANK: the items in the key's order; it measures how many sit in their place. */
export function rank(answer: readonly unknown[], key: readonly unknown[]): Verdict {
  const placed = key.filter((item, k) => answer[k] === item).length;
  return { passed: answer.length === key.length && placed === key.length, measured: placed };
}

/** `positions` with `atoms` turned rigidly by `degrees` about the axis from atom axis[0] to atom axis[1],
 * right-handed (Rodrigues), written into `out` (which may be `positions`). */
export function turn(positions: ArrayLike<number>, axis: [number, number], atoms: number[], degreesBy: number,
  out: Float32Array | number[] = Array.from(positions)): Float32Array | number[] {
  if (out !== positions) for (let i = 0; i < positions.length; i++) out[i] = positions[i];
  const origin = at(positions, axis[0]);
  const direction = sub(at(positions, axis[1]), origin);
  const k = scale(direction, 1 / norm(direction));
  const theta = (degreesBy * Math.PI) / 180;
  const [cos, sin] = [Math.cos(theta), Math.sin(theta)];
  for (const i of atoms) {
    const v = sub(at(positions, i), origin);
    const kv = cross(k, v);
    const along = dot(v, k) * (1 - cos);
    for (let j = 0; j < 3; j++) out[3 * i + j] = v[j] * cos + kv[j] * sin + k[j] * along + origin[j];
  }
  return out;
}
