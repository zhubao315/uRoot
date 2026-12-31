---
title: "uRoot 1.0 · 内容资产清单（CONTENT_ASSET_INVENTORY）"
created: 2026-12-30
updated: 2026-12-30
status: audit
version: "0.1.0"
tags:
  - audit
  - roadmap
  - ancestry-platform
---

# 01 · 内容资产清单（CONTENT_ASSET_INVENTORY）

> 定位：uRoot 1.0 路线图 Prompt 00 审计基线文档之一。清单以仓库实际文件逐类复算；每一项标注**是否已实现 / 部分实现 / 规划中 / 未验证 / 授权受限**。
> 本文件不修改任何代码与数据。

## 1. 公开数据资产总览（`data/` 37 文件）

| 资产 | 路径 | 实值 | 状态 |
|---|---|---|---|
| 来源注册表 | `data/registry/sources.yml` | 29 来源 | 已实现（desk_checked） |
| 许可分级 | `data/registry/licenses.yml` | A–I 九级 | 已实现 |
| 更新策略 | `data/registry/update-policy.yml` | 13 类策略 | 已实现 |
| 数据集目录 | `data/catalog/datasets.yml` | 5 Manifest | 已实现（3 未检索） |
| 专题索引 | `data/catalog/topics/` | 14 专题（CG01–06 / MG01–08） | 已实现（`planned_index_only`） |
| 校验和 | `data/manifests/checksums.json` | 8 文件 | 已实现 |
| 数据集锁 | `data/manifests/dataset-lock.json` | 5 数据集（2 public_allowed） | 已实现 |
| 纯虚构样本 | `data/fixtures/synthetic/` | 6 文件 / 6 记录 | 已实现（`synthetic_not_real`） |
| 年号表 | `data/calendar/era-years.yml` | 34 条（14→34） | 已实现 |
| 罗马字表 | `data/names/dialect-romanizations.yml` | 25 组（21→25） | 已实现 |
| 历史地名 | `data/places/historical-places.yml` | 23 条（17→23） | 已实现 |
| 派生地名 | `data/derived/normalized-places.yml` | 已实现 | 已实现 |
| 共享 cM 参考 | `data/derived/shared-cm-reference.json` | `uroot-internal-screening-envelope-v1` | 已实现（非概率） |
| 古 DNA 参考 | `data/derived/aadr-sample-reference-catalog.json` | 元数据参考 | 已实现（metadata_only） |
| 种子书目 | `data/public/literature-seeds.json` | 6 条 CC0 书目事实 | 已实现 |
| 文献索引 | `docs/data/research-index.json` | 226 条 | 已实现 |

## 2. 来源注册表结构（29 来源实测）

**reuse_class 分布**（= authorization_status）：

| 等级 | 数量 | source_id |
|---|---|---|
| `open_redistributable` | 6 | GEONAMES、WIKIDATA、AADR、OPENALEX、UROOT-DERIVED-RESEARCH、UROOT-SYNTHETIC |
| `open_metadata_only` | 14 | CBDB、HK-PRO、LOC-CHRONICLING-AMERICA、NLB-NAS-SG、OPEN-ARCHIVES、CHGIS、TGAZ、IGSR-1000G、SHARED-CM-PROJECT、CROSSREF、PUBMED、EUROPEPMC、PMC-OAI、DATACITE |
| `api_with_agreement` | 2 | SHL-OPEN-DATA、NARA-CATALOG |
| `link_only` | 6 | NLC-ANCIENT-BOOKS、TAIWAN-MEMORY、ARCHIVES-NZ、NAA-AU、LAC-CA、ISOGG-Y-DNA |
| `permission_required` | 1 | CADAL-QIAOPI |

**authentication**：`none` 25、`api_key` 2、`institution_login` 1、`username` 1。
**privacy_class**：`public_or_unknown` 14、`mixed_personal` 9、`historical_public` 2、`anonymized_research` 2、`aggregated_research` 1、`synthetic_no_pii` 1。
**license**：`not_assumed` 21、`CC0` 5、`CC BY` 2、`CC BY-NC-SA` 1。

