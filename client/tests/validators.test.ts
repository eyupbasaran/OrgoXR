// The client's exercise validators against the shared golden vectors, which the Python reference passes too
// (pipeline/tests/test_validators.py).
import { readFileSync } from 'node:fs';
import { fileURLToPath } from 'node:url';
import { describe, expect, it } from 'vitest';
import {
  approach, arrow, axeq, choice, cip, configuration, dihedral, ez, orient, pose, profile, rank, rmsd, turn, type Verdict,
} from '../src/exercise/validators';

interface Case {
  name: string;
  validator?: string;
  function?: string;
  input: Record<string, any>; // eslint-disable-line @typescript-eslint/no-explicit-any
  expected: { passed?: boolean; measured?: number | null; positions?: number[][] };
}

const VECTORS = fileURLToPath(new URL('../../validators/vectors/v1.json', import.meta.url));
const cases: Case[] = JSON.parse(readFileSync(VECTORS, 'utf8')).cases;

function verdict({ validator, input }: Case): Verdict {
  const flat = (positions: number[][]) => positions.flat();
  if (validator === 'VAL-CIP') return cip(input.answer, input.key);
  if (validator === 'VAL-CHOICE') return choice(input.answer, input.key);
  if (validator === 'VAL-ORIENT') return orient(flat(input.positions), input.centre, input.away, input.view, input.tolerance);
  if (validator === 'VAL-DIHEDRAL') return dihedral(flat(input.positions), input.quad, input.target, input.tolerance, input.absolute);
  if (validator === 'VAL-RANK') return rank(input.answer, input.key);
  if (validator === 'VAL-ARROW') return arrow(input.answer, input.key);
  if (validator === 'VAL-EZ') return ez(input.answer, input.key);
  if (validator === 'VAL-PROFILE') return profile(input.answer, input.targets, input.k);
  if (validator === 'VAL-APPROACH') {
    return approach(flat(input.positions), input.nucleophile, input.centre, input.reference, input.low, input.high,
      input.plane, input.normal);
  }
  if (validator === 'VAL-POSE') return pose(input.answer, input.key, input.tolerance);
  if (validator === 'VAL-RMSD') return rmsd(flat(input.answer), flat(input.key), input.tolerance);
  if (validator === 'VAL-AXEQ') {
    return axeq(flat(input.positions), input.ring, input.atom, input.substituent, input.answer, input.tolerance);
  }
  throw new Error(`no validator ${validator}`);
}

describe('golden vectors', () => {
  for (const item of cases.filter((c) => c.validator)) {
    it(`${item.validator}: ${item.name}`, () => {
      expect(verdict(item)).toEqual({ passed: item.expected.passed, measured: item.expected.measured });
    });
  }
  for (const item of cases.filter((c) => c.function === 'configuration')) {
    it(`configuration: ${item.name}`, () => {
      const { positions, centre, priorities } = item.input;
      expect(configuration(positions.flat(), centre, priorities)).toBe((item.expected as { label: string }).label);
    });
  }
  for (const item of cases.filter((c) => c.function === 'turn')) {
    it(`turn: ${item.name}`, () => {
      const { positions, axis, atoms, degrees } = item.input;
      const turned = turn(positions.flat(), axis, atoms, degrees);
      item.expected.positions!.flat().forEach((value, i) => expect(Math.abs(turned[i] - value)).toBeLessThanOrEqual(1e-6));
    });
  }
});
