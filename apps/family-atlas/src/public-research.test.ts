import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { dirname, resolve } from 'node:path';
import { fileURLToPath } from 'node:url';
import test from 'node:test';
import {
  CATEGORY_LABELS,
  isSafePublicItem,
  loadPublicIndex,
  normalizeZh,
  queryPublicIndex,
  type PublicIndex,
  type PublicStats,
} from './public-research';

const HERE = dirname(fileURLToPath(import.meta.url));
const ROOT = resolve(HERE, '../../..');
const index = JSON.parse(readFileSync(resolve(ROOT, 'docs/data/research-index.json'), 'utf8')) as PublicIndex;
const stats = JSON.parse(readFileSync(resolve(ROOT, 'docs/data/research-stats.json'), 'utf8')) as PublicStats;

test('public research index is real, bounded and honest', () => {
  assert.equal(index.schema, 'uroot-research-site-index/1');
  assert.equal(stats.schema, 'uroot-research-site-stats/1');
  assert.equal(index.items.length, 323);
  assert.equal((stats.counts as Record<string, number>).real_external_dataset_records, 0);
  assert.equal((stats.counts as Record<string, number>).sources, 29);
  assert.ok(index.items.every(isSafePublicItem));
  assert.equal(CATEGORY_LABELS.hint_table, '检索提示表');
  assert.equal(CATEGORY_LABELS.surname, '姓氏百科');
  assert.equal(CATEGORY_LABELS.clan, '宗族与支派');
  assert.equal(CATEGORY_LABELS.jiapu, '家谱目录');
  assert.equal(CATEGORY_LABELS.ytree, 'Y-DNA 树');
  assert.equal(CATEGORY_LABELS.migration_event, '迁徙脉络');
  assert.equal(CATEGORY_LABELS.historical_place, '历史地名');
  assert.equal(CATEGORY_LABELS.service_offering, '祖源服务');
  assert.equal(CATEGORY_LABELS.consultation_stage, '咨询流程');
  assert.equal(normalizeZh('福建泉州府同安縣', index.match_vocab.zh_trad_to_simple), normalizeZh('福建泉州府同安县', index.match_vocab.zh_trad_to_simple));
});

test('hans/hant, pinyin candidate (OR), era and DOI matching work', () => {
  const place = queryPublicIndex(index, '同安縣');
  assert.equal(place.length, 2, 'PLACE-tongan (hint_table) + HPL-TONGAN (Prompt 07 historical_place)');
  assert.deepEqual(place.map((r) => r.item.id).sort(), ['HPL-TONGAN', 'PLACE-tongan']);
  assert.ok(place.every((r) => r.basis.some((b) => b.includes('简繁匹配'))));
  assert.ok(place.every((r) => r.basis.some((b) => b.includes('历史地名别名'))));

  const roman = queryPublicIndex(index, 'Chan');
  assert.equal(roman.length, 5, 'same spelling maps to multiple surnames (OR, not AND), incl. surname profile + clan + jiapu');
  assert.ok(roman.some((r) => r.item.id === 'ROM-陈'));
  assert.ok(roman.some((r) => r.item.id === 'ROM-曾'));
  assert.ok(roman.some((r) => r.item.id === 'SURN-CHEN'));
  assert.ok(roman.some((r) => r.item.id === 'CLAN-CHEN'));
  assert.ok(roman.some((r) => r.item.id === 'JIC-CHEN'));
  assert.ok(roman.every((r) => r.basis.some((b) => b.includes('同拼写多姓'))));

  const era = queryPublicIndex(index, '順治');
  assert.equal(era.length, 1);
  const doi = queryPublicIndex(index, '10.1038/s41586-021-03336-2');
  assert.equal(doi.length, 1);
});

test('synthetic fixtures are hidden by default and marked when shown', () => {
  const all = queryPublicIndex(index, '', { limit: 500 });
  assert.ok(all.every((r) => !r.item.synthetic));
  const withSynthetic = queryPublicIndex(index, '', { includeSynthetic: true, limit: 500 });
  const synth = withSynthetic.filter((r) => r.item.synthetic);
  assert.equal(synth.length, 6);
  assert.ok(synth.every((r) => r.item.verification_status === 'synthetic_not_real'));
});

test('authorization filter and loader work', async () => {
  const open = queryPublicIndex(index, '', { authorization: 'public_allowed', limit: 500 });
  assert.ok(open.length > 0);
  assert.ok(open.every((r) => r.item.authorization_status === 'public_allowed'));
  const loaded = await loadPublicIndex(async (url) => {
    const file = url.endsWith('research-index.json') ? 'docs/data/research-index.json' : 'docs/data/research-stats.json';
    return { ok: true, json: async () => JSON.parse(readFileSync(resolve(ROOT, file), 'utf8')) };
  });
  assert.equal(loaded.index.items.length, index.items.length);
});
