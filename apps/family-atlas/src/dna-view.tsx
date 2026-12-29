import React, { useEffect, useMemo, useRef, useState } from 'react';
import type { AtlasData } from './gedcom';
import {
  analyzeProfile,
  buildCloudAiSummary,
  consentIsActive,
  DNA_ENGINE_VERSION,
  emptyDnaDataset,
  generateHypotheses,
  groupSegmentsByMatch,
  haplogroupSummary,
  importDnaHaplogroups,
  importDnaMatches,
  importDnaSegments,
  importDnaSharedMatches,
  lineageEvidenceScope,
  loadDemoDnaDataset,
  recomputeDerived,
  relationshipRanges,
  runDnaResearchCycle,
  type ConsentRecord,
  type DNADataset,
  type DNAHypothesis,
} from './dna';
import { deleteDnaLocal, getDnaStoreMeta, loadEncryptedDna, saveEncryptedDna, type DnaStoreMeta } from './dna-store';
import { detectConflicts, generateDnaReport } from './evidence';
import { Icon, type IconName } from './icons';

export type DnaSubView = 'overview' | 'matches' | 'shared' | 'clusters' | 'chromosomes' | 'y' | 'mt' | 'ancestry' | 'hypotheses';

export const DNA_SUBPAGES: { id: DnaSubView; label: string; icon: IconName }[] = [
  { id: 'overview', label: 'DNA 概览', icon: 'dna' },
  { id: 'matches', label: '亲缘匹配', icon: 'person' },
  { id: 'shared', label: '共享匹配', icon: 'link' },
  { id: 'clusters', label: '匹配聚类', icon: 'layers' },
  { id: 'chromosomes', label: '染色体浏览器', icon: 'map' },
  { id: 'y', label: 'Y-DNA', icon: 'tree' },
  { id: 'mt', label: 'mtDNA', icon: 'flag' },
  { id: 'ancestry', label: '祖源分析', icon: 'pin' },
  { id: 'hypotheses', label: '研究假设与报告', icon: 'report' },
];

type Props = {
  atlas: AtlasData;
  dna: DNADataset;
  onChange: React.Dispatch<React.SetStateAction<DNADataset>>;
  notify: (message: string, isError?: boolean) => void;
  subView: DnaSubView;
  onSubView: (sub: DnaSubView) => void;
  cloudOptIn: boolean;
  onOpenSettings: () => void;
};

function downloadText(filename: string, text: string) {
  const url = URL.createObjectURL(new Blob([text], { type: 'text/markdown;charset=utf-8' }));
  const a = document.createElement('a');
  a.href = url;
  a.download = filename;
  a.click();
  URL.revokeObjectURL(url);
}

function StageBadge({ status }: { status: string }) {
  const tone = status.startsWith('completed') ? 'ok' : status.startsWith('pending') || status.startsWith('not_permitted') || status.startsWith('not_generated') ? 'pending' : status.startsWith('blocked') ? 'blocked' : 'external';
  return <span className={`stage-badge stage-${tone}`}>{status}</span>;
}

function GpsBadge({ status }: { status: string }) {
  const label: Record<string, string> = { proven: '已证明', probable: '很可能', possible: '可能', unresolved: '未决', disproven: '已否定' };
  return <span className={`gps-badge gps-${status}`}><Icon name={status === 'possible' ? 'info' : 'flag'} size={12} />{label[status] ?? status}</span>;
}

