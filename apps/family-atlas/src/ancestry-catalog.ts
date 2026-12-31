/* Browser-local, read-only fusion of the three 1.0 public ancestry domains
 * (surname / clan / jiapu) into the uRoot workbench (Prompt 08).
 *
 * Hard boundaries (roadmap 07_IMPLEMENTATION_PHASES / 03_DATA_MODEL_EXTENSION):
 * - Public items are ONLY read from the static index; they are NEVER auto-written
 *   into the formal Obsidian Vault, never auto-merged into tree people, and never
 *   used to auto-generate kinship or lineage conclusions.
 * - The `surname_id` in each subtitle is a SEARCH-ONLY anchor (同姓≠同宗): linking
 *   SurnameProfile → ClanRecord → JiapuCatalog is a cross-reference clue, NOT a
 *   blood-lineage assertion.
 * - Hall names / prefectures are cultural labels; jiapu entries are catalog-level
 *   metadata only (no page images, no living-person names).
 * - Original Vault place names / person names are preserved verbatim; this module
 *   never rewrites or normalizes the private Vault.
 */
import {
  CATEGORY_LABELS,
  isSafePublicItem,
  type PublicIndex,
  type PublicIndexItem,
} from './public-research';

export type AncestryDomain = 'surname' | 'clan' | 'jiapu';

export const ANCESTRY_DOMAINS: readonly AncestryDomain[] = ['surname', 'clan', 'jiapu'];

export const ANCESTRY_DOMAIN_LABELS: Record<AncestryDomain, string> = {
  surname: CATEGORY_LABELS.surname,
  clan: CATEGORY_LABELS.clan,
  jiapu: CATEGORY_LABELS.jiapu,
};

export const ANCESTRY_BOUNDARIES: readonly string[] = [
  '同姓≠同宗：姓氏锚点（SURN-*）仅作检索线索，不把同一姓氏的宗族或家谱合并为同一血缘来源。',
  '同宗说法≠已证血缘：堂号、郡望是文化标签，不是血缘事实；不凭姓氏或堂号自动合并人物。',
  '史实确凿≠世系已证：家谱目录只登记馆藏目录级信息，不发布谱页影像，不含在世者姓名。',
  '保真与隔离：公开资料只读，永不自动写入正式 Obsidian Vault，不改写原文地名，不生成亲属关系；确认加入研究参考仅存于当前会话。',
];

export const ANCESTRY_FUSION_NOTICE =
  '公开姓氏 / 宗族 / 家谱目录为只读参考，按 SURN-* 检索锚点串联；仅作研究线索，永不自动写入正式 Obsidian Vault、不合并人物、不推断世系。';

export interface AncestryCluster {
  surnameId: string;
  surname: PublicIndexItem | null;
  clans: PublicIndexItem[];
  jiapu: PublicIndexItem[];
}

export interface AncestryCatalog {
  clusters: AncestryCluster[];
  counts: Record<AncestryDomain, number>;
  total: number;
  boundaries: readonly string[];
  notice: string;
}

const SURNAME_ANCHOR = /^SURN-[A-Z0-9]+/;

/** Extract the read-only `SURN-*` anchor from a public item's subtitle or id. */
export function surnameAnchorOf(item: PublicIndexItem): string | null {
  const fromSubtitle = SURNAME_ANCHOR.exec(String(item.subtitle || '').trim());
  if (fromSubtitle) return fromSubtitle[0];
  const fromId = SURNAME_ANCHOR.exec(String(item.id || '').trim());
  return fromId ? fromId[0] : null;
}

/** Build a read-only, surname-anchored view of the three public ancestry domains. */
export function buildAncestryCatalog(index: PublicIndex): AncestryCatalog {
  const byAnchor = new Map<string, AncestryCluster>();
  const counts: Record<AncestryDomain, number> = { surname: 0, clan: 0, jiapu: 0 };
  let total = 0;

  const clusterFor = (anchor: string): AncestryCluster => {
    let cluster = byAnchor.get(anchor);
    if (!cluster) {
      cluster = { surnameId: anchor, surname: null, clans: [], jiapu: [] };
      byAnchor.set(anchor, cluster);
    }
    return cluster;
  };

  for (const item of index.items) {
    if (!isSafePublicItem(item)) continue;
    if (item.candidate_identity || item.synthetic) continue;
    if (item.category !== 'surname' && item.category !== 'clan' && item.category !== 'jiapu') continue;
    const anchor = surnameAnchorOf(item);
    if (!anchor) continue;
    const cluster = clusterFor(anchor);
    if (item.category === 'surname') {
      cluster.surname = item;
      counts.surname += 1;
    } else if (item.category === 'clan') {
      cluster.clans.push(item);
      counts.clan += 1;
    } else {
      cluster.jiapu.push(item);
      counts.jiapu += 1;
    }
    total += 1;
  }

  const clusters = Array.from(byAnchor.values()).sort((a, b) => a.surnameId.localeCompare(b.surnameId));
  return {
    clusters,
    counts,
    total,
    boundaries: ANCESTRY_BOUNDARIES,
    notice: ANCESTRY_FUSION_NOTICE,
  };
}

export interface AncestryQueryOptions {
  domain?: AncestryDomain | 'all';
  limit?: number;
}

export interface AncestryMatch {
  item: PublicIndexItem;
  surnameId: string;
  domainLabel: string;
}

/** Search only within the read-only public ancestry catalog (surname/clan/jiapu). */
export function queryAncestryCatalog(
  catalog: AncestryCatalog,
  query: string,
  opts: AncestryQueryOptions = {},
): AncestryMatch[] {
  const norm = (text: string) => String(text || '').toLowerCase().replace(/\s+/g, '');
  const needle = norm(query.trim());
  const domain = opts.domain ?? 'all';
  const limit = opts.limit ?? 80;
  const matches: AncestryMatch[] = [];

  for (const cluster of catalog.clusters) {
    const group: PublicIndexItem[] = [];
    if (domain === 'all' || domain === 'surname') if (cluster.surname) group.push(cluster.surname);
    if (domain === 'all' || domain === 'clan') group.push(...cluster.clans);
    if (domain === 'all' || domain === 'jiapu') group.push(...cluster.jiapu);
    for (const item of group) {
      if (needle) {
        const hay = norm(
          [item.title, item.subtitle, item.summary, item.id, cluster.surnameId, ...(item.search_terms || [])].join(' '),
        );
        if (!hay.includes(needle)) continue;
      }
      matches.push({
        item,
        surnameId: cluster.surnameId,
        domainLabel: ANCESTRY_DOMAIN_LABELS[item.category as AncestryDomain] || item.category,
      });
      if (matches.length >= limit) return matches;
    }
  }
  return matches;
}

/** Look up the read-only cluster for a given `SURN-*` anchor. */
export function findAncestryCluster(catalog: AncestryCatalog, surnameId: string): AncestryCluster | null {
  return catalog.clusters.find((c) => c.surnameId === surnameId) ?? null;
}
