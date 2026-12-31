---
title: "uRoot 1.0 · 验收矩阵（ACCEPTANCE_MATRIX）"
created: 2026-12-30
updated: 2026-12-30
status: audit
version: "0.1.0"
tags:
  - audit
  - roadmap
  - ancestry-platform
---

# 08 · 验收矩阵（ACCEPTANCE_MATRIX）

> 定位：uRoot 1.0 路线图 Prompt 00 审计基线文档之一。为 Prompt 00–12 预置验收口径；状态一律使用严格枚举 `PASS / FAIL / PARTIAL / NOT IMPLEMENTED / NOT VERIFIED / BLOCKED BY LICENSE / BLOCKED BY SOURCE ACCESS`。
> 本文件不修改任何代码与数据。

## 1. Prompt 00 本组验收

| # | 验收项 | 状态 | 依据 |
|---|---|---|---|
| 00-1 | 9 份审计文档已产出 | PASS | `docs/roadmap/1.0-ancestry-platform/00`–`08` |
| 00-2 | 结论有仓库文件/代码依据 | PASS | 文档逐项标注文件路径 |
| 00-3 | 严格区分五类状态 | PASS | 全文使用枚举 |
| 00-4 | 未重复创建已有 Schema/模板 | PASS | 仅规划未建文件 |
| 00-5 | 未修改现有代码/数据 | PASS | 仅新增 `docs/roadmap/1.0-ancestry-platform/` |
| 00-6 | 未伪造真实数据 | PASS | `real_external_dataset_records = 0` 如实 |
| 00-7 | 给出排序执行计划 | PASS | `07_IMPLEMENTATION_PHASES.md` |

## 2. 全量验收矩阵（Prompt 00–12 预置）

| 组 | 验收项 | 目标状态 | 验证方式 |
|---|---|---|---|
| 01 | 首页六大导航 + 首屏文案 | 待实现 | `docs/index.html` 检查 + `test_brand_sync.py` |
| 01 | 品牌/导航/页脚与 research-center/工作台对齐 | 待实现 | `test_main_site_topbar_and_footer_parity` |
| 02 | 29 来源运营状态枚举 | 待实现 | `data-registry-validate` + `sources.yml` |
| 02 | 真实记录接入（如实现） | 待实现 | `research-stats.json` `real_external_dataset_records` |
| 03 | 首批 20 姓氏百科 | 待实现 | 数据文件 + 页面 + 测试 |
| 03 | `SurnameProfile`/`SurnameOriginClaim` schema | 待实现 | `schema/` 新增 + 校验 |
| 04 | 宗族支派堂号郡望字辈 | 待实现 | 数据文件 + schema |
| 05 | 家谱目录版本数字化 | 待实现 | `JiapuCatalog`/`Edition`/`Volume` |
| 06 | Y-DNA 树 Explorer | 待实现 | `YTreeNode`/`YTreeBranch` |
| 07 | 迁徙内容中心 | 待实现 | `MigrationEvent`/`HistoricalPlace` |
| 08 | 工作台融合 surnames/clans/jiapu | 待实现 | `apps/family-atlas` 构建 + 测试 |
| 09 | 祖源服务中心 | 待实现 | 服务页 + 流程 |
| 10 | 资料中心升级 | 待实现 | `research-center.html` + 索引 |
| 11 | SEO 与内容发现 | 待实现 | `sitemap.xml` / 结构化数据 |
| 12 | 数据质量/安全/生产验收 | 待实现 | 验收报告 + CI |

## 3. 既有基线验收（0.1.0，已 PASS，1.0 不得回归）

| 项 | 状态 | 依据 |
|---|---|---|
| `validate-repo` | PASS | `links_checked=807 errors=0` |
| `validate-vault` | PASS | fixtures 两库 |
| `validate-archives` | PASS | preserved=24 |
| `validate-prompts` | PASS | 21+21+4 |
| `privacy-audit-repo` | PASS | denylist_terms=0 |
| `validate-research` | PASS | roles=8 schemas=4 |
| `validate-dna` | PASS | schemas=9 evals=12/12 |
| `data-registry-validate` | PASS | 29 来源 |
| `data-audit` | PASS | checksums 8/8 |
| `site-index-build --check` | PASS | items=226 |
| pytest | PASS | 163 passed |
| 前端构建 | PASS | typecheck + 46 tests + vite build |

## 4. 诚实边界

- 本矩阵中「待实现」均表示 1.0 尚未开始，不得在报告中写成已通过。
- 既有基线状态基于 0.1.0 的 `16_PROMPT10_PRODUCTION_ACCEPTANCE_MATRIX.md` 与本次仓库实况，1.0 每组实施后需重跑全链校验防止回归。
- 不伪造外部在线查档、盲评、大规模性能或真机回归成绩。
- 公开资料与私人研究数据彻底分离；不编造人物、亲属关系、日期、地名、堂号、郡县、字辈、馆藏号、档号、引语或来源。
