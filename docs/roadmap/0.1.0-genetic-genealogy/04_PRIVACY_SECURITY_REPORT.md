# 隐私与安全报告（0.0.7）

> 详见 [spec/dna-privacy-and-security.md](../../../spec/dna-privacy-and-security.md) 与 [spec/dna-privacy-and-consent.md](../../../spec/dna-privacy-and-consent.md)。

## 已实现控制

| 控制 | 实现 | 验证 |
|---|---|---|
| 原始基因型文件拒绝 | 扩展名黑名单 + `rsID`/allele 行模式 + 仓库扫描 | `test_dna_research.py`、`validate-dna`、TS `dna.test.ts` |
| 直接标识符脱敏 | 邮箱/手机/身份证/SSN 正则脱敏 + 原始字段清洗 | 单测覆盖 |
| DNA 本地加密 | AES-256-GCM + PBKDF2-SHA256 310,000 迭代；无口令不落未加密 IndexedDB | Python + TS 测试 |
| 云端 AI 默认关闭 | 未 opt-in 抛 `PermissionError`；仅发送脱敏聚合摘要，正则二次检查 | 单测覆盖 |
| 禁止用途 | 医疗诊断、疾病风险、保险核保、就业筛查、执法取证 | `reject_prohibited_use()` 测试 |
| 知情授权与撤回 | `ConsentRecord` 状态/撤回/过期检查 | 单测覆盖 |
| 删除边界诚实说明 | `deletion_boundary_statement()` 列出可保证与不可保证项 | 单测覆盖 |
| 仓库 PII 审计 | 身份证、手机、SSN、邮箱、绝对路径、token 前缀 + 合成标记 | `privacy-audit-repo: PASS (denylist_terms=0)` |
| 在世者私有 | 在世者默认排除可分享 GEDCOM；敏感发现私密待审核 | `validate-vault`、`validate-repo` WARN 2 条为预期 |

## 威胁模型对应

- 检测平台原始文件意外入库 → 导入器与 CI 双重拒绝。
- 匹配别名含真实姓名/邮箱 → 导入时脱敏，建议化名；不进入公开 Pages。
- 浏览器被他人访问 → DNA 加密口令必需；家谱工作区可选加密。
- 云端模型泄漏 → 默认不发；opt-in 仅聚合统计且不含坐标/名称/ID。
- 删除不彻底 → `deletion_boundary_statement()` 明确无法删除检测平台、系统备份、浏览器历史与外部导出文件。

## 合规提醒（非法律意见）

《中华人民共和国人类遗传资源管理条例实施细则》（2026-11）、PIPL、GDPR、美国 GINA 的适用局限由使用者自行评估。工具不构成法律或医学意见。

## 待验证

- 真实第三方渗透测试 / 独立安全审计：**待验证**（未执行）。
- 加密口令内存残余、浏览器崩溃转储等侧信道：**待验证**。
