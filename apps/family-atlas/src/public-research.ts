/* Browser-local query over the uRoot static Open Research Data Hub index (0.1.0).
 * GitHub Pages is static: no backend, no server API key. External records are
 * candidates only and are NEVER auto-written into the formal Vault.
 */

export interface PublicIndexItem {
  id: string;
  category: string;
  title: string;
  subtitle: string;
  summary: string;
  source_id: string;
  dataset_id: string;
  reuse_class: string;
  authorization_status: string;
  verification_status: string;
  candidate_identity: boolean;
  synthetic: boolean;
  local: boolean;
  url: string;
  match_basis: string[];
  search_terms: string[];
}

export interface PublicMatchVocab {
  notice: string;
  zh_trad_to_simple: Record<string, string>;
  romanization_groups: Array<{
    han: string;
    traditional: string;
    pinyin: string;
    hints: Array<{ text: string; variety?: string; caution?: string | null }>;
  }>;
  historical_place_aliases: Array<{
    key: string;
    historical_name: string;
    aliases: string[];
    modern_mapping: string[];
    certainty: string;
    requires_verification: boolean;
  }>;
}

export interface PublicIndex {
  schema: string;
  version: string;
  data_hub_version: string;
  categories: string[];
  match_vocab: PublicMatchVocab;
  items: PublicIndexItem[];
}

export interface PublicStats {
  schema: string;
  version: string;
  counts: Record<string, number | Record<string, number>>;
  honesty_notes: string[];
}

export interface PublicQueryOptions {
  category?: string;
  authorization?: string;
  limit?: number;
  includeSynthetic?: boolean;
}

export interface PublicQueryResult {
  item: PublicIndexItem;
  basis: string[];
}

export const PUBLIC_INDEX_URL = '../data/research-index.json';
export const PUBLIC_STATS_URL = '../data/research-stats.json';

export const CATEGORY_LABELS: Record<string, string> = {
  source: '来源登记',
  dataset: '数据集',
  topic: '专题索引',
  literature: '种子文献',
  literature_topic: '文献主题',
  literature_collection: '专题集合',
  archive_guide: '档案指南',
  reference: '参考文档',
  hint_table: '检索提示表',
  surname: '姓氏百科',
  clan: '宗族与支派',
  jiapu: '家谱目录',
  ytree: 'Y-DNA 树',
  migration_event: '迁徙脉络',
  historical_place: '历史地名',
  service_offering: '祖源服务',
  consultation_stage: '咨询流程',
  synthetic_fixture: '虚构结构样本',
};

const BASIS_LABELS: Record<string, string> = {
  chinese_zh_hans_hant: '简繁匹配',
  pinyin_candidate: '拼音候选',
  pinyin_ambiguous_surnames: '同拼写多姓（须复核）',
  historical_place_alias: '历史地名别名',
  doi_exact: 'DOI 精确',
};

const FORBIDDEN_TOKENS = (
  'private-family-vault|.vcf|.bam|.cram|.fastq|api_key=|sk-'
).split('|');

export function normalizeZh(text: string, zhMap: Record<string, string>): string {
  let out = '';
  const s = String(text ?? '');
  for (let i = 0; i < s.length; i++) {
    const ch = s.charAt(i);
    out += zhMap[ch] || ch;
  }
  return out.toLowerCase().replace(/\s+/g, '');
}

export function isSafePublicItem(item: PublicIndexItem): boolean {
  const blob = JSON.stringify(item).toLowerCase();
  if (FORBIDDEN_TOKENS.some((token) => blob.includes(token))) return false;
  if (item.synthetic && item.verification_status !== 'synthetic_not_real') return false;
  return true;
}

interface QueryExpansion {
  options: string[][];
  basis: string[];
}

