---
title: "uRoot 1.0 · Prompt 05 验收报告（家谱目录版本数字化中心）"
created: 2026-12-30
updated: 2026-12-30
status: acceptance
version: "0.1.0"
tags:
  - roadmap
  - ancestry-platform
  - prompt-05
---

# 11 · Prompt 05 验收报告 · 家谱目录版本数字化中心（1.0）

> 定位：uRoot 1.0 阶段 B 第 3 组交付的验收记录。状态使用严格枚举 `PASS / FAIL / PARTIAL / NOT IMPLEMENTED / NOT VERIFIED / BLOCKED BY LICENSE / BLOCKED BY SOURCE ACCESS`。
> 验收依据：本仓库真实文件、实跑命令与测试输出。

## 1. 交付物清单

| 类别 | 文件 | 说明 |
|---|---|---|
| Schema | `schema/ancestry/jiapu-catalog.schema.json` | `JiapuCatalog`（1.0，draft 2020-12）；`catalog_ref` / `holding_institution` 必填、`living_person_excluded` 常量 `true`、`lineage_auto_completed` 常量 `false`、`concept_boundaries` 必填 |
| Schema | `schema/ancestry/jiapu-edition.schema.json` | `JiapuEdition`（1.0）；`digitization_status` / `rights_status` / `image_publication_allowed` 必填，`image_publication_allowed` 常量 `false` |
| Schema | `schema/ancestry/jiapu-volume.schema.json` | `JiapuVolume`（1.0）；`caveat` 常量 `"同姓≠同宗"`、`digitized_url` 仅 `rights_verified` 时允许（当前一律 `null`）、`evidence_fragment_ids` 必填 |
| 数据生成器 | `scripts/build_jiapu.py` | 单一数据源复算 10 条目录 + 10 条版本 + 10 条卷册 + 索引 |
| 数据 | `data/ancestry/jiapu/JIC-*.yml` | 10 条 `JiapuCatalog`（馆藏目录级，目录号「待核」） |
| 数据 | `data/ancestry/jiapu/JIE-*.yml` | 10 条 `JiapuEdition`（`digitization_status: metadata_only`、不发布谱页影像） |
| 数据 | `data/ancestry/jiapu/JIV-*.yml` | 10 条 `JiapuVolume`（卷册占位，`evidence_fragment_ids: []`） |
| 数据 | `data/ancestry/jiapu-index.yml` | 家谱索引（`total_jiapu_catalogs: 10`、`total_jiapu_editions: 10`、`total_jiapu_volumes: 10`） |
| 索引接入 | `scripts/uRoot/data_hub/site_index.py` | 新增 `jiapu` category；`counts` 新增 `jiapu_catalogs=10`、`jiapu_editions=10`、`jiapu_volumes=10`；`indexed_items 256→266`；`generated_from` / `definitions` / `honesty_notes` 同步更新 |
| 页面 | `docs/jiapu.html` | 家谱目录、版本与数字化静态页（三条概念边界、10 目录条目、10 版本占位、数据与权利说明） |
| 页面 | `docs/index.html#clans` | 增加「查看家谱目录与版本 →」链接到 `jiapu.html`（保持 CRLF） |
| 页面 | `docs/sitemap.xml` | 新增 `/jiapu.html` 路由 |
| 前端 | `docs/library.js` | `CATEGORY_LABELS` 新增 `jiapu: '家谱目录'` |
| 前端 | `apps/family-atlas/src/public-research.ts` | `CATEGORY_LABELS` 同步新增 `jiapu` |
| 测试 | `scripts/tests/test_prompt05_jiapu.py` | 6 项：10 目录/版本/卷册、锚定已存在姓氏与宗族、目录级与「待核」、不发布谱页影像、索引接入、schema 契约 |
| 测试同步 | `scripts/tests/test_site_index.py`、`test_prompt09_studies.py`、`test_prompt09_workflow.py`、`test_prompt09_entity_search.py`、`apps/family-atlas/src/public-research.test.ts` | 索引条目 256→266、公开节点 250→260、`Chan` 搜索命中 4→5（含 `JIC-CHEN`）同步更新 |

## 2. 验收矩阵（Prompt 05）

