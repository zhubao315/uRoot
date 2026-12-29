---
title: "Prompt 09 实仓审计与实现计划 · 统一全局检索、知识关联与 AI 研究工作流"
created: 2026-12-30
updated: 2026-12-30
status: audit_approved_for_implementation
version_baseline: "0.1.0"
target_version: "0.1.0"
tags:
  - audit
  - prompt-09
  - entity-link
  - research-search
  - ai-workflow
---

# Prompt 09 实仓审计与实现计划

> 定位：本文件是 0.1.0 线 Prompt 09 的**阶段一交付物**，对应「先提交审计和实现计划，再按阶段改造」。审计基于 0.1.0 已发布基线（本地 `2bae1f2` / 发布树 `2cc40fb`，远端 main `1c5c57e5fcd2`，tag/Release `v0.1.0` `Kit version: 0.1.0`，CI 四项全 success）。所有统计均来自实仓读取，不构造虚假数字，不把「规划」写成「已实现」。

## 1. 审计范围与基线

| 项 | 实测值 |
|---|---|
| 产品版本 | `0.1.0`（`__version__`、`DATA_HUB_VERSION`、`DNA_ENGINE_VERSION`、`brand/tokens.json`、`package.json` 一致） |
| Vault `SCHEMA_VERSION` | `"1.0"`（与产品版本解耦，保持不变） |
| Python 模块 | `scripts/uRoot/` 55 个 `.py`；`scripts/tests/` 20 个测试模块 |
| 主站与文档 | `docs/` 97 文件；`docs/data/research-index.json` 226 条 / `research-stats.json` |
| 8 角色 YAML | `agents/roles/` 8 个（含 `genetic_capabilities`、`allowed_tools`、`forbidden_actions`） |
| 静态索引 | `scripts/uRoot/data_hub/site_index.py`（10 分类，`hint_table` 82 条检索提示） |
| 现有证据网络 | `scripts/uRoot/dna/evidence_network.py`（722 行，5 类 track：`genealogical` / `archive` / `genetic` / `ai_hypothesis` / `conflict`） |
| 现有编排器 | `scripts/uRoot/research/orchestrator.py`（680 行，T01–T08 主干 DAG，8 步） |
| 已有自动化测试 | 146 pytest passed + Atlas 46 tests |

## 2. 逐项能力三态审计（Prompt 09 目标 → 实仓现状）

