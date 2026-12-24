# 02 · 数据模型 / Data Model

- 状态：v1.0（`schema_version: "1.0"`）
- 相关：[reference/vault-data-model.md](../reference/vault-data-model.md)、[reference/gedcom-chinese-export.md](../reference/gedcom-chinese-export.md)、[schema/huaren-frontmatter.schema.json](../schema/huaren-frontmatter.schema.json)

## 核心决策

1. **Markdown + YAML frontmatter 是唯一母版**；GEDCOM、报告、图表与 AI 输出都是派生视图。
2. **一个实体一个 Markdown 文件**，文件名必须以稳定 ID 开头（如 `P000001-chen-yongfu.md`）。
3. **原始值（raw）与规范化值分开**；校验器不补全缺失值。
4. **关系不默认亲生**；非亲生关系必须有说明。
5. **evidence_tier 与 status 是两套枚举**，并有组合约束。
6. **隐私字段是一等规则**：`living`/`unknown` 不得 `public`，`sensitive: true` 必须 `private`。
7. **未知推荐字段允许保留**（便于研究笔记），但必填键、枚举与引用必须合法；引用型字段名（`*_id` / `*_ids`）若不在已知映射中会产生警告。

## 通用 frontmatter

每个实体至少包含：

```yaml
id: P000001                 # 稳定 ID，永久不复用
entity_type: person         # 14 类之一，且必须与所在文件夹一致
title: 陈永福（虚构人物）
status: lead                # lead | transcribed | reviewed | corroborated | verified | rejected
evidence_tier: speculative  # strong_signal | moderate_signal | speculative
source_ids: [SRC0001]       # 引用的来源 ID 列表；source 记录自身必须为空 []
privacy:
  level: family             # public | family | private
  living: true              # true | false | "unknown"（与 living_status 一致）
  sensitive: false          # 敏感记录必须为 true 且 level: private
created: 2026-12-24         # 必填 ISO 日期
updated: 2026-12-24         # 必填 ISO 日期，不得早于 created
tags: [person]              # 可选
synthetic: true             # 仅虚构 fixture：fictional: true 的库中所有实体必须为 true
```

`title` 必填且非空。人物另有 `living_status: living | deceased | unknown`。

通用组合规则（`scripts/validate-vault` 强制）：

- `status: verified` → `evidence_tier: strong_signal`。
- `status` 为 `corroborated` 或 `verified` → 不得 `speculative`。
- 非 `source` 实体处于 `transcribed`、`reviewed`、`corroborated`、`verified` 时 → 至少有一个 `source_ids`。
- `source` 记录的 `source_ids` 必须为空（不得自引）。
- 所有引用字段（`source_ids`、`place_id`、`person_ids`、`family_ids`、`clan_id` 等）必须指向存在且类型正确的实体；家庭与人物成员关系必须互反。
- 以上为硬错误；`living_status: unknown` 会额外给出“默认不进入可分享 GEDCOM”的警告。

## 实体类型与 ID

| entity_type | 目录 | ID 模式 | 用途 |
|---|---|---|---|
| `person` | `people/` | `P` + 6 位数字（`P000001`） | 人物 |
| `family` | `families/` | `FAM` + 6 位数字（`FAM000001`） | 婚姻/伴侣、子女与关系类型 |
| `clan` | `clans/` | `CLAN` + 4 位数字（`CLAN0001`） | 宗族/支派/房支 |
| `surname` | `surnames/` | `SUR` + 4 位数字（`SUR0001`） | 姓氏、堂号、郡望、字辈 |
| `jiapu` | `jiapu/` | `JIAPU` + 4 位数字（`JIAPU0001`） | 族谱版本、卷次与馆藏 |
| `place` | `places/` | `PLACE` + 4 位数字（`PLACE0001`） | 历史地名与今地名 |
| `source` | `sources/` | `SRC` + 4 位数字（`SRC0001`） | 史料来源与引用 |
| `document` | `documents/` | `DOC` + 4 位数字（`DOC0001`） | 扫描件/文献/附件登记 |
| `transcription` | `transcriptions/` | `TRN` + 4 位数字（`TRN0001`） | 逐页转录、OCR 草稿 |
| `migration` | `migrations/` | `MIG` + 4 位数字（`MIG0001`） | 迁徙事件/路线 |
| `event` | `events/` | `EVT` + 4 位数字（`EVT0001`） | 生平/家族事件 |
| `archive_request` | `archive-requests/` | `REQ` + 4 位数字（`REQ0001`） | 查档请求与回复跟进 |
| `interview` | `interviews/` | `INT` + 4 位数字（`INT0001`） | 口述访谈与同意 |
| `hypothesis` | `hypotheses/` | `HYP` + 4 位数字（`HYP0001`） | 可证伪假设、反证与检验 |