**resource_type 覆盖**（去重计）：`passenger_list` 4、`immigration` 3、`literature_metadata` 3、`person_authority` 2、`local_gazetteer` 2、`epigraphy` 2、`historical_gazetteer` 2、`open_access_full_text` 2、`genealogy_catalog` 1、`surname` 1、`historical_place` 1、`era` 1、`institution` 1、`taboo_chars` 1、`kinship` 1、`social_relations` 1、`official_postings` 1、`bibliography` 1、`jiapu` 1、`rare_book` 1、`qiaopi` 1、`family_letter` 1、`ancient_book` 1、`household_document` 1、`deed` 1、`photograph` 1、`archive_catalog` 1、`migration` 1、`trade` 1、`land` 1、`exclusion_act` 1、`court_record` 1、`digital_object` 1、`historical_newspaper` 1、`ocr_batch` 1、`page_image` 1、`newspaper` 1、`archive_record` 1、`oral_history` 1、`map` 1、`government_record` 1、`head_tax` 1、`railway_worker` 1、`civil_registration` 1、`structured_genealogy` 1、`administrative_boundary` 1、`place_name` 1、`alias` 1、`administrative_hierarchy` 1、`person` 1、`place` 1、`event` 1、`authority_id` 1、`population_genetics` 1、`reference_panel` 1、`ancient_dna_metadata` 1、`genotype_dataset` 1、`shared_cm_reference` 1、`haplogroup_reference` 1、`citation_graph` 1、`doi_metadata` 1、`dataset_metadata` 1、`doi` 1、`bibliography_facts` 1、`derived_reference` 1、`synthetic_fixture` 1。

## 3. 已接入的记录级数据（诚实计数）

| 项 | 值 | 说明 |
|---|---|---|
| `real_external_dataset_records` | **0** | 尚无任何外部真实数据集记录级接入 |
| `synthetic_fixture_records` | 6 | 纯虚构结构样本，单独标记 |
| `seed_literature_records` | 6 | CC0 书目事实（DOI/题名/期刊/年份） |
| `bibliography_cards` | 4 | 已核验 DOI 卡 |
| `archive_guides` | 45 | 24 国际 + 21 华人 |
| `reference_docs` | 13 | 参考文档 |
| `topics` | 14 | 全部 `planned_index_only` |
| `datasets` | 5 | 2 `public_allowed` |

## 4. 文档与研究内容

| 资产 | 数量 | 路径 |
|---|---|---|
| 档案指南 | 45 | `archives/`（国际 24 + 大陆 6 + 港澳台 3 + 海外 12） |
| 文献主题 | 14 | `literature/research-topics/T01–T14.md` |
| 文献集合 | 12 | `literature/collections/C01–C12.md` |
| 已核验 DOI 卡 | 4 | `literature/bibliography/` |
| 参考文档 | 13 | `reference/` |
| 提示词 | 21 + 4 模板 | `prompts/` |
| 复核卡 | 21 | `review-cards/` |
| 检查清单 | 7 | `checklists/` |
| 工作流 | 10 | `workflows/` |
| 规格 | 26 | `spec/` |
| 虚构案例 | 3 | `examples/` |
| 验收报告 | 17 | `docs/roadmap/0.1.0-public-research-data/` |
| 路线图 | 8 | `docs/roadmap/` 各版本 |

## 5. 1.0 需要的**尚不存在**的内容资产（缺口）

| 资产 | 现状 | 目标 Prompt |
|---|---|---|
| 姓氏百科（`SurnameProfile` / `SurnameOriginClaim`） | **无** | Prompt 03 |
| 宗族支派堂号郡望字辈（`ClanRecord` / `ClanBranch`） | **无**（仅 `vault-template/clans/` 模板） | Prompt 04 |
| 家谱目录版本数字化（`JiapuCatalog` / `JiapuEdition` / `JiapuVolume`） | 仅 `JiapuCatalog` 概念 + 1 个 synthetic 样本 | Prompt 05 |
| Y-DNA 树 Explorer（`YTreeNode` / `YTreeBranch`） | 仅 `ISOGG` 外链 + 工作台 Y-DNA 子页 | Prompt 06 |
| 迁徙内容中心（`MigrationEvent` / `HistoricalPlace`） | 仅 `synthetic-migration-events` 样本 + workspace 时间线 | Prompt 07 |
| 祖源服务（`EvidenceFragment` 服务化） | 有 schema 与服务占位描述 | Prompt 09 |
| SEO / sitemap 覆盖新页 | 仅有 `robots.txt` + `sitemap.xml`（未覆盖新内容页） | Prompt 11 |

## 诚实边界

- 所有计数来自 `docs/data/research-stats.json` 与对 `data/` 目录的直接复算；无任何虚构馆藏量、人物量或迁徙记录量。
- `real_external_dataset_records = 0` 是诚实边界，不是遗漏：GitHub Pages 无后端与服务器 API Key，需密钥来源只能本地环境变量或用户授权连接器调用。
- 6 个纯虚构样本单独标记，绝不与真实记录混算。
- 公开资料与私人研究数据彻底分离；不编造人物、亲属关系、日期、地名、堂号、郡县、字辈、馆藏号、档号、引语或来源。
