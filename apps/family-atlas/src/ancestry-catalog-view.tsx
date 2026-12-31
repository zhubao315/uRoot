import { useEffect, useMemo, useState } from 'react';
import { Icon } from './icons';
import {
  ANCESTRY_BOUNDARIES,
  ANCESTRY_DOMAINS,
  ANCESTRY_DOMAIN_LABELS,
  buildAncestryCatalog,
  findAncestryCluster,
  queryAncestryCatalog,
  type AncestryCatalog,
  type AncestryDomain,
} from './ancestry-catalog';
import { CATEGORY_LABELS, type PublicIndex, type PublicIndexItem } from './public-research';

export interface AncestryCatalogViewProps {
  index: PublicIndex | null;
  onConfirmReference?: (item: PublicIndexItem) => void;
}

function ClusterLink({ item, onOpen }: { item: PublicIndexItem; onOpen: (item: PublicIndexItem) => void }) {
  return (
    <button className="pr-item" type="button" onClick={() => onOpen(item)}>
      <div className="pr-item-top">
        <span className="pr-badge">{CATEGORY_LABELS[item.category] || item.category}</span>
      </div>
      <strong>{item.title}</strong>
      {item.subtitle && <small>{item.subtitle}</small>}
    </button>
  );
}

export function AncestryCatalogView({ index, onConfirmReference }: AncestryCatalogViewProps) {
  const [query, setQuery] = useState('');
  const [domain, setDomain] = useState<AncestryDomain | 'all'>('all');
  const [selectedAnchor, setSelectedAnchor] = useState('');
  const [selected, setSelected] = useState<PublicIndexItem | null>(null);
  const [confirmedId, setConfirmedId] = useState('');

  const catalog: AncestryCatalog | null = useMemo(
    () => (index ? buildAncestryCatalog(index) : null),
    [index],
  );

  useEffect(() => { setSelected(null); setConfirmedId(''); }, [selectedAnchor]);

  const matches = useMemo(
    () => (catalog ? queryAncestryCatalog(catalog, query, { domain, limit: 60 }) : []),
    [catalog, query, domain],
  );

  const activeCluster = useMemo(
    () => (catalog && selectedAnchor ? findAncestryCluster(catalog, selectedAnchor) : null),
    [catalog, selectedAnchor],
  );

  return (
    <section className="panel pr-panel" aria-labelledby="ac-title">
      <div className="panel-heading">
        <div>
          <h3 id="ac-title">姓氏 · 宗族 · 家谱 融合目录（1.0）</h3>
          <p>
            按 <code>SURN-*</code> 检索锚点把公开姓氏源流说法、宗族文化标签与家谱馆藏目录只读串联；
            帮助在家族树与 Obsidian Vault 研究中找到线索，而不改写原文或推断血缘。
          </p>
        </div>
        <span className="timeline-count">
          {catalog ? `姓氏 ${catalog.counts.surname} · 宗族 ${catalog.counts.clan} · 家谱 ${catalog.counts.jiapu}` : '静态索引'}
        </span>
      </div>
      <div className="pr-boundary"><Icon name="shield" size={15} /><span>{catalog?.notice}</span></div>

      {!catalog && <p className="quiet-copy">正在载入本地静态索引…</p>}

      {catalog && (
        <>
          <div className="pr-stats">
            <span>姓氏百科 <b>{catalog.counts.surname}</b></span>
            <span>宗族文化标签 <b>{catalog.counts.clan}</b></span>
            <span>家谱馆藏目录 <b>{catalog.counts.jiapu}</b></span>
            <span>姓氏锚点组 <b>{catalog.clusters.length}</b></span>
          </div>
          <div className="pr-controls">
            <div className="pr-search"><Icon name="search" size={15} /><label className="visually-hidden" htmlFor="ac-query">检索公开姓氏、宗族与家谱目录</label><input id="ac-query" type="search" placeholder="姓氏 / 堂号 / 郡望 / 族谱目录 / SURN-*" value={query} onChange={(e) => setQuery(e.currentTarget.value)} /></div>
            <select aria-label="按公开域筛选" value={domain} onChange={(e) => setDomain(e.currentTarget.value as AncestryDomain | 'all')}>
              <option value="all">全部三类公开域</option>
              {ANCESTRY_DOMAINS.map((d) => <option key={d} value={d}>{ANCESTRY_DOMAIN_LABELS[d]}</option>)}
            </select>
          </div>

          <div className="ac-boundaries">
            {ANCESTRY_BOUNDARIES.map((line) => <p key={line}><Icon name="info" size={13} /><span>{line}</span></p>)}
          </div>

          {matches.length ? (
            <div className="pr-results">
              {matches.map(({ item, surnameId, domainLabel }) => (
                <button className="pr-item" type="button" key={`${item.category}:${item.id}`} onClick={() => { setSelectedAnchor(surnameId); setSelected(item); }}>
                  <div className="pr-item-top">
                    <span className="pr-badge">{domainLabel}</span>
                    <span className="pr-basis">{surnameId} · 仅检索锚点</span>
                  </div>
                  <strong>{item.title}</strong>
                  {item.subtitle && <small>{item.subtitle}</small>}
                </button>
              ))}
            </div>
          ) : <div className="empty-state"><h3>没有匹配的公开条目</h3><p>可放宽筛选；此处只展示真实已登记的公开姓氏 / 宗族 / 家谱目录，不提供虚构或编造记录。</p></div>}

          {activeCluster && (
            <div className="pr-detail" role="region" aria-label="同姓只读关联目录">
              <div className="pr-detail-head">
                <div><span className="eyebrow">READ-ONLY ANCHOR · {activeCluster.surnameId}</span><h4>同姓只读关联（仅检索线索，非血缘合并）</h4></div>
                <button className="text-button" type="button" onClick={() => setSelectedAnchor('')}>收起关联</button>
              </div>
              <p className="ac-anchor-note">下列条目共享 <code>{activeCluster.surnameId}</code> 检索锚点：同姓≠同宗，不表示它们出自同一祖先或同一谱系；堂号/郡望为文化标签，家谱仅目录级登记。</p>
              <div className="ac-cluster-grid">
                <div className="ac-cluster-col">
                  <h5>{ANCESTRY_DOMAIN_LABELS.surname}</h5>
                  {activeCluster.surname ? <ClusterLink item={activeCluster.surname} onOpen={setSelected} /> : <p className="quiet-copy">无公开条目</p>}
                </div>
                <div className="ac-cluster-col">
                  <h5>{ANCESTRY_DOMAIN_LABELS.clan}（文化标签）</h5>
                  {activeCluster.clans.length ? activeCluster.clans.map((it) => <ClusterLink key={it.id} item={it} onOpen={setSelected} />) : <p className="quiet-copy">无公开条目</p>}
                </div>
                <div className="ac-cluster-col">
                  <h5>{ANCESTRY_DOMAIN_LABELS.jiapu}（馆藏目录级）</h5>
                  {activeCluster.jiapu.length ? activeCluster.jiapu.map((it) => <ClusterLink key={it.id} item={it} onOpen={setSelected} />) : <p className="quiet-copy">无公开条目</p>}
                </div>
              </div>
              <div className="pr-warn">保真边界：以上关联仅供检索；不会把公开条目写入正式 Vault、不会改写 Vault 原文地名或姓名，也不会按姓氏 / 堂号自动合并家族树人物。</div>
            </div>
          )}

          {selected && (
            <div className="pr-detail" role="region" aria-label="公开条目详情">
              <div className="pr-detail-head">
                <div><span className="eyebrow">{CATEGORY_LABELS[selected.category] || selected.category}</span><h4>{selected.title}</h4></div>
                <button className="text-button" type="button" onClick={() => setSelected(null)}>收起详情</button>
              </div>
              {selected.summary && <p>{selected.summary}</p>}
              <div className="pr-kv">
                <span>条目 ID</span><b>{selected.id}</b>
                <span>来源 ID</span><b>{selected.source_id || '—'}</b>
                <span>授权状态</span><b>{selected.authorization_status || '—'}</b>
                <span>核验状态</span><b>{selected.verification_status || '—'}</b>
                <span>匹配依据</span><b>{(selected.match_basis || []).join(' · ') || '本地精确包含'}</b>
              </div>
              <div className="pr-detail-actions">
                <a className="button button-secondary" href={selected.url} target="_blank" rel="noopener noreferrer"><Icon name="external" size={14} />查看原始条目 ↗</a>
                {onConfirmReference && (
                  <button className="button button-primary" type="button" onClick={() => { onConfirmReference(selected); setConfirmedId(selected.id); }}>
                    <Icon name={confirmedId === selected.id ? 'check' : 'plus'} size={14} />
                    {confirmedId === selected.id ? '已作为参考记录' : '确认加入研究参考'}
                  </button>
                )}
              </div>
              {confirmedId === selected.id && <p className="quiet-copy">已记录为当前会话参考清单；此操作不会自动写入正式 Vault 或生成亲属关系。</p>}
            </div>
          )}
        </>
      )}
    </section>
  );
}
