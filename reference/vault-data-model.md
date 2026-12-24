# 研究库数据模型 / Vault Data Model

> 适用：在 Obsidian 或任意文本编辑器中建立/维护研究库；理解 14 类实体、ID、frontmatter 与校验规则。  
> 相关：[vault-template/](../vault-template/README.md)、[spec/02 数据模型](../spec/02_data_model.md)、[schema/huaren-frontmatter.schema.json](../schema/huaren-frontmatter.schema.json)、[GEDCOM 导出](gedcom-chinese-export.md)

## 文件即数据库

- 每个实体是一个 Markdown 文件：YAML frontmatter + 正文（笔记、原文摘录、引用、推理）。
- **Markdown + YAML 是唯一母版**；GEDCOM、报告、OCR 草稿与 AI 输出都是派生视图。
- 推荐从 `vault-template/` 复制一份新库（详见 [模板说明](../vault-template/README.md) 与 [Obsidian 设置指南](../guides/beginner-02-obsidian-setup.md)）；不用 Obsidian 也可（[无 Obsidian 设置](../guides/no-obsidian-setup.md)）。
- 文件夹与 `entity_type` 的对应：

| `entity_type` | 文件夹 | ID 格式 | 示例 |
|---|---|---|---|
| `person` | `people/` | `P` + 6 位 | `P000001` |
| `family` | `families/` | `FAM` + 6 位 | `FAM000001` |
| `clan` | `clans/` | `CLAN` + 4 位 | `CLAN0001` |
| `surname` | `surnames/` | `SUR` + 4 位 | `SUR0001` |
| `jiapu` | `jiapu/` | `JIAPU` + 4 位 | `JIAPU0001` |
| `place` | `places/` | `PLACE` + 4 位 | `PLACE0001` |
| `source` | `sources/` | `SRC` + 4 位 | `SRC0001` |
| `document` | `documents/` | `DOC` + 4 位 | `DOC0001` |
| `transcription` | `transcriptions/` | `TRN` + 4 位 | `TRN0001` |
| `migration` | `migrations/` | `MIG` + 4 位 | `MIG0001` |
| `event` | `events/` | `EVT` + 4 位 | `EVT0001` |
| `archive_request` | `archive-requests/` | `REQ` + 4 位 | `REQ0001` |
| `interview` | `interviews/` | `INT` + 4 位 | `INT0001` |
| `hypothesis` | `hypotheses/` | `HYP` + 4 位 | `HYP0001` |

文件名必须以实体 ID 开头，如 `P000001-chen-yongfu.md`。`scripts/validate-vault` 会检查 ID 模式、`entity_type` 与文件夹一致、文件名前缀。

## 稳定 ID 与不合并原则

- ID 一经分配永不复用、不重编号；删记录时保留 tombstone/说明更好。
- 两个疑似同一人时：**不合并、不删除**。保留各自 ID，新建 `hypothesis` 或笔记记录“为何可能是/不是同一人”、支持与反证、待查字段。确需整理时写清“关联/确认同一人”的决定与依据，仍保留原记录（或建立 `merged_into` 说明），不得静默覆盖。
- 家族/来源/地点等同样保持稳定 ID；OCR 草稿、提案、AI 草稿用新 ID，不要占用已存在 ID。

## 通用 frontmatter 字段

每个模板实体包含（校验器强制）：

```yaml
id: P000001
entity_type: person
title: 陈永福（虚构人物）
status: lead                 # lead | transcribed | reviewed | corroborated | verified | rejected
evidence_tier: speculative   # strong_signal | moderate_signal | speculative
source_ids: [SRC0001]        # 引用来源；source 自身必须 []
privacy:
  level: family              # public | family | private
  living: true               # true | false | "unknown"
  sensitive: false
created: 2026-12-24          # ISO 日期，必填
updated: 2026-12-24          # ISO 日期，必填且不早于 created
synthetic: true              # 仅虚构示例库；fictional: true 的库所有实体必须有
```

规则要点：

