---
title: "uRoot 1.0 · Prompt 07 验收报告（迁徙与历史地名内容中心）"
created: 2026-12-30
updated: 2026-12-30
status: acceptance
version: "0.1.0"
tags:
  - roadmap
  - ancestry-platform
  - prompt-07
---

# 14 · Prompt 07 验收报告 · 迁徙与历史地名内容中心（1.0）

> 定位：uRoot 1.0 阶段 B 第 6 组交付的验收记录。状态使用严格枚举 `PASS / FAIL / PARTIAL / NOT IMPLEMENTED / NOT VERIFIED / BLOCKED BY LICENSE / BLOCKED BY SOURCE ACCESS`。
> 验收依据：本仓库真实文件、实跑命令与测试输出。

## 1. 交付物清单

| 类别 | 文件 | 说明 |
|---|---|---|
| Schema | `schema/ancestry/migration-event.schema.json` | `MigrationEvent`（1.0，draft 2020-12）；`era` / `from_place` / `to_place` / `cause_note` / `sources` / `evidence_level` 必填，`caveat` 常量「迁徙方向≠已证到达地」、`direction_only` 常量 `true`、`destination_confirmed` 常量 `false`、`ship_name` 与 `port_of_departure` 常量 `null`、`travel_companions` 空数组、`candidate_identity=false`、`lineage_auto_completed=false`、`living_person_excluded=true` |
| Schema | `schema/ancestry/historical-place.schema.json` | `HistoricalPlace`（1.0）；`historical_name` / `modern_name` / `historical_names` / `era_range` / `source_refs` 必填，`caveat` 常量「历史地名≠唯一现代区划」、`coordinates` 常量 `null`、`requires_verification` 常量 `true`、三条概念边界必填 |
| 数据生成器 | `scripts/build_migration.py` | 单一数据源严格一对一派生：10 `MigrationEvent` 来自 `data/ancestry/claims/SURN-*.yml` 既有 migration 说法；23 `HistoricalPlace` 来自 `data/places/historical-places.yml` 既有检索提示条目；不新增任何地名映射、沿革、坐标或事件细节 |
| 数据 | `data/ancestry/migration/MIG-*.yml` | 10 条方向性迁徙线索（陈 林 黄 王 李 张 刘 吴 杨 郭，锚定首批 10 姓 `SURN-*` 与其 `CLAIM-*-02`），`migration_type=unknown`、`date_precision=imprecise` |
| 数据 | `data/ancestry/places/HPL-*.yml` | 23 条历史地名参考实体（`coordinates: null`、`requires_verification: true`、年代口径待考） |
| 数据 | `data/ancestry/migration-index.yml`、`data/ancestry/places-index.yml` | 迁徙脉络与历史地名索引（10 / 23） |
| 索引接入 | `scripts/uRoot/data_hub/site_index.py` | 新增 `migration_event` / `historical_place` 两个 category；`counts` 新增 `migration_events=10`、`historical_places=23`；`indexed_items 282→315`；`generated_from` / `definitions` / `honesty_notes` 同步更新 |
| 页面 | `docs/migration.html` | 迁徙与历史地名中心静态页（hero 统计 10/23/0/0、四条边界、10 迁徙线索卡、23 历史地名卡、数据与权利说明） |
| 页面 | `docs/index.html#migration` | 增加「打开迁徙与历史地名中心 →」链接到 `migration.html`（保持 CRLF 538） |
| 页面 | `docs/sitemap.xml` | 新增 `/migration.html` 与 `/#migration` 路由 |
| 前端 | `docs/library.js`、`apps/family-atlas/src/public-research.ts` | `CATEGORY_LABELS` 新增 `migration_event: '迁徙脉络'`、`historical_place: '历史地名'` |
| 测试 | `scripts/tests/test_prompt07_migration.py` | 6 项：10 迁徙/23 地名、方向性且无编造细节、1:1 派生与 null 坐标、索引接入、schema 契约、静态页与导航 |
| 测试同步 | `scripts/tests/test_site_index.py`、`test_prompt09_studies.py`、`test_prompt09_workflow.py`、`test_prompt04_clans.py`、`test_prompt05_jiapu.py`、`test_prompt06_ytree.py`、`test_prompt02_source_operations.py`、`apps/family-atlas/src/public-research.test.ts` | 索引条目 282→315、公开节点 276→309、`同安縣` 命中 1→2（含 `HPL-TONGAN`）、新增两类计数断言与标签 |

## 2. 验收矩阵（Prompt 07）

