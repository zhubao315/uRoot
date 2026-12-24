# 含中文姓名的 GEDCOM 导出 / GEDCOM with Chinese Names

> 适用：将研究库导出为 GEDCOM 7.0.18 或 5.5.1，保留中文姓名、字号/罗马字变体、来源、非亲生关系与隐私排除。  
> 相关：`scripts/gedcom_export`、`scripts/gedcom_validate`、[提示词 18](../prompts/18-gedcom-export-check.md)、[复核卡 18](../review-cards/18-gedcom-export-check.md)、[数据模型](vault-data-model.md)

## 为什么不能直接把中文名塞进 `1 NAME`

GEDCOM 的 `NAME` 传统格式用 `/姓/名` 区分 surname 与 given name，许多软件依赖这个斜杠结构。直接用罗马字或未规范的中文名会带来问题：

- 把“Tan Kim Bok”拆成 `/Tan/ Kim Bok` 会**臆造姓氏边界**（Tan 可能是姓，也可能被听写为名或混写）。
- 把“陈永福”整个塞进姓名而不标 surname/given，软件无法正确排序与显示。
- 忽略字号、谱名、字号异体与方言拼写，会丢失研究信息。
- 把嗣子/收养/继子女写成 `birth`，会歪曲关系事实。

本工具箱的做法：

1. **中文主名**写成 `1 NAME /姓/名` 的 `/` 结构（如 `1 NAME /陈/永福`）并附 `GIVN`/`SURN`。
2. **罗马字/字号变体**作为附加 `NAME` 行保留**完整文本**，不拆姓氏边界，并附说明（来源或方言）。
3. **非亲生关系**按 `relation_type` 使用对应 `PEDI`（`step`/`jisi`/`lineage_designated`/`unknown` 为 `PEDI OTHER` 并写 `PHRASE`）；`step`/`jisi`/`lineage_designated`/`unknown` 同时带自定义 `_HRRL` 与 NOTE；`adopted`/`foster` 用 `PEDI ADOPTED`/`PEDI FOSTER` 且不带 `_HRRL`；不得写成 `birth`。
4. **原始日期/地点**尽量转换；无法确定时用 `ABT`/`EST`/`BEF`/`AFT` 或原文文本，不补造精确值；原文写入 `NOTE`。
5. **默认只导出** `living_status: deceased` 且 `privacy.living: false` 的人物（在世 `living` 与 `unknown` 状态者默认排除）；仅由被排除的人构成的家庭事实也会随之移除；`--include-living` 仅供授权私有副本。

> 具体输出字段可能随实现细节略有差异；以实际运行 `scripts/gedcom_export` 与 `scripts/gedcom_validate` 结果为准。Goldens 见 `fixtures/golden-runs/`（纯虚构）。

## 命令

```bash
scripts/gedcom_export fixtures/demo-vault --version 7.0.18 -o /tmp/demo-7.ged
scripts/gedcom_export fixtures/demo-vault --version 5.5.1 -o /tmp/demo-5.ged
scripts/gedcom_export fixtures/demo-vault --version 7.0.18 --include-living -o /tmp/demo-private.ged
scripts/gedcom_validate /tmp/demo-7.ged --completeness-vault fixtures/demo-vault
```

- `--version`：`7.0.18`（默认）或 `5.5.1`。
- 输出 UTF-8（GEDCOM 7 要求；5.5.1 仍写 `1 CHAR UTF-8` 并在头部声明）。
- 导出命令输出 JSON 报告：版本、人数/家庭数/来源数、被排除的在世/未知者、错误与警告、完整性提示。
- `scripts/gedcom_export`：`--version 7.0.18|5.5.1`、`-o/--output`（默认 `-` 输出 GEDCOM 到 stdout，JSON 报告到 stderr；给文件路径时 GEDCOM 写入文件，JSON 报告打印到 stdout）、`--include-living`（私有本地导出）、`--export-date`（默认 `24 DEC 2026`）、`--report-json FILE`（把导出/校验/完整性报告另存 JSON）。
- `gedcom_validate FILE [--version ...] [--completeness-vault VAULT] [--include-living] [--json]`：独立校验结构，并可选对照库生成完整性报告（缺失日期/地点/来源/父母等，仅提示，**不补造**）。

## 头部与版本差异