> 注：提示词/复核卡编号为 `00`–`20`，与实体 ID 无关。稳定 ID 一经分配不复用；人物“合并”不得删除原记录冒名顶替，应保留原 ID、记录证据与合并决定/否决记录。

## 日期对象（vault-date）

```yaml
date:
  raw: 光緒二十三年八月十五日      # 必须：原文，不得改写
  calendar: lunar                   # 必须：gregorian | lunar | regnal | ganzhi | republic | julian | unknown
  precision: day                    # 必须：day | month | year | unknown
  era: 光緒                         # regnal 时必填
  era_year: 23                      # regnal 时必填（正整数）
  republic_year: 20                 # republic 时必填（正整数；民国元年=1912）
  ganzhi_year: 丁酉                  # ganzhi 时必填
  lunar_year: 1897                  # 可选数值字段
  lunar_month: 8
  lunar_day: 15
  leap_month: false
  gregorian:                        # 可选；只在能确定时填写
    year: 1897                      # 1..2200
    month: 9                        # 1..12，可 null
    day: 11                         # 1..31，可 null；有 day 必须有 month
    certainty: inferred             # exact | inferred | range | unknown
```

规则（`_check_date`）：`raw`、`calendar`、`precision` 必填；`gregorian` 可整体省略；`precision: year` 时不得填月/日；`precision: unknown` 时 `gregorian` 应为空/缺省；`certainty: exact` 要求年、月、日齐全且为合法日历日期；`certainty: range` 仅作范围提示。校验器**不要求** `gregorian` 一定存在，也不会替用户生成它。详见 [reference/calendar-conversion.md](../reference/calendar-conversion.md)。

`name`（人物）与 `birth_date`/`death_date`/`marriage_date`/`date` 等字段均使用同一日期对象；独立 ISO 字段（如 `accessed_date`、`submitted_date`）使用 `YYYY-MM-DD` 字符串，可为 `null`。

## 人物（person）

```yaml
name:
  raw: 陳永福                       # 非空
  primary: 陈永福                   # 非空
  simplified: 陈永福                 # 文本或 null（必需键）
  traditional: 陳永福                # 文本或 null（必需键）
  surname: 陈                       # 文本或 null（必需键）
  given: 永福                       # 文本或 null（必需键）
  variants:                         # 必需列表，可为空
    - text: Tan Eng Hock
      type: romanized               # 见下
      dialect: 闽南语
      romanization_scheme: 教会罗马字/殖民听写
      variety: 同安
      source_ids: [SRC0003]
      note: 入境记录拼写；同拼写可能对应其他汉字
gender: male                        # male | female | unknown | other
living_status: deceased             # living | deceased | unknown
birth_date: {raw: ..., calendar: ..., precision: ...}
death_date: {raw: ..., calendar: ..., precision: ...}
birth_place: {raw: 福建同安樟溪（虚构）, place_id: PLACE0001}
death_place: {raw: ..., place_id: null}       # place_id 可为 null，但有 place_id 时必须同时保留 raw
residence_places: [{raw: ..., place_id: ...}]
occupation: 农户（虚构）             # 文本、列表或 null
family_ids: [FAM000001, FAM000004]   # 必填列表；必须与家庭记录互反
clan_ids: [CLAN0001]                 # 可选
```

姓名变体 `type` 允许值：`simplified`、`traditional`、`alias`、`courtesy`、`art_name`、`childhood`、`genealogical_form`、`married`、`maiden`、`immigrant_name`、`romanized`、`dialect`、`official`、`other`。

- 罗马字变体（`type: romanized`）必须至少填写 `dialect`、`romanization_scheme`、`variety` 之一（推荐三项齐全）；校验器阻止“裸罗马字”进入记录。
- 中文变体保留原文与异体字；女性可保留本姓、夫姓、某门某氏等，不补造名讳。
- 仅凭姓名不得合并人物：见 `scripts/name_match`（恒返回 `auto_merge_allowed: false`）。

## 家庭（family）

