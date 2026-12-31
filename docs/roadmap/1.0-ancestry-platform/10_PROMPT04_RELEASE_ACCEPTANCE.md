---
title: "uRoot 1.0 · Prompt 04 验收报告（宗族支派堂号郡望字辈）"
created: 2026-12-30
updated: 2026-12-30
status: acceptance
version: "0.1.0"
tags:
  - roadmap
  - ancestry-platform
  - prompt-04
---

# 10 · Prompt 04 验收报告 · 宗族支派堂号郡望字辈（1.0）

> 定位：uRoot 1.0 阶段 B 第 2 组交付的验收记录。状态使用严格枚举 `PASS / FAIL / PARTIAL / NOT IMPLEMENTED / NOT VERIFIED / BLOCKED BY LICENSE / BLOCKED BY SOURCE ACCESS`。
> 验收依据：本仓库真实文件、实跑命令与测试输出。

## 1. 交付物清单

| 类别 | 文件 | 说明 |
|---|---|---|
| Schema | `schema/ancestry/clan-record.schema.json` | `ClanRecord`（1.0，draft 2020-12）；`living_person_excluded` 常量 `true`、`lineage_auto_completed` 常量 `false`、`concept_boundaries` 必填；`hall_name` / `prefecture` 为文化标签字段 |
| Schema | `schema/ancestry/clan-branch.schema.json` | `ClanBranch`（1.0）；`caveat` 常量 `"同姓≠同宗"`、`lineage_auto_completed` 常量 `false`、`ancestor_note` 必填 |
| 数据生成器 | `scripts/build_clans.py` | 单一数据源复算 10 条 ClanRecord + 10 条 ClanBranch + 索引 |
| 数据 | `data/ancestry/clans/CLAN-*.yml` | 10 条 `ClanRecord`（堂号/郡望文化标签） |
| 数据 | `data/ancestry/clans/CLAN-*.branches.yml` | 10 个 branches 包，共 10 条 `ClanBranch`（迁祖说明一律「待考」） |
| 数据 | `data/ancestry/clans-index.yml` | 宗族索引（`total_clan_records: 10`、`total_clan_branches: 10`） |
| 索引接入 | `scripts/uRoot/data_hub/site_index.py` | 新增 `clan` category；`counts` 新增 `clan_records=10`、`clan_branches=10`；`indexed_items 246→256`；`generated_from` / `definitions` / `honesty_notes` 同步更新 |
| 页面 | `docs/clans.html` | 宗族、支派与堂号郡望静态页（三条概念边界、10 宗族标签、10 支派待考、数据与权利说明） |
| 页面 | `docs/index.html#clans` | 增加「查看宗族与支派 →」链接到 `clans.html`（保持 CRLF） |
| 页面 | `docs/sitemap.xml` | 新增 `/clans.html` 路由 |
| 前端 | `docs/library.js` | `CATEGORY_LABELS` 新增 `clan: '宗族与支派'` |
| 前端 | `apps/family-atlas/src/public-research.ts` | `CATEGORY_LABELS` 同步新增 `clan` |
| 测试 | `scripts/tests/test_prompt04_clans.py` | 5 项：10 宗族 / 10 支派 / 锚定已存在姓氏 / 文化标签 / 强制 caveat / 索引接入 / schema 契约 |
| 测试同步 | `scripts/tests/test_site_index.py`、`test_prompt09_studies.py`、`test_prompt09_workflow.py`、`test_prompt09_entity_search.py`、`apps/family-atlas/src/public-research.test.ts` | 索引条目 246→256、公开节点 240→250、`Chan` 搜索命中 3→4（含 `CLAN-CHEN`）同步更新 |

## 2. 验收矩阵（Prompt 04）