| Prompt 09 目标 | 实仓现状 | 状态 |
|---|---|---|
| `ExternalResourceRef`（外部资源统一引用） | `data_hub/catalog.py` 的 `ResearchRecord` + `provenance_chain()` 已实现七层追溯链；`site_index.py` 的索引条目带 `source_id`、`dataset_id`、`reuse_class`、`authorization_status`、`verification_status`；但**尚无**面向「公开资料 ↔ 内部 Case/实体」的轻量统一引用类型 | **部分存在 → 本轮新建统一类型** |
| `ResearchEntityLink`（实体关联与消歧记录） | `dna/evidence_network.py` 的 `_node`/`_edge` 与 `detect_conflicts()` 已建图与冲突检测；`research/evidence.py` 有 `evaluate_claim`/`evaluate_relationship`/`build_independence_map`；但**尚无**跨来源实体消歧的独立结构（含 `match_features`、`contradictory_features`、`supporting_sources`、`missing_fields`、`alternative_candidates`、`reviewer_required`） | **部分存在 → 本轮新建** |
| `ResearchSearchService`（跨来源统一检索服务） | `site_index.py` 生成静态索引，`docs/library.js` 与 `apps/family-atlas/src/public-research.ts` 提供浏览器本地检索（简繁/拼音候选/历史地名/DOI）；但**尚无一体的** Python 侧跨来源检索服务（同时覆盖公开索引 + 本地 Case 记录 + 统一证据网络） | **部分存在 → 本轮新建** |
| 跨来源实体消歧 | `orchestrator.build_plan()` 的 T05 `identity_disambiguation`（身份消歧任务类型）；`evidence.py` 独立性并查集；无结构化多候选消歧档案 | **仅规划 / 任务位已存在 → 本轮落地结构** |
| 统一证据网络扩展 | `dna/evidence_network.py` 六轨（genealogical/archive/genetic/ai_hypothesis/conflict + claim）已覆盖家谱/档案/DNA/假说/冲突；**未纳入**公开资料中心 226 条索引与文献/迁徙专题的节点与边 | **部分存在 → 本轮扩展到公开资料轨** |
| 17 步 AI 研究工作流 | `orchestrator.build_plan()` 为 T01–T08 八步主干 DAG；8 角色、`build_plan`/`execute_ready_tasks`/`export_task_packages`/`ingest_external_result` 已就绪 | **仅 8 步 → 本轮扩展为 17 步编排** |
| 研究计划自动生成 | `build_plan()` 已按 objective 自动生成 T01–T08 DAG 与 `task-manifest.yaml`；尚无覆盖公开资料检索、跨来源消歧、证据网络整合的 17 步自动计划 | **部分存在 → 本轮扩展** |
| 5 个跨模块研究示例 | `e2e.py` / `eval_scenarios.py` 有 A/B/C 端到端纯虚构案例；`data/fixtures/synthetic/` 6 个结构样本；**尚无** 5 个明确的「家谱 + 迁徙 + DNA + 文献 + 公开资料」跨模块示例 | **仅规划 → 本轮新增 5 例** |
| 统一研究报告 | `research/report_writer.py`（763 行，实跑 pytest/Evals/E2E/probes/校验的 `reports/*.md`）、`dna/evidence_network.py:generate_evidence_report()`、`research/pdf_report.py`；**尚无**把公开资料引用、实体消歧、证据网络与 17 步工作流合一的统一研究报告 | **部分存在 → 本轮新增统一报告** |
| 隐私安全与测试 | `privacy-audit-repo`、`test_privacy.py`、`FORBIDDEN_TOKENS`、用户显式确认才记会话参考、不自动写 Vault；需扩展到新类型与新服务 | **已存在 → 本轮补测** |

## 3. 已存在 / 仅规划 / 受限 三态划分

| 能力 | 状态 | 依据与边界 |
|---|---|---|
| 静态索引 226 条、真实统计、简繁/拼音/地名/DOI 本地检索 | **已存在** | Prompt 08 已发布，`site-index-build --check` PASS，`real_external_dataset_records=0` |
| 8 角色、T01–T08 DAG、有界并发、外部任务包诚实回传、补丁审批备份回滚撤销 | **已存在** | `orchestrator.py`、`patch.py`、`roles.py`、`test_orchestrator_redteam.py` |
| GPS 五要素、来源独立性并查集、红队 9 字段、7 类 fatal 规则 | **已存在** | `evidence.py`、`redteam.py`、`constants.py` |
| DNA 六轨证据网络（`detect_conflicts`、关系证据详情、证据报告） | **已存在（限 DNA+家谱+档案）** | `dna/evidence_network.py` 722 行，未接公开资料轨 |
| `ExternalResourceRef` / `ResearchEntityLink` / `ResearchSearchService` 统一类型与服务 | **仅规划 → 本轮实现** | 三类型与服务层将作为 Prompt 09 核心增量 |
| 跨来源实体消歧档案、17 步自动计划、5 跨模块示例、统一研究报告 | **仅规划 → 本轮实现** | 扩展现有编排器与证据网络，不推翻既有 8 步主干 |
| 真实外部数据集记录（CBDB 人物、家谱目录、NARA 索引等） | **受限（未接入）** | `BLOCKED BY LICENSE / BLOCKED BY SOURCE ACCESS`；需 API Key 与逐数据集授权；无服务器密钥 |
| 真实 AI Provider 网关、在线查档、盲评、真 OCR/HTR 模型 | **受限 / Planned** | 仅本地环境变量或用户主动授权连接器；本地执行标 `local_deterministic_simulation` |
| 私人研究数据（`/oc/private-family-vault`、在世者、原始基因型） | **永久隔离** | 不进入任何公开索引、统一检索服务或证据网络公开轨 |

## 4. GitHub Pages 架构约束与隐私红线（设计红线）