| 编号 | 验收项 | 状态 | 依据 |
|---|---|---|---|
| 07-1 | `MigrationEvent` / `HistoricalPlace` 两个公开实体 Schema | PASS | `schema/ancestry/` 两个 JSON Schema，draft 2020-12 |
| 07-2 | `caveat` 常量「迁徙方向≠已证到达地」/「历史地名≠唯一现代区划」，三条概念边界必填 | PASS | `test_prompt07_schemas_declare_required_fields_and_boundaries` |
| 07-3 | 10 条迁徙脉络一对一派生自既有 `CLAIM-*-02` migration 说法，不编造日期/船名/港口/路线/同行人/原因 | PASS | `test_migration_events_are_direction_only_with_no_invented_details`；`claim_ref` 全量核验存在于既有 claims |
| 07-4 | 23 条历史地名一对一派生自 `data/places/historical-places.yml`，`coordinates=null`、不编造坐标/沿革 | PASS | `test_historical_places_are_1_to_1_derived_with_null_coordinates` |
| 07-5 | 不指向任何具体个人或家族，不采集在世者迁徙经历 | PASS | `candidate_identity=false`、`living_person_excluded=true`、`direction_only=true`、`destination_confirmed=false`；`privacy-audit-repo` PASS |
| 07-6 | 现代行政区划与历史地名并列时标注年代口径 | PASS | `era_range` 明示「年代口径待考」，`modern_names` 保留既有映射全量，`requires_verification=true` |
| 07-7 | 三条概念边界在内容页可见，并增加迁徙方向/历史地名两条专属边界 | PASS | `docs/migration.html` `#boundaries` |
| 07-8 | 既有 18 schema 与 Prompt 03–06 schema 不改结构 | PASS | 仅新增 `schema/ancestry/` 两个文件 |
| 07-9 | 静态索引 `migration_event` / `historical_place` category 接入 | PASS | `docs/data/research-index.json` items=315（10 + 23）；`site-index-build --check` PASS |
| 07-10 | `real_external_dataset_records` 保持诚实为 0 | PASS | `docs/data/research-stats.json` = 0 |
| 07-11 | 既有测试不回归 | PASS | 见 §3 实跑记录 |

## 3. 实跑记录（2026-12-30）

| 检查 | 结果 |
|---|---|
| `scripts/build_migration.py` | PASS（wrote 23 historical places, 10 migration events） |
| `scripts/site-index-build` / `--check` | PASS（items=315, sources=29, datasets=5, archive_guides=45, seed_literature=6, synthetic=6, real_external_records=0；migration_events=10, historical_places=23） |
| `scripts/source-operations-report --check` | PASS（sources=29, desk_checked=29, ingested=0, real_external_records=0） |
| `scripts/validate-repo` | PASS（archives=45 prompts=21 links_checked=807 errors=0 warnings=2 既有 living_status WARN） |
| `scripts/validate-vault` / `validate-archives` / `validate-prompts` | PASS |
| `scripts/privacy-audit-repo` | PASS（scanned_files=878, denylist_terms=0） |
| `scripts/validate-research` / `validate-dna` / `data-registry-validate` / `data-audit` | PASS（validate-dna evals=12/12, scanned_files=967） |
| `pytest`（p07 + site_index + p09 两组 + p02/03/04/05/06 + brand_sync） | PASS（54 passed；同步 `同安縣` 命中 1→2 断言） |
| 前端 `tsc --noEmit` / `tsx --test`（46 tests）/ `vite build` | PASS（同步 `同安縣` 命中 1→2 与两个 CATEGORY_LABELS 断言） |

## 4. 诚实边界与待验证

- **只记方向性线索**：`MigrationEvent` 一对一派生自既有姓氏 migration 源流说法，仅保留原文概略年代与泛称方向；`direction_only=true`、`destination_confirmed=false`、`migration_type=unknown`，不指向任何具体个人或家族，不写为确定到达地。
- **不编造事件细节**：`ship_name=null`、`port_of_departure=null`、`travel_companions=[]`；不编造具体日期、路线、船名、港口、同行人或迁徙原因，口述路线不作为文献证明。
- **不编造地名细节**：`HistoricalPlace` 一对一派生自 `data/places/historical-places.yml`，`coordinates=null`、`era_range` 标注年代口径待考、`requires_verification=true`；不新增任何地名映射、沿革或精确年代，不自动改写族谱原文地名。
- **三条概念边界**：同姓≠同宗、同宗说法≠已证血缘、史实确凿≠世系已证，在节点与页面同时可见。
- **未验证**：具体港口、船单、入境记录、侨批与逐条地名沿革尚未在线核验；真实外部迁徙数据集记录仍为 0；涉及在世者与难民/非法迁移经历须匿名化并人工复核，本组不采集。
- **未推送远端**：本次 commit 仅本地提交，未 push；待用户指示后统一推送。

## 5. 下一步

- Prompt 08：家族树与 Obsidian 融合（`surnames / clans / jiapu` 接入工作台）。