- **7.0.18**：`1 GEDC` 下 `2 VERS 7.0.18`（实际导出的补丁版本）、`2 FORM LINEAGE-LINKED`；不写 `CHAR`（UTF-8 隐含）；LF 换行；`1 SCHMA` 声明三个自定义标签 schema（`_HRPL`、`_HRRL`、`_HRPT`，其 URI 使用保留示例域 `https://huaren-roots.example/gedcom/…`，仅作标签标识）。`1 SOUR HUAREN_ROOTS` 带 `NAME`/`VERS 1.0.0`；`1 LANG zh-Hans`；`1 PLAC` 定义 `FORM City, County, State, Country`。
- **5.5.1**：`2 VERS 5.5.1`；`1 CHAR UTF-8`；CRLF 换行；不使用 `SCHMA`（校验器会拒绝 5.5.1 中的 `SCHMA`）；其余结构尽量与 7.0.18 对应。
- 两版本都保留 `HEAD`、`SUBM`、`INDI`、`FAM`、`SOUR`、`TRLR`，并写入导出日期（`1 DATE`，CLI 默认 `24 DEC 2026`，可用 `--export-date` 覆盖；示例为 2026-12-24）。
- xref 使用稳定业务 ID：`@P000001@`、`@FAM000001@`、`@SRC0001@`（如导出）。`_HRPL`/`_HRRL`/`_HRPT` 等自定义下划线标签在 GEDCOM 中允许保留，阅读软件可能忽略或显示为自定义项；关键语义同时写入 `NOTE`。

## 中文姓名写法

```gedcom
0 @P000001@ INDI
1 NAME /陈/永福
2 TYPE BIRTH
2 LANG zh-Hans
2 GIVN 永福
2 SURN 陈
1 NAME 陳永福
2 TYPE OTHER
3 PHRASE raw_form
2 LANG zh-Hant
1 NAME Tan Eng Hock
2 TYPE AKA
3 PHRASE romanized, dialect=闽南语, scheme=教会罗马字; …
2 LANG nan
```

- 中文主名：`1 NAME /陈/永福`（GEDCOM 的 `/姓/名` 结构）+ `SURN` 姓、`GIVN` 名、`TYPE BIRTH`、`LANG zh-Hans`。`raw` 原文若与主名不同（繁体/异体），另起 `1 NAME <raw>`、`TYPE OTHER` + `PHRASE raw_form`，保留原字形。
- 变体（罗马字、字号、侨居名）：附加 `1 NAME <完整文本>`、`TYPE AKA`/`OTHER`，`PHRASE` 写类别与 `dialect`/`scheme`（`LANG` 用语言代码，如 `nan`、`yue`、`cmn`）；**不**为罗马字臆造 `/<姓>/ <名>` 边界。中文变体（如“永福公”）也完整保留。
- 女性“某门某氏”等原文同样保留，不补造名讳。
- 变体只作附加姓名线索；身份对应仍以来源与证据为准，GEDCOM 导入其他软件后不会自动合并。

## 日期与地点

| 库内情况 | 导出处理 |
|---|---|
| `gregorian` 完整且 `certainty: exact` | 直接写 GEDCOM 日期（如 `11 SEP 1897`） |
| 年/月精度 | 只写已知精度（如 `1897`、`SEP 1897`），不补日 |
| 农历/年号/民国/干支可换算到年或区间 | 尽量写年/区间；原文与推导写入 `NOTE` |
| 无法确定 | `ABT`/`EST`/`BEF`/`AFT` 或文本日期；不编造 |
| 有 `raw` 但无 `gregorian` | 保留原文到 `NOTE`，日期字段缺失并在完整性报告提示 |
| 地点有今译/历史层级 | `PLAC` 写可读层级或原文，原文与 `place_id` 映射写入 `NOTE` |

- 导出的日期文本遵循 GEDCOM 的 `DD MMM YYYY` 格式（英文月份缩写）。
- 不把“约 1938 年”写成 `1938`（精确）；写 `ABT 1938` 或在 `NOTE` 说明。例如库内 `民國九年`（年精度、换算 1920）实际导出为 `2 DATE ABT 1920`，并另起 `NOTE` 保留原记日期（`原记日期：民國九年`）。
- 地点写入 `PLAC`，可在第 3 层加自定义 `_HRPL PLACE0001` 指向库内 place ID；并附 `NOTE` 保留原文地点。缺失地点由完整性检查提示，用户自行补充来源后再导出。

## 关系与非亲生类型

子女在家庭记录中的 `PEDI`（7.0）或 `PEDI` 兼容写法（5.5.1）：

| `relation_type` | `PEDI` | 自定义 `_HRRL` | `NOTE` |
|---|---|---|---|
| `biological` | `BIRTH` | 不写 | 可空 |
| `adopted` | `ADOPTED` | 不写 | 写原文依据/来源 |
| `step` | `OTHER` + `PHRASE stepchild (继子女)` | `step` | 说明继亲关系 |
| `foster` | `FOSTER` | 不写 | 说明寄养 |
| `jisi`（嗣子） | `OTHER` + `PHRASE jisi, ritual heir (嗣子)` | `jisi` | 必须说明是宗法承继/出继入继，不是现代收养 |
| `lineage_designated` | `OTHER` + `PHRASE relationship type: lineage_designated` | `lineage_designated` | 说明指定承祸/继承 |
| `unknown` | 无 `PEDI` | `unknown` | 说明关系未详 |

