import assert from 'node:assert/strict';
import { readdirSync, readFileSync } from 'node:fs';
import test from 'node:test';
import { parseVaultMarkdown, type VaultMarkdownInput } from './vault-import.ts';

function fixtureInputs(): VaultMarkdownInput[] {
  const inputs: VaultMarkdownInput[] = [];
  for (const folder of ['people', 'families', 'sources', 'places', 'migrations', 'events']) {
    const folderUrl = new URL(`../../../fixtures/demo-vault/${folder}/`, import.meta.url);
    for (const fileName of readdirSync(folderUrl)) {
      if (!fileName.endsWith('.md') || fileName === 'README.md') continue;
      const path = `${folder}/${fileName}`;
      inputs.push({ path, text: readFileSync(new URL(`../../../fixtures/demo-vault/${path}`, import.meta.url), 'utf8') });
    }
  }
  const metaPath = new URL('../../../fixtures/demo-vault/_meta/uRoot-vault.yml', import.meta.url);
  inputs.push({ path: '_meta/uRoot-vault.yml', text: readFileSync(metaPath, 'utf8') });
  return inputs;
}

test('imports the synthetic uRoot Vault frontmatter without changing source files', () => {
  const atlas = parseVaultMarkdown(fixtureInputs(), 'synthetic-demo-vault');
  assert.equal(atlas.importKind, 'vault');
  assert.equal(atlas.fictional, true);
  assert.equal(atlas.people.length, 21);
  assert.equal(atlas.families.length, 7);
  assert.equal(atlas.sources.length, 8);
  assert.equal(atlas.places?.length, 5);
  assert.equal(atlas.migrations?.length, 3);
  assert.equal(atlas.originalText, '');
  assert.equal(atlas.missingRequired?.length, 0);
  const jisi = atlas.people.find((person) => person.id === 'P000004')?.parentages.find((parentage) => parentage.familyId === 'FAM000001');
  assert.equal(jisi?.relation, 'jisi');
  assert.ok(jisi?.sourceIds.includes('SRC0001'));
  assert.ok(atlas.migrations?.some((migration) => migration.sourceIds.length > 0));
  assert.ok(atlas.warnings.some((warning) => warning.includes('生存状态未知')));
});

test('supports staged Markdown batches and reports required folders before completion', () => {
  const peopleAndSources = fixtureInputs().filter((input) => input.path.startsWith('people/') || input.path.startsWith('sources/'));
  const partial = parseVaultMarkdown(peopleAndSources, 'partial-vault', { allowPartial: true });
  assert.equal(partial.people.length, 21);
  assert.deepEqual(partial.missingRequired, []);

  const peopleOnly = parseVaultMarkdown(peopleAndSources.filter((input) => input.path.startsWith('people/')), 'people-batch', { allowPartial: true });
  assert.deepEqual(peopleOnly.missingRequired, ['来源 sources/']);
  assert.throws(() => parseVaultMarkdown(peopleAndSources.filter((input) => input.path.startsWith('people/')), 'incomplete'), /必要的 Vault 记录/);
});

test('rejects path traversal and duplicate stable IDs instead of merging them', () => {
  const unsafe = parseVaultMarkdown([{ path: '../people/P000001-test.md', text: '---\nid: P000001\nentity_type: person\n---' }], 'unsafe-vault', { allowPartial: true });
  assert.equal(unsafe.people.length, 0);
  assert.ok(unsafe.warnings.some((warning) => warning.includes('不安全的本地路径')));

  const duplicate = [
    { path: 'people/P000001-a.md', text: '---\nid: P000001\nentity_type: person\ntitle: A\n---' },
    { path: 'people/P000001-b.md', text: '---\nid: P000001\nentity_type: person\ntitle: B\n---' },
  ];
  assert.throws(() => parseVaultMarkdown(duplicate, 'duplicate-vault', { allowPartial: true }), /重复实体 ID P000001/);
});