1. **无后端数据库、无安全服务器 API Key**：统一检索服务以 Python 确定性服务 + 静态索引 JSON 双形态提供；浏览器侧仅本地检索，绝不内嵌密钥。
2. **公开资料与私人研究数据彻底分离**：`ExternalResourceRef` 只引用公开/已授权资源；私人 Case 实体只留在本地 Vault，统一证据网络不得把公开候选自动写成亲属关系。
3. **候选身份与消歧不升级**：`candidate_identity: true`、`reviewer_required: true`；缺字段、矛盾特征、替代候选必须显式列出，禁止自动合并或确认。
4. **不新建子品牌**：沿用单一品牌 uRoot 与 R Lettermark。
5. **真实统计口径不变**：`real_external_dataset_records=0`、`synthetic=6` 单独标记，5 个跨模块示例全部使用纯虚构结构样本，绝不冒充真实家谱/DNA/迁徙记录。

## 5. 核心数据结构设计（草案）

### 5.1 `ExternalResourceRef`
统一引用公开资料中心条目、Case 内证据或外部书目：`ref_id`、`source_id`、`dataset_id`、`category`、`uri`、`reuse_class`、`authorization_status`、`verification_status`、`candidate_identity`、`sha256`（可选）、`provenance_chain`。

### 5.2 `ResearchEntityLink` / 跨来源消歧档案
`link_id`、`entity_a`、`entity_b`、`link_type`、`candidate_identity`、`match_features`、`contradictory_features`、`supporting_sources`、`missing_fields`、`alternative_candidates`、`reviewer_required`、`confidence_label`（不输出虚假概率）。

### 5.3 `ResearchSearchService`
统一入口 `search(query, opts)`：并行检索静态索引（`site_index.py`）、Case 内部记录、统一证据网络节点；返回带 `match_basis`、`authorization_status`、`synthetic`、`candidate_identity` 的归一结果，沿用 Prompt 08 的 token 内 OR / token 间 AND 与简繁/拼音/地名/DOI 匹配。

## 6. 分阶段实现计划（Prompt 09 = 独立提交链）

| 阶段 | 交付物 | 验收 |
|---|---|---|
| 一（本文件） | `02_PROMPT09_AUDIT_AND_PLAN.md` | 三态划分、红线、数据结构草案齐全 |
| 二 | `scripts/uRoot/research/entity_link.py` + `external_ref.py` + `research_search.py`（含 `ExternalResourceRef`、`ResearchEntityLink`、`ResearchSearchService` 与消歧档案） | 纯确定性、无网络、私有路径/在世者/原始基因型过滤；新增 `test_prompt09_entity_search.py` |
| 三 | 扩展 `dna/evidence_network.py` 或新增 `research/unified_evidence_network.py` 纳入公开资料轨；`orchestrator.py` 扩展 17 步自动计划与研究计划生成器 | 不破坏既有 8 步主干与 146 pytest；17 步 DAG 无环、外部任务包诚实回传 |
| 四 | 5 个跨模块纯虚构研究示例 + 统一研究报告生成器（合并公开资料引用、消歧、证据网络、17 步工作流） | 示例全虚构标记、不升级结论；报告含诚实边界与真实统计 |
| 五 | 隐私安全补测、README/CHANGELOG/验收报告、`docs/roadmap/0.1.0-public-research-data/03_PROMPT09_RELEASE_ACCEPTANCE.md`；独立提交并全量验证 | pytest / Atlas build / 12 校验 / CI 全绿；Prompt 09 独立提交记录 |

## 7. 阶段执行纪律（用户明确要求）

- 每组独立执行、形成提交记录、运行测试后再进入下一组；**不把 01–10 一次性整体重构**。
- 本轮仅执行 **Prompt 09**；Prompt 10（生产级验收 13 份报告）在 Prompt 09 完成后独立启动。
- 每处统计与索引均可用脚本复算；权限与隐私边界检查贯穿每阶段。

## 8. 诚实边界声明

真实 AI Provider 网关、外部在线查档与盲评、大规模性能基准、真实 OCR/HTR 模型接入与评测集均标注「待验证 / Planned」；本地执行标 `local_deterministic_simulation`；不编造人物、亲属关系、日期、地名、堂号、馆藏号、档号、引语或来源；所有消歧结果保持 `candidate_identity` 与 `reviewer_required`，不输出虚假亲属概率。
