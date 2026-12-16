// The geometry of the 2D panel, without three.js: which bonds the panel draws over the base SVG and how,
// where each curved arrow runs, and when a step's drawing switches from its start's wedges and charges to
// its end's. All in the depiction's SVG units (y down). The panel (skeletalPanel.ts) turns these into meshes.
import type { Arrow, Depiction, Step, StepManifest } from '../lesson/package';

export type P = [number, number];

const LABEL_GAP = 8; // SVG units a line stops short of an atom drawn as a label (not carbon)
const LONE_PAIR_OUT = 9; // units out from the atom where an arrow from a lone pair starts
const SHORT_OF = 8; // units short of the atom an arrow ends on, along its last stretch
const BULGE = 0.38; // of the chord, how far an arrow bows out
const MIN_BULGE = 11; // units an arrow bows out at least
export const SIDE = 5; // units between the lines of a double bond

const sub = (a: P, b: P): P => [a[0] - b[0], a[1] - b[1]];
const add = (a: P, b: P): P => [a[0] + b[0], a[1] + b[1]];
const scale = (a: P, k: number): P => [a[0] * k, a[1] * k];
const norm = (a: P): number => Math.hypot(a[0], a[1]);
const unit = (a: P): P => (norm(a) > 1e-9 ? scale(a, 1 / norm(a)) : [0, -1]);
const mid = (a: P, b: P): P => scale(add(a, b), 0.5);

/** The drawn atoms' coordinates: the same for every intermediate, so the first one's serve. */
export function coordsOf(depiction: Depiction): (P | null)[] {
  return Object.values(depiction.coords)[0];
}

/** The bonds that stay through the step but that only its other intermediate draws as a wedge or a hash: the base SVG
 * leaves them out, so the drawing of intermediate `id` needs them as plain lines (the C–H bonds of an alkene whose
 * carbons become stereocentres). */
export function plainBonds(depiction: Depiction, step: StepManifest, id: string): [number, number][] {
  const wedged = (key: string) => (depiction.stereo[key] ?? []).map(({ atoms: [a, b] }) => `${Math.min(a, b)}-${Math.max(a, b)}`);
  const own = new Set(wedged(id));
  const other = new Set([step.from, step.to].flatMap(wedged).filter((pair) => !own.has(pair)));
  return step.bonds.filter(({ role, atoms }) => role === 'spectator' && other.has(atoms.join('-'))).map(({ atoms }) => atoms);
}

/** The middle of the drawing, to bow arrows and put second lines on the inside. */
export function centreOf(coords: (P | null)[]): P {
  const drawn = coords.filter((c): c is P => c !== null);
  return scale(drawn.reduce((sum, c) => add(sum, c), [0, 0] as P), 1 / Math.max(drawn.length, 1));
}

/** The frame where the drawing switches from the step's start (its wedges and charges) to its end: the TS,
 * or for a step without one, where its changing bonds are half way on average. */
export function switchFrame(step: Step): number {
  if (step.manifest.ts_frame !== null) return step.manifest.ts_frame;
  const bonds = step.manifest.bonds;
  const changing = bonds.map((bond, k) => [bond, k] as const).filter(([bond]) => bond.role !== 'spectator');
  if (!changing.length) return step.frames - 1;
  for (let f = 0; f < step.frames; f++) {
    let sum = 0;
    for (const [bond, k] of changing) {
      const span = bond.order_end - bond.order_start;
      sum += span ? (step.bondOrders[f * bonds.length + k] - bond.order_start) / span : 1;
    }
    if (sum / changing.length >= 0.5) return f;
  }
  return step.frames - 1;
}

/** The ends of the line for bond i–j, stopped short of atoms drawn as labels. */
export function bondEnds(coords: (P | null)[], elements: string[], i: number, j: number): [P, P] | null {
  const [a, b] = [coords[i], coords[j]];
  if (!a || !b) return null;
  const along = unit(sub(b, a));
  const length = norm(sub(b, a));
  const cutA = elements[i] === 'C' ? 0 : Math.min(LABEL_GAP, length / 3);
  const cutB = elements[j] === 'C' ? 0 : Math.min(LABEL_GAP, length / 3);
  return [add(a, scale(along, cutA)), sub(b, scale(along, cutB))];
}