- `title` 非空。
- `status: verified` 必须 `evidence_tier: strong_signal`；`corroborated`/`verified` 不得 `speculative`。
- 非 `source` 实体在 `transcribed` 及以上状态必须有至少一个 `source_ids`。
- `privacy.level: public` 不得用于 `living`/`unknown` 人物；`sensitive: true` 必须 `private`；人物 `living_status` 与 `privacy.living` 必须一致。
- 未知的额外字段可保留（便于研究笔记），但已知引用字段必须指向存在且类型正确的实体（`source_ids`、`place_id`、`person_ids`、`family_ids` 等）；未知引用型字段会有警告。

枚举与精确约束的权威来源：`scripts/huaren/vault.py` 与 `scripts/huaren/constants.py`；本文与 [spec/02](../spec/02_data_model.md) 与其保持一致。

## 人物（person）

```yaml
synthetic: true
id: P000009
entity_type: person
title: 陈金木（虚构人物）
status: reviewed
evidence_tier: moderate_signal
source_ids: [SRC0001, SRC0002]
privacy: {level: family, living: false, sensitive: false}
created: 2026-12-24
updated: 2026-12-24
name:
  raw: 陳金木
  primary: 陈金木
  simplified: 陈金木
  traditional: 陳金木
  surname: 陈
  given: 金木
  variants:
    - text: Tan Kim Bok
      type: romanized
      dialect: 闽南语
      romanization_scheme: 英文/马来亚殖民时期习惯拼写
      variety: 同安
      source_ids: [SRC0003]
      note: 入境记录与口述拼写（虚构）；同拼写可能对应其他汉字。
gender: male
living_status: deceased
birth_date: {raw: 光緒三十四年, calendar: regnal, era: 光緒, era_year: 34, precision: year}
death_date: {raw: 1965年, calendar: gregorian, precision: year, gregorian: {year: 1965, certainty: inferred}}
birth_place: {raw: 福建同安樟溪（虚构）, place_id: PLACE0001}
death_place: {raw: 新加坡（虚构）, place_id: PLACE0005}
residence_places:
  - {raw: 新加坡（虚构）, place_id: PLACE0005}
occupation: 咖啡店店员（虚构）
family_ids: [FAM000003, FAM000004]
clan_ids: [CLAN0001]
```

- `name` 字段：`raw`、`primary` 非空；`simplified`、`traditional`、`surname`、`given` 为必需键（可为 `null`）；`variants` 必填列表（可为空）。
- 变体 `type` 允许：`simplified`、`traditional`、`alias`、`courtesy`、`art_name`、`childhood`、`genealogical_form`、`married`、`maiden`、`immigrant_name`、`romanized`、`dialect`、`official`、`other`。
- `type: romanized` 必须至少填 `dialect`、`romanization_scheme`、`variety` 之一（建议三项齐全）；不写“裸罗马字”。
- `gender`：`male | female | unknown | other`（以常量表为准；不确定用 `unknown`）。
- `birth_date`/`death_date` 为 vault-date 或 `null`；`birth_place`/`death_place` 为 `{raw, place_id}` 或 null，有 `place_id` 必须有 `raw`。
- `family_ids` 必填列表，且与家庭记录互反：家庭里出现的每个 partner/child 必须在其 `family_ids` 中列出该 `FAM`，反之亦然。
- `living_status`：`living | deceased | unknown`；未知按在世处理。

## 家庭（family）

```yaml
synthetic: true
id: FAM000001
entity_type: family
title: 陈守仁与林氏家庭（虚构）
status: reviewed
evidence_tier: moderate_signal
source_ids: [SRC0001]
privacy: {level: family, living: false, sensitive: false}
created: 2026-12-24
updated: 2026-12-24
partners:
  - {person_id: P000001, role: husband, note: 虚构户主}
  - {person_id: P000002, role: wife, note: ""}
relationship_type: monogamous_marriage
residence_type: patrilocal
marriage_date: {raw: 民國九年, calendar: republic, republic_year: 9, precision: year}
marriage_place: {raw: 福建同安樟溪（虚构）, place_id: PLACE0001}
children:
  - {person_id: P000003, relation_type: biological, birth_order: 1, note: null}
  - {person_id: P000004, relation_type: jisi, birth_order: 2, note: "嗣子：据族谱卷三，为承祧安排，非默认亲生。"}
```

