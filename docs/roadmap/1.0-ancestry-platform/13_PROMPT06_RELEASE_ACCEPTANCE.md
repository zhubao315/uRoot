---
title: "uRoot 1.0 · Prompt 06 验收报告（Y-DNA 树 Explorer）"
created: 2026-12-30
updated: 2026-12-30
status: acceptance
version: "0.1.0"
tags:
  - roadmap
  - ancestry-platform
  - prompt-06
---

# 13 · Prompt 06 验收报告 · Y-DNA 树 Explorer（1.0）

> 定位：uRoot 1.0 阶段 B 第 5 组交付的验收记录。状态使用严格枚举 `PASS / FAIL / PARTIAL / NOT IMPLEMENTED / NOT VERIFIED / BLOCKED BY LICENSE / BLOCKED BY SOURCE ACCESS`。
> 验收依据：本仓库真实文件、实跑命令与测试输出。

## 1. 交付物清单

| 类别 | 文件 | 说明 |
|---|---|---|
| Schema | `schema/ancestry/y-tree-node.schema.json` | `YTreeNode`（1.0，draft 2020-12）；`haplogroup` / `parent_id` / `source_refs` / `evidence_level` 必填，`caveat` 常量 `"群体遗传≠个人家系"`、`candidate_identity` 常量 `false`、`lineage_auto_completed` 常量 `false`、`rights_status` 仅 `metadata_only \| public_derived_reference \| link_only` |
| Schema | `schema/ancestry/y-tree-branch.schema.json` | `YTreeBranch`（1.0）；`node_id` / `descendant_nodes` / `defining_markers_note` / `source_refs` / `caveat` 必填，同样强制 `caveat` 与 `candidate_identity=false` |
| 数据生成器 | `scripts/build_ytree.py` | 单一数据源复算 16 节点 + 16 分支 + 索引；`CAVEAT` / `RIGHTS` / `MARKER_NOTE` / `GEO_NOTE` 常量集中管理 |
| 数据 | `data/ancestry/ytree/YT-*.yml` | 16 个 `YTreeNode`（A / BT / B / CT / C / D / E / F / IJK / K / NO / N / O / P / Q / R 主干），`evidence_level=moderate_signal`、`rights_status=metadata_only` |
| 数据 | `data/ancestry/ytree/ytree.branches.yml` | 16 条 `YTreeBranch`，`defining_markers_note` 明确定义标记以 ISOGG 外链为准、禁止镜像，不转录或编造定义标记 |
| 数据 | `data/ancestry/ytree-index.yml` | Y 树索引（`total_nodes: 16`、`total_branches: 16`、`caveat: 群体遗传≠个人家系`、`external_reference: https://isogg.org/tree/`） |
| 索引接入 | `scripts/uRoot/data_hub/site_index.py` | 新增 `ytree` category；`counts` 新增 `ytree_nodes=16`、`ytree_branches=16`；`indexed_items 266→282`；`generated_from` / `definitions` / `honesty_notes` 同步更新 |
| 页面 | `docs/ytree.html` | Y-DNA 树 Explorer 静态页（hero 统计 16/16/0/0、四条边界含不镜像外部树、16 单倍群节点卡片、数据与权利说明、ISOGG 外链） |
| 页面 | `docs/index.html#y-dna` | 增加「打开 Y-DNA 树 Explorer →」链接到 `ytree.html`（保持 CRLF 537） |
| 页面 | `docs/sitemap.xml` | 新增 `/ytree.html` 路由 |
| 前端 | `docs/library.js` / `apps/family-atlas/src/public-research.ts` | `CATEGORY_LABELS` 同步新增 `ytree: 'Y-DNA 树'` |
| 测试 | `scripts/tests/test_prompt06_ytree.py` | 5 项：16 节点/16 分支、群体层级与无个人 DNA 字段、ISOGG marker defer、索引接入、schema 契约 |
| 测试同步 | `scripts/tests/test_site_index.py`、`test_prompt09_studies.py`、`test_prompt09_workflow.py`、`test_prompt04_clans.py`、`test_prompt05_jiapu.py`、`test_prompt02_source_operations.py`、`apps/family-atlas/src/public-research.test.ts` | 索引条目 266→282、公开节点 260→276；site_index 增 `ytree` 计数断言；前端 items 282 + `ytree` 标签 |

## 2. 验收矩阵（Prompt 06）