export function expandPublicQuery(
  raw: string,
  norm: (text: string) => string,
  vocab: PublicMatchVocab,
): QueryExpansion {
  const tokens = raw.trim().toLowerCase().split(/\s+/).filter(Boolean);
  const options: string[][] = [];
  const basis = new Set<string>();
  for (const token of tokens) {
    const nt = norm(token);
    const opts = [nt];
    if (nt && nt !== token.replace(/\s+/g, '')) basis.add('chinese_zh_hans_hant');
    let surnameHits = 0;
    for (const g of vocab.romanization_groups || []) {
      const hit = nt === norm(g.pinyin) || (g.hints || []).some((h) => nt === norm(h.text));
      if (hit) {
        basis.add('pinyin_candidate');
        surnameHits += 1;
        if (g.han) opts.push(norm(g.han));
        if (g.traditional) opts.push(norm(g.traditional));
      }
    }
    if (surnameHits > 1) basis.add('pinyin_ambiguous_surnames');
    for (const p of vocab.historical_place_aliases || []) {
      const names = [p.historical_name, ...(p.aliases || []), ...(p.modern_mapping || [])].filter(Boolean);
      if (names.some((n) => norm(n).includes(nt) || nt.includes(norm(n)))) {
        basis.add('historical_place_alias');
        names.forEach((n) => opts.push(norm(n)));
      }
    }
    options.push(Array.from(new Set(opts.filter(Boolean))));
  }
  return { options, basis: Array.from(basis) };
}

export function queryPublicIndex(
  index: PublicIndex,
  query: string,
  opts: PublicQueryOptions = {},
): PublicQueryResult[] {
  const norm = (text: string) => normalizeZh(text, index.match_vocab.zh_trad_to_simple || {});
  const stripped = query.trim();
  const expansion = stripped
    ? expandPublicQuery(stripped, norm, index.match_vocab)
    : { options: [], basis: [] };
  const includeSynthetic = opts.includeSynthetic ?? opts.category === 'synthetic_fixture';
  const limit = opts.limit ?? 80;

  const results: PublicQueryResult[] = [];
  for (const item of index.items) {
    if (!isSafePublicItem(item)) continue;
    if (opts.category && opts.category !== 'all' && item.category !== opts.category) continue;
    if (!includeSynthetic && item.synthetic) continue;
    if (opts.authorization && item.authorization_status !== opts.authorization) continue;
    if (expansion.options.length) {
      const hay = norm(
        [
          item.title, item.subtitle, item.summary, item.id, item.source_id,
          item.dataset_id, item.authorization_status, item.reuse_class,
          ...(item.search_terms || []),
        ].join(' '),
      );
      const ok = expansion.options.every((optsForToken) => optsForToken.some((t) => hay.includes(t)));
      if (!ok) continue;
    }
    const itemBasis = Array.from(new Set([...(item.match_basis || []), ...expansion.basis]))
      .map((key) => BASIS_LABELS[key] || key);
    results.push({ item, basis: itemBasis });
    if (results.length >= limit) break;
  }
  return results;
}

export function formatBasis(basis: string[]): string {
  return (basis || []).join(' · ');
}

export async function loadPublicIndex(
  fetcher: (url: string) => Promise<{ ok: boolean; json: () => Promise<unknown> }> = (url) => fetch(url),
): Promise<{ index: PublicIndex; stats: PublicStats }> {
  const [indexRes, statsRes] = await Promise.all([fetcher(PUBLIC_INDEX_URL), fetcher(PUBLIC_STATS_URL)]);
  if (!indexRes.ok || !statsRes.ok) throw new Error('public research index unavailable');
  const index = (await indexRes.json()) as PublicIndex;
  const stats = (await statsRes.json()) as PublicStats;
  if (index.schema !== 'uroot-research-site-index/1' || !Array.isArray(index.items)) {
    throw new Error('invalid public research index');
  }
  if (stats.schema !== 'uroot-research-site-stats/1' || !stats.counts) {
    throw new Error('invalid public research stats');
  }
  return { index, stats };
}