- `partners` 非空列表（允许单亲世系家庭）；`relationship_type` 允许 `monogamous_marriage`、`polygynous_union`、`concubinage`、`remarriage`、`cohabitation`、`lineage_succession`、`unknown`、`other`。
- `residence_type`：`patrilocal`、`uxorilocal`、`neolocal`、`matrilocal`、`unknown`。入赘/从妻居用 `uxorilocal`，它不改变生物关系、不自动改姓。
- `children[].relation_type`：`biological`、`adopted`、`step`、`foster`、`jisi`、`lineage_designated`、`unknown`；**非 `biological` 必须有非空 `note`**。
- 同一家庭中 partner 与 child 不重叠、同一人不重复；家庭与 `person.family_ids` 互反。

## 来源（source）

```yaml
synthetic: true
id: SRC0003
entity_type: source
title: 虚构新加坡入境登记摘录
status: reviewed
evidence_tier: moderate_signal
source_ids: []
privacy: {level: family, living: unknown, sensitive: false}
created: 2026-12-24
updated: 2026-12-24
source_type: archive_record      # jiapu_scan | archive_record | oral_interview | gazetteer | tombstone | website | book | database | letter | photograph | other
citation: 《虚构入境登记摘录》，1938 年，档案号 FICT-SG-038（虚构示意，不对应真实馆藏）。
reliability: secondary           # primary | secondary | derivative | unknown
creator: null
publication_date: null
repository: 虚构档案馆（示例）
call_number: FICT-SG-038
url: null                        # 必须是 http(s) URL 或 null；不编造
accessed_date: null
language: zh-Hans
```

- `source_ids` 对 `source` 必须为空（不自引）；引用其他来源写在正文或 `hypothesis`。
- `reliability` 是来源类型判断（原始/二手/衍生/未知），不是 `evidence_tier`；二者不要混用。
- 无 URL 就写 `null`；不要用 `example.com`、假链接或猜测档号。

## 宗族、姓氏、族谱

```yaml
# clan
name: 同安樟溪陈氏（虚构宗族）
surname_id: SUR0001
ancestral_home: 福建同安樟溪（虚构）
associated_place_ids: [PLACE0001]
family_ids: [FAM000001, FAM000002]
jiapu_ids: [JIAPU0001]
person_ids: [P000001, P000005]
hall_names: [（虚构）未详，待查]

# surname
name:
  primary: 陈
  traditional: 陳
  simplified: 陈
  romanizations:
    - {text: Tan, dialect: 闽南语（福建话）, scheme: 新加坡/马来西亚常见拼写, note: 仅作检索线索}
tanghao: [颍川堂（虚构设定，待真实文献核实）]
junwang: [颍川郡（示例，待核）]
zibei:
  - text: 守德承先泽，贻谋裕后昆（虚构字辈诗）
    generation_chars: [守, 德, 承, 先, 泽, 贻, 谋, 裕, 后, 昆]
    source_ids: [SRC0001]

# jiapu
clan_id: CLAN0001
surname_id: SUR0001
edition: 民国二十年（1931）石印本（虚构）
script: 繁体
compiled_date: {raw: 民國二十年, calendar: republic, republic_year: 20, precision: year}
coverage:
  start_year: 1600
  end_year: 1930
  place_ids: [PLACE0001]
  note: 缺卷首，实际起讫待核。
volumes: unknown
holdings:
  - {repository: 虚构同安宗亲会资料室, call_number: 虚构缩微卷 01, access_status: needs_verification, url: null, note: 仅存缩微胶卷且缺卷首。}
document_ids: [DOC0001]
```

