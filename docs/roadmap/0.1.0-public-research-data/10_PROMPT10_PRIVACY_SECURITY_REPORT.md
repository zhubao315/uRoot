---
title: "Prompt 10 · 隐私安全报告"
created: 2026-12-30
updated: 2026-12-30
status: production_acceptance
version: "0.1.0"
tags:
  - audit
  - prompt-10
  - acceptance
---

# Prompt 10 · 隐私安全报告

> 定位：0.1.0 线 Prompt 10 生产级验收报告之一。验收状态严格使用 `PASS / FAIL / PARTIAL / NOT IMPLEMENTED / NOT VERIFIED / BLOCKED BY LICENSE / BLOCKED BY SOURCE ACCESS`；所有统计来自真实文件复算与实跑命令，不构造虚假数字，不把「规划」写为「已实现」，不伪造外部在线查档或盲评成绩。

## 1. 实跑结果

- `privacy-audit-repo`：**PASS**，scanned_files=674，skipped_preserved=24，denylist_terms=0，无 PII 模式或缺失虚构标记。
- 静态索引 `docs/data/research-index.json`（235,782 B）：不含私有路径、在世者、原始基因型或凭据。
- 前端 `FORBIDDEN_TOKENS` 与 Python `entity_link.FORBIDDEN_TOKENS` 一致过滤 `private-family-vault / .vcf / .bam / .cram / .fastq / api_key= / sk-` 等。

## 2. 逐项验收

| 目标 | 状态 | 依据 |
|---|---|---|
| 仓库 PII 与虚构标记审计 | PASS | `privacy-audit-repo` denylist_terms=0 |
| 原始 VCF/BAM/CRAM/FASTQ/FASTA/SAM/BED 永不入库 | PASS | DNA 导入拒绝 + 索引/引用过滤 |
| 在世者资料、身份号码、住址、受限档案影像隔离 | PASS | 公开索引无此类字段；私人研究数据彻底分离 |
| 无服务器 API Key / 凭据进入 JS/HTML/Git/Pages | PASS | 密钥仅本地环境变量或用户主动授权连接器 |
| 外部资料须显式确认才记会话参考，不自动写 Vault | PASS | 工作台 `confirmPublicReference` + Prompt 09 `auto_confirmed=false` |
| 真实生产环境渗透测试 / 第三方安全审计 | NOT VERIFIED | 纯静态站点，未执行外部渗透测试 |

## 诚实边界

- 真实 AI Provider 网关、外部在线查档与盲评、大规模性能基准（如 10,000 人物 / 100,000 匹配）、真实 OCR/HTR 模型接入与评测集均标注 `NOT VERIFIED / NOT IMPLEMENTED`；本地执行标 `local_deterministic_simulation`。
- 公开资料与私人研究数据彻底分离；不编造人物、亲属关系、日期、地名、堂号、馆藏号、档号、引语或来源。
- 真实外部数据集记录数为 **0**（如实展示）；6 条纯虚构结构样本单独标记 `synthetic_not_real`，绝不与真实记录混算。
- DNA 匹配聚类连通分量统一标注「共享匹配关系群组」，Shared cM 区间为非唯一粗略筛查包络，不输出虚假亲属概率。
