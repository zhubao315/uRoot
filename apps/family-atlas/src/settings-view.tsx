import type { DNADataset } from './dna';
import { consentIsActive, DELETION_BOUNDARY, PROHIBITED_USES, RELATIONSHIP_DISCLAIMER } from './dna';
import type { DnaStoreMeta } from './dna-store';
import { Icon } from './icons';

export function SettingsView({ dna, dnaMeta, cloudOptIn, onCloudOptIn, onClearDna, onOpenWorkspaces, onOpenSaveDialog }: {
  dna: DNADataset;
  dnaMeta: DnaStoreMeta | null;
  cloudOptIn: boolean;
  onCloudOptIn: (value: boolean) => void;
  onClearDna: () => void;
  onOpenWorkspaces: () => void;
  onOpenSaveDialog: () => void;
}) {
  const activeConsents = dna.consents.filter((c) => consentIsActive(c));
  return (
    <div className="settings-stack">
      <section className="panel" aria-labelledby="settings-privacy-title">
        <div className="panel-heading">
          <div>
            <h3 id="settings-privacy-title">数据与隐私设置</h3>
            <p>默认本地优先：不上传家谱、档案或 DNA 数据；云端 AI 需显式授权，且只发送脱敏聚合摘要。</p>
          </div>
          <span className="timeline-count"><Icon name="lock" size={14} /> LOCAL FIRST</span>
        </div>
        <div className="settings-grid">
          <div className="setting-card">
            <div className="setting-card-head"><Icon name="shield" size={18} /><strong>本地处理</strong><span className="setting-state setting-state-ok">默认</span></div>
            <p>所有导入、解析、聚类、片段重叠与三角验证均在浏览器本地执行，标注为 <code>local_deterministic_simulation</code>。原始基因型文件（VCF/BAM/CRAM/FASTQ/FASTA/SAM/BED）被明确拒绝导入。</p>
          </div>
          <div className="setting-card">
            <div className="setting-card-head"><Icon name="lock" size={18} /><strong>DNA 本地加密</strong><span className={`setting-state ${dnaMeta ? 'setting-state-ok' : 'setting-state-muted'}`}>{dnaMeta ? '已加密保存' : '未写入本地库'}</span></div>
            <p>DNA 研究数据只有在设置加密口令后才会写入浏览器本地库（Web Crypto AES-GCM + PBKDF2，310,000 次迭代）；无口令不会落未加密 IndexedDB。</p>
            {dnaMeta && <small>本地加密记录：{dnaMeta.recordCount} 条 · 更新于 {dnaMeta.updatedAt.slice(0, 10)} · Schema {dnaMeta.schemaVersion}</small>}
          </div>
          <div className="setting-card">
            <div className="setting-card-head"><Icon name="external" size={18} /><strong>云端 AI 授权</strong><span className={`setting-state ${cloudOptIn ? 'setting-state-warn' : 'setting-state-ok'}`}>{cloudOptIn ? '已授权（opt-in）' : '未授权（默认关闭）'}</span></div>
            <p>开启后仅允许发送脱敏聚合摘要（测试类型、参考基因组版本、匹配数量、cM 分桶、候选关系标签、质量标记等），不含匹配名称、外部 ID、片段坐标或原始基因型。</p>
            <label className="save-consent"><input type="checkbox" checked={cloudOptIn} onChange={(e) => onCloudOptIn(e.currentTarget.checked)} /><span>我理解并显式授权仅发送脱敏聚合摘要到云端模型；可随时关闭。</span></label>
          </div>
          <div className="setting-card">
            <div className="setting-card-head"><Icon name="check" size={18} /><strong>知情授权记录</strong><span className="setting-state">{activeConsents.length} 条生效</span></div>
            {dna.consents.length ? (
              <ul className="consent-list">
                {dna.consents.map((c) => (
                  <li key={c.consentId}><strong>{c.consentId}</strong> · {c.subjectRef} · 状态 {c.status} · 用途 {c.purpose} · {consentIsActive(c) ? '生效中' : '已失效/撤回'}</li>
                ))}
              </ul>
            ) : <p>尚未登记 DNA 研究知情授权；导入 DNA 数据时建议在 DNA 工作区创建授权记录。</p>}
          </div>
        </div>
      </section>

      <section className="panel" aria-labelledby="settings-delete-title">
        <div className="panel-heading"><div><h3 id="settings-delete-title">数据控制与删除边界</h3><p>诚实说明可保证与不可保证的删除范围。</p></div></div>
        <div className="boundary-box">
          <Icon name="info" size={17} />
          <p>{DELETION_BOUNDARY}</p>
        </div>
        <div className="settings-actions">
          <button className="button button-secondary" type="button" onClick={onOpenWorkspaces}>管理研究项目与加密备份</button>
          <button className="button button-secondary" type="button" onClick={onOpenSaveDialog}>保存当前家谱资料</button>
          <button className="button button-danger" type="button" onClick={onClearDna}>删除本浏览器 DNA 加密副本</button>
        </div>
      </section>

      <section className="panel" aria-labelledby="settings-compliance-title">
        <div className="panel-heading"><div><h3 id="settings-compliance-title">用途限制与合规提醒</h3><p>DNA 研究只服务于生物学亲缘与寻根研究命题，不覆盖家谱、法律、收养、继亲或嗣承关系。</p></div></div>
        <div className="compliance-grid">
          <div className="compliance-card compliance-warn">
            <strong>禁止用途</strong>
            <p>不得用于：{PROHIBITED_USES.join('、')}。涉及在世亲属的敏感发现应私密保存、人工审核，不自动写入正式家谱。</p>
          </div>
          <div className="compliance-card">
            <strong>cM 解释边界</strong>
            <p>{RELATIONSHIP_DISCLAIMER}</p>
          </div>
          <div className="compliance-card">
            <strong>合规提醒</strong>
            <p>请自行评估适用法规，包括《中华人民共和国人类遗传资源管理条例实施细则》、个人信息保护法（PIPL）、欧盟 GDPR 及美国 GINA 的适用局限。本工具不构成法律或医学意见。</p>
          </div>
        </div>
      </section>
    </div>
  );
}
