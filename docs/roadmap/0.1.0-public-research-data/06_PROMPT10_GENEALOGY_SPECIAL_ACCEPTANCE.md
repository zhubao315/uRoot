---
title: "Prompt 10 · 家谱与姓氏专项验收报告"
created: 2026-12-30
updated: 2026-12-30
status: production_acceptance
version: "0.1.0"
tags:
  - audit
  - prompt-10
  - acceptance
---

# Prompt 10 · 家谱与姓氏专项验收报告

> 定位：0.1.0 线 Prompt 10 生产级验收报告之一。验收状态严格使用 `PASS / FAIL / PARTIAL / NOT IMPLEMENTED / NOT VERIFIED / BLOCKED BY LICENSE / BLOCKED BY SOURCE ACCESS`；所有统计来自真实文件复算与实跑命令，不构造虚假数字，不把「规划」写为「已实现」，不伪造外部在线查档或盲评成绩。

## 1. 资产与红线

- 6 个中国谱牒专题（CG01–CG06，`planned_index_only`）；`JiapuCatalog` / `PersonAuthority` / `gazetteer_entry` 数据模型；raw/normalized 分离。
- 固定红线：`lineage_auto_completed: false`、`candidate_identity: true`、`original_overwritten: false`。
- 检索提示：25 组方言罗马字、23 条历史地名三层（原始/历史/现代），`requires_verification: true`。

## 2. 逐项验收

| 目标 | 状态 | 依据 |
|---|---|---|
| 家谱模型与七层追溯链 | PASS | `catalog.py` + `data-hub/research-record.schema.json` |
| 简繁/拼音候选/历史地名别名检索 | PASS | 同安縣 1、Chan 2（陈/曾 OR 并标须复核）、順治 1；匹配依据透明化 |
| 外部历史人物一律 Candidate Identity | PASS | 索引与实体关联均 `candidate_identity` 标注，不自动写库 |
| 真实家谱目录与人物记录级查询 | BLOCKED BY LICENSE | 需逐数据集授权；当前真实外部记录 0 |
| 真实在线谱牒查档与 OCR/HTR 转录 | NOT IMPLEMENTED | 无后端密钥；OCR 仅 mock/tesseract，PaddleOCR/HTR 标 Planned |

## 诚实边界

- 真实 AI Provider 网关、外部在线查档与盲评、大规模性能基准（如 10,000 人物 / 100,000 匹配）、真实 OCR/HTR 模型接入与评测集均标注 `NOT VERIFIED / NOT IMPLEMENTED`；本地执行标 `local_deterministic_simulation`。
- 公开资料与私人研究数据彻底分离；不编造人物、亲属关系、日期、地名、堂号、馆藏号、档号、引语或来源。
- 真实外部数据集记录数为 **0**（如实展示）；6 条纯虚构结构样本单独标记 `synthetic_not_real`，绝不与真实记录混算。
- DNA 匹配聚类连通分量统一标注「共享匹配关系群组」，Shared cM 区间为非唯一粗略筛查包络，不输出虚假亲属概率。
