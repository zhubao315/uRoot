---
title: "Prompt 10 · 数据质量检查报告"
created: 2026-12-30
updated: 2026-12-30
status: production_acceptance
version: "0.1.0"
tags:
  - audit
  - prompt-10
  - acceptance
---

# Prompt 10 · 数据质量检查报告

> 定位：0.1.0 线 Prompt 10 生产级验收报告之一。验收状态严格使用 `PASS / FAIL / PARTIAL / NOT IMPLEMENTED / NOT VERIFIED / BLOCKED BY LICENSE / BLOCKED BY SOURCE ACCESS`；所有统计来自真实文件复算与实跑命令，不构造虚假数字，不把「规划」写为「已实现」，不伪造外部在线查档或盲评成绩。

## 1. 真实统计（由 `scripts/site-index-build` 复算）

- Source Registry：`29`；Dataset Manifest：`5`（可公开再发布 `2`）。
- 专题索引：`14`；档案指南：`45`；参考文档：`13`。
- 种子文献书目：`6`；校验覆盖：`8` 文件 SHA-256。
- 检索提示表：`82`（34 纪年 + 25 姓氏罗马字 + 23 历史地名）。
- 虚构结构样本：`6`（单独标记）；**真实外部数据集记录：`0`**。

## 2. 逐项验收

| 目标 | 状态 | 依据 |
|---|---|---|
| checksums 全部匹配 | PASS | `verify_checksums()` ok=True，checked=8 |
| 公开目录守卫：`data/public/` 每文件有 `public_allowed` Manifest 支撑 | PASS | `data-audit` PASS |
| `classify_operations()` 只收紧、不放大 reuse_class 权利 | PASS | A–I 许可分级强制，`data-registry-validate` PASS |
| 虚构样本逐文件带 `synthetic / fictional / 虚构` 标记 | PASS | `data/fixtures/synthetic/` 7 文件全部含标记，索引中 `synthetic_not_real` |
| 统计 JSON 含 `generated_from` / `definitions` / `honesty_notes` | PASS | `research-stats.json` 可复算，不把提示表/虚构样本计为真实记录 |
| 真实外部数据集记录入库与逐条质量核验 | BLOCKED BY LICENSE | 需逐数据集授权与 API Key；无服务器密钥；当前真实记录 0 |

## 诚实边界

- 真实 AI Provider 网关、外部在线查档与盲评、大规模性能基准（如 10,000 人物 / 100,000 匹配）、真实 OCR/HTR 模型接入与评测集均标注 `NOT VERIFIED / NOT IMPLEMENTED`；本地执行标 `local_deterministic_simulation`。
- 公开资料与私人研究数据彻底分离；不编造人物、亲属关系、日期、地名、堂号、馆藏号、档号、引语或来源。
- 真实外部数据集记录数为 **0**（如实展示）；6 条纯虚构结构样本单独标记 `synthetic_not_real`，绝不与真实记录混算。
- DNA 匹配聚类连通分量统一标注「共享匹配关系群组」，Shared cM 区间为非唯一粗略筛查包络，不输出虚假亲属概率。
