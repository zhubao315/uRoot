---
title: "Prompt 10 · 迁徙、侨批与历史地理专项验收报告"
created: 2026-12-30
updated: 2026-12-30
status: production_acceptance
version: "0.1.0"
tags:
  - audit
  - prompt-10
  - acceptance
---

# Prompt 10 · 迁徙、侨批与历史地理专项验收报告

> 定位：0.1.0 线 Prompt 10 生产级验收报告之一。验收状态严格使用 `PASS / FAIL / PARTIAL / NOT IMPLEMENTED / NOT VERIFIED / BLOCKED BY LICENSE / BLOCKED BY SOURCE ACCESS`；所有统计来自真实文件复算与实跑命令，不构造虚假数字，不把「规划」写为「已实现」，不伪造外部在线查档或盲评成绩。

## 1. 资产与红线

- 8 个迁徙专题（MG01–MG08，`planned_index_only`）；`MigrationEvent` / `QiaopiCatalog` 模型。
- 固定红线：`map_line_drawn_without_source: false`、`recipient_kinship_inferred: false`、`original_amount_and_date_preserved: true`。
- 23 条历史地名三层映射全部 `requires_verification: true`，不自动改写族谱原文地名。

## 2. 逐项验收

| 目标 | 状态 | 依据 |
|---|---|---|
| 迁徙与侨批模型及红线字段 | PASS | `catalog.py` `migration_event_record()` / `qiaopi_record()` |
| 历史地名别名检索提示 | PASS | 23 条纳入 `hint_table`，`historical_place_alias` 匹配依据标注 |
| 地图线路必须来自真实记录或明确研究假设 | PASS | 无无来源线路；`map_line_drawn_without_source: false` |
| 真实迁徙数据集记录与侨批影像入库 | BLOCKED BY LICENSE | 需授权；真实外部记录 0 |
| 真实历史 GIS 底图与在线查档 | NOT VERIFIED | 遵守地图合规，离线静态，无在线核验 |

## 诚实边界

- 真实 AI Provider 网关、外部在线查档与盲评、大规模性能基准（如 10,000 人物 / 100,000 匹配）、真实 OCR/HTR 模型接入与评测集均标注 `NOT VERIFIED / NOT IMPLEMENTED`；本地执行标 `local_deterministic_simulation`。
- 公开资料与私人研究数据彻底分离；不编造人物、亲属关系、日期、地名、堂号、馆藏号、档号、引语或来源。
- 真实外部数据集记录数为 **0**（如实展示）；6 条纯虚构结构样本单独标记 `synthetic_not_real`，绝不与真实记录混算。
- DNA 匹配聚类连通分量统一标注「共享匹配关系群组」，Shared cM 区间为非唯一粗略筛查包络，不输出虚假亲属概率。