- 非 `biological` 关系在库内已有 `note`（必填）；导出必须保留到 `NOTE` 与（按上表）`_HRRL`；家庭级另有 `NOTE` 汇总“关系类型：…；居住类型：…”与说明。
- 不要把 `jisi` 写成 `BIRTH` 或仅写 `ADOPTED`（词义不等同）；不要把不确定关系默认写成亲生。
- 额外伴侣（如超过两名合法婚姻伴侣槽位）通过 `_HRPT @Pxxxxxx@` 记录并加 `NOTE`；导出报告会说明。
- 不导出空的家庭：若所有成员/子女均被隐私排除或不存在，避免生成只有父母空壳的 `FAM`；被排除者引用从家庭中移除并记入报告（`excluded_people` / `excluded_living_or_unknown`），不生成假亲属。
- `relationship_type`（一夫一妻、妾、再婚、同居、承祧等）与 `residence_type`（入赘/从妻居 `uxorilocal` 等）不是 GEDCOM 标准枚举，写入家庭 `NOTE`（如“关系类型：monogamous_marriage；居住类型：patrilocal”）；`uxorilocal` 不改变生物关系。

## 隐私排除

- 默认排除：`living_status` 为 `living` 或 `unknown`，或 `privacy.living` 非 `false` 的人物。
- 排除规则连带处理：家庭中只保留仍被导出的人物；`children` 中引用被排除者时跳过该子女；`partners` 中被排除者移除；若家庭无剩余有效成员则跳过家庭。报告列明被排除的 ID（或数量）与受影响家庭数。
- `--include-living`：明确用于本地私有授权副本；仍保留 `NOTE`/隐私提示不写公开文件。输出文件不要放仓库根目录公开分享。
- 即使不含在世者，导出文件仍可能含历史敏感信息（过继、非婚生、难民等）；公开前按 [分享前清单](../checklists/share-safely.md) 人工审查。

## 来源与引用

- 每个 `source` 导出为 `0 @SRC0001@ SOUR`，包含 `1 TITL`（题名）、`1 PUBL`（出版/来源说明，如有）、`1 REPO`/`1 CALN`（馆藏与档号，如有）、`1 NOTE`（完整中文引用、类型、可靠性、访问日期与 URL 如为 http(s)）；并另附 `1 NOTE [huaren:SRC0001] status=…; tier=…` 保留来源记录在库中的状态与证据层级。
- 人物/家庭/事件上的来源引用写入 `1 SOUR @SRC0001@`；无法确定具体事件时附在人物或家庭 `NOTE`。人物另有 `NOTE [huaren:P000001] status=…; tier=…`。
- 不编造 `REPO`、`CALN`、URL；`source.url` 为空时省略或写“无 URL”。
- 完整中文引用格式见 [来源引用](source-citation-zh.md)。

## 完整性报告与校验

`scripts/gedcom_export` / `scripts/gedcom_validate --completeness-vault` 报告：

- 结构：`HEAD`/`GEDC`/`VERS`/`CHAR`/`SUBM`/`TRLR` 及记录层级是否合法；
- 引用：`@I…@`/`@F…@`/`@S…@` 交叉引用是否有效、有无重复 xref；
- 关系：家庭 `HUSB`/`WIFE`/`CHIL` 与 `INDI` 的 `FAMC`/`FAMS` 是否一致、有无悬空；
- 完整性提示（非错误）：缺出生/死亡日期、缺地点、缺来源、家庭无子女、人物无家庭等，数量与清单；
- 版本一致性：7.0 与 5.5.1 的字段差异（如 `_HRRL` 自定义标签保留、`NOTE` 结构）。

校验失败（如缺少 `TRLR`、版本不支持、xref 断裂）退出码非 0；完整性提示不阻断导出，但应在 [提示词 18](../prompts/18-gedcom-export-check.md) 复核卡中说明是否补查。

## 兼容性提示

- 不同家谱软件对中文 `NAME`、附加 `NAME`、`_HRRL`/`NOTE` 的显示不同；导入后务必抽查姓名、关系、来源。
- 某些软件只看第一个 `NAME` 或忽略 `NOTE`；中文主名放第一个 `NAME`，罗马字放附加 `NAME` 并写 `NOTE`。
- 5.5.1 旧软件可能不识别 UTF-8 或中文；可另导出本地兼容副本，但不要把不完整/变形版本当母版。
- 本工具箱不做“云同步”或自动上传；导出物由用户自行保管与分享。
