// What the 3D view shows (FR-L03, L07, L09, L10, L11): which atoms, arrows, labels and charges, whether the atoms
// that take no part are dimmed (focus), and how atoms are drawn: ball-and-stick, sticks or space-filling. One state
// for every step's view; a change of drawing style eases over STYLE_TIME, so atoms grow or shrink in place.
import { BALL, BOND_RADIUS } from './palette';

export type Style = 'ball' | 'stick' | 'space';
export const STYLES: Style[] = ['ball', 'stick', 'space'];
export const STYLE_NAMES: Record<Style, string> = { ball: 'Ball and stick', stick: 'Sticks', space: 'Space-filling' };

/** How a style draws: atoms at `vdw` × their van der Waals radius, but no smaller than `floor` Å; bonds at `sticks` × their
 * radius (space-filling hides them inside the atoms). */
const SHAPES: Record<Style, { vdw: number; floor: number; sticks: number }> = {
  ball: { vdw: BALL, floor: 0, sticks: 1 },
  stick: { vdw: 0, floor: BOND_RADIUS, sticks: 1 },
  space: { vdw: 1, floor: 0, sticks: 0 },
};
const STYLE_TIME = 0.45; // s

export const display = {
  hydrogens: true, // false hides the hydrogens that take no part in the step
  arrows: true,
  labels: false, // element and map number on every atom shown
  charges: false, // δ+ and δ− on atoms that carry a partial charge
  focus: false, // dim the atoms that take no part
  style: 'ball' as Style,
  // the drawing now, easing towards the style's
  vdw: BALL,
  floor: 0,
  sticks: 1,
  version: 0, // goes up whenever anything above changes, so views know to redraw
};

/** Ease the drawing towards the style's; true while it moves. */
export function advanceDisplay(seconds: number): boolean {
  const goal = SHAPES[display.style];
  const step = seconds / STYLE_TIME;
  let moving = false;
  for (const key of ['vdw', 'floor', 'sticks'] as const) {
    const gap = goal[key] - display[key];
    if (Math.abs(gap) < 1e-4) {
      display[key] = goal[key];
      continue;
    }
    const span = Math.max(Math.abs(SHAPES.space[key] - SHAPES.stick[key]), Math.abs(SHAPES.ball[key] - SHAPES.space[key]), 0.2);
    display[key] += Math.sign(gap) * Math.min(Math.abs(gap), span * step);
    moving = true;
  }
  if (moving) display.version++;
  return moving;
}

export type Toggle = 'hydrogens' | 'arrows' | 'labels' | 'charges' | 'focus' | 'style';

/** Flip a toggle, or move on to the next drawing style. */
export function toggle(name: Toggle): void {
  if (name === 'style') display.style = STYLES[(STYLES.indexOf(display.style) + 1) % STYLES.length];
  else display[name] = !display[name];
  display.version++;
}
