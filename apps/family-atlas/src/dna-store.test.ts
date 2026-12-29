import assert from 'node:assert/strict';
import { test } from 'node:test';
import 'fake-indexeddb/auto';
import { parseGedcom } from './gedcom.ts';
import { loadDemoDnaDataset } from './dna.ts';
import { deleteDnaLocal, getDnaStoreMeta, loadEncryptedDna, saveEncryptedDna } from './dna-store.ts';

test('DNA local store refuses plaintext, encrypts, decrypts and deletes', async () => {
  const dataset = loadDemoDnaDataset('SYN-PROFILE-001', []);
  await deleteDnaLocal();
  await assert.rejects(() => saveEncryptedDna(dataset, ''), /必须加密/);
  const meta = await saveEncryptedDna(dataset, 'dna-passphrase');
  assert.equal(meta.encrypted, true);
  assert.equal(meta.recordCount, dataset.profiles.length + dataset.matches.length + dataset.segments.length + dataset.sharedMatches.length + dataset.haplogroups.length + dataset.consents.length + dataset.importReports.length);
  const stored = await getDnaStoreMeta();
  assert.equal(stored?.encrypted, true);
  const loaded = await loadEncryptedDna('dna-passphrase');
  assert.equal(loaded.matches.length, dataset.matches.length);
  assert.equal(loaded.segments.length, dataset.segments.length);
  await assert.rejects(() => loadEncryptedDna('wrong-pass'), /解密失败|口令/);
  await deleteDnaLocal();
  assert.equal(await getDnaStoreMeta(), null);
});

test('evidence network keeps tracks separate and flags DNA vs genealogy conflicts', async () => {
  const { buildEvidenceNetwork, generateEvidenceReport, searchAll } = await import('./evidence.ts');
  const ged = `0 HEAD
1 GEDC
2 VERS 7.0.18
1 CHAR UTF-8
1 NOTE synthetic fixture
0 @P000001@ INDI
1 NAME /虚构/父
1 BIRT
2 DATE 1950
0 @P000002@ INDI
1 NAME /虚构/子
1 BIRT
2 DATE 1975
0 @P000003@ INDI
1 NAME /虚构/甲
1 BIRT
2 DATE 1977
0 @F1@ FAM
1 HUSB @P000001@
1 CHIL @P000002@
0 @S1@ SOUR
1 TITL 虚构族谱
0 TRLR`;
  const atlas = parseGedcom(ged, 'synthetic-demo.ged');
  assert.ok(atlas.sources.length >= 1);
  atlas.people[0].sourceIds = [atlas.sources[0].id];
  const dataset = loadDemoDnaDataset('SYN-PROFILE-001', atlas.people);
  dataset.profiles[0].ownerPersonRef = 'P000001';
  const network = buildEvidenceNetwork(atlas, dataset);
  assert.ok(network.nodes.some((n) => n.type === 'Person' && n.track === 'genealogical'));
  assert.ok(network.nodes.some((n) => n.type === 'ArchiveSource' && n.track === 'archive'));
  assert.ok(network.nodes.some((n) => n.type === 'DNAMatch' && n.track === 'genetic'));
  assert.ok(network.edges.some((e) => e.type === 'genealogical_relationship'));
  assert.ok(network.edges.some((e) => e.type === 'candidate_biological_relationship'));
  assert.ok(network.edges.some((e) => e.type === 'archive_support'));
  const codes = network.conflicts.map((c) => c.code);
  assert.ok(codes.includes('CONF-DNA-GENE'));
  assert.ok(codes.includes('CONF-CLUSTER-NOTRI') || codes.includes('CONF-QA-mixed_genome_builds'));
  const report = generateEvidenceReport(network);
  assert.ok(report.includes('家谱轨') && report.includes('DNA 遗传轨') && report.includes('证据边界'));
  const hits = searchAll(atlas, dataset, network.conflicts, '虚构匹配甲');
  assert.ok(hits.some((h) => h.group === 'DNA 匹配'));
  const peopleHits = searchAll(atlas, dataset, network.conflicts, '父');
  assert.ok(peopleHits.some((h) => h.group === '人物'));
});
