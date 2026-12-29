---
title: "Prompt 10 · DNA 与古 DNA 专项验收报告"
created: 2026-12-30
updated: 2026-12-30
status: production_acceptance
version: "0.1.0"
tags:
  - audit
  - prompt-10
  - acceptance
---

# Prompt 10 · DNA 与古 DNA 专项验收报告

> 定位：0.1.0 线 Prompt 10 生产级验收报告之一。验收状态严格使用 `PASS / FAIL / PARTIAL / NOT IMPLEMENTED / NOT VERIFIED / BLOCKED BY LICENSE / BLOCKED BY SOURCE ACCESS`；所有统计来自真实文件复算与实跑命令，不构造虚假数字，不把「规划」写为「已实现」，不伪造外部在线查档或盲评成绩。

## 1. 资产与整改

- DNA Research Data Layer：9 Schema + 9 模型 + CSV/TSV 导入 + 确定性 cM/聚类/片段重叠/三角验证 + AES-256-GCM 加密 + opt-in 脱敏摘要 + 12 DNA Evals。
- 文献库：14 统一主题 T01–T14、12 专题集合 C01–C12、6 篇 CC0 种子书目（仅书目事实，不含摘要全文）。
- 两项关键整改：`RELATIONSHIP_REFERENCE_VERSION = "uroot-internal-screening-envelope-v1"`（上游 Shared cM Project v4.0，2020-03，近 60,000 份提交，`unique: False`，无概率）；`CLUSTER_INTERPRETATION_LABEL = "共享匹配关系群组"`（连通分量 ≠ 单一共同祖先支系）。

## 2. 逐项验收

| 目标 | 状态 | 依据 |
|---|---|---|
| DNA Schema / 模型 / Evals | PASS | `validate-dna` PASS（schemas=9，evals=12/12） |
| 原始基因型文件拒绝导入 | PASS | 拒绝 VCF/BAM/CRAM/FASTQ/FASTA/SAM/BED，`test_privacy.py` / `test_dna_research.py` |
| 非唯一筛查包络与群组标签整改 | PASS | 无虚假亲属概率；统一「共享匹配关系群组」 |
| 古 DNA 样本绑定原始研究 DOI | PASS | `aadr-sample-reference-catalog.json` 零样本行，无虚构样本 |
| 禁止由群体遗传结果推导现代个人/姓氏/宗族祖先身份 | PASS | 架构红线生效：群体统计不能证明个人身份，绝不输出此类结论（合规防护，非功能缺失） |
| 真实外部 DNA 数据集_records 与在线数据库查询 | BLOCKED BY LICENSE | 需授权；真实外部记录 0 |

## 诚实边界

- 真实 AI Provider 网关、外部在线查档与盲评、大规模性能基准（如 10,000 人物 / 100,000 匹配）、真实 OCR/HTR 模型接入与评测集均标注 `NOT VERIFIED / NOT IMPLEMENTED`；本地执行标 `local_deterministic_simulation`。
- 公开资料与私人研究数据彻底分离；不编造人物、亲属关系、日期、地名、堂号、馆藏号、档号、引语或来源。
- 真实外部数据集记录数为 **0**（如实展示）；6 条纯虚构结构样本单独标记 `synthetic_not_real`，绝不与真实记录混算。
- DNA 匹配聚类连通分量统一标注「共享匹配关系群组」，Shared cM 区间为非唯一粗略筛查包络，不输出虚假亲属概率。
