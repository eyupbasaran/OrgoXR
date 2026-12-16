// Lesson packages: manifest.json plus lesson.bin (docs/build/01-architecture.md §3).
// Arrays are little-endian and frame-major; f16 arrays are widened to Float32Array once, at load.
import { DataUtils } from 'three';

export type Vec3 = [number, number, number];
export type Site = { lone_pair: number } | { atom: number } | { bond: [number, number] };

export interface Bond {
  atoms: [number, number];
  role: 'forming' | 'breaking' | 'changing' | 'spectator';
  order_start: number;
  order_end: number;
}

export interface Arrow {
  from: Site;
  to: Site;
  anchor_bond: number;
  bulge: { frame_atoms: [number, number, number]; direction: Vec3 };
  group: number;
  number: number;
}

interface BufferView {
  offset: number;
  dtype: 'f32' | 'f16' | 'u8' | 'u16' | 'u32';
  shape: number[];
}

export interface Segment {
  kind: 'approach' | 'path' | 'departure' | 'hold';
  start: number;
  end: number; // inclusive
  interpolated: boolean;
}

export interface StepManifest {
  id: string;
  from: string;
  to: string;
  // summary: structures and arrows only, no computed path and no energies; static: one stereoisomer, one frame
  kind: 'irc' | 'scan' | 'summary' | 'static';
  qualitative: boolean;
  ts_frame: number | null;
  frames: { count: number; [array: string]: BufferView | number };
  segments: Segment[];
  bonds: Bond[];
  arrows: Arrow[];
  focus: number[];
  dihedral?: [number, number, number, number]; // a conformation step: the dihedral it turns
  view?: { quaternion: [number, number, number, number]; pivot: Vec3 };
}

export interface Manifest {
  schema: string;
  id: string;
  title: string;
  module: string;
  provenance: { compiler: string; method: string; solvent: string | null; qualitative_energies: boolean };
  atoms: { element: string; map: number }[];
  intermediates: { id: string; name: string; formal_charges: number[]; lone_pairs?: number[]; cip: ('R' | 'S' | null)[] }[];
  steps: StepManifest[];
  stereo?: Stereo; // a stereochemistry lesson: its static steps are stereoisomers, laid out in one row
  depiction_2d?: Depiction;
  exercises?: ExerciseKey[]; // answer keys, in the order a student meets them (pipeline/orgoxr/exercises.py)
}

/** A site an arrow starts or ends at, by atom row: a lone pair, or a bond (a < b). */
export type ArrowSiteKey = ['lp', number] | ['bond', number, number];

/** An exercise's answer key (docs/plan/07-exercise-catalog.md): its type, template and validator, the step it
 * is set on, and what the validator needs. Atoms are rows. */
export type ExerciseKey = { id: string; template: string; step: string; then?: 'play' } & (
  | { validator: 'VAL-ORIENT'; centre: number; away: number; tolerance: number }
  | { validator: 'VAL-CIP'; centre: number; priorities: [number, number, number, number]; answer: 'R' | 'S';
      groups?: number[][] } // groups: EX-S07's four groups, by priority, to swap
  | { validator: 'VAL-CIP'; centres: [number, number]; priorities: [number[], number[]]; answer: string } // EX-S04: "R,S"
  | { validator: 'VAL-DIHEDRAL'; dihedral: [number, number, number, number]; target: number; tolerance: number;
      turn: { axis: [number, number]; atoms: number[]; start: number }; absolute?: boolean }
  | { validator: 'VAL-RANK'; centre?: number; answer: (number | string)[]; items?: Record<string, number>;
      energies?: Record<string, number> } // atoms by CIP priority, or words (with the frame showing each) by energy
  | { validator: 'VAL-ARROW'; sets: [ArrowSiteKey, ArrowSiteKey][][]; // the canonical set first
      regions?: Regions } // EX-D-COMPARE, from density.json: what the arrows are compared with
  | { validator: 'VAL-CHOICE'; options: (string | number)[]; answer: string | number; atoms?: number[];
      condition?: 'acid' | 'base'; other?: string; mirror?: boolean } // number options are atoms to pick; other: EX-S06's
  | { validator: 'VAL-POSE'; pose: [number, number, number, number]; tolerance: number; // to the viewer's frame
      conformation?: { dihedral: [number, number, number, number]; target: number; tolerance: number;
        turn: { axis: [number, number]; atoms: number[]; start: number } }; // EX-C04: the dihedral as well
      newman?: { front: [number, string][]; back: [number, string][] } } // EX-C04's drawing: degrees on the page, label
  | { validator: 'VAL-RMSD'; other: string; turn: [number, number, number, number]; tolerance: number;
      answer: 'superimposable' | 'impossible'; closest?: number }
  | { validator: 'VAL-EZ'; atoms: [number, number]; answer: 'E' | 'Z' }
  | { validator: 'VAL-PROFILE'; targets: number[]; k: number } // frames counted through the lesson's steps
  | { validator: 'VAL-APPROACH'; nucleophile: number; centre: number; reference: number; low: number; high: number;
      plane?: [number, number, number]; normal?: number; fragment: number[]; distance: number }
  | { validator: 'VAL-AXEQ'; ring: number[]; atom: number; substituent: number; answer: 'axial' | 'equatorial';
      tolerance: number }
);