| 编号 | 验收项 | 状态 | 依据 |
|---|---|---|---|
| 05-1 | `JiapuCatalog` / `JiapuEdition` / `JiapuVolume` 三个公开实体 Schema | PASS | `schema/ancestry/` 三个 JSON Schema，draft 2020-12 |
| 05-2 | 强制 `rights_status` / `verification_status` / `entity_id` / `created_at` / `updated_at` | PASS | `test_jiapu_schemas_declare_required_fields_and_boundaries` |
| 05-3 | 首批 10 个家谱目录锚定 Prompt 03 的 `surname_id` 与 Prompt 04 的 `clan_id` | PASS | 每条 `JiapuCatalog` 的 `surname_id` / `clan_id` 均在对应目录存在 |
| 05-4 | 只登记馆藏目录级信息，目录号/索书号「待核」不编造 | PASS | `catalog_ref: 待核`、`holding_institution` 含「待核」、`catalog_note` 明示 |
| 05-5 | `digitization_status` / `rights_status` 必填，未核不写 `rights_verified` | PASS | 10/10 `JiapuEdition` 为 `metadata_only`，`rights_status=public_derived_reference` |
| 05-6 | 不发布谱页影像，除非 `rights_verified` | PASS | `image_publication_allowed=false`、`digitized_url=null`、`evidence_fragment_ids=[]` |
| 05-7 | 不含在世者姓名 / 活人族谱 | PASS | `living_person_excluded=true`；`privacy-audit-repo` PASS |
| 05-8 | 三条概念边界在内容页可见 | PASS | `docs/jiapu.html` `#boundaries` |
| 05-9 | 静态索引 `jiapu` category 接入 | PASS | `docs/data/research-index.json` items=266（jiapu=10）；`site-index-build --check` PASS |
| 05-10 | `real_external_dataset_records` 保持诚实为 0 | PASS | `docs/data/research-stats.json` = 0 |
| 05-11 | 既有关联边界保持（`SurnameProfile` 无 `clan_id`、`ClanRecord` 无家谱回指） | PASS | `test_jiapu_schemas_declare_required_fields_and_boundaries` |
| 05-12 | 既有测试不回归 | PASS | 见 §3 实跑记录 |

## 3. 实跑记录（2026-12-30）

| 检查 | 结果 |
|---|---|
| `scripts/site-index-build` / `--check` | PASS（items=266, sources=29, datasets=5, archive_guides=45, seed_literature=6, synthetic=6, real_external_records=0；jiapu=10, jiapu_editions=10, jiapu_volumes=10） |
| `scripts/validate-repo` | PASS（archives=45 prompts=21 links_checked=807 errors=0 warnings=2 既有 living_status WARN） |
| `scripts/validate-vault` / `validate-archives` / `validate-prompts` | PASS |
| `scripts/privacy-audit-repo` | PASS（scanned_files=809, denylist_terms=0） |
| `scripts/validate-research` / `validate-dna` / `data-registry-validate` / `data-audit` | PASS |
| `pytest test_prompt05_jiapu.py + test_site_index.py` | PASS（10 passed） |
| `pytest test_prompt09_entity_search.py + test_prompt09_studies.py + test_prompt09_workflow.py` | PASS（17 passed） |
| 前端 `tsc --noEmit` / `tsx --test`（46 tests）/ `vite build` | PASS（直接调用工具链；`npm run` 包装层在本机沙箱超时，非代码问题） |

## 4. 诚实边界与待验证

- **只登记目录级**：`JiapuCatalog` 仅含题名、藏所与目录号字段，且目录号与索书号核验前一律「待核」，不编造任何真实谱名、卷数、馆藏号或档号。
- **不发布谱页影像**：所有 `JiapuEdition.image_publication_allowed=false`、`JiapuVolume.digitized_url=null`、`evidence_fragment_ids=[]`；`rights_status` 不写 `rights_verified`。页码级证据须在取得授权并以 `EvidenceFragment`（含 `artifact_sha256`、`page_id`、`rights_status`、`review_status`）形式登记后才可建立，本组不伪造。
- **不含在世者**：不采集活人族谱，不含任何在世者姓名；`living_person_excluded=true`。
- **来源依据**：检索路径引用既有馆藏指南 `archives/chinese/mainland/02-jiapu.md`（先找目录与藏所，再谈卷次与内容），未实测登录、借阅、复制报价或各谱实际藏卷。
- **未验证**：具体馆藏目录号、版本年代与数字化范围尚未逐条核验（`desk_checked`）；外部在线查档与逐谱核证待 Prompt 02 真实数据接入。
- **未推送远端**：本次 commit 仅本地提交，未 push；待用户指示后统一推送。

## 5. 下一步

- Prompt 02：公开资料库与真实数据接入体系（依赖 03/04/05 的真实需求再拉数据，授权未知禁入 `data/public/`）。
