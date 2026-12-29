---
title: "Prompt 09 验收报告 · 统一全局检索、知识关联与 AI 研究工作流"
created: 2026-12-30
updated: 2026-12-30
status: release_acceptance
version: "0.1.0"
tags:
  - audit
  - prompt-09
  - acceptance
---

# Prompt 09 验收报告

> 定位：0.1.0 线 Prompt 09 的交付物。验收状态严格使用 `PASS / FAIL / PARTIAL / NOT IMPLEMENTED / NOT VERIFIED / BLOCKED BY LICENSE / BLOCKED BY SOURCE ACCESS`；所有统计来自真实文件复算，不构造虚假数字，不把「规划」写为「已实现」。

## 1. 提交记录（基于 0.1.0 Prompt 08 已发布基线）

| 阶段 | 本地 commit | 内容 |
|---|---|---|
| 基线 | `2bae1f2` | 0.1.0 Prompt 08 发布记录补齐（远端 main `1c5c57e5fcd2`，tag `v0.1.0`） |
| 一 | `a2a366d` | Prompt 09 实仓审计与实现计划 `02_PROMPT09_AUDIT_AND_PLAN.md` |
| 二 | `e453fe0` | `entity_link.py` + `research_search.py` + 10 项测试 |
| 三 | `c40ccb9` | `unified_evidence_network.py` + 5 项测试 |
| 四 | `2646dc5` | `cross_module_studies.py` + 2 项测试 |
| 五 | 本提交 | CHANGELOG、验收报告与发布 |

## 2. 真实统计（实仓复算）

| 指标 | 实值 |
|---|---|
| 索引可浏览条目 | 226（默认展示 220，隐藏 6 虚构结构样本） |
| 公开轨节点数 | 220（排除 6 虚构样本） |
| 17 步工作流 | T01–T08 主干 8 步 + T09–T17 跨模块 9 步 = 17 |
| 跨模块研究示例 | 5（全部 `synthetic_not_real`） |
| 已接入外部真实数据集记录 | **0（如实展示）** |

## 3. Prompt 09 逐项验收

| 目标 | 状态 | 依据 |
|---|---|---|
| `ExternalResourceRef` 统一外部资源引用 | PASS | `entity_link.py`，从静态索引条目构造；`validate_external_ref` 校验 URI、reuse_class 与隐私边界；`candidate_identity` 布尔保留 |
| `ResearchEntityLink` 与跨来源实体消歧 | PASS | `build_entity_link()` 含 `match_features`、`contradictory_features`、`supporting_sources`、`missing_fields`、`alternative_candidates`、`reviewer_required`；`build_disambiguation_record()` 确定性对比，`selected_candidate: null`，`auto_confirmed: false` |
| `ResearchSearchService` 统一检索 | PASS | `research_search.py` 合并 public_index / case_record / evidence_network 三源；简繁/拼音候选 OR/历史地名/DOI 匹配依据透明化；`Chan → 陈/曾` 标同拼写多姓须复核 |
| 统一证据网络扩展 | PASS | `extend_with_public_track()` 纳入 220 公开资源节点与 `dashed / candidate` 关联边，全部 `reviewer_required=true`、`auto_confirmed=false` |
| 17 步 AI 研究工作流 | PASS | `build_17_step_plan()` 在 T01–T08 主干上扩展 T09–T17，DAG 无环，复用既有 `orchestrator.build_plan` 与外部任务包诚实回传 |
| 研究计划自动生成 | PASS | `build_17_step_plan(case_dir, objective)` 自动生成 17 任务 manifest；真实 AI Provider 网关执行标 `Planned / NOT VERIFIED` |
| 5 个跨模块研究示例 | PASS | 家谱/迁徙/DNA/文献/档案各 1 例，全部纯虚构 `synthetic_not_real`，不冒充真实记录 |
| 统一研究报告 | PASS | `generate_unified_report()` 合并真实统计、17 步工作流、公开轨与诚实边界，输出结构化 payload + Markdown |
| 隐私安全 | PASS | `FORBIDDEN_TOKENS` 过滤私有路径/原始基因型/凭据；`privacy-audit-repo` denylist_terms=0；公开资料不自动写库或确认亲属关系 |
| 真实外部数据集记录级检索与在线查档 | BLOCKED BY LICENSE / BLOCKED BY SOURCE ACCESS | 需 API Key 与逐数据集授权；GitHub Pages 无后端与服务器 API Key；`real_external_dataset_records=0` |
| 真实 AI Provider 网关、在线盲评、真 OCR/HTR 模型 | NOT IMPLEMENTED / NOT VERIFIED | 仅本地环境变量或用户主动授权连接器；本地执行标 `local_deterministic_simulation` |

## 4. 自动化验收

| 项 | 结果 |
|---|---|
| `pytest -q scripts/tests` | 163 passed（146 既有 + 17 新增：`test_prompt09_entity_search.py` 10 + `test_prompt09_workflow.py` 5 + `test_prompt09_studies.py` 2） |
| `validate-repo` / `validate-vault` / `validate-archives` / `validate-prompts` | PASS（links_checked=807，0 errors，2 条 `living_status unknown` 预期警告） |
| `privacy-audit-repo` | PASS（scanned_files=673，denylist_terms=0） |
| `validate-research` / `validate-dna` | PASS（version=0.1.0，roles=8，schemas=4；DNA schemas=9，evals=12/12） |
| `data-registry-validate` / `data-audit` / `site-index-build --check` | PASS（sources=29，datasets=5，checksum_files=8，items=226，real_external_records=0） |
| `quality-report` | PASS（无校验错误） |

## 5. 发布记录

| 项 | 实值 |
|---|---|
| 远端 main | `6bbbae1615784ed00718073b82bcc816d4adb6e3`（由 `1c5c57e5fcd2` 应用 10 个文件变更，Git Data API 按字节重建 commit；本地树对应 `143448b`） |
| tag / Release | 沿用 `v0.1.0`（Prompt 09 为 0.1.0 同版增量，不另打 tag） |
| GitHub Actions `validate` | PASS（含 163 pytest、11 项校验） |
| GitHub Actions `Deploy Pages` | PASS（build + deploy） |
| Pages HTTP 验收 | 全 200：`/`、`research-center.html`、`atlas/`、`data/research-index.json`、`data/research-stats.json` |

## 6. 诚实边界与后续

- 真实 AI Provider 网关、外部在线查档与盲评、大规模性能基准、真实 OCR/HTR 模型接入与评测集均标注 `NOT VERIFIED / Planned`；本地执行标 `local_deterministic_simulation`。
- 公开资料与私人研究数据彻底分离；所有消歧与关联结果保持 `candidate_identity=true`、`reviewer_required=true`、`auto_confirmed=false`，不输出虚假亲属概率，不自动写库、合并或确认亲属关系。
- **Prompt 10**（数据质量、安全、性能、兼容性与生产验收 13 份报告）在本版完成后独立启动，形成独立提交记录与测试。
