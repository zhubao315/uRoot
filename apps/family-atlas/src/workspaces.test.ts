import assert from 'node:assert/strict';
import { test } from 'node:test';
import 'fake-indexeddb/auto';
import { parseGedcom, type AtlasData } from './gedcom.ts';
import { exportEncryptedBackup, importEncryptedBackup, listWorkspaces, saveWorkspace, getWorkspace, deleteWorkspace } from './workspaces.ts';

const fixture = `0 HEAD
1 GEDC
2 VERS 7.0.18
1 CHAR UTF-8
1 NOTE synthetic fixture
0 @P000001@ INDI
1 NAME /Lin/Xiaoming
1 BIRT
2 DATE ABT 1901
2 PLAC Fictional River Village
0 TRLR`;
const atlas: AtlasData = parseGedcom(fixture, 'synthetic-demo.ged');

test('workspace CRUD and encrypted backup round-trip', async () => {
  const meta = await saveWorkspace(atlas, { name: '项目 A', password: 'strong-passphrase' });
  assert.equal(meta.encrypted, true);
  const list = await listWorkspaces();
  assert.ok(list.some((w) => w.workspace_id === meta.workspace_id));

  const loaded = await getWorkspace(meta.workspace_id, 'strong-passphrase');
  assert.equal(loaded?.atlas.people.length, atlas.people.length);
  await assert.rejects(() => getWorkspace(meta.workspace_id, 'bad-pass'), /口令/);

  const backup = await exportEncryptedBackup(atlas, 'backup-pass');
  const restored = await importEncryptedBackup(backup, 'backup-pass');
  assert.equal(restored.people.length, atlas.people.length);
  await assert.rejects(() => importEncryptedBackup(backup, 'wrong'), /口令|解密失败/);

  await deleteWorkspace(meta.workspace_id);
});