```yaml
partners:                           # 非空列表；允许单亲世系家庭
  - {person_id: P000001, role: husband, note: 虚构户主}
  - {person_id: P000002, role: wife, note: ""}
relationship_type: monogamous_marriage
residence_type: patrilocal
marriage_date: {raw: 民國九年, calendar: republic, republic_year: 9, precision: year}
marriage_place: {raw: 福建同安樟溪（虚构）, place_id: PLACE0001}
children:
  - {person_id: P000003, relation_type: biological, birth_order: 2, note: null}
  - {person_id: P000004, relation_type: jisi, birth_order: 3, note: "嗣子：据族谱卷三……不是现代意义的收养，也不是默认亲生。"}
  - {person_id: P000021, relation_type: unknown, birth_order: 4, note: "谱中仅见“一女”而未记名，待考。"}
```

- `relationship_type` 允许值：`monogamous_marriage`、`polygynous_union`、`concubinage`、`remarriage`、`cohabitation`、`lineage_succession`、`unknown`、`other`。
- `residence_type` 允许值：`patrilocal`、`uxorilocal`、`neolocal`、`matrilocal`、`unknown`。`uxorilocal` 只描述居住/入赘安排，不改变生物学关系，也不自动意味着子女改姓。
- 伴侣 `role`：`husband`、`wife`、`spouse`、`partner`、`unknown`（可省略）。
- 子女 `relation_type`：`biological`、`adopted`、`step`、`foster`、`jisi`（嗣子）、`lineage_designated`（承祧/指定继承）、`unknown`；`birth_order` 为正整数或 null。
- **非 `biological` 子女必须写非空 `note`**，说明原文依据与关系性质；否则校验失败。
- 互反规则：家庭中的每个 partner/child 必须在对应人物 `family_ids` 中列出该 `FAM`；人物的每个 `family_ids` 也必须真的在该家庭中担任 partner 或 child；同一家庭中 partner 与 child 不得重叠；同一人不得在同一家庭中重复出现。

## 来源（source）

```yaml
source_type: jiapu_scan              # jiapu_scan | archive_record | oral_interview | gazetteer | tombstone | website | book | database | letter | photograph | other
citation: 《同安樟溪陈氏支谱》（虚构），民国二十年石印本，卷三，第1页。  # 必填
reliability: primary                 # primary | secondary | derivative | unknown
creator: null
publication_date: null
repository: null
call_number: null
url: null                            # 必须是 http(s) URL 或 null；不得编造
accessed_date: null                  # YYYY-MM-DD 或 null
language: zh-Hant
```

- `reliability` 是**来源类型**判断（原始/二手/衍生/未知），与实体的 `evidence_tier`（强/中/推测信号）不同；一个 `primary` 来源可以被用于 `speculative` 假设，一个 `derivative` 来源也可提供中等信号，但不得冒充原件。
- 网络族谱、数据库摘要与 AI 草稿应在 `citation`/正文明确标注为衍生来源；不得编造 `url`、`repository` 或 `call_number`。
- 来源记录不要填写自己的 `source_ids`；引用其他来源时写在正文或假设中。

## 地点（place）

```yaml
place_type: village                  # 非空文本（village/town/county/city/province/port/...）
names:                               # 非空列表
  - {text: 樟溪（虚构）, language: zh-Hant, status: historical}   # historical | current | alias | variant
historical_hierarchy: [福建, 同安, 樟溪（虚构）]
modern_mapping:
  - {modern_name: 厦门市同安区樟溪社区（虚构示例）, verification: needs_verification, note: 虚构映射}
coordinates: null                    # 可为 null；仅在有可靠来源时填写（文本或映射）
```

原文名保留在 `names`；不把今地名覆盖原文。`modern_mapping` 是候选与核验状态，不是确定结论。另有 `ancestral_home`、`historical_hierarchy`、`modern_mapping` 等可在模板中扩展；引用地点字段必须使用 `{raw, place_id}` 并保留 `raw`。

## 姓氏、宗族与族谱

### 姓氏（surname）

```yaml
name:
  primary: 陈                     # 必填
  traditional: 陳                 # 必填
  simplified: 陈
  romanizations:
    - {text: Tan, dialect: 闽南语（福建话）, scheme: 新加坡/马来西亚常见拼写, note: 仅作检索线索}
tanghao: [颍川堂（虚构设定，待真实文献核实）]
junwang: [颍川郡（示例，待核）]
zibei:
  - text: 守德承先泽，贻谋裕后昆（虚构字辈诗）
    generation_chars: [守, 德, 承, 先, 泽, 贻, 谋, 裕, 后, 昆]
    source_ids: [SRC0001]
```

