// The client's exercise validators against the shared golden vectors, which the Python reference passes too
// (pipeline/tests/test_validators.py).
import { readFileSync } from 'node:fs';
import { fileURLToPath } from 'node:url';
import { describe, expect, it } from 'vitest';
import { arrow, choice, cip, dihedral, orient, rank, turn, type Verdict } from '../src/exercise/validators';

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
  throw new Error(`no validator ${validator}`);
}

describe('golden vectors', () => {
  for (const item of cases.filter((c) => c.validator)) {
    it(`${item.validator}: ${item.name}`, () => {
      expect(verdict(item)).toEqual({ passed: item.expected.passed, measured: item.expected.measured });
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