- `jiapu.holdings` 非空列表；`access_status`：`online_open | online_restricted | offline | unknown | needs_verification`。没有馆藏信息也写 `needs_verification`，不猜。
- `volumes` 可为正整数、`"unknown"` 或 `null`。
- 堂号、郡望、字辈须标来源；通用堂号/网络字辈不等于本支证据。

## 地点、文献、转录

```yaml
# place
place_type: village
names:
  - {text: 樟溪（虚构）, language: zh-Hant, status: historical}
historical_hierarchy: [福建, 同安, 樟溪（虚构）]
modern_mapping:
  - {modern_name: 厦门市同安区樟溪社区（虚构示例）, verification: needs_verification, note: 虚构映射}
coordinates: null

# document
document_type: jiapu_volume      # jiapu_volume | tombstone_rubbing | household_register | letter | certificate | photograph | gazetteer_page | passenger_list | other
repository: 虚构演示附件库
call_number: 虚构-DOC0001
jiapu_id: JIAPU0001
page_count: 1
file: attachments/originals/fictional-chen-jiapu-page01.svg
pages:
  - page: 1
    file: attachments/originals/fictional-chen-jiapu-page01.svg
    transcription_ids: [TRN0001]
capture_note: 虚构 SVG 占位图；真实项目保存原始像素文件，不覆盖原件。

# transcription
document_id: DOC0001
page_ref: "1"
raw_text: |
  守仁公：長子永福，次子永祿。
uncertainty_markers: []
ocr_generated: false
reviewed_by: null
```

- `document.file` 与 `pages[].file` 必须是库内相对路径（禁止绝对路径与 `..`），文件必须存在。
- `transcription`: `raw_text` 含 `[?]` 时 `uncertainty_markers` 必须包含 `"[?]"`；`ocr_generated: true` 时 `status` 只能 `lead`/`transcribed` 且 `reviewed_by` 必须为空。

## 迁徙、事件、查档、访谈、假设

```yaml
# migration
migration_type: overseas         # internal | overseas | return | forced | unknown
person_ids: [P000009]
date: {raw: 1938年, calendar: gregorian, year: 1938, precision: year}
from_place: {raw: 福建同安樟溪（虚构）, place_id: PLACE0001}
to_place: {raw: 新加坡（虚构）, place_id: PLACE0005}
route_note: 据口述与入境登记摘要；船名未详，不补造。

# event
event_type: occupation           # birth | marriage | death | burial | census | purchase | migration | reunion | occupation | education | other
person_ids: [P000009]
date: {raw: 1948年, calendar: gregorian, year: 1948, precision: year}
place: {raw: 新加坡（虚构）, place_id: PLACE0005}
description: 虚构口述称 1948 年前后在新加坡咖啡店任店员。

# archive_request
institution: 虚构同安宗亲会资料室
question: 请查《同安樟溪陈氏支谱》卷首……
channel: 电子邮件（虚构渠道）
request_state: answered          # draft | submitted | acknowledged | answered | closed | rejected
submitted_date: 2026-10-01
response_date: 2026-11-05
response_summary: 资料室答复（虚构）：仅存缩微胶卷……
follow_up_date: null
records_searched: [虚构《同安樟溪陈氏支谱》缩微胶卷目录]
target_place: {raw: 同安樟溪（虚构）, place_id: PLACE0001}

# interview
interviewee_name: 陈氏长辈（化名“阿伯”，虚构）
interviewee_person_id: null
date: {raw: "2026-08-15", calendar: gregorian, year: 2026, month: 8, day: 15, precision: day}
place: {raw: 线上访谈（虚构）, place_id: null}
consent:
  recorded: true
  sharing_scope: family_only     # private | family_only | research_share | public
  anonymize: true
  note: 虚构同意：仅限家属内部研究使用；公开分享须匿名化。
key_claims:
  - {claim: 金木公约 1938 年从樟溪下南洋（虚构口述）, evidence_tier: moderate_signal, note: 与虚构入境条目部分呼应，仍需档案核实。}

# hypothesis
claim: 虚构人物陈金木与新加坡入境条目 Tan Kim Bok 为同一人。
supporting_evidence:
  - {source_id: SRC0002, summary: 口述称约 1938 年从樟溪下南洋，与年份、拼写、出发地吻合（虚构）。}
counter_evidence: []
test_plan: [调阅入境档案原件核对出生年与父母名]
decision: 保持 corroborated；缺原件与出生年，不升级 verified。
related_person_ids: [P000009]
```

