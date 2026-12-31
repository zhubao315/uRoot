---
title: "uRoot 1.0 · 数据模型扩展规划（DATA_MODEL_EXTENSION）"
created: 2026-12-30
updated: 2026-12-30
status: audit
version: "0.1.0"
tags:
  - audit
  - roadmap
  - ancestry-platform
---

# 03 · 数据模型扩展规划（DATA_MODEL_EXTENSION）

> 定位：uRoot 1.0 路线图 Prompt 00 审计基线文档之一。**不重复创建已存在的 Schema 或模板**；只规划 1.0 需要新增的公开实体，并说明与既有模型的边界。
> 本文件不修改任何代码与数据。

## 1. 既有模型（18 个 Schema，不得重复创建）

| 目录 | 文件 | 用途 |
|---|---|---|
| `schema/data-hub/` | `source-registry.schema.json` | 来源注册表 |
| `schema/data-hub/` | `dataset-manifest.schema.json` | 数据集清单 |
| `schema/data-hub/` | `research-record.schema.json` | 公开研究记录 |
| `schema/data-hub/` | `evidence-fragment.schema.json` | 页码级证据片段（16 字段） |
| `schema/dna/` | 9 个 | claim/cluster/consent/haplogroup/import-report/match/profile/segment/triangulation |
| `schema/research/` | 4 个 | claim/proposed-patch/red-team-report/task |
| `schema/` | `uRoot-frontmatter.schema.json` | Vault frontmatter |

## 2. 1.0 新增公开实体（规划）

> 所有新增实体均放在 `schema/data-hub/` 或新建 `schema/ancestry/`，**不覆盖**既有 18 个 schema。
> 每个实体强制字段必须包含：`entity_id`、`source_refs`、`rights_status`、`verification_status`、`candidate_identity`（如适用）、`created_at`、`updated_at`。

### 2.1 姓氏（Prompt 03）

```text
SurnameProfile
  surname_id, character, pinyin, romanizations[], regions[],
  origin_claims[], population_note, sources[], rights_status,
  verification_status: unverified|desk_checked|reviewed
SurnameOriginClaim
  claim_id, surname_id, claim_type: origin|migration|genealogy_school,
  statement, era, place, source_refs[], evidence_level:
    strong_signal|moderate_signal|speculative,
  caveat ("同姓≠同宗" 强制字段)
```

### 2.2 宗族 / 支派（Prompt 04）

```text
ClanRecord
  clan_id, surname_id, hall_name(堂号), prefecture(郡望), zibei(字辈),
  main_branch, region, sources[], verification_status
ClanBranch
  branch_id, clan_id, branch_name, ancestor_note, region,
  zibei_sequence, sources[]
```

### 2.3 家谱目录 / 版本 / 卷册（Prompt 05）

```text
JiapuCatalog   { catalog_id, title, surname_id, clan_id?, holding_institution,
                 catalog_ref, edition_count, sources[] }
JiapuEdition   { edition_id, catalog_id, edition_label, publish_era,
                 format, volume_count, digitization_status, rights_status }
JiapuVolume    { volume_id, edition_id, volume_no, page_range,
                 digitized_url?, evidence_fragment_ids[] }
```

### 2.4 Y-DNA 树（Prompt 06）

```text
YTreeNode   { node_id, haplogroup, parent_id, name, era?, geographic_note,
              source_refs[], evidence_level, caveat("群体遗传≠个人家系") }
YTreeBranch { branch_id, node_id, descendant_nodes[], defining_markers_note? }
```

### 2.5 迁徙与历史地名（Prompt 07）

```text
MigrationEvent  { event_id, era, from_place, to_place, cause_note,
                  sources[], evidence_level }
HistoricalPlace { place_id, modern_name, historical_names[], era_range,
                  coordinates?, source_refs[] }
```

## 3. 与既有模型的边界（强制）

| 既有模型 | 与新增实体的关系 | 禁止 |
|---|---|---|
| `Vault`（Markdown+YAML，Schema 1.0） | 私人研究母版，**不被公开实体写入** | 公开实体不自动写入 Vault |
| `EvidenceFragment`（data-hub） | 页码级证据，供新增实体 `evidence_fragment_ids` 引用 | 不合并为同一 schema |
| `research-record` | 公开研究记录，与 `SurnameProfile` 等并列 | 不把姓氏/宗族数据塞进 research-record |
| `dna` 9 schema | DNA 研究层，独立于 Y-DNA 树公开内容 | 不把公开 Y 树节点写入 DNA store |
| `name_match` | 姓名匹配，恒返回候选 | 不凭姓氏/堂号自动合并人物 |

## 4. 三条概念边界在模型层的强制表达

1. **同姓 ≠ 同宗**：`SurnameProfile` 无 `clan_id` 外键；`ClanRecord` 可引用 `surname_id`，但 `SurnameProfile` 不反向承诺任何宗族。
2. **同宗说法 ≠ 已证血缘**：`SurnameOriginClaim.evidence_level` 最高 `strong_signal`，且 `caveat` 必填。
3. **史实确凿 ≠ 世系已证**：所有涉及世系的实体带 `lineage_auto_completed: false` 语义约束（见 `data/catalog/topics/` 既有 red_lines）。

## 5. 版本策略

- 新增实体 schema 版本号 `1.0`，与产品版本解耦。
- 数据资产版本沿用 `data/registry/*.yml` 的 `version`（现 `0.0.8`，1.0 期升 `0.1.0` 或 `1.0`，待 Prompt 02 定）。
- 既有 18 schema 不修改结构，只在新实体中引用。

## 诚实边界

- 本文为**规划**，未创建任何 schema 文件；所有实体字段为设计建议，待对应 Prompt 实现时以代码/测试为准。
- 不伪造任何真实姓氏来源、宗族世系、家谱版本或 Y 树数据。
- 公开资料与私人研究数据彻底分离；`SurnameProfile` 等公开实体永不自动写入私人 Vault。