| 编号 | 验收项 | 状态 | 依据 |
|---|---|---|---|
| 04-1 | `ClanRecord` / `ClanBranch` 两个公开实体 Schema | PASS | `schema/ancestry/` 两个 JSON Schema，draft 2020-12 |
| 04-2 | 强制 `rights_status` / `verification_status` / `entity_id` / `created_at` / `updated_at` | PASS | `test_clan_schemas_declare_required_fields_and_boundaries` |
| 04-3 | 首批 10 个宗族文化标签锚定 Prompt 03 的 `surname_id` | PASS | 每条 `ClanRecord` 的 `surname_id` 均在 `data/ancestry/surnames/` 存在 |
| 04-4 | 郡望 / 堂号标注为文化标签，非血缘事实 | PASS | `hall_name_is_cultural_label=true`、`prefecture_is_cultural_label=true`；文案明示「非血缘结论」 |
| 04-5 | 支派条目 `caveat: 同姓≠同宗`、迁祖说明待考 | PASS | 10/10 `ClanBranch`；`ancestor_note` 全含「待考」，`lineage_auto_completed=false` |
| 04-6 | 不含任何在世者姓名 / 活人族谱 | PASS | `living_person_excluded=true`；`test_clan_records_link_to_existing_surnames_and_are_cultural_labels` 扫描无 living 字段；`privacy-audit-repo` PASS |
| 04-7 | 三条概念边界在内容页可见 | PASS | `docs/clans.html` `#boundaries` |
| 04-8 | 静态索引 `clan` category 接入 | PASS | `docs/data/research-index.json` items=256（clan=10）；`site-index-build --check` PASS |
| 04-9 | `real_external_dataset_records` 保持诚实为 0 | PASS | `docs/data/research-stats.json` = 0 |
| 04-10 | 不改 `SurnameProfile` 回指宗族 | PASS | `SurnameProfile` 仍无 `clan_id`（Prompt 03 边界保持） |
| 04-11 | 既有测试不回归 | PASS | 见 §3 实跑记录 |

## 3. 实跑记录（2026-12-30）

| 检查 | 结果 |
|---|---|
| `scripts/site-index-build` / `--check` | PASS（items=256, sources=29, datasets=5, archive_guides=45, seed_literature=6, synthetic=6, real_external_records=0；clan=10, clan_branches=10） |
| `scripts/validate-repo` | PASS（archives=45 prompts=21 links_checked=807 errors=0 warnings=2 既有 living_status WARN） |
| `scripts/validate-vault` / `validate-archives` / `validate-prompts` | PASS |
| `scripts/privacy-audit-repo` | PASS（denylist_terms=0） |
| `scripts/validate-research` / `validate-dna` / `data-registry-validate` / `data-audit` | PASS |
| `pytest test_prompt04_clans.py + test_prompt03_surnames.py + test_site_index.py + test_brand_sync.py` | PASS（27 passed） |
| `pytest test_prompt09_entity_search.py + test_prompt09_studies.py + test_prompt09_workflow.py` | PASS（17 passed） |
| `pytest test_repo_archives_prompts.py + test_privacy.py` | PASS（8 passed） |
| 前端 `tsc --noEmit` / `tsx --test`（46 tests）/ `vite build` | PASS（直接调用工具链；`npm run` 包装层在本机沙箱超时，非代码问题） |

## 4. 诚实边界与待验证

- **文化标签不是血缘事实**：`hall_name`（堂号）与 `prefecture`（郡望）来自传统姓氏书与已出版族谱的通行**文化标签**，全部标注 `*_is_cultural_label=true`，不写作血缘事实、不构成血缘结论。
- **支派迁祖一律待考**：`ClanBranch.ancestor_note` 均为「迁祖名讳与迁入年代待考，不编造」，`zibei_sequence` 留空；不虚构迁祖名讳、生卒或世系。
- **不含在世者**：不采集活人族谱，不含任何现代宗族领袖/成员姓名；`living_person_excluded=true`。
- **字辈**：按传统做法留空（`zibei: []` + `zibei_note` 说明），待有公开出版来源时再录具体序列。
- **未验证**：文化标签未做外部在线逐条核证（`desk_checked`）；外部在线核验待 Prompt 02 真实数据接入。
- **未推送远端**：本次 commit 仅本地提交，未 push；待用户指示后统一推送。

## 5. 下一步

- Prompt 05：家谱目录版本数字化中心（`JiapuCatalog` / `JiapuEdition` / `JiapuVolume`），依赖 03/04 的 `surname_id` / `clan_id` 锚点。
