---
title: "uRoot 1.0 · Prompt 03 验收报告（中国姓氏百科）"
created: 2026-12-30
updated: 2026-12-30
status: acceptance
version: "0.1.0"
tags:
  - roadmap
  - ancestry-platform
  - prompt-03
---

# 09 · Prompt 03 验收报告 · 中国姓氏百科（1.0）

> 定位：uRoot 1.0 阶段 B 第 1 组交付的验收记录。状态使用严格枚举 `PASS / FAIL / PARTIAL / NOT IMPLEMENTED / NOT VERIFIED / BLOCKED BY LICENSE / BLOCKED BY SOURCE ACCESS`。
> 验收依据：本仓库真实文件、实跑命令与测试输出。

## 1. 交付物清单

| 类别 | 文件 | 说明 |
|---|---|---|
| Schema | `schema/ancestry/surname-profile.schema.json` | `SurnameProfile`（1.0，draft 2020-12），含 `rights_status` / `verification_status` / `candidate_identity=false` / `lineage_auto_completed=false` / `concept_boundaries`，**无 `clan_id` 外键** |
| Schema | `schema/ancestry/surname-origin-claim.schema.json` | `SurnameOriginClaim`（1.0），`caveat` 常量 `"同姓≠同宗"`，`evidence_level` 枚举 `strong_signal / moderate_signal / speculative` |
| 数据生成器 | `scripts/build_surnames.py` | 由单一数据源生成 20 姓氏 profile + claims + 索引，可复算 |
| 数据 | `data/ancestry/surnames/SURN-*.yml` | 20 条 `SurnameProfile`（首批 20 个常见姓氏） |
| 数据 | `data/ancestry/claims/SURN-*.yml` | 20 个 claims 包，共 60 条 `SurnameOriginClaim`（每姓氏 3 条：origin / migration / genealogy_school） |
| 数据 | `data/ancestry/surnames-index.yml` | 姓氏索引清单（`total_profiles: 20`、`total_claims: 60`、三条概念边界） |
| 索引接入 | `scripts/uRoot/data_hub/site_index.py` | 新增 `surname` category；`counts` 新增 `surname_profiles=20`、`surname_origin_claims=60`；`generated_from` / `definitions` / `honesty_notes` 同步更新 |
| 页面 | `docs/surnames.html` | 中国姓氏百科静态页（三条概念边界、20 姓氏列表、数据与权利说明、共享品牌/导航/页脚） |
| 页面 | `docs/index.html#surnames` | 区块从「内容建设中」升级为「已上线」，链接到 `surnames.html`（保持 CRLF） |
| 页面 | `docs/sitemap.xml` | 新增 `/surnames.html` 路由 |
| 前端 | `docs/library.js` | `CATEGORY_LABELS` 新增 `surname: '姓氏百科'` |
| 前端 | `apps/family-atlas/src/public-research.ts` | `CATEGORY_LABELS` 同步新增 `surname` |
| 测试 | `scripts/tests/test_prompt03_surnames.py` | 6 项：20 姓氏 / 60 说法 / schema 字段 / 强制 caveat / 索引接入 / schema 契约 |
| 测试 | `scripts/tests/test_site_index.py` | 新增 `surname_profiles` / `surname_origin_claims` / `indexed_by_category["surname"]` 断言 |
| 测试同步 | `scripts/tests/test_prompt09_studies.py`、`test_prompt09_workflow.py`、`test_prompt09_entity_search.py`、`apps/family-atlas/src/public-research.test.ts` | 索引条目数 226→246、公开节点 220→240、`Chan` 搜索命中 2→3 同步更新 |

## 2. 验收矩阵（Prompt 03）

