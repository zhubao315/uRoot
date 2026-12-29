---
title: "Prompt 08 验收报告 · 公开研究资料中心与工作台产品整合"
created: 2026-12-30
updated: 2026-12-30
status: release_acceptance
version: "0.1.0"
tags:
  - audit
  - prompt-08
  - acceptance
---

# Prompt 08 验收报告

> 定位：0.1.0 线 Prompt 08 的阶段五交付物。验收状态严格使用 `PASS / FAIL / PARTIAL / NOT IMPLEMENTED / NOT VERIFIED / BLOCKED BY LICENSE / BLOCKED BY SOURCE ACCESS`；所有统计来自真实文件复算，不构造虚假数字，不把「规划」写为「已实现」。

## 1. 版本与提交记录

| 阶段 | 本地 commit | 内容 |
|---|---|---|
| 基线 | `ca85bfb` | 0.0.8 已发布基线（远端 main `6209f2f0083d`，tag `v0.0.8`） |
| 一 | `e673989` | Prompt 08 实仓审计与实现计划 `00_PROMPT08_AUDIT_AND_PLAN.md` |
| 二 | `cd720db` | 静态搜索索引与真实统计生成器 + 5 项测试 + CI |
| 三 | `b6ecb4a` | 主站 Research Library（本地检索、筛选、详情、检索提示表） |
| 四 | `5d0e1d1` | 工作台跨模块资料查询入口 + 4 项前端测试 |
| 五 | `2cc40fb` | 版本归一 0.1.0、CHANGELOG/README、验收报告、发布 |

产品版本 `__version__ = "0.1.0"`、`DATA_HUB_VERSION = "0.1.0"`、`DNA_ENGINE_VERSION = "0.1.0"`、`brand/tokens.json`、`apps/family-atlas/package.json`、主站与文档一律归一；Vault `SCHEMA_VERSION` 保持 `"1.0"`；数据资产版本保持 `0.0.8`（与产品版本解耦，checksums 不变）。

## 2. 真实统计（由 `scripts/site-index-build` 复算）

| 指标 | 实值 |
|---|---|
| 索引可浏览条目 | 226（默认展示 220，隐藏 6 条虚构结构样本） |
| 登记来源 | 29 |
| 数据集清单 / 可公开再发布 | 5 / 2 |
| 专题索引 / 文献主题 / 专题集合 | 14 / 14 / 12 |
| 档案指南 / 参考文档 | 45 / 13 |
| 种子文献书目记录 | 6（CC0，仅书目事实，不含摘要全文） |
| 检索提示表条目 | 82（34 纪年 + 25 姓氏罗马字 + 23 历史地名） |
| 虚构结构样本 | 6 文件 / 6 条记录（单独标记，不计真实记录） |
| **已接入外部真实数据集记录** | **0（如实展示）** |

## 3. Prompt 08 逐项验收

| 目标 | 状态 | 依据 |
|---|---|---|
| 产品信息架构升级（不新建子品牌，沿用 R Lettermark 与 tokens） | PASS | 主站 `docs/research-center.html` 升级为 Research Library，`docs/index.html` 导航/入口对齐，单一品牌 |
| Research Library 与真实统计 | PASS | 6 项真实统计条由 `research-stats.json` 渲染，附 definitions 与 honesty_notes |
| 全局搜索（浏览器本地） | PASS | `docs/library.js` 载入静态索引本地过滤；简繁匹配、拼音候选、历史地名别名匹配透明标注；OR 语义避免同拼写多姓误合并 |
| 高级筛选与分类导航 | PASS | 分类/授权状态/核验状态/来源 ID 筛选 + 虚构样本开关 + 10 个分类 chips |
| 家谱/人物/姓氏/地点/迁徙/DNA/文献/档案分类浏览 | PARTIAL | 通过 14 专题、14 文献主题、12 集合、45 档案指南、82 检索提示表与 29 来源分类浏览；**真实外部数据集记录级页面须待授权接入（BLOCKED BY LICENSE / BLOCKED BY SOURCE ACCESS）** |
| 统一资源详情页 | PASS | 主站详情抽屉 + 工作台详情区，展示 source_id、dataset_id、reuse_class、授权/核验状态、匹配依据、候选身份/虚构警示与原始外链 |
| 工作台跨模块资料查询入口 | PASS | 全局搜索追加「公开资料」候选、历史档案中心内联查询面板、人物档案与证据核验中心「关联公开来源」入口；既有 9 项导航保留 |
| 静态搜索索引 | PASS | `docs/data/research-index.json`（226 条）与 `research-stats.json`，`scripts/site-index-build --check` 纳入 CI |
| 移动端/桌面端适配 | PASS | 主站 `library.css` 响应式（桌面双栏 / 移动单栏与抽屉）、导航汉堡菜单；工作台 `.pr-*` 响应式 |
| 权限与隐私边界检查 | PASS | 索引不含私有路径/在世者/原始基因型/凭据；外部资料须用户显式确认才记入会话参考清单，绝不自动写入 Vault；`privacy-audit-repo` PASS |
| README / CHANGELOG / 使用文档更新 | PASS | `README.md`、`README_EN.md`、`CHANGELOG.md`、`docs/RELEASE_CHECKLIST.md`、`spec/` 同步 0.1.0 |
| 真实外部数据集接入与记录级查询 | BLOCKED BY LICENSE / BLOCKED BY SOURCE ACCESS | 29 来源中 3 个待接入数据集为 `not_assumed` / `metadata_only` / `api_with_agreement`，需 API Key 与逐数据集授权；GitHub Pages 无后端与服务器 API Key |
| 真实 OCR/HTR 模型、外部在线查档、真实 AI Provider 网关 | NOT IMPLEMENTED / NOT VERIFIED | 标注 `Planned` / `待验证`，仅本地环境变量或用户主动授权连接器 |

