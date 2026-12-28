import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { test } from 'node:test';
import { parseGedcom } from './gedcom.ts';

// Shared cross-language golden fixture with scripts/tests/contract-fixture.ged
// Python contract_check.py validates the same file via uRoot.gedcom.validate_gedcom.
const fixturePath = new URL('../../../scripts/tests/contract-fixture.ged', import.meta.url);
const fixture = readFileSync(fixturePath, 'utf-8');

test('TypeScript parser matches Python GEDCOM 7.0.18 contract counts', () => {
  const atlas = parseGedcom(fixture, 'contract-fixture.ged');
  assert.equal(atlas.people.length, 3);
  assert.equal(atlas.families.length, 1);
  assert.equal(atlas.sources.length, 1);
  assert.equal(atlas.fictional, true);
  const names = atlas.people.map((p) => p.name).sort();
  assert.deepEqual(names, ['Chen Guoliang', 'Chen Yongfu', 'Wang Xiuying']);
});