export function DnaView({ atlas, dna, onChange, notify, subView, onSubView, cloudOptIn, onOpenSettings }: Props) {
  const [profileId, setProfileId] = useState(() => dna.profiles[0]?.profileId ?? 'UROOT-PROFILE-001');
  const [query, setQuery] = useState('');
  const [selectedMatchId, setSelectedMatchId] = useState('');
  const [selectedChrom, setSelectedChrom] = useState('1');
  const [password, setPassword] = useState('');
  const [busy, setBusy] = useState(false);
  const [storeMeta, setStoreMeta] = useState<DnaStoreMeta | null>(null);
  const [showReport, setShowReport] = useState(false);
  const matchesInput = useRef<HTMLInputElement>(null);
  const segmentsInput = useRef<HTMLInputElement>(null);
  const sharedInput = useRef<HTMLInputElement>(null);
  const haploInput = useRef<HTMLInputElement>(null);

  useEffect(() => { getDnaStoreMeta().then(setStoreMeta).catch(() => setStoreMeta(null)); }, []);

  const profile = dna.profiles.find((p) => p.profileId === profileId) ?? dna.profiles[0];
  const activeProfileId = profile?.profileId ?? profileId;
  const analysis = useMemo(() => (profile ? analyzeProfile(activeProfileId, dna) : null), [activeProfileId, dna, profile]);
  const matches = useMemo(() => dna.matches.filter((m) => !profile || m.profileId === activeProfileId), [dna.matches, activeProfileId, profile]);
  const segmentsByMatch = useMemo(() => groupSegmentsByMatch(dna.segments), [dna.segments]);
  const chromosomes = useMemo(() => [...new Set(dna.segments.map((s) => s.chromosome))].sort((a, b) => {
    const order = (x: string) => (Number.isFinite(Number(x)) ? Number(x) : x === 'X' ? 23 : x === 'Y' ? 24 : 25);
    return order(a) - order(b);
  }), [dna.segments]);
  const cycle = useMemo(() => {
    if (!profile || !matches.length) return null;
    return runDnaResearchCycle(activeProfileId, dna, {
      atlas: { people: atlas.people.map((p) => ({ id: p.id, name: p.name, sourceIds: p.sourceIds })), families: atlas.families.map((f) => ({ partners: f.partners, children: f.children.map((c) => ({ personId: c.personId })) })), sources: atlas.sources },
    });
  }, [activeProfileId, atlas, dna, matches.length, profile]);
  const hypotheses = useMemo<DNAHypothesis[]>(() => {
    if (!profile || !matches.length) return [];
    return generateHypotheses(activeProfileId, dna, { people: atlas.people.map((p) => ({ id: p.id, name: p.name, sourceIds: p.sourceIds })), families: atlas.families.map((f) => ({ partners: f.partners, children: f.children.map((c) => ({ personId: c.personId })) })), sources: atlas.sources });
  }, [activeProfileId, atlas, dna, matches.length, profile]);

  const readFile = async (event: React.ChangeEvent<HTMLInputElement>, kind: 'matches' | 'segments' | 'shared' | 'haplo') => {
    const file = event.currentTarget.files?.[0];
    event.currentTarget.value = '';
    if (!file) return;
    try {
      const text = await file.text();
      const pid = activeProfileId;
      if (kind === 'matches') {
        const res = importDnaMatches(text, file.name, { profileId: pid, existing: dna.matches });
        onChange((prev) => recomputeDerived({
          ...prev,
          profiles: [...prev.profiles.filter((p) => p.profileId !== pid), { ...res.profile, ownerPersonRef: prev.profiles.find((p) => p.profileId === pid)?.ownerPersonRef ?? null }],
          matches: [...prev.matches, ...res.matches],
          importReports: [...prev.importReports, res.report],
        }));
        setProfileId(pid);
        notify(`已导入匹配摘要：接受 ${res.report.rowsAccepted} 行、拒绝 ${res.report.rowsRejected} 行、重复 ${res.report.duplicates} 行；原始基因型不入库。`);
      } else if (kind === 'segments') {
        const res = importDnaSegments(text, file.name, { profileId: pid });
        onChange((prev) => recomputeDerived({ ...prev, segments: [...prev.segments, ...res.segments], importReports: [...prev.importReports, res.report] }));
        notify(`已导入片段：接受 ${res.report.rowsAccepted} 行、拒绝 ${res.report.rowsRejected} 行、重复 ${res.report.duplicates} 行。`);
      } else if (kind === 'shared') {
        const res = importDnaSharedMatches(text, file.name, { profileId: pid });
        onChange((prev) => {
          const existing = new Set(prev.sharedMatches.map((e) => `${e.profileId}|${[e.matchId, e.sharedMatchId].sort().join('|')}`));
          const fresh = res.edges.filter((e) => !existing.has(`${e.profileId}|${[e.matchId, e.sharedMatchId].sort().join('|')}`));
          return recomputeDerived({ ...prev, sharedMatches: [...prev.sharedMatches, ...fresh], importReports: [...prev.importReports, res.report] });
        });
        notify(`已导入共享匹配边 ${res.report.rowsAccepted} 条；共享匹配聚类不等于片段三角验证。`);
      } else {
        const res = importDnaHaplogroups(text, file.name, { profileId: pid });
        onChange((prev) => recomputeDerived({ ...prev, haplogroups: [...prev.haplogroups, ...res.observations], importReports: [...prev.importReports, res.report] }));
        notify(`已导入单倍群观察 ${res.report.rowsAccepted} 条；Y-DNA 只沿父系、mtDNA 只沿母系。`);
      }
    } catch (cause) {
      notify(cause instanceof Error ? cause.message : 'DNA 文件导入失败。', true);
    }
  };

  const loadDemo = () => {
    const demo = loadDemoDnaDataset(profileId, atlas.people);
    onChange(demo);
    notify('已载入纯虚构 DNA 演示数据（5 匹配 / 6 片段 / 4 共享边 / 2 单倍群）；不对应任何真实人物或检测结果。');
  };

  const resetDna = () => {
    if (!window.confirm('清空当前标签页内存中的 DNA 数据？不会删除已加密保存的本地副本。')) return;
    onChange(emptyDnaDataset());
    setSelectedMatchId('');
    notify('已清空当前内存中的 DNA 数据。');
  };

  const addConsent = () => {
    const record: ConsentRecord = {
      consentId: `CONSENT-${Date.now()}`, subjectRef: activeProfileId, provider: profile?.provider ?? 'uroot',
      scope: ['family_history_research'], purpose: 'family_history_research', grantedAt: new Date().toISOString().slice(0, 10),
      status: 'granted', notes: '用户在本设备确认：仅用于家族史研究；可随时撤回；禁止医疗/保险/执法用途。',
    };
    onChange((prev) => ({ ...prev, consents: [...prev.consents.filter((c) => c.subjectRef !== activeProfileId), record] }));
    notify('已记录本地知情授权（仅家族史研究用途）。');
  };

  const saveEncrypted = async () => {
    if (!password) { notify('DNA 数据必须加密保存：请输入口令。', true); return; }
    setBusy(true);
    try {
      const meta = await saveEncryptedDna(dna, password);
      setStoreMeta(meta);
      notify(`已加密保存 DNA 数据（AES-GCM + PBKDF2，${meta.recordCount} 条记录）；口令仅存于内存。`);
    } catch (cause) {
      notify(cause instanceof Error ? cause.message : '加密保存失败。', true);
    } finally { setBusy(false); }
  };

  const loadEncrypted = async () => {
    if (!password) { notify('请输入解锁口令。', true); return; }
    setBusy(true);
    try {
      const loaded = await loadEncryptedDna(password);
      onChange(loaded);
      setProfileId(loaded.profiles[0]?.profileId ?? profileId);
      notify(`已解锁并载入加密 DNA 数据（${loaded.matches.length} 匹配 / ${loaded.segments.length} 片段）。`);
    } catch (cause) {
      notify(cause instanceof Error ? cause.message : '解锁失败。', true);
    } finally { setBusy(false); }
  };

  const removeEncrypted = async () => {
    if (!window.confirm('删除此浏览器中保存的加密 DNA 数据？当前内存中的数据仍保留到你刷新或清空。')) return;
    await deleteDnaLocal();
    setStoreMeta(null);
    notify('已删除此浏览器中保存的加密 DNA 数据。');
  };

  const filteredMatches = matches.filter((m) => `${m.displayAlias} ${m.matchId} ${m.externalMatchId} ${m.providerRelationshipRaw}`.toLowerCase().includes(query.trim().toLowerCase()))
    .toSorted((a, b) => (b.totalSharedCm - a.totalSharedCm) || a.matchId.localeCompare(b.matchId));
  const selectedMatch = matches.find((m) => m.matchId === selectedMatchId) ?? filteredMatches[0];
  const reportMarkdown = useMemo(() => (profile ? generateDnaReport(activeProfileId, hypotheses, atlas, dna) : ''), [activeProfileId, atlas, dna, hypotheses, profile]);
  const chromSegments = dna.segments.filter((s) => s.chromosome === selectedChrom);
  const buildsForChrom = [...new Set(chromSegments.map((s) => s.genomeBuild))];
  const maxEnd = Math.max(1, ...chromSegments.map((s) => s.endPosition));
  const ySummary = haplogroupSummary(dna.haplogroups.filter((o) => o.profileId === activeProfileId)).y_dna;
  const mtSummary = haplogroupSummary(dna.haplogroups.filter((o) => o.profileId === activeProfileId)).mt_dna;
  const hasDna = dna.profiles.length > 0 || dna.matches.length > 0;

  const importButtons = (
    <div className="dna-import-bar">
      <button className="button button-primary" type="button" onClick={() => matchesInput.current?.click()}><Icon name="upload" size={16} />导入匹配摘要</button>
      <input ref={matchesInput} className="visually-hidden" type="file" tabIndex={-1} accept=".csv,.tsv,.txt,text/csv,text/tab-separated-values,text/plain" onChange={(e) => readFile(e, 'matches')} aria-label="导入 DNA 匹配摘要 CSV/TSV" />
      <button className="button button-secondary" type="button" onClick={() => segmentsInput.current?.click()}><Icon name="upload" size={16} />导入片段表</button>
      <input ref={segmentsInput} className="visually-hidden" type="file" tabIndex={-1} accept=".csv,.tsv,.txt,text/csv,text/tab-separated-values,text/plain" onChange={(e) => readFile(e, 'segments')} aria-label="导入 DNA 片段表 CSV/TSV" />
      <button className="button button-secondary" type="button" onClick={() => sharedInput.current?.click()}><Icon name="upload" size={16} />导入共享匹配</button>
      <input ref={sharedInput} className="visually-hidden" type="file" tabIndex={-1} accept=".csv,.tsv,.txt,text/csv,text/tab-separated-values,text/plain" onChange={(e) => readFile(e, 'shared')} aria-label="导入共享匹配 CSV/TSV" />
      <button className="button button-secondary" type="button" onClick={() => haploInput.current?.click()}><Icon name="upload" size={16} />导入单倍群</button>
      <input ref={haploInput} className="visually-hidden" type="file" tabIndex={-1} accept=".csv,.tsv,.txt,text/csv,text/tab-separated-values,text/plain" onChange={(e) => readFile(e, 'haplo')} aria-label="导入单倍群观察 CSV/TSV" />
      <button className="button button-secondary" type="button" onClick={loadDemo}><Icon name="eye" size={16} />载入虚构 DNA 演示</button>
      {hasDna && <button className="text-button danger-text" type="button" onClick={resetDna}>清空内存 DNA</button>}
    </div>
  );

  return (
    <section className="dna-workspace" aria-labelledby="dna-title">
      <div className="dna-subnav" role="tablist" aria-label="DNA 亲缘研究二级导航">
        {DNA_SUBPAGES.map((item) => (
          <button key={item.id} type="button" role="tab" aria-selected={subView === item.id} className={`dna-subnav-item ${subView === item.id ? 'is-active' : ''}`} onClick={() => onSubView(item.id)}>
            <Icon name={item.icon} size={15} /><span>{item.label}</span>
            {item.id === 'matches' && dna.matches.length > 0 && <span className="nav-count-dark">{dna.matches.length}</span>}
            {item.id === 'hypotheses' && hypotheses.length > 0 && <span className="nav-count-dark">{hypotheses.length}</span>}
          </button>
        ))}
      </div>

      <div className="dna-profile-bar">
        <label className="dna-profile-field">测试档案 ID<input value={profileId} onChange={(e) => setProfileId(e.currentTarget.value.trim() || 'UROOT-PROFILE-001')} aria-label="DNA 测试档案 ID" /></label>
        <span className="dna-profile-meta">{profile ? `${profile.pseudonymousKitId} · ${profile.provider} · ${profile.testType} · ${profile.genomeBuild}` : '尚未建立 DNA 测试档案'}</span>
        <span className="dna-mode-pill">LOCAL DETERMINISTIC · v{DNA_ENGINE_VERSION}</span>
      </div>

      {subView === 'overview' && (
        <div className="dna-stack">
          {importButtons}
          <div className="dna-privacy-note">
            <Icon name="shield" size={16} />
            <span>仅接受用户授权导出的 CSV/TSV 摘要表；拒绝 VCF/BAM/FASTQ 等原始基因型文件。DNA 数据默认只在此标签页内存中；写入浏览器本地库必须加密（无口令不落盘）。</span>
          </div>
          {!hasDna ? (
            <div className="empty-state dna-empty">
              <span className="empty-state-icon"><Icon name="dna" size={26} /></span>
              <h3>还没有 DNA 数据</h3>
              <p>导入匹配摘要、片段表、共享匹配或单倍群观察，或载入纯虚构演示体验完整流程。uRoot 不执行爬虫、登录绕过或未授权 API。</p>
            </div>
          ) : (
            <>
              <section className="metrics" aria-label="DNA 概览统计">
                <div className="metric-card"><div className="metric-icon"><Icon name="person" size={17} /></div><div><div className="metric-value">{matches.length}</div><div className="metric-label">亲缘匹配</div><div className="metric-detail">共享 {analysis?.stats.totalSharedCmSum ?? 0} cM</div></div></div>
                <div className="metric-card"><div className="metric-icon"><Icon name="map" size={17} /></div><div><div className="metric-value">{dna.segments.length}</div><div className="metric-label">片段记录</div><div className="metric-detail">{chromosomes.length} 条染色体</div></div></div>
                <div className="metric-card"><div className="metric-icon"><Icon name="layers" size={17} /></div><div><div className="metric-value">{analysis?.clusters.length ?? 0}</div><div className="metric-label">匹配聚类</div><div className="metric-detail">共享匹配连通分量</div></div></div>
                <div className="metric-card"><div className="metric-icon"><Icon name="check" size={17} /></div><div><div className="metric-value">{analysis?.triangulations.length ?? 0}</div><div className="metric-label">三角验证候选</div><div className="metric-detail">需人工复核</div></div></div>
                <div className="metric-card"><div className="metric-icon"><Icon name="tree" size={17} /></div><div><div className="metric-value">{dna.haplogroups.length}</div><div className="metric-label">单倍群观察</div><div className="metric-detail">Y-DNA / mtDNA</div></div></div>
                <div className="metric-card"><div className="metric-icon"><Icon name="flag" size={17} /></div><div><div className="metric-value">{analysis?.qualityFlags.length ?? 0}</div><div className="metric-label">质量提示</div><div className="metric-detail">不静默修改数据</div></div></div>
              </section>

              <section className="panel dna-panel">
                <div className="panel-heading"><div><h3>关系范围筛查（非概率、非唯一称谓）</h3><p>共享 cM 仅作粗略筛查；范围重叠、内婚制、家谱坍缩与检测覆盖率都会影响解释。</p></div><span className="timeline-count">{relationshipRanges(0).reference.version}</span></div>
                <div className="range-table">
                  {matches.slice(0, 8).map((m) => {
                    const r = relationshipRanges(m.totalSharedCm);
                    return (
                      <div className="range-row" key={m.matchId}>
                        <strong>{m.displayAlias || m.matchId}</strong>
                        <span>{m.totalSharedCm} cM</span>
                        <div className="chip-row">{r.candidates.map((c) => <span className="info-chip" key={c.relationship}>{c.labelZh}</span>)}</div>
                      </div>
                    );
                  })}
                </div>
                <p className="disclaimer-line"><Icon name="info" size={14} />{relationshipRanges(0).disclaimer}</p>
              </section>

              {analysis && analysis.qualityFlags.length > 0 && (
                <section className="panel dna-panel">
                  <div className="panel-heading"><div><h3>数据质量提示</h3><p>确定性质量检查；仅提示，不自动修正。</p></div></div>
                  <ul className="flag-list">
                    {analysis.qualityFlags.map((f) => (
                      <li key={f.code} className={`flag-item flag-${f.severity}`}><span className="flag-code">{f.code}</span><span>{f.message}</span>{f.refs.length > 0 && <small>{f.refs.slice(0, 5).join('、')}</small>}</li>
                    ))}
                  </ul>
                </section>
              )}
            </>
          )}

          <section className="panel dna-panel">
            <div className="panel-heading"><div><h3>知情授权与加密存储</h3><p>DNA 必须加密后才能写入浏览器本地库；口令只存于内存，遗忘无法恢复。</p></div></div>
            <div className="consent-row">
              <span className={`consent-pill ${dna.consents.some((c) => consentIsActive(c)) ? 'is-active' : ''}`}>
                {dna.consents.some((c) => consentIsActive(c)) ? '已有有效知情授权' : '尚未记录知情授权'}
              </span>
              <button className="button button-secondary" type="button" onClick={addConsent}>记录家族史研究授权</button>
            </div>
            {dna.consents.length > 0 && (
              <ul className="consent-list">
                {dna.consents.map((c) => <li key={c.consentId}><strong>{c.consentId}</strong> · {c.status} · 用途 {c.purpose} · 范围 {c.scope.join('、')} · {c.grantedAt}</li>)}
              </ul>
            )}
            <div className="dna-encrypt-box">
              <label className="password-field">DNA 加密口令<input type="password" autoComplete="off" placeholder="输入加密 / 解锁口令" value={password} onChange={(e) => setPassword(e.currentTarget.value)} /></label>
              <div className="backup-actions">
                <button className="button button-primary" type="button" disabled={busy || !hasDna} onClick={saveEncrypted}><Icon name="lock" size={16} />加密保存 DNA</button>
                <button className="button button-secondary" type="button" disabled={busy} onClick={loadEncrypted}><Icon name="upload" size={16} />解锁载入</button>
                {storeMeta && <button className="text-button danger-text" type="button" onClick={removeEncrypted}>删除本地加密 DNA</button>}
              </div>
              <small className="store-note">{storeMeta ? `本地已有加密副本：${storeMeta.recordCount} 条记录 · 更新于 ${storeMeta.updatedAt.slice(0, 19).replace('T', ' ')}` : '本地尚无加密 DNA 副本（不会写入明文 IndexedDB）。'}</small>
            </div>
          </section>
        </div>
      )}

      {subView === 'matches' && (
        <div className="dna-stack">
          {importButtons}
          <section className="panel dna-panel">
            <div className="panel-heading">
              <div><h3>亲缘匹配</h3><p>按共享 cM 降序；cM 筛查区间不是概率，也不能换算成唯一亲属称谓。</p></div>
              <div className="person-search"><Icon name="search" size={15} /><label className="visually-hidden" htmlFor="dna-match-search">搜索匹配</label><input id="dna-match-search" type="search" placeholder="搜索匹配名称 / ID" value={query} onChange={(e) => setQuery(e.currentTarget.value)} /></div>
            </div>
            {filteredMatches.length ? (
              <div className="dna-split">
                <div className="table-wrap">
                  <table className="data-table">
                    <thead><tr><th>匹配</th><th>共享 cM</th><th>片段</th><th>最长 cM</th><th>平台原始关系</th><th>关联人物</th></tr></thead>
                    <tbody>
                      {filteredMatches.map((m) => (
                        <tr key={m.matchId} className={selectedMatch?.matchId === m.matchId ? 'row-selected' : ''} onClick={() => setSelectedMatchId(m.matchId)}>
                          <td><strong>{m.displayAlias || m.matchId}</strong><small>{m.matchId}</small></td>
                          <td>{m.totalSharedCm}</td><td>{m.segmentCount}</td><td>{m.largestSegmentCm}</td>
                          <td>{m.providerRelationshipRaw || '—'}</td>
                          <td>{m.linkedPersonRef || '未关联'}</td>
                        </tr>
                      ))}
                    </tbody>
                  </table>
                </div>
                {selectedMatch && (
                  <aside className="dna-detail">
                    <h4>{selectedMatch.displayAlias || selectedMatch.matchId}</h4>
                    <dl className="detail-list">
                      <div><dt>匹配 ID</dt><dd>{selectedMatch.matchId}</dd></div>
                      <div><dt>外部 ID</dt><dd>{selectedMatch.externalMatchId}</dd></div>
                      <div><dt>共享 cM</dt><dd>{selectedMatch.totalSharedCm}</dd></div>
                      <div><dt>片段数 / 最长</dt><dd>{selectedMatch.segmentCount} / {selectedMatch.largestSegmentCm} cM</dd></div>
                      <div><dt>平台原始关系</dt><dd>{selectedMatch.providerRelationshipRaw || '未提供'}</dd></div>
                      <div><dt>共享匹配引用</dt><dd>{selectedMatch.sharedMatchRefs.join('、') || '无'}</dd></div>
                      <div><dt>关联人物（待核验）</dt><dd>{selectedMatch.linkedPersonRef || '未关联'}</dd></div>
                    </dl>
                    <div className="detail-block">
                      <span className="field-label">cM 粗略筛查候选（不唯一）</span>
                      <div className="chip-row">{relationshipRanges(selectedMatch.totalSharedCm).candidates.map((c) => <span className="info-chip" key={c.relationship}>{c.labelZh} · {c.minCm}–{c.maxCm}</span>)}</div>
                    </div>
                    {segmentsByMatch[selectedMatch.matchId]?.length ? (
                      <div className="detail-block">
                        <span className="field-label">片段坐标</span>
                        {segmentsByMatch[selectedMatch.matchId].map((s) => <div className="mini-seg" key={s.segmentId}>{s.chromosome} · {s.startPosition.toLocaleString()}–{s.endPosition.toLocaleString()} · {s.genomeBuild} · {s.phase || '相位未定'}</div>)}
                      </div>
                    ) : <p className="quiet-copy">尚无片段坐标；不能执行片段重叠或三角验证。</p>}
                    <p className="disclaimer-line"><Icon name="info" size={14} />DNA 匹配不能证明或否定家谱关系；不得自动改写家谱、法律、收养、继亲或嗣承关系。</p>
                  </aside>
                )}
              </div>
            ) : <div className="empty-state"><span className="empty-state-icon"><Icon name="dna" size={24} /></span><h3>还没有匹配记录</h3><p>导入用户授权导出的匹配摘要 CSV/TSV，或载入纯虚构演示。</p></div>}
          </section>
        </div>
      )}

      {subView === 'shared' && (
        <div className="dna-stack">
          {importButtons}
          <section className="panel dna-panel">
            <div className="panel-heading"><div><h3>共享匹配</h3><p>共享匹配边用于连通分量聚类；它不是片段三角验证。</p></div><span className="timeline-count">{dna.sharedMatches.length} 条边</span></div>
            {dna.sharedMatches.length ? (
              <div className="table-wrap">
                <table className="data-table">
                  <thead><tr><th>匹配 A</th><th>匹配 B</th><th>说明</th></tr></thead>
                  <tbody>
                    {dna.sharedMatches.map((e, i) => {
                      const a = matches.find((m) => m.matchId === e.matchId || m.externalMatchId === e.matchId);
                      const b = matches.find((m) => m.matchId === e.sharedMatchId || m.externalMatchId === e.sharedMatchId);
                      return <tr key={`${e.matchId}-${e.sharedMatchId}-${i}`}><td>{a?.displayAlias || e.matchId}</td><td>{b?.displayAlias || e.sharedMatchId}</td><td>共享匹配边（聚类用）</td></tr>;
                    })}
                  </tbody>
                </table>
              </div>
            ) : <div className="empty-state"><span className="empty-state-icon"><Icon name="link" size={24} /></span><h3>尚未导入共享匹配</h3><p>支持 match_id + shared_match_id（或 match_a / match_b）两列表格。</p></div>}
          </section>
        </div>
      )}

      {subView === 'clusters' && (
        <div className="dna-stack">
          {importButtons}
          <section className="panel dna-panel">
            <div className="panel-heading"><div><h3>共享匹配关系群组</h3><p>共享匹配连通分量（connected_components_shared_matches）只表示「共享匹配关系群组」，不等于已识别共同祖先，也不等于片段三角验证；间接连接、内婚制与家谱坍缩可能合并不同支系。</p></div><span className="timeline-count">{dna.clusters.length} 个群组</span></div>
            {dna.clusters.length ? (
              <div className="cluster-grid">
                {dna.clusters.map((c) => {
                  const triCount = dna.triangulations.filter((t) => t.participants.filter((p) => c.matchIds.includes(p)).length >= 2).length;
                  return (
                    <article className="cluster-card" key={c.clusterId}>
                      <div className="cluster-card-top"><span className="source-id">{c.clusterId}</span><span className="info-chip">{c.matchIds.length} 人</span></div>
                      <div className="chip-row">{c.matchIds.map((id) => <span className="member-chip" key={id}>{matches.find((m) => m.matchId === id)?.displayAlias || id}</span>)}</div>
                      <p className="cluster-meta">算法：{c.algorithm} v{c.algorithmVersion} · 边 {c.sharedMatchEdges.length} 条</p>
                      <p className={`cluster-tri ${triCount ? 'has-tri' : ''}`}>{triCount ? `关联 ${triCount} 个三角验证候选（仍需人工复核）` : '尚无片段三角验证：共享匹配聚类不能当作共同祖先证据'}</p>
                    </article>
                  );
                })}
              </div>
            ) : <div className="empty-state"><span className="empty-state-icon"><Icon name="layers" size={24} /></span><h3>尚无匹配聚类</h3><p>至少需要 2 位存在共享匹配关系的匹配者；或导入 shared_match_refs 字段。</p></div>}
          </section>
        </div>
      )}

      {subView === 'chromosomes' && (
        <div className="dna-stack">
          {importButtons}
          <section className="panel dna-panel">
            <div className="panel-heading">
              <div><h3>染色体浏览器</h3><p>按同一条染色体、同一参考基因组版本分泳道展示；跨版本坐标禁止直接比较。</p></div>
              <label className="dna-profile-field">染色体
                <select value={selectedChrom} onChange={(e) => setSelectedChrom(e.currentTarget.value)}>
                  {(chromosomes.length ? chromosomes : ['1']).map((c) => <option key={c} value={c}>{c}</option>)}
                </select>
              </label>
            </div>
            {chromSegments.length ? (
              <>
                {buildsForChrom.length > 1 && <div className="inline-warning"><Icon name="warning" size={15} />该染色体包含多个参考基因组版本（{buildsForChrom.join('、')}），已分泳道显示且不进行跨版本重叠比较。</div>}
                {buildsForChrom.map((build) => {
                  const lane = chromSegments.filter((s) => s.genomeBuild === build);
                  return (
                    <div className="chrom-lane" key={build}>
                      <div className="chrom-lane-head"><strong>染色体 {selectedChrom} · {build}</strong><span>{lane.length} 条片段</span></div>
                      <div className="chrom-browser" role="img" aria-label={`染色体 ${selectedChrom} ${build} 片段示意`}>
                        {lane.map((s, i) => {
                          const left = (s.startPosition / maxEnd) * 100;
                          const width = Math.max(0.6, ((s.endPosition - s.startPosition) / maxEnd) * 100);
                          const match = matches.find((m) => m.matchId === s.matchId);
                          return (
                            <div className="chrom-row" key={s.segmentId}>
                              <span className="chrom-match-label" title={s.matchId}>{match?.displayAlias || s.matchId}</span>
                              <div className="chrom-track"><span className={`chrom-bar chrom-bar-${i % 4}`} style={{ left: `${left}%`, width: `${width}%` }} title={`${s.startPosition.toLocaleString()}–${s.endPosition.toLocaleString()} · ${s.snpCount ?? '—'} SNP · ${s.phase || '相位未定'}`} /></div>
                              <span className="chrom-coords">{Math.round(s.startPosition / 1_000_000)}–{Math.round(s.endPosition / 1_000_000)} Mb</span>
                            </div>
                          );
                        })}
                      </div>
                    </div>
                  );
                })}
                {dna.triangulations.length > 0 && (
                  <div className="tri-list">
                    <h4>三角验证候选（同染色体同版本 ≥3 人重叠 ≥1 Mb）</h4>
                    {dna.triangulations.map((t) => (
                      <div className="tri-card" key={t.triangulationId}>
                        <strong>{t.triangulationId}</strong>
                        <span>染色体 {t.chromosome} · {t.genomeBuild} · {t.overlapStart.toLocaleString()}–{t.overlapEnd.toLocaleString()}（{(t.overlapBp / 1_000_000).toFixed(2)} Mb）</span>
                        <span className="chip-row">{t.participants.map((p) => <span className="member-chip" key={p}>{matches.find((m) => m.matchId === p)?.displayAlias || p}</span>)}</span>
                        <small>状态：{t.status} · 仅为候选观察，相位、家谱路径与共同祖先仍需人工审核。</small>
                      </div>
                    ))}
                  </div>
                )}
                <div className="table-wrap">
                  <table className="data-table">
                    <thead><tr><th>片段</th><th>匹配</th><th>位置</th><th>SNP</th><th>版本</th><th>相位</th><th>来源行</th></tr></thead>
                    <tbody>
                      {chromSegments.map((s) => (
                        <tr key={s.segmentId}><td>{s.segmentId}</td><td>{matches.find((m) => m.matchId === s.matchId)?.displayAlias || s.matchId}</td><td>{s.startPosition.toLocaleString()}–{s.endPosition.toLocaleString()}</td><td>{s.snpCount ?? '—'}</td><td>{s.genomeBuild}</td><td>{s.phase || '未定'}</td><td>{s.sourceRowRef}</td></tr>
                      ))}
                    </tbody>
                  </table>
                </div>
              </>
            ) : <div className="empty-state"><span className="empty-state-icon"><Icon name="map" size={24} /></span><h3>没有片段坐标</h3><p>导入包含 chromosome / start_position / end_position / genome_build 的片段表后，这里会绘制染色体条带。</p></div>}
          </section>
        </div>
      )}

      {(subView === 'y' || subView === 'mt') && (
        <div className="dna-stack">
          {importButtons}
          {(() => {
            const isY = subView === 'y';
            const summary = isY ? ySummary : mtSummary;
            const scope = lineageEvidenceScope(isY ? 'y_dna' : 'mt_dna', isY ? 'paternal_line' : 'paternal_line');
            return (
              <section className="panel dna-panel">
                <div className="panel-heading"><div><h3>{isY ? 'Y-DNA · 父系单倍群' : 'mtDNA · 母系单倍群'}</h3><p>{isY ? 'Y-DNA 只沿父系传递（父→子），不能用于支持母系关系。' : 'mtDNA 只沿母系传递（母→子女），不能支持父系关系。'}</p></div><span className="timeline-count">{summary.count} 条观察</span></div>
                {!isY && (
                  <div className="inline-warning"><Icon name="warning" size={15} />边界检查：mtDNA 对父系关系的支持判定为「{scope.supports ? '可支持' : '不可支持'}」（{scope.reason}）。mtDNA 不能支持父系关系。</div>
                )}
                {summary.haplogroups.length ? (
                  <div className="haplo-grid">
                    {summary.haplogroups.map((h) => (
                      <article className="haplo-card" key={h.haplogroup}>
                        <strong>{h.haplogroup}</strong>
                        <span>{h.count} 条观察</span>
                        <small>末端 SNP：{h.terminalSnps.join('、') || '未记录'} · 分辨率：{h.resolutions.join('、') || '未知'} · 平台：{h.providers.join('、')}</small>
                      </article>
                    ))}
                  </div>
                ) : <div className="empty-state"><span className="empty-state-icon"><Icon name={isY ? 'tree' : 'flag'} size={24} /></span><h3>尚无 {isY ? 'Y-DNA' : 'mtDNA'} 观察</h3><p>导入含 lineage_type 与 haplogroup 两列的单倍群表。</p></div>}
                <p className="disclaimer-line"><Icon name="info" size={14} />{summary.note}</p>
              </section>
            );
          })()}
        </div>
      )}

      {subView === 'ancestry' && (
        <div className="dna-stack">
          {importButtons}
          <section className="panel dna-panel">
            <div className="panel-heading"><div><h3>祖源分析</h3><p>诚实边界：当前数据层不导入或推算祖源成分（ethnicity）百分比。</p></div></div>
            <div className="honest-box">
              <Icon name="info" size={17} />
              <div>
                <strong>不显示虚构的祖源百分比</strong>
                <p>uRoot 0.0.8 的 DNA 数据层只处理匹配摘要、共享匹配、片段坐标与单倍群观察。没有导入祖源成分数据时，这里不会生成任何族群比例或迁徙推断。单倍群深层历史起源不等于你家族中某位具体祖先的身份。</p>
              </div>
            </div>
            <div className="haplo-grid">
              <article className="haplo-card"><strong>Y-DNA 父系</strong><span>{ySummary.count} 条观察</span><small>{ySummary.haplogroups.map((h) => h.haplogroup).join('、') || '尚未导入'}</small></article>
              <article className="haplo-card"><strong>mtDNA 母系</strong><span>{mtSummary.count} 条观察</span><small>{mtSummary.haplogroups.map((h) => h.haplogroup).join('、') || '尚未导入'}</small></article>
              <article className="haplo-card"><strong>常染色体匹配</strong><span>{matches.length} 位匹配</span><small>仅作共享 cM 粗略筛查，不等同祖源成分</small></article>
            </div>
          </section>
        </div>
      )}

      {subView === 'hypotheses' && (
        <div className="dna-stack">
          <section className="panel dna-panel">
            <div className="panel-heading">
              <div><h3>DNA 研究假设与报告</h3><p>本地确定性模拟（local_deterministic_simulation）；假说最高 possible/unresolved，人工复核 pending_review，不自动写入家谱。</p></div>
              <span className="timeline-count">{hypotheses.length} 条假设</span>
            </div>
            {!profile || !matches.length ? (
              <div className="empty-state"><span className="empty-state-icon"><Icon name="report" size={24} /></span><h3>尚无可分析的 DNA 数据</h3><p>先导入匹配摘要（可附片段与共享匹配），再生成候选假说。</p></div>
            ) : (
              <>
                <div className="hypothesis-actions">
                  <button className="button button-primary" type="button" onClick={() => { setShowReport(true); notify('已生成 DNA 研究报告草稿（local_deterministic_simulation）；需人工审核，不会写入正式家谱。'); }}><Icon name="refresh" size={16} />生成研究报告草稿</button>
                  <button className="button button-secondary" type="button" onClick={() => downloadText(`uroot-dna-report-${activeProfileId}.md`, reportMarkdown)}><Icon name="download" size={16} />下载 Markdown 报告</button>
                  <button className="button button-secondary" type="button" onClick={() => { navigator.clipboard?.writeText(reportMarkdown); notify('已复制报告文本到剪贴板。'); }}><Icon name="copy" size={16} />复制报告</button>
                </div>
                <div className="guard-banner"><Icon name="shield" size={15} />自动合并：不允许 · 修改正式家谱：不允许 · Proposed Patch：不生成（需人工审核后另行审批）</div>
                <div className="workflow-grid">
                  {(cycle?.workflow ?? []).map((s) => (
                    <div className="workflow-step" key={s.stage}><span className="workflow-stage">{s.stage}</span><StageBadge status={s.status} /></div>
                  ))}
                </div>
                <div className="hypothesis-list">
                  {hypotheses.map((h) => (
                    <article className="hypothesis-card" key={h.hypothesisId}>
                      <div className="hypothesis-top"><strong>{h.hypothesisId}</strong><GpsBadge status={h.gpsStatus} /><span className="stage-badge stage-pending">{h.humanReviewStatus}</span></div>
                      <div className="hypothesis-grid">
                        <div><span className="field-label">涉及人物（家谱轨待核验）</span><p>{h.peopleInvolved.length ? h.peopleInvolved.join('、') : '未关联人物'}</p></div>
                        <div><span className="field-label">DNA 引用</span><p>{h.dnaDataRefs.join('、')}</p></div>
                        <div><span className="field-label">匹配</span><p>{h.matches.map((m) => `${m.displayAlias || m.matchId}（${m.totalSharedCm} cM）`).join('；')}</p></div>
                        <div><span className="field-label">候选家谱路径</span><p>{h.candidateGenealogicalPaths.length ? h.candidateGenealogicalPaths.map((p) => `${p.personA}↔${p.personB}（${p.relation}）`).join('；') : '当前资料无可确认路径'}</p></div>
                        <div><span className="field-label">支持证据</span><p>{h.supportingEvidence.join('；')}</p></div>
                        <div><span className="field-label">反对/限制证据</span><p>{h.opposingEvidence.join('；') || '无'}</p></div>
                        <div><span className="field-label">缺失数据</span><p>{h.missingData.join('；') || '无'}</p></div>
                        <div><span className="field-label">历史来源</span><p>{h.historicalSources.length ? h.historicalSources.map((s) => s.title).join('；') : '尚未关联档案来源'}</p></div>
                      </div>
                      <details className="hypothesis-details"><summary>待解问题与推理方式</summary><ul>{h.unresolvedQuestions.map((q) => <li key={q}>{q}</li>)}</ul><p>推理方式：{h.reasoningMethod} · 模型：{h.aiModel} v{h.aiModelVersion} · 执行模式：{h.executionMode}</p></details>
                    </article>
                  ))}
                </div>
                {cycle && cycle.archiveResearchPlan.length > 0 && (
                  <div className="archive-plan">
                    <h4>档案研究计划（待人工执行）</h4>
                    {cycle.archiveResearchPlan.map((p) => (
                      <div className="archive-plan-item" key={p.taskId}>
                        <strong>{p.taskId}</strong><span>{p.objective}</span>
                        <small>建议来源：{p.suggestedSourceTypes.join('、')}；查询：{p.queries.join('；')}；注意：{p.caveats.join(' ')}</small>
                      </div>
                    ))}
                  </div>
                )}
                {(() => {
                  const conflicts = detectConflicts(atlas, dna);
                  return conflicts.length > 0 ? (
                    <div className="conflict-mini"><h4>冲突与待研究命题</h4>{conflicts.map((c) => <div key={c.id}><strong>{c.code}</strong> {c.title}</div>)}</div>
                  ) : null;
                })()}
                <div className="cloud-summary-box">
                  <h4>云端 AI 摘要预览（默认关闭）</h4>
                  {cloudOptIn ? (
                    <>
                      <p>已开启云端 AI 授权：仅可发送脱敏聚合摘要（不含匹配名称、外部 ID、片段坐标或原始基因型）。</p>
                      <pre className="code-block">{JSON.stringify(buildCloudAiSummary(dna, true), null, 2)}</pre>
                    </>
                  ) : (
                    <p>尚未开启云端 AI 授权：不会向任何云端模型发送 DNA 数据。<button className="text-button" type="button" onClick={onOpenSettings}>前往数据与隐私设置开启</button></p>
                  )}
                </div>
                {showReport && (
                  <div className="report-draft">
                    <div className="report-draft-head"><h4>DNA 研究报告草稿</h4><button className="text-button" type="button" onClick={() => setShowReport(false)}>收起</button></div>
                    <pre className="report-pre">{reportMarkdown}</pre>
                  </div>
                )}
              </>
            )}
          </section>
        </div>
      )}
    </section>
  );
}