/** The electrons each atom, and each of the step's bonds, has gained (or lost, when negative) at `frame` since the step began
 * (pipeline/orgoxr/density.py, `regions`). */
export interface Regions {
  frame: number;
  atoms: number[];
  bonds: number[];
}

/** The 2D drawing (ADR-14): SVG units, y down. Every atom keeps its place through the lesson; coords are null
 * for a hydrogen the drawing leaves implicit. Each step's base SVG has the drawn atoms and the bonds that stay
 * the same, without wedges or charges. */
export interface Depiction {
  size: [number, number];
  coords: Record<string, ([number, number] | null)[]>; // per intermediate
  stereo: Record<string, { atoms: [number, number]; style: 'wedge' | 'hash' }[]>; // per intermediate, narrow end first
  base_svg: Record<string, string>; // per step
}

export interface Stereo {
  relations: { between: [string, string]; relation: 'enantiomers' | 'diastereomers' | 'identical' }[];
  chiral: Record<string, boolean>;
  double_bonds: Record<string, { atoms: [number, number]; label: 'E' | 'Z' }[]>;
  mirrors: { between: [string, string]; x: number }[]; // mirror planes x = constant, Å
}

export interface Step {
  manifest: StepManifest;
  frames: number;
  atoms: number;
  positions: Float32Array; // [frames, atoms, 3], Å
  energy: Float32Array; // [frames], kcal/mol from the lesson's first frame; in a summary step, which has none, the level
  // the step before ended on, only so that what is drawn along it has a height
  s: Float32Array; // [frames], reaction coordinate
  t: Float32Array; // [frames], seconds at 1× speed
  bondOrders: Float32Array; // [frames, bonds], Wiberg
  charges: Float32Array; // [frames, atoms], e
}

export interface Lesson {
  manifest: Manifest;
  elements: string[];
  steps: Step[];
}

const MAJOR = 'orgoxr.lesson/1.';

/** Whether no path was computed for this step: its two structures and its arrows are shown, and what moves between
 * them is drawn (ADR-10). Wherever the app names the method or an energy it must say so instead. */
export const schematic = (step: StepManifest): boolean => step.kind === 'summary';

export function decode(manifest: Manifest, buffer: ArrayBuffer): Lesson {
  if (!manifest.schema.startsWith(MAJOR)) throw new Error(`unsupported lesson schema ${manifest.schema}`);
  let level = 0; // the last energy read
  const steps = manifest.steps.map((step) => {
    const read = (name: string): Float32Array => {
      const view = step.frames[name] as BufferView | undefined;
      if (!view) throw new Error(`step ${step.id} has no ${name} array`);
      const length = view.shape.reduce((a, b) => a * b, 1);
      if (view.dtype === 'f32') return new Float32Array(buffer, view.offset, length);
      if (view.dtype !== 'f16') throw new Error(`${name}: unexpected type ${view.dtype}`);
      const halves = new Uint16Array(buffer, view.offset, length);
      const out = new Float32Array(length);
      for (let i = 0; i < length; i++) out[i] = DataUtils.fromHalfFloat(halves[i]);
      return out;
    };
    const energy = schematic(step) ? new Float32Array(step.frames.count).fill(level) : read('energy');
    level = energy[energy.length - 1];
    return {
      manifest: step,
      frames: step.frames.count,
      atoms: manifest.atoms.length,
      positions: read('positions'),
      energy,
      s: read('s'),
      t: read('t'),
      bondOrders: read('bond_orders'),
      charges: read('charges'),
    };
  });
  return { manifest, elements: manifest.atoms.map((atom) => atom.element), steps };
}

export async function load(folder: string): Promise<Lesson> {
  const manifest = (await (await fetch(`${folder}/manifest.json`)).json()) as Manifest & { binary: { uri: string; byte_length: number } };
  return decode(manifest, await binary(folder, manifest.binary.uri, manifest.binary.byte_length));
}

/** A lesson's binary file, lesson.bin or density.bin, or, from a host that serves no binary files (a Claude artifact),
 * the same bytes as base64 text beside it, lesson.bin.base64.txt (`npm run build:text`). A host that answers a
 * missing file with a page shows up by the length, which the manifest gives. */
export async function binary(folder: string, uri: string, length: number): Promise<ArrayBuffer> {
  const direct = await fetch(`${folder}/${uri}`).catch(() => undefined);
  if (direct?.ok) {
    const buffer = await direct.arrayBuffer();
    if (buffer.byteLength === length) return buffer;
  }
  const text = await (await fetch(`${folder}/${uri}${TEXT}`)).text();
  return fromBase64(text.trim());
}

export const TEXT = '.base64.txt'; // the suffix of a binary file written as base64 text

export function fromBase64(text: string): ArrayBuffer {
  const chars = atob(text);
  const bytes = new Uint8Array(chars.length);
  for (let i = 0; i < chars.length; i++) bytes[i] = chars.charCodeAt(i);
  return bytes.buffer;
}
