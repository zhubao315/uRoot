import { useMemo, useState } from 'react';
import type { AtlasData } from './gedcom';
import type { DNADataset } from './dna';
import { buildEvidenceNetwork, generateEvidenceReport, type EvidenceTrack } from './evidence';
import { Icon } from './icons';

const TRACK_LABELS: Record<EvidenceTrack, string> = {
  genealogical: '家谱轨',
  archive: '档案轨',
  genetic: 'DNA 遗传轨',
  ai_hypothesis: 'AI 分析轨',
  claim: '命题轨',
  conflict: '冲突/待研究',
};

export function EvidenceView({ atlas, dna, onNavigate, notify, onOpenPublicResearch }: {
  atlas: AtlasData;
  dna: DNADataset;
  onNavigate: (view: string) => void;
  notify: (message: string, isError?: boolean) => void;
  onOpenPublicResearch?: (seed: string) => void;
}) {
  const network = useMemo(() => buildEvidenceNetwork(atlas, dna), [atlas, dna]);
  const [track, setTrack] = useState<EvidenceTrack | 'all'>('all');
  const [showReport, setShowReport] = useState(false);
  const report = useMemo(() => generateEvidenceReport(network), [network]);
  const counts = useMemo(() => {
    const map: Record<string, number> = {};
    for (const n of network.nodes) map[n.track] = (map[n.track] ?? 0) + 1;
    return map;
  }, [network.nodes]);
  const visibleNodes = network.nodes.filter((n) => track === 'all' || n.track === track);
  const visibleEdges = network.edges.filter((e) => track === 'all' || e.track === track);
  const hasData = atlas.people.length > 0 || atlas.sources.length > 0 || dna.matches.length > 0;

  const download = () => {
    const url = URL.createObjectURL(new Blob([report], { type: 'text/markdown;charset=utf-8' }));
    const a = document.createElement('a');
    a.href = url;
    a.download = 'uroot-evidence-report.md';
    a.click();
    URL.revokeObjectURL(url);
  };

  return (
    <div className="evidence-stack">
      <section className="panel evidence-panel" aria-labelledby="evidence-title">
        <div className="panel-heading">
          <div>
            <h3 id="evidence-title">证据核验中心</h3>
            <p>统一证据网络：家谱、档案、DNA 与 AI 假说各自成轨；冲突只作为待研究命题，不自动改写家谱。</p>
            {onOpenPublicResearch && <button className="pr-cross-link" type="button" onClick={() => onOpenPublicResearch('')}><Icon name="external" size={13} />关联公开研究来源（候选）</button>}
          </div>
          <span className="timeline-count">{network.nodes.length} 节点 · {network.edges.length} 边 · {network.conflicts.length} 冲突</span>
        </div>
        {!hasData ? (
          <div className="empty-state"><span className="empty-state-icon"><Icon name="evidence" size={24} /></span><h3>尚无证据可核验</h3><p>导入家谱、档案或 DNA 摘要后，这里会显示跨轨道的证据关系与冲突。</p></div>
        ) : (
          <>
            <div className="track-filter" role="group" aria-label="按证据轨道筛选">
              <button type="button" className={`filter-chip ${track === 'all' ? 'is-active' : ''}`} onClick={() => setTrack('all')}>全部 {network.nodes.length}</button>
              {(Object.keys(TRACK_LABELS) as EvidenceTrack[]).map((t) => (
                <button key={t} type="button" className={`filter-chip ${track === t ? 'is-active' : ''}`} onClick={() => setTrack(t)}>{TRACK_LABELS[t]} {counts[t] ?? 0}</button>
              ))}
            </div>

            <section className="conflict-section" aria-labelledby="conflict-title">
              <div className="evidence-subhead"><h4 id="conflict-title">冲突与待研究命题</h4><span>共 {network.conflicts.length} 条</span></div>
              {network.conflicts.length ? (
                <div className="conflict-grid">
                  {network.conflicts.map((c) => (
                    <article className={`conflict-card conflict-${c.severity}`} key={c.id}>
                      <div className="conflict-top"><span className="conflict-code">{c.code}</span><span className="conflict-severity">{c.severity}</span></div>
                      <strong>{c.title}</strong>
                      <p>{c.detail}</p>
                      {c.refs.length > 0 && <small>引用：{c.refs.join('、')}</small>}
                    </article>
                  ))}
                </div>
              ) : <p className="quiet-copy">当前数据未检测到冲突；未检测到不等于已证明。</p>}
            </section>

            <div className="evidence-actions">
              <button className="button button-primary" type="button" onClick={() => setShowReport((v) => !v)}><Icon name="report" size={16} />{showReport ? '收起联合证据报告' : '生成联合证据报告'}</button>
              <button className="button button-secondary" type="button" onClick={download}><Icon name="download" size={16} />下载 Markdown</button>
              <button className="button button-secondary" type="button" onClick={() => { navigator.clipboard?.writeText(report); notify('已复制联合证据报告。'); }}><Icon name="copy" size={16} />复制报告</button>
            </div>
            {showReport && <pre className="report-pre">{report}</pre>}

            <div className="evidence-split">
              <section>
                <div className="evidence-subhead"><h4>证据节点</h4><span>{visibleNodes.length} 个</span></div>
                <div className="evidence-node-list">
                  {visibleNodes.slice(0, 80).map((n) => (
                    <div className={`evidence-node node-${n.track}`} key={n.id}>
                      <span className="node-type">{n.type}</span>
                      <strong>{n.label}</strong>
                      <small>{TRACK_LABELS[n.track]}{n.type === 'Person' ? ` · ${n.meta.id}` : ''}</small>
                    </div>
                  ))}
                </div>
                {visibleNodes.length > 80 && <p className="quiet-copy">仅显示前 80 个节点；完整内容见报告。</p>}
              </section>
              <section>
                <div className="evidence-subhead"><h4>证据关系</h4><span>{visibleEdges.length} 条</span></div>
                <div className="evidence-edge-list">
                  {visibleEdges.slice(0, 60).map((e) => (
                    <div className="evidence-edge" key={e.id}>
                      <span className={`edge-style edge-${e.lineStyle}`} aria-hidden="true" />
                      <span>{e.source} <Icon name="chevron" size={12} /> {e.target}</span>
                      <small>{e.type} · {e.label}</small>
                    </div>
                  ))}
                </div>
                {visibleEdges.length > 60 && <p className="quiet-copy">仅显示前 60 条关系；完整内容见报告。</p>}
              </section>
            </div>

            <div className="quick-links">
              <button className="text-button" type="button" onClick={() => onNavigate('tree')}>查看家族图谱 <Icon name="chevron" size={13} /></button>
              <button className="text-button" type="button" onClick={() => onNavigate('dna')}>查看 DNA 亲缘研究 <Icon name="chevron" size={13} /></button>
              <button className="text-button" type="button" onClick={() => onNavigate('sources')}>查看历史档案中心 <Icon name="chevron" size={13} /></button>
            </div>
          </>
        )}
      </section>
    </div>
  );
}
