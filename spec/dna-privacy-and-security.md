# uRoot DNA 隐私与安全文档（0.0.7 起）

> 面向研究者与维护者。默认本地优先、默认不上传云端 AI、DNA 必须加密、知情授权、可查看/导出/删除、删除边界诚实说明。

## 1. 数据分级

| 级别 | 示例 | 处理 |
|---|---|---|
| 禁止入库 | VCF / BAM / CRAM / FASTQ / FASTA / SAM / BED、rsID/allele 行 | 导入器与仓库审计双重拒绝，永不进入 Vault 或公开 Pages |
| 敏感摘要 | 匹配别名、外部 ID、片段坐标、单倍群 | 仅本地加密保存；直接标识符自动脱敏；不进入公开 Pages |
| 可聚合摘要 | 匹配数、cM 分桶、候选关系标签、质量标记 | 仅显式 opt-in 后发往云端 AI；正则二次检查禁止原始基因型键 |
| 公开材料 | `fixtures/dna/` 纯虚构样例 | 必须含 `synthetic fictional 虚构` 标记与 `fictional: true` |

## 2. 加密实现

- Python `DNAVaultStore.encrypt_bytes/decrypt_bytes`：`cryptography` AES-256-GCM + PBKDF2-SHA256，默认 310,000 次迭代（拒绝 <100,000），16 字节 salt、12 字节 nonce，信封 `uroot-dna-local-encrypted`；缺依赖明确报错。
- 工作台 `dna-store.ts` 复用 `crypto.ts`（Web Crypto AES-GCM + PBKDF2，`KDF_ITERATIONS=310_000`，`.uroot` 信封），无口令不落未加密 IndexedDB。
- 口令仅存于内存，不明文保存；遗忘无法恢复。

## 3. 云端 AI 边界

`build_cloud_ai_summary(dna_data, user_opt_in=...)`：
- 未 opt-in 抛 `PermissionError`；
- 含原始基因型键（`RAW_FORBIDDEN_CLOUD_KEYS`）抛 `ValueError`；
- 只复制聚合统计白名单字段（profile_id、test_type、provider、genome_build、match_count、cluster_count、segment_count、top_cm_bucket、candidate_relationship_labels、hypothesis_ids、claim_ids、consent_status、data_quality_summary、fields_sent、receiver、purpose、withdraw_instructions）；
- 输出再经正则二次检查；`reject_prohibited_use()` 拒绝医疗/疾病/保险/执法用途；`consent_is_active()` 检查状态、撤回与过期。

## 4. 同意与删除

- 知情授权记录含 `scope`、`purpose`、`granted_at`、`expires_at`、`status`、`withdrawn_at`。
- 删除边界（`deletion_boundary_statement`）：只能删除本浏览器由本应用保存的 DNA 研究数据与本地加密副本；无法删除检测平台、操作系统备份、浏览器历史记录或已导出的外部文件。**如实说明，不承诺不可能的删除**。
- 在世亲属的敏感发现应私密保存、人工审核，不自动写入正式家谱或公开导出。

## 5. 合规提醒

- 中国《人类遗传资源管理条例实施细则》（2026-11）、《个人信息保护法》（PIPL）、欧盟 GDPR、美国 GINA（不覆盖人寿/伤残/长期护理保险）等限制，视所在法域与用途而定。
- 禁止用途：医疗诊断、疾病风险预测、健康筛查、保险核保、就业筛查、执法取证。
- 本工具不构成法律或医学意见；使用者须自行取得合法授权并评估合规义务。

## 6. 仓库与运行时审计

- `scripts/uRoot/privacy.py::audit_repo`：扫描 PII（身份证、手机、SSN、邮箱、绝对用户路径、token 前缀）与 `fixtures/` 合成标记。
- `scripts/validate-dna`：扫描原始基因型文件扩展名与行模式。
- `scripts/privacy-audit-repo`：CI 必过项。
- 自动化测试覆盖脱敏、同意、云端摘要、拒绝用途与删除边界，见 [reports/dna-research-test.md](../reports/dna-research-test.md)。
