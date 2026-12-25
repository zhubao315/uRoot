import 'fake-indexeddb/auto';
import assert from 'node:assert/strict';
import test from 'node:test';
import type { AtlasData } from './gedcom.ts';
import { deleteWorkspace, loadWorkspace, saveWorkspace } from './local-store.ts';

const sampleAtlas: AtlasData = {
  people: [],
  families: [],
  sources: [],
  warnings: [],
  fileName: 'synthetic-test.ged',
  originalText: '0 HEAD\n1 NOTE synthetic fixture\n0 TRLR',
  recordCount: 0,
  fictional: true,
};

test('IndexedDB is opt-in, restores the raw GEDCOM locally, and supports deletion', async () => {
  await deleteWorkspace();
  assert.equal(await loadWorkspace(), null);

  await saveWorkspace(sampleAtlas);
  sampleAtlas.fileName = 'mutated-after-save.ged';
  const stored = await loadWorkspace();
  assert.ok(stored);
  assert.equal(stored.atlas.fileName, 'synthetic-test.ged');
  assert.equal(stored.atlas.originalText, '0 HEAD\n1 NOTE synthetic fixture\n0 TRLR');
  assert.equal(stored.schemaVersion, 1);

  await deleteWorkspace();
  assert.equal(await loadWorkspace(), null);
});