堂号、郡望、字辈均须标注来源；同姓通用堂号/郡望不等于本支证据；网络版字辈诗不得替换本支原文。

### 宗族（clan）

```yaml
name: 同安樟溪陈氏（虚构宗族）        # 必填
surname_id: SUR0001                  # 必填
ancestral_home: 福建同安樟溪（虚构）
associated_place_ids: [PLACE0001]
family_ids: [FAM000001, FAM000002]
jiapu_ids: [JIAPU0001]
person_ids: [P000001, P000005]
hall_names: [（虚构）未详，待查]
```

### 族谱（jiapu）

```yaml
clan_id: CLAN0001                    # 必填
surname_id: SUR0001                  # 必填
edition: 民国二十年（1931）石印本（虚构）
script: 繁体
compiled_date: {raw: 民國二十年, calendar: republic, republic_year: 20, precision: year}
coverage:
  start_year: 1600
  end_year: 1930
  place_ids: [PLACE0001]
  note: 缺卷首，实际起讫待核。
volumes: unknown                     # 正整数、'unknown' 或 null
holdings:                            # 非空列表；没有馆藏信息时也写 needs_verification，不猜测
  - repository: 虚构同安宗亲会资料室     # 必填
    call_number: 虚构缩微卷 01
    access_status: needs_verification   # online_open | online_restricted | offline | unknown | needs_verification
    url: null                           # http(s) 或 null
    note: 据虚构答复邮件：仅存缩微胶卷且缺卷首。
document_ids: [DOC0001]
```

## 文献、转录、迁徙、事件

### 文献（document）

```yaml
document_type: jiapu_volume          # jiapu_volume | tombstone_rubbing | household_register | letter | certificate | photograph | gazetteer_page | passenger_list | other
repository: 虚构演示附件库
call_number: 虚构-DOC0001
jiapu_id: JIAPU0001                  # 可选；有则必须是 JIAPU####
page_count: 1
file: attachments/originals/fictional-chen-jiapu-page01.svg   # 库内相对路径，文件必须存在；不得绝对路径或 ..
pages:
  - page: 1
    file: attachments/originals/fictional-chen-jiapu-page01.svg
    transcription_ids: [TRN0001]
capture_note: 虚构 SVG 占位图；真实项目保存原始像素文件，不覆盖原件。
```

### 转录（transcription）

```yaml
document_id: DOC0001                 # 必填
page_ref: "1"                        # 必填（字符串或整数）
raw_text: |                          # 必填的转录文本（原文、[?] 标记保留）
  守仁公：長子永福，次子永祿。
uncertainty_markers: []              # 必填列表；raw_text 含 "[?]" 时列表必须包含 "[?]"
ocr_generated: false
reviewed_by: null
```

OCR 草稿规则：`ocr_generated: true` 时 `status` 只能是 `lead` 或 `transcribed`，且 `reviewed_by` 必须为空（不得声称已人工复核）；只有人工核对原图后才能改写 `status`/`reviewed_by`。

### 迁徙（migration）

```yaml
migration_type: overseas             # internal | overseas | return | forced | unknown
person_ids: [P000009]                # 非空
date: {raw: 1938年, calendar: gregorian, year: 1938, precision: year}   # 必填 date 对象
from_place: {raw: 福建同安樟溪（虚构）, place_id: PLACE0001}              # 必填
to_place: {raw: 新加坡（虚构）, place_id: PLACE0005}                      # 必填
route_note: 据虚构口述与入境登记摘录：1938 年自厦门登船赴新加坡；船名未详，不补造。
```

### 事件（event）

```yaml
event_type: occupation               # birth | marriage | death | burial | census | purchase | migration | reunion | occupation | education | other
person_ids: [P000009]                # 非空
date: {raw: 1948年, calendar: gregorian, year: 1948, precision: year}
place: {raw: 新加坡（虚构）, place_id: PLACE0005}
description: 虚构口述称，1948 年前后在新加坡一家咖啡店任店员。   # 必填
```

## 查档请求、访谈与假设

### 查档请求（archive_request）

