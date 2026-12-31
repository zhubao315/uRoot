import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { dirname, resolve } from 'node:path';
import { fileURLToPath } from 'node:url';
import test from 'node:test';
import {
  ANCESTRY_BOUNDARIES,
  ANCESTRY_DOMAINS,
  buildAncestryCatalog,
  findAncestryCluster,
  queryAncestryCatalog,
  surnameAnchorOf,
} from './ancestry-catalog';
import type { PublicIndex } from './public-research';

const HERE = dirname(fileURLToPath(import.meta.url));
const ROOT = resolve(HERE, '../../..');
const index = JSON.parse(readFileSync(resolve(ROOT, 'docs/data/research-index.json'), 'utf8')) as PublicIndex;

test('ancestry catalog extracts all three 1.0 public domains', () => {
  const catalog = buildAncestryCatalog(index);
  assert.deepEqual(Array.from(ANCESTRY_DOMAINS), ['surname', 'clan', 'jiapu']);
  assert.equal(catalog.counts.surname, 20);
  assert.equal(catalog.counts.clan, 10);
  assert.equal(catalog.counts.jiapu, 10);
  assert.equal(catalog.total, 40);
  assert.equal(catalog.clusters.length, 20);
  assert.equal(catalog.boundaries, ANCESTRY_BOUNDARIES);
  assert.ok(catalog.notice.includes('不自动写入正式 Obsidian Vault'));
});

test('surname anchor links surname -> clan -> jiapu as read-only clue, not lineage', () => {
  const catalog = buildAncestryCatalog(index);
  const chen = findAncestryCluster(catalog, 'SURN-CHEN');
  assert.ok(chen, 'SURN-CHEN cluster must exist');
  assert.equal(chen.surname?.id, 'SURN-CHEN');
  assert.equal(chen.clans.length, 1);
  assert.equal(chen.clans[0].id, 'CLAN-CHEN');
  assert.equal(chen.jiapu.length, 1);
  assert.equal(chen.jiapu[0].id, 'JIC-CHEN');
  // every linked item is read-only, non-candidate, non-synthetic
  const linked = [chen.surname!, ...chen.clans, ...chen.jiapu];
  assert.ok(linked.every((it) => it.candidate_identity === false && it.synthetic === false));
  assert.ok(linked.every((it) => it.authorization_status === 'public_derived_reference'));
  // 许/徐 stay distinct anchors (same spelling, different surnames)
  assert.ok(findAncestryCluster(catalog, 'SURN-XU3'));
  assert.ok(findAncestryCluster(catalog, 'SURN-XU2'));
});

test('surnameAnchorOf is grounded in subtitle or id only', () => {
  const chen = index.items.find((i) => i.id === 'CLAN-CHEN')!;
  assert.equal(surnameAnchorOf(chen), 'SURN-CHEN');
  const jiapu = index.items.find((i) => i.id === 'JIC-CHEN')!;
  assert.equal(surnameAnchorOf(jiapu), 'SURN-CHEN');
  const source = index.items.find((i) => i.category === 'source')!;
  assert.equal(surnameAnchorOf(source), null);
});

test('queryAncestryCatalog filters by domain and keyword within the read-only catalog', () => {
  const catalog = buildAncestryCatalog(index);
  const all = queryAncestryCatalog(catalog, '');
  assert.equal(all.length, 40);
  const clans = queryAncestryCatalog(catalog, '', { domain: 'clan' });
  assert.equal(clans.length, 10);
  assert.ok(clans.every((m) => m.item.category === 'clan'));
  const jiapu = queryAncestryCatalog(catalog, '', { domain: 'jiapu' });
  assert.equal(jiapu.length, 10);
  const chen = queryAncestryCatalog(catalog, '陈');
  assert.equal(chen.length, 3);
  assert.deepEqual(chen.map((m) => m.item.id).sort(), ['CLAN-CHEN', 'JIC-CHEN', 'SURN-CHEN']);
});

test('fidelity boundaries forbid auto-writing Vault and auto-merging people', () => {
  const joined = ANCESTRY_BOUNDARIES.join(' ');
  assert.ok(joined.includes('同姓≠同宗'));
  assert.ok(joined.includes('同宗说法≠已证血缘'));
  assert.ok(joined.includes('史实确凿≠世系已证'));
  assert.ok(joined.includes('永不自动写入正式 Obsidian Vault'));
  assert.ok(joined.includes('不改写原文地名'));
  assert.ok(joined.includes('不凭姓氏或堂号自动合并人物'));
  assert.ok(joined.includes('不发布谱页影像'));
});