| 编号 | 验收项 | 状态 | 依据 |
|---|---|---|---|
| 03-1 | `SurnameProfile` / `SurnameOriginClaim` 两个公开实体 Schema | PASS | `schema/ancestry/` 两个 JSON Schema，draft 2020-12 |
| 03-2 | 强制字段 `rights_status` / `verification_status` / `entity_id` / `source_refs`（claim） | PASS | `test_schemas_declare_required_public_entity_fields` |
| 03-3 | 首批 20 个常见姓氏 | PASS | `data/ancestry/surnames/*.yml` 共 20 个，`SURN-XU3`（许）/ `SURN-XU2`（徐）冲突已区分 |
| 03-4 | 源流说法全部带 `caveat: 同姓≠同宗` | PASS | `test_origin_claims_carry_mandatory_caveat_and_bounded_evidence`（60/60） |
| 03-5 | `SurnameProfile` 无 `clan_id` 外键 | PASS | schema 与数据均无 `clan_id`；`test_first_batch_has_20_surnames_and_60_claims` |
| 03-6 | `evidence_level` 最高 `strong_signal`，不提升为血缘结论 | PASS | 60 条全为 `moderate_signal`（origin/migration）或 `speculative`（genealogy_school） |
| 03-7 | 三条概念边界在内容页可见 | PASS | `docs/surnames.html` `#boundaries`；`docs/index.html#surnames` |
| 03-8 | 静态索引 `surname` category 接入 | PASS | `docs/data/research-index.json` items=246（surname=20）；`site-index-build --check` PASS |
| 03-9 | `real_external_dataset_records` 保持诚实为 0 | PASS | `docs/data/research-stats.json` = 0 |
| 03-10 | 无虚构人物 / 家系 / 馆藏号 | PASS | 数据仅含源流说法与检索线索，无人物表；`privacy-audit-repo` PASS |
| 03-11 | 公开资料与私人 Vault 分离 | PASS | 公开实体不写 Vault；`candidate_identity=false`；`lineage_auto_completed=false` |
| 03-12 | 既有测试不回归 | PASS | 见 §3 实跑记录 |

## 3. 实跑记录（2026-12-30）

| 检查 | 结果 |
|---|---|
| `scripts/site-index-build` | PASS（items=246, sources=29, datasets=5, topics=14, archive_guides=45, seed_literature=6, synthetic=6, real_external_records=0） |
| `scripts/site-index-build --check` | PASS（items=246） |
| `scripts/validate-repo` | PASS（archives=45 prompts=21 links_checked=807 errors=0 warnings=2 既有 living_status WARN） |
| `scripts/validate-vault` | PASS |
| `scripts/validate-archives` | PASS（preserved=24 new=21 total=45） |
| `scripts/validate-prompts` | PASS（numbered_prompts=21 review_cards=21 user_templates=4） |
| `scripts/privacy-audit-repo` | PASS（scanned_files=744 denylist_terms=0） |
| `scripts/validate-research` | PASS（version=0.1.0, roles=8, schemas=4） |
| `scripts/validate-dna` | PASS（schemas=9, evals=12/12） |
| `scripts/data-registry-validate` | PASS（version=0.1.0, sources=29, datasets=5） |
| `scripts/data-audit` | PASS（sources=29, datasets=5, checksum_files=8） |
| `pytest scripts/tests/test_prompt03_surnames.py + test_site_index.py + test_prompt09_*.py + test_brand_sync.py` | PASS（29 passed） |
| `pytest scripts/tests/test_prompt09_entity_search.py + test_calendar_names_places.py + test_data_hub.py + test_evidence_ledger.py` | PASS（43 passed） |
| `apps/family-atlas` `npm run build` | PASS（typecheck + 46 tests + vite build） |

## 4. 诚实边界与待验证

- **源流说法的性质**：60 条 `SurnameOriginClaim` 均为「传统姓氏书 / 谱牒源流说法」，`verification_status: desk_checked`（案头核对），**不是**经原始谱页或一手文献逐条核证的结果；`evidence_level` 最高为 `moderate_signal`，`genealogy_school` 为 `speculative`。未做外部在线核验（待 Prompt 02 真实数据接入后升级）。
- **方言罗马字**：复用 `data/names/dialect-romanizations.yml` 既有提示，仅作检索线索，同拼写多姓须复核；未新增未经核验的拼法。
- **无真实谱系/馆藏**：本组不包含任何具体家族世系、堂号出处、馆藏号、谱页影像或 DNA 数据；宗族 / 家谱 / Y 树为后续 Prompt 04–07。
- **未推送远端**：本次 commit 仅本地提交，未 push；待用户指示后统一推送。
- 产品版本仍为 `0.1.0`；本组新增 schema 版本号为 `1.0`，与产品版本解耦。数据资产 `data/registry/*.yml` 的 `version` 仍为 `0.0.8`（按规划由 Prompt 02 定）。

## 5. 下一步

- Prompt 04：宗族支派堂号郡望字辈（`ClanRecord` / `ClanBranch`），依赖本组 `surname_id` 锚点。