```yaml
institution: 虚构同安宗亲会资料室       # 必填
question: 请查《同安樟溪陈氏支谱》卷首……  # 必填
channel: 电子邮件（虚构渠道）           # 必填
request_state: answered              # draft | submitted | acknowledged | answered | closed | rejected
submitted_date: 2026-10-01           # submitted 及之后必填
response_date: 2026-11-05            # answered/closed 必填
response_summary: 资料室答复（虚构）：仅存缩微胶卷……  # answered/closed 必填
follow_up_date: null
records_searched: [虚构《同安樟溪陈氏支谱》缩微胶卷目录]
target_place: {raw: 同安樟溪（虚构）, place_id: PLACE0001}
```

### 口述访谈（interview）

```yaml
interviewee_name: 陈氏长辈（化名“阿伯”，虚构）   # 必填；默认匿名化/私有
interviewee_person_id: null            # 可选；指向人物时须为 P 编号
date: {raw: '2026-08-15', calendar: gregorian, year: 2026, month: 8, day: 15, precision: day}
place: {raw: 线上访谈（虚构）, place_id: null}
consent:
  recorded: true
  sharing_scope: family_only          # private | family_only | research_share | public
  anonymize: true
  note: 虚构同意：仅限家属内部研究使用；公开分享须匿名化。
key_claims:
  - claim: 金木公约 1938 年从樟溪下南洋……（虚构口述）
    evidence_tier: moderate_signal
    note: 与虚构入境条目可部分呼应，仍需档案核实。
```

`consent.recorded`、`sharing_scope`、`anonymize` 必填；`key_claims` 必填列表，每项须有 `claim` 与 `evidence_tier`。涉及敏感经历时 `privacy.level: private`、`privacy.sensitive: true`。

### 假设（hypothesis）

```yaml
claim: 虚构人物陈金木与新加坡入境条目 Tan Kim Bok 为同一人。   # 必填
supporting_evidence:
  - {source_id: SRC0002, summary: 口述称约 1938 年从樟溪下南洋，与年份、拼写、出发地吻合（虚构）。}
counter_evidence:
  - {source_id: SRC0001, summary: 族谱未载其出洋后英文名（局限，不能单独证明同一人）。}
test_plan: [调阅虚构入境档案原件核对出生年、父母名与同行人, 寻找 1938 年前后署名 Tan Kim Bok 的侨批]
decision: 两条来源相互支持但缺少原件与出生年字段，保持 corroborated，不提升为 verified。
related_person_ids: [P000009, P000011]
related_family_ids: [FAM000003]
related_place_ids: [PLACE0001, PLACE0005]
```

- 支持/反证条目必须含合法 `source_id`（`SRC####`）与非空 `summary`。
- `status: rejected` 时必须有非空 `decision` 作为理由。
- 状态只能按规则取 `lead`/`corroborated` 等；`verified` 必须 `strong_signal`；`speculative` 不得 `corroborated`/`verified`。

## 库级元数据（`_meta/huaren-vault.yml`）

```yaml
schema_version: "1.0"                # 必须为 "1.0"
vault_id: "my-family-vault"          # 非空
title: "我的华人寻根研究库"             # 非空
fictional: false                     # 布尔；仅虚构测试库为 true
synthetic_marker: ""                 # fictional: true 时必须非空
created: 2026-12-24
updated: 2026-12-24
privacy:
  default_export: living_excluded    # living_excluded | private_full
  living_cutoff_years: 100           # 1..150
```

`fictional: true` 的库：所有实体必须有 `synthetic: true`；每个 fixture 文件（包括 JSON/YAML/SVG）必须含虚构标记。`privacy.default_export: living_excluded` 与 GEDCOM 默认导出行为一致。

## 校验、Schema 与 GEDCOM

- **运行时权威校验**：`scripts/validate-vault`（`scripts/huaren/vault.py`）加载所有实体并检查上述规则、引用完整性、家庭互反、附件路径、日期、隐私、合成标记。
- **JSON Schema**：`schema/huaren-frontmatter.schema.json` 提供机器可读的结构、枚举与条件约束描述，供编辑器/外部工具使用；当 Schema 与本文件或校验器不一致时，以校验器与测试为准并应尽快同步修正。
- **GEDCOM 映射**：中文主名写成 `/中文姓/名` 并附 `GIVN`/`SURN`；罗马字变体保留完整文本，不臆造姓氏边界；非亲生关系用 `PEDI` + 自定义 `_HRRL` + `NOTE`；默认排除 `living_status != deceased` 或 `privacy.living != false` 的人物。详见 [reference/gedcom-chinese-export.md](../reference/gedcom-chinese-export.md)。