| 编号 | 验收项 | 状态 | 依据 |
|---|---|---|---|
| 06-1 | `YTreeNode` / `YTreeBranch` 两个公开实体 Schema | PASS | `schema/ancestry/` 两个 JSON Schema，draft 2020-12 |
| 06-2 | `caveat` 常量 `"群体遗传≠个人家系"`、`candidate_identity=false`、`lineage_auto_completed=false` | PASS | `test_ytree_schemas_declare_required_fields_and_boundaries` |
| 06-3 | 强制 `rights_status` / `verification_status` / `entity_id` / `source_refs` / `created_at` / `updated_at` | PASS | 同上；16 节点与 16 分支全量断言 |
| 06-4 | 首批 16 个主干单倍群节点 + 16 条分支，parent/descendant 引用闭合 | PASS | `test_first_batch_has_16_nodes_and_16_branches`、`test_nodes_are_population_level_with_caveat_and_no_personal_dna` |
| 06-5 | 仅群体遗传学层面，不含任何个人 DNA 结果或家系血缘结论 | PASS | 禁用字段 `profile_id` / `genotype` / `vcf` / `snp_call` / `terminal_snp` / `confidence` / `provider` 全量扫描通过；hero 统计 0/0 |
| 06-6 | 定义 SNP 标记以 ISOGG 外链为准，不镜像、不转录、不编造 | PASS | `defining_markers_note` 含「ISOGG」「禁止镜像」，`external_reference` 指向 `https://isogg.org/tree/` |
| 06-7 | 三条概念边界在内容页可见，并增加「群体遗传 ≠ 个人家系」与「不镜像外部树」 | PASS | `docs/ytree.html` `#boundaries`；节点 `concept_boundaries` 含三条边界 |
| 06-8 | 既有 DNA 层 schema 与姓氏/宗族回指不被改动 | PASS | `test_ytree_schemas_declare_required_fields_and_boundaries` 断言 `schema/dna/haplogroup.schema.json` 无 `caveat` 必填 |
| 06-9 | 静态索引 `ytree` category 接入 | PASS | `docs/data/research-index.json` items=282（ytree=16）；`site-index-build --check` PASS |
| 06-10 | `real_external_dataset_records` 保持诚实为 0 | PASS | `docs/data/research-stats.json` = 0 |
| 06-11 | 既有测试不回归 | PASS | 见 §3 实跑记录 |

## 3. 实跑记录（2026-12-30）

| 检查 | 结果 |
|---|---|
| `scripts/build_ytree.py` | PASS（wrote 16 nodes, 16 branches） |
| `scripts/site-index-build` / `--check` | PASS（items=282, sources=29, datasets=5, archive_guides=45, seed_literature=6, synthetic=6, real_external_records=0；ytree_nodes=16, ytree_branches=16） |
| `scripts/source-operations-report --check` | PASS（sources=29, desk_checked=29, ingested=0, real_external_records=0） |
| `scripts/validate-repo` | PASS（archives=45 prompts=21 links_checked=807 errors=0 warnings=2 既有 living_status WARN） |
| `scripts/validate-vault` / `validate-archives` / `validate-prompts` | PASS |
| `scripts/privacy-audit-repo` | PASS（scanned_files=837, denylist_terms=0） |
| `scripts/validate-research` / `validate-dna` / `data-registry-validate` / `data-audit` | PASS（validate-dna evals=12/12, scanned_files=926） |
| `pytest test_prompt06_ytree.py + test_site_index.py + test_prompt09_* + test_prompt04_clans.py + test_prompt05_jiapu.py + test_prompt02_source_operations.py` | PASS（31 passed；修正 1 处测试措辞断言「不镜像」→「禁止镜像」后） |
| 前端 `tsc --noEmit` / `tsx --test`（46 tests）/ `vite build` | PASS（直接调用工具链；`npm run` 包装层在本机沙箱超时，非代码问题） |

## 4. 诚实边界与待验证

- **仅群体遗传学参考**：16 个单倍群主干节点是群体层面的参考分类，不指向任何个人，也不构成任何家系血缘结论；`caveat` 固定为 `"群体遗传≠个人家系"`。
- **不展示个人 DNA 结果**：不采集、不存储、不展示任何个人基因型、终端 SNP、置信度或检测机构字段；个人 DNA 数据仍严格留在工作台本地加密层（opt-in），与本公开实体完全隔离。
- **不镜像外部树**：定义 SNP 标记与现行分类以 ISOGG Y-DNA Tree 外链为准，本库不转录、不镜像、不编造定义标记；`source_refs` 记 `ISOGG-Y-DNA` / `AADR` 仅作来源标注，未接入真实数据集。
- **三条概念边界**：同姓≠同宗、同宗说法≠已证血缘、史实确凿≠世系已证，在节点与页面同时可见。
- **未验证**：节点为 desk_checked 的概略主干参考，非对 ISOGG 现行树逐节点的实时核验；真实外部数据集记录仍为 0。
- **未推送远端**：本次 commit 仅本地提交，未 push；待用户指示后统一推送。

## 5. 下一步

- Prompt 07：祖源探索与迁徙内容中心（`MigrationEvent` / `HistoricalPlace`）。