## 4. 自动化验收

| 项 | 结果 |
|---|---|
| `pytest -q scripts/tests` | 146 passed（141 既有 + 5 `test_site_index.py`） |
| `npm run build`（typecheck + test + vite build） | PASS（46 tests：42 既有 + 4 `public-research.test.ts`） |
| `validate-repo` / `validate-vault` / `validate-archives` / `validate-prompts` | PASS（links_checked=807，0 errors） |
| `privacy-audit-repo` | PASS（denylist_terms=0） |
| `validate-research` / `validate-dna` | PASS（version=0.1.0，roles=8，schemas=4；DNA schemas=9，evals=12/12） |
| `data-registry-validate` / `data-audit` / `site-index-build --check` | PASS（sources=29，datasets=5，checksum_files=8，items=226，real_external_records=0） |
| `quality-report` | PASS（2 条 `living_status unknown` 为预期提示） |
| GitHub Actions `validate` / `pages` / `release` | 见第 5 节发布记录 |

## 5. 发布记录

| 项 | 实值 |
|---|---|
| 远端 main | `8e2d7d967cf8e0d440cbfdab5bbde27b94e8449a`（由 0.0.8 基线 `6209f2f0083d` 应用 41 个文件变更，Git Data API 按字节重建 commit；本地树对应 `2cc40fb`） |
| tag / Release | `v0.1.0` · `Kit version: 0.1.0` · `Overall status: PASS`（`https://github.com/zhubao315/uRoot/releases/tag/v0.1.0`） |
| GitHub Actions `validate` | PASS（含新增 `Verify static research index and honest statistics`：`site-index-build --check`） |
| GitHub Actions `uRoot Workbench CI` | PASS（typecheck + 46 tests + vite build） |
| GitHub Actions `Deploy Pages` | PASS（build + deploy） |
| GitHub Actions `release` | PASS（quality report + test suite + idempotent release） |
| Pages HTTP 验收 | 全 200：`/`（含 `0.1.0`）、`research-center.html`、`atlas/`、`data/research-index.json`（235782 B）、`data/research-stats.json`（2894 B）、`library.css`、`library.js` |
| Pages 真实统计核验 | `indexed_items=226`、`real_external_dataset_records=0`、`synthetic_fixture_records=6`（与本地生成器完全一致） |

发布方式：本地与远端 git 历史分叉且代理阻断 smart-HTTP CONNECT，使用 `D:/Zhu_Bao/_work/push_via_api.py 2cc40fb ca85bfb` 通过 Git Data REST API 逐文件按字节重建 commit 并更新 main；随后创建 `refs/tags/v0.1.0` 触发 release workflow。

## 6. 诚实边界与后续

- 真实 AI Provider 网关、外部在线查档与盲评、大规模性能基准、真实 OCR/HTR 模型接入与评测集均标注「待验证 / Planned」；本地执行标 `local_deterministic_simulation`。
- 外部资料与私人研究数据彻底分离；不编造人物、亲属关系、日期、地名、堂号、馆藏号、档号、引语或来源。
- **Prompt 09**（统一全局检索、知识关联与 AI 研究工作流）与 **Prompt 10**（生产级验收 13 份报告，状态枚举见本文件第 3 节）在本版发布后各自独立启动，形成独立提交记录与测试。