/** How a changing bond of order `order` is drawn, as the 3D view draws it (render/molecule.ts): `whole` solid
 * lines, and one dashed line for the fraction above them, whose dashes fill as it grows. */
export function bondStyle(order: number): { whole: number; duty: number } {
  const whole = Math.floor(order + 0.02);
  const fraction = Math.max(order - whole, 0);
  return { whole, duty: Math.min(Math.max((fraction - 0.1) / 0.8, 0), 1) };
}

/** The unit normal to a–b on the side of `towards`. */
export function sideOf(a: P, b: P, towards: P): P {
  const along = unit(sub(b, a));
  const normal: P = [-along[1], along[0]];
  const m = mid(a, b);
  const inward = (towards[0] - m[0]) * normal[0] + (towards[1] - m[1]) * normal[1];
  return inward >= 0 ? normal : scale(normal, -1);
}

/** A curved arrow as a quadratic Bézier: start, control and end. From a lone pair it starts just off its
 * atom, away from the atom's drawn neighbours; from a bond, at the bond's middle. It ends at the middle of a
 * bond (a bond that forms ends between its atoms), or short of an atom, coming in along the curve. It bows by
 * at least `MIN_BULGE`, to whichever side keeps its middle farther from the drawn atoms, so a short arrow
 * from a bond to its own end still arcs clear, and cyclic arrows run round the outside of their ring. */
export function arrowPath(arrow: Arrow, coords: (P | null)[], neighbours: number[][]): [P, P, P] | null {
  const drawn = coords.filter((c): c is P => c !== null);
  const clearance = (p: P) => Math.min(...drawn.map((c) => norm(sub(c, p))));
  const roomier = (a: P, b: P) => (clearance(a) >= clearance(b) ? a : b);
  const at = (i: number) => coords[i];
  const site = (s: Arrow['from']): P | null => {
    if ('bond' in s) {
      const [a, b] = [at(s.bond[0]), at(s.bond[1])];
      return a && b ? mid(a, b) : null;
    }
    return at('atom' in s ? s.atom : s.lone_pair);
  };
  let start = site(arrow.from);
  let end = site(arrow.to);
  if (!start || !end) return null;
  if ('lone_pair' in arrow.from) {
    const atom = start;
    const near = neighbours[arrow.from.lone_pair].map(at).filter((c): c is P => c !== null);
    if (near.length) {
      start = add(atom, scale(unit(sub(atom, scale(near.reduce((s, c) => add(s, c), [0, 0] as P), 1 / near.length))), LONE_PAIR_OUT));
    } else {
      const normal = sideOf(atom, end, add(atom, [0, -1]));
      start = roomier(add(atom, scale(normal, LONE_PAIR_OUT)), sub(atom, scale(normal, LONE_PAIR_OUT)));
    }
  }
  const chord = norm(sub(end, start));
  const bow = Math.max(BULGE * chord, MIN_BULGE);
  const normal = sideOf(start, end, add(mid(start, end), [0, -1]));
  const control = roomier(add(mid(start, end), scale(normal, bow)), sub(mid(start, end), scale(normal, bow)));
  if ('atom' in arrow.to) end = sub(end, scale(unit(sub(end, control)), SHORT_OF));
  return [start, control, end];
}

/** The point at t along a quadratic Bézier. */
export function bezier([a, b, c]: [P, P, P], t: number): P {
  const u = 1 - t;
  return [u * u * a[0] + 2 * u * t * b[0] + t * t * c[0], u * u * a[1] + 2 * u * t * b[1] + t * t * c[1]];
}

/** Each atom's bonded neighbours at the start of the step (a bond that forms is not there yet). */
export function neighboursOf(step: Step, atoms: number): number[][] {
  const found: number[][] = Array.from({ length: atoms }, () => []);
  for (const { atoms: [i, j], order_start: order } of step.manifest.bonds) {
    if (order < 0.5) continue;
    found[i].push(j);
    found[j].push(i);
  }
  return found;
}
