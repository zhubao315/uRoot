import { useEffect, useMemo, useState } from 'react';
import { Icon } from './icons';
import {
  CATEGORY_LABELS,
  formatBasis,
  loadPublicIndex,
  queryPublicIndex,
  type PublicIndex,
  type PublicIndexItem,
  type PublicQueryResult,
  type PublicStats,
} from './public-research';

export interface PublicResearchSectionProps {
  seedQuery?: string;
  onConfirmReference?: (item: PublicIndexItem) => void;
  compact?: boolean;
}

export function PublicResearchSection({ seedQuery = '', onConfirmReference, compact = false }: PublicResearchSectionProps) {
  const [index, setIndex] = useState<PublicIndex | null>(null);
  const [stats, setStats] = useState<PublicStats | null>(null);
  const [status, setStatus] = useState<'loading' | 'ready' | 'unavailable'>('loading');
  const [query, setQuery] = useState(seedQuery);
  const [category, setCategory] = useState('all');
  const [authorization, setAuthorization] = useState('');
  const [includeSynthetic, setIncludeSynthetic] = useState(false);
  const [selected, setSelected] = useState<PublicQueryResult | null>(null);
  const [confirmedId, setConfirmedId] = useState('');

  useEffect(() => {
    let alive = true;
    loadPublicIndex()
      .then(({ index: idx, stats: st }) => {
        if (!alive) return;
        setIndex(idx);
        setStats(st);
        setStatus('ready');
      })
      .catch(() => { if (alive) setStatus('unavailable'); });
    return () => { alive = false; };
  }, []);

  useEffect(() => { setQuery(seedQuery); }, [seedQuery]);

  const results = useMemo(() => {
    if (!index) return [];
    return queryPublicIndex(index, query, {
      category,
      authorization: authorization || undefined,
      includeSynthetic,
      limit: compact ? 30 : 60,
    });
  }, [index, query, category, authorization, includeSynthetic, compact]);

  const authOptions = useMemo(() => {
    if (!index) return [];
    return Array.from(new Set(index.items.map((i) => i.authorization_status).filter(Boolean))).sort();
  }, [index]);

  const counts = stats?.counts as Record<string, number> | undefined;

  return (
    <section className="panel pr-panel" aria-labelledby="pr-title">
      <div className="panel-heading">
        <div>
          <h3 id="pr-title">公开研究资料查询</h3>
          <p>基于静态索引在浏览器本地检索 uRoot 公开来源、专题、档案指南、文献与检索提示；外部资料仅作候选，不会自动写入正式 Vault。</p>
        </div>
        <span className="timeline-count">{status === 'ready' ? `${results.length} / ${index?.items.length ?? 0} 条` : '静态索引'}</span>
      </div>
      <div className="pr-boundary"><Icon name="shield" size={15} /><span>公开资料与私人研究数据彻底分离；拼音候选与历史地名别名仅作检索线索；虚构结构样本默认隐藏。</span></div>

      {status === 'loading' && <p className="quiet-copy">正在载入本地静态索引…</p>}
      {status === 'unavailable' && <div className="empty-state"><span className="empty-state-icon"><Icon name="archive" size={24} /></span><h3>公开资料索引暂不可用</h3><p>请通过 GitHub Pages 部署站点访问；本地开发服务器不提供 ../data/ 静态索引。</p></div>}
      {status === 'ready' && index && (
        <>
          <div className="pr-stats">
            <span>登记来源 <b>{counts?.sources ?? 0}</b></span>
            <span>专题索引 <b>{counts?.topics ?? 0}</b></span>
            <span>档案指南 <b>{counts?.archive_guides ?? 0}</b></span>
            <span>已接入外部真实记录 <b>{counts?.real_external_dataset_records ?? 0}</b></span>
          </div>
          <div className="pr-controls">
            <div className="pr-search"><Icon name="search" size={15} /><label className="visually-hidden" htmlFor="pr-query">检索公开研究资料</label><input id="pr-query" type="search" placeholder="来源 / 姓氏 / 地名 / 专题 / DOI / 档案指南" value={query} onChange={(e) => setQuery(e.currentTarget.value)} /></div>
            <select aria-label="按分类筛选" value={category} onChange={(e) => setCategory(e.currentTarget.value)}>
              <option value="all">全部分类</option>
              {index.categories.map((cat) => <option key={cat} value={cat}>{CATEGORY_LABELS[cat] || cat}</option>)}
            </select>
            <select aria-label="按授权状态筛选" value={authorization} onChange={(e) => setAuthorization(e.currentTarget.value)}>
              <option value="">全部授权状态</option>
              {authOptions.map((a) => <option key={a} value={a}>{a}</option>)}
            </select>
            <label className="pr-check"><input type="checkbox" checked={includeSynthetic} onChange={(e) => setIncludeSynthetic(e.currentTarget.checked)} />显示虚构样本</label>
          </div>
          {results.length ? (
            <div className="pr-results">
              {results.map((result) => {
                const it = result.item;
                return (
                  <button className="pr-item" type="button" key={`${it.category}:${it.id}`} onClick={() => setSelected(result)}>
                    <div className="pr-item-top">
                      <span className={`pr-badge ${it.synthetic ? 'is-synthetic' : /public_allowed/.test(it.authorization_status) ? 'is-open' : 'is-plan'}`}>{it.synthetic ? '虚构结构样本' : CATEGORY_LABELS[it.category] || it.category}</span>
                      {it.candidate_identity && <span className="pr-badge is-plan">候选身份</span>}
                      {formatBasis(result.basis) && <span className="pr-basis">{formatBasis(result.basis)}</span>}
                    </div>
                    <strong>{it.title}</strong>
                    {it.subtitle && <small>{it.subtitle}</small>}
                    <span className="pr-meta">{[it.source_id, it.authorization_status, it.verification_status].filter(Boolean).join(' · ')}</span>
                  </button>
                );
              })}
            </div>
          ) : <div className="empty-state"><h3>没有匹配的公开资料</h3><p>可放宽筛选；若某类数据尚未接入，真实统计会显示 0，不提供虚构记录。</p></div>}

          {selected && (
            <div className="pr-detail" role="region" aria-label="公开资料详情">
              <div className="pr-detail-head">
                <div><span className="eyebrow">{CATEGORY_LABELS[selected.item.category] || selected.item.category}</span><h4>{selected.item.title}</h4></div>
                <button className="text-button" type="button" onClick={() => setSelected(null)}>收起详情</button>
              </div>
              {selected.item.summary && <p>{selected.item.summary}</p>}
              <div className="pr-kv">
                <span>条目 ID</span><b>{selected.item.id}</b>
                <span>来源 ID</span><b>{selected.item.source_id || '—'}</b>
                <span>数据集 ID</span><b>{selected.item.dataset_id || '—'}</b>
                <span>复用级别</span><b>{selected.item.reuse_class || '—'}</b>
                <span>授权状态</span><b>{selected.item.authorization_status || '—'}</b>
                <span>核验状态</span><b>{selected.item.verification_status || '—'}</b>
                <span>匹配依据</span><b>{formatBasis(selected.basis) || '本地精确包含'}</b>
              </div>
              {selected.item.synthetic && <div className="pr-warn">虚构结构样本：仅用于字段与流程测试，绝不代表真实人物、家谱、迁徙或 DNA 记录。</div>}
              {selected.item.candidate_identity && <div className="pr-warn">候选身份：外部来源记录须经人工复核，不能据此认定身份或亲属关系。</div>}
              <div className="pr-detail-actions">
                <a className="button button-secondary" href={selected.item.url} target="_blank" rel="noopener noreferrer"><Icon name="external" size={14} />查看原始条目 ↗</a>
                {onConfirmReference && (
                  <button className="button button-primary" type="button" onClick={() => { onConfirmReference(selected.item); setConfirmedId(selected.item.id); }}>
                    <Icon name={confirmedId === selected.item.id ? 'check' : 'plus'} size={14} />
                    {confirmedId === selected.item.id ? '已作为参考记录' : '确认加入研究参考'}
                  </button>
                )}
              </div>
              {confirmedId === selected.item.id && <p className="quiet-copy">已记录为当前研究参考清单；此操作不会自动写入正式 Vault 或生成亲属关系。</p>}
            </div>
          )}
        </>
      )}
    </section>
  );
}

export interface PublicResearchModalProps {
  seedQuery: string;
  onClose: () => void;
  onConfirmReference: (item: PublicIndexItem) => void;
}

export function PublicResearchModal({ seedQuery, onClose, onConfirmReference }: PublicResearchModalProps) {
  useEffect(() => {
    const onKey = (e: KeyboardEvent) => { if (e.key === 'Escape') onClose(); };
    document.addEventListener('keydown', onKey);
    return () => document.removeEventListener('keydown', onKey);
  }, [onClose]);

  return (
    <div className="pr-modal-backdrop" onClick={(e) => { if (e.target === e.currentTarget) onClose(); }}>
      <div className="pr-modal" role="dialog" aria-modal="true" aria-labelledby="pr-modal-title">
        <div className="pr-modal-head">
          <div><span className="eyebrow">OPEN RESEARCH DATA HUB</span><h3 id="pr-modal-title">关联公开研究资料</h3></div>
          <button className="icon-button" type="button" aria-label="关闭" onClick={onClose}><Icon name="close" size={18} /></button>
        </div>
        <PublicResearchSection seedQuery={seedQuery} onConfirmReference={onConfirmReference} compact />
      </div>
    </div>
  );
}
