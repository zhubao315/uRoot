import type { AtlasData } from './gedcom';
import type { DNADataset, QualityFlag } from './dna';
import { Icon, type IconName } from './icons';

type OverviewProps = {
  atlas: AtlasData;
  dna: DNADataset;
  workspaceCount: number;
  conflictsCount: number;
  qualityFlags: QualityFlag[];
  onNavigate: (view: string) => void;
  onImportGedcom: () => void;
  onImportVault: () => void;
  onOpenDnaImport: () => void;
  onLoadDemo: () => void;
  onCreateProject: () => void;
  onOpenDnaSub: (sub: string) => void;
};

function StatCard({ icon, label, value, detail, tone }: { icon: IconName; label: string; value: string | number; detail: string; tone?: string }) {
  return (
    <div className={`metric-card ${tone ?? ''}`}>
      <div className="metric-icon"><Icon name={icon} size={17} /></div>
      <div>
        <div className="metric-value">{typeof value === 'number' ? value.toLocaleString('zh-Hans') : value}</div>
        <div className="metric-label">{label}</div>
        <div className="metric-detail">{detail}</div>
      </div>
    </div>
  );
}

export function OverviewView(props: OverviewProps) {
  const { atlas, dna, workspaceCount, conflictsCount, qualityFlags } = props;
  const hasAtlas = atlas.people.length > 0 || atlas.families.length > 0 || atlas.sources.length > 0;
  const hasDna = dna.profiles.length > 0 || dna.matches.length > 0;
  const hasAnyData = hasAtlas || hasDna;
  const profiles = dna.profiles;
  const hypothesesReady = profiles.length > 0 && dna.matches.length > 0;

  if (!hasAnyData) {
    return (
      <section className="panel onboarding-panel" aria-labelledby="onboarding-title">
        <div className="onboarding-head">
          <span className="eyebrow"><span className="eyebrow-rule" />START HERE · 本地优先</span>
          <h2 id="onboarding-title">从一条真实证据开始，建立你的寻根研究空间</h2>
          <p>uRoot 不会自动载入任何虚构样例，也不会在无数据时显示虚构统计。请选择一种方式开始；所有资料默认只保存在此设备。</p>
        </div>
        <div className="onboarding-grid">
          <button className="onboarding-card" type="button" onClick={props.onCreateProject}>
            <span className="onboarding-icon"><Icon name="layers" size={22} /></span>
            <strong>创建研究项目</strong>
            <span>建立本地项目空间，可稍后导入资料并设置加密口令。</span>
          </button>
          <button className="onboarding-card" type="button" onClick={props.onImportGedcom}>
            <span className="onboarding-icon"><Icon name="upload" size={22} /></span>
            <strong>导入 GEDCOM</strong>
            <span>读取 UTF-8 GEDCOM 7.x/5.5 文件；只在本标签页内存中解析。</span>
          </button>
          <button className="onboarding-card" type="button" onClick={props.onImportVault}>
            <span className="onboarding-icon"><Icon name="book" size={22} /></span>
            <strong>导入 Vault</strong>
            <span>只读解析 uRoot Markdown Vault 的 frontmatter 与来源、迁徙、地点实体。</span>
          </button>
          <button className="onboarding-card" type="button" onClick={props.onOpenDnaImport}>
            <span className="onboarding-icon"><Icon name="dna" size={22} /></span>
            <strong>导入 DNA 匹配</strong>
            <span>仅接受用户授权导出的 CSV/TSV 摘要表；拒绝原始基因型文件。</span>
          </button>
          <button className="onboarding-card onboarding-demo" type="button" onClick={props.onLoadDemo}>
            <span className="onboarding-icon"><Icon name="eye" size={22} /></span>
            <strong>载入纯虚构演示</strong>
            <span>载入合成人物、关系与 DNA 演示数据，仅用于体验界面，不对应真实个人。</span>
          </button>
        </div>
        <div className="onboarding-foot">
          <Icon name="shield" size={15} />
          <span>本地优先 · 默认不上传云端 AI · DNA 数据必须加密后才写入浏览器本地库 · 不自动写入正式家谱</span>
        </div>
      </section>
    );
  }

  return (
    <div className="overview-stack">
      <section className="metrics" aria-label="研究总览统计">
        <StatCard icon="person" label="人物" value={atlas.people.length} detail={hasAtlas ? `${atlas.fileName}` : '尚未导入家谱'} />
        <StatCard icon="tree" label="家庭关系" value={atlas.families.length} detail="保留原始关系类型" />
        <StatCard icon="archive" label="档案来源" value={atlas.sources.length} detail="可回溯引用" />
        <StatCard icon="dna" label="DNA 匹配" value={dna.matches.length} detail={hasDna ? `${profiles.length} 个档案` : '尚未导入 DNA'} />
        <StatCard icon="layers" label="匹配聚类" value={dna.clusters.length} detail="共享匹配连通分量" />
        <StatCard icon="check" label="三角验证候选" value={dna.triangulations.length} detail="≥3 人同版本片段重叠" />
        <StatCard icon="flag" label="冲突/待研究命题" value={conflictsCount} detail="不自动改写家谱" tone={conflictsCount ? 'metric-warn' : ''} />
        <StatCard icon="layers" label="本地研究项目" value={workspaceCount} detail="IndexedDB 本地空间" />
      </section>

      <section className="panel overview-tracks" aria-labelledby="tracks-title">
        <div className="panel-heading">
          <div>
            <h3 id="tracks-title">四类证据轨道</h3>
            <p>家谱、档案、DNA 与 AI 分析相互关联，但从不混为一谈；DNA 只支持生物学亲缘研究命题。</p>
          </div>
          <span className="timeline-count">{hasAtlas ? '家谱轨已载入' : '家谱轨未载入'} · {hasDna ? 'DNA 轨已载入' : 'DNA 轨未载入'}</span>
        </div>
        <div className="track-grid">
          <button className="track-card" type="button" onClick={() => props.onNavigate('tree')}>
            <span className="track-badge track-genealogical">家谱轨</span>
            <strong>{atlas.people.length} 位人物 · {atlas.families.length} 个家庭</strong>
            <span>社会/法律/收养/继亲/嗣承关系记录；来源 {atlas.sources.length} 条。</span>
            <em>进入家族图谱 <Icon name="chevron" size={13} /></em>
          </button>
          <button className="track-card" type="button" onClick={() => props.onNavigate('sources')}>
            <span className="track-badge track-archive">档案轨</span>
            <strong>{atlas.sources.length} 条来源 · {atlas.migrations?.length ?? 0} 条迁徙</strong>
            <span>地方志、族谱、户籍与口述来源；缺失记录不等于反证。</span>
            <em>进入历史档案中心 <Icon name="chevron" size={13} /></em>
          </button>
          <button className="track-card" type="button" onClick={() => props.onNavigate('dna')}>
            <span className="track-badge track-genetic">DNA 轨</span>
            <strong>{dna.matches.length} 匹配 · {dna.segments.length} 片段 · {dna.haplogroups.length} 单倍群</strong>
            <span>共享 cM 只作粗略筛查；共享匹配聚类 ≠ 片段三角验证；跨参考基因组版本不比较。</span>
            <em>进入 DNA 亲缘研究 <Icon name="chevron" size={13} /></em>
          </button>
          <button className="track-card" type="button" onClick={() => props.onNavigate('evidence')}>
            <span className="track-badge track-ai">AI 分析轨</span>
            <strong>{hypothesesReady ? '可生成候选假说（待人工审核）' : '尚无可分析 DNA 数据'}</strong>
            <span>本地确定性模拟 local_deterministic_simulation；假说最高 possible/unresolved；不自动写入家谱。</span>
            <em>进入证据核验中心 <Icon name="chevron" size={13} /></em>
          </button>
        </div>
      </section>

      {qualityFlags.length > 0 && (
        <section className="panel overview-quality" aria-labelledby="quality-title">
          <div className="panel-heading">
            <div>
              <h3 id="quality-title">DNA 数据质量提示</h3>
              <p>确定性检查结果，仅作提示；不会静默修改原始导入记录。</p>
            </div>
            <button className="text-button" type="button" onClick={() => props.onOpenDnaSub('overview')}>查看 DNA 概览 <Icon name="chevron" size={13} /></button>
          </div>
          <ul className="flag-list">
            {qualityFlags.map((f) => (
              <li key={f.code} className={`flag-item flag-${f.severity}`}>
                <span className="flag-code">{f.code}</span>
                <span>{f.message}</span>
                {f.refs.length > 0 && <small>{f.refs.slice(0, 5).join('、')}</small>}
              </li>
            ))}
          </ul>
        </section>
      )}

      <section className="panel overview-quick" aria-labelledby="quick-title">
        <div className="panel-heading">
          <div>
            <h3 id="quick-title">下一步建议</h3>
            <p>基于当前已载入的真实数据给出操作入口；未载入的轨道不会显示虚构统计。</p>
          </div>
        </div>
        <div className="quick-grid">
          {hasAtlas && (
            <button className="quick-card" type="button" onClick={() => props.onNavigate('tree')}>
              <Icon name="tree" size={18} /><span><strong>核对家族图谱</strong><small>{atlas.people.length} 位人物待核验来源</small></span>
            </button>
          )}
          {!hasAtlas && (
            <button className="quick-card" type="button" onClick={props.onImportGedcom}>
              <Icon name="upload" size={18} /><span><strong>导入家谱资料</strong><small>GEDCOM 或 uRoot Vault</small></span>
            </button>
          )}
          {hasDna && (
            <button className="quick-card" type="button" onClick={() => props.onOpenDnaSub('hypotheses')}>
              <Icon name="report" size={18} /><span><strong>生成 DNA 研究假设</strong><small>本地确定性模拟，待人工审核</small></span>
            </button>
          )}
          {!hasDna && (
            <button className="quick-card" type="button" onClick={props.onOpenDnaImport}>
              <Icon name="dna" size={18} /><span><strong>导入 DNA 匹配摘要</strong><small>CSV / TSV，拒绝原始基因型</small></span>
            </button>
          )}
          {conflictsCount > 0 && (
            <button className="quick-card" type="button" onClick={() => props.onNavigate('evidence')}>
              <Icon name="warning" size={18} /><span><strong>查看 {conflictsCount} 条冲突/待研究命题</strong><small>证据核验中心</small></span>
            </button>
          )}
          <button className="quick-card" type="button" onClick={() => props.onNavigate('report')}>
            <Icon name="book" size={18} /><span><strong>查看家族研究报告</strong><small>仅由已导入资料生成</small></span>
          </button>
          <button className="quick-card" type="button" onClick={() => props.onNavigate('settings')}>
            <Icon name="shield" size={18} /><span><strong>数据与隐私设置</strong><small>加密备份 · 云端 AI 授权 · 删除边界</small></span>
          </button>
        </div>
      </section>
    </div>
  );
}