- `archive_request`: `request_state` 为 `submitted` 及之后必须有 `submitted_date`；`answered`/`closed` 需要 `response_date` 与 `response_summary`。
- `interview`: `consent.recorded`、`sharing_scope`、`anonymize` 必填；`key_claims` 每项需 `claim` 与 `evidence_tier`；敏感内容 `privacy.sensitive: true` + `private`。
- `hypothesis`: 支持/反证条目需合法 `source_id` 与非空 `summary`；`rejected` 必须有非空 `decision`。

## 日期对象（vault-date）摘要

```yaml
raw: 光緒二十三年八月十五日     # 必填，原文
calendar: lunar                  # 必填：gregorian | lunar | regnal | ganzhi | republic | julian | unknown
precision: day                   # 必填：day | month | year | unknown
gregorian: {year: 1897, month: 9, day: 11, certainty: inferred}  # 可选；inferred 不要求完整日期
```

- `calendar: regnal` → 需要 `era` 与正整数 `era_year`；`republic` → 需要正整数 `republic_year`；`ganzhi` → 需要 `ganzhi_year`。
- `precision: year` 时 `gregorian.month`/`day` 必须为空；`precision: unknown` 时不得有 `gregorian` 数值。
- `certainty: exact` 要求年、月、日齐全且为合法公历日期。
- 校验器不要求 `gregorian`；不替用户补全。详见 [历法换算](calendar-conversion.md)。

## 库级元数据与 `fictional` 规则

`_meta/huaren-vault.yml` 含 `schema_version: "1.0"`、`vault_id`、`title`、`fictional`、`synthetic_marker`、`created`、`updated`、`privacy.default_export`、`privacy.living_cutoff_years`。

- 真实用户库：`fictional: false`、`synthetic_marker: ""`。
- 虚构测试/示例库：`fictional: true`、非空 `synthetic_marker`，且**所有人物/实体** `synthetic: true`。`fixtures/` 下每个文件（含 JSON/SVG）必须含虚构标记（`虚构`/`synthetic`/`fictional`/`示例数据`），由 `scripts/privacy-audit-repo` 检查。

## 校验与常见报错

```bash
scripts/validate-vault fixtures/demo-vault
scripts/validate-vault fixtures/minimal-vault
scripts/validate-vault /path/to/my-vault --json
```

| 报错关键词 | 含义 | 修复 |
|---|---|---|
| `id ... does not match` / `filename must start with` | ID 格式错或文件名未以 ID 开头 | 改用正确前缀与位宽；重命名文件 |
| `does not match folder` | `entity_type` 与文件夹不符 | 移到正确文件夹或改 `entity_type` |
| `unknown source_id` / `unknown place_id` | 引用了不存在的实体 | 建对应实体或删除错误引用 |
| `must be one of` | 枚举值不合法 | 按本文/常量表改值 |
| `non-biological child requires note` | 非亲生子女未写说明 | 补原文依据 `note` |
| `family_ids` / `reciprocal` | 家庭与人物关系不互反 | 两边同步补齐或移除 |
| `living or unknown status may not be public` | 在世/未知人物被设为公开 | 改 `family`/`private` |
| `sensitive` / `private` | 敏感记录未设私有 | 设 `sensitive: true` + `level: private` |
| `synthetic` / `fictional` | 虚构库实体缺 `synthetic: true` 或文件缺标记 | 补标记 |
| `romanized` / `dialect` | 罗马字变体缺方言/方案/variety | 补至少一项并建议三项齐全 |

完整规则以 `scripts/huaren/vault.py` 为准；改动模型时同步更新本文、[spec/02](../spec/02_data_model.md)、模板、Schema 与测试。
