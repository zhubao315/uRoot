# 迁徙事件与路线 / Migration Events

> 适用：记录与解释家族迁徙（村→县→港口→侨居地、再迁徙、返乡、强制迁移）。  
> 相关：[海外华人总论](../archives/diaspora/chinese-diaspora-research.md)、[工作流：迁徙时间线](../workflows/migration-timeline.md)、[提示词 07](../prompts/07-migration-timeline.md)

## 迁徙是多段事件，不是一句“下南洋”

“下南洋”“闯关东”“走西口”“过金山”是宏观说法，家族史需要拆成可核实的**分段**：

1. **祖籍地内迁徙**：村→乡→县→港口/商埠（如从同安樟溪到厦门、从澄海到汕头、从台山到香港/广州）。
2. **出境/登船**：口岸、船公司、船名、日期、登记姓名、同行人、护照/入境证/船单。
3. **抵达与入境**：入境口岸、检查站、入境登记、移民局/海关、隔离/扣留记录。
4. **侨居地内迁徙**：种植园、矿场、铁路、城市街区、会馆/方言群聚居区。
5. **回迁/往返/接眷**：侨批、汇款、回乡记录、配偶子女抵达、二次移民。
6. **强制或危机迁徙**：排华驱逐、战争、难民安置、千里搬迁、土地改革/集体迁移等（敏感记录需隐私处理）。

每段应分别建 `migration` 实体，附日期、起点/终点原文与 `place_id`、依据与不确定性；不要用一条记录混合多个阶段。

## `migration` 字段

```yaml
id: MIG0001
entity_type: migration
title: 陈金木 1938 年由同安赴新加坡（虚构）
status: reviewed
evidence_tier: moderate_signal
migration_type: overseas        # internal | overseas | return | forced | unknown
person_ids: [P000009]           # 非空；不确定时可先写 hypothesis 关联
date: {raw: 1938年, calendar: gregorian, year: 1938, precision: year}
from_place: {raw: 福建同安樟溪（虚构）, place_id: PLACE0001}
to_place: {raw: 新加坡（虚构）, place_id: PLACE0005}
route_note: 据口述与入境登记摘要；船名未详，不补造。
source_ids: [SRC0003, SRC0004]
```

规则：

- `person_ids` 至少一个；若迁徙者身份尚未确认，在 `hypothesis` 中写明“哪条记录可能属于谁”，不要先合并。
- `date` 使用 vault-date（保留原历法与精度）；知道“约 1938 年”就写 `precision: year` 或 `certainty: range`，不要伪造月日。
- 起点/终点保留原文 `raw`；`place_id` 只在有对应 `place` 实体时填，否则写 `null` 并在 `route_note` 说明。
- 路线细节（船名、船公司、港口、途经地、同行人、费用）写 `route_note` 或另建来源/事件；没有证据就写“未详”。
- 出生地、居住地与迁徙方向可能冲突；以来源时间与语境为准，不强行统一。

## 常见迁徙语境与档案入口

| 语境 | 时间 | 起点/终点线索 | 常见记录 | 对应指南 |
|---|---|---|---|---|
| 闽粤“下南洋” | 19 世纪中叶–20 世纪中叶 | 厦门/汕头/海口/香港→新加坡、槟城、巴达维亚、曼谷、马尼拉、西贡 | 船单、入境登记、侨批、会馆名册、种植园/矿场档案 | [新加坡](../archives/diaspora/singapore.md)、[马来西亚](../archives/diaspora/malaysia.md)、[印尼](../archives/diaspora/indonesia.md)、[泰国](../archives/diaspora/thailand.md) |
| 契约华工 | 19 世纪 | 厦门/澳门/香港/广州→古巴、秘鲁、加勒比、南美 | 契约、船单、种植园/铁路公司记录、领事/公证档案 | [拉丁美洲](../archives/diaspora/latin-america-chinese.md) |
| 北美/澳洲淘金与铁路 | 19 世纪中–20 世纪初 | 广东四邑/珠三角→旧金山、维多利亚、悉尼等 | 入境/人头税、人口普查、铁路/矿场、排华案件、归化 | [美国](../archives/diaspora/united-states-chinese.md)、[加拿大](../archives/diaspora/canada-chinese.md)、[澳大利亚](../archives/diaspora/australia-chinese.md) |
| 一战华工/海员 | 1910s–1940s | 山东/河北/天津/上海/香港/新加坡→欧洲、美洲 | 劳工团名册、海员登记、船单、市政/港口档案 | [欧洲](../archives/diaspora/europe-chinese.md) |
| 印支离散 | 1970s–1990s | 越南/柬埔寨/老挝→难民营→美加澳欧 | 难民安置档案、营区记录、口述、社团 | [越南与柬埔寨](../archives/diaspora/vietnam-cambodia.md) |
| 台海与两岸 | 1949 前后 | 大陆→台湾/香港/海外 | 户籍、入境/出境、军籍/眷村、侨务档案 | [台湾](../archives/chinese/taiwan/archives.md)、[香港](../archives/chinese/hong-kong/archives.md) |
| 大陆内部迁徙 | 明清–当代 | 晋南→华北、山东→东北、东南沿海→内陆、三线建设等 | 族谱、方志、户籍、单位档案、口述 | [地方志](../archives/chinese/mainland/03-gazetteers.md)、[户籍与民事](../archives/chinese/mainland/04-household-civil-records.md) |

> 上表仅作检索方向；各篇指南均标注 `desk_checked`，具体馆藏与规则需按指南核实。

## 时间线重建原则

1. **每条记录只放确定/原文信息**：日期、地点、来源、原文拼写。解释放推理列/`route_note`。
2. **区分“同一人不同次”与“不同人”**：多次出洋/返乡、兄弟同船、父子先后出发很常见；用年龄、父母名、同行人、职业、登记号区分。
3. **注意往返**：华侨常多次往返；“final arrival”前可能有数次短期回乡。返乡后再出洋要另建记录。
4. **不强行补路线**：不知道船名、港口或途经地就留空；可从侨批邮戳、会馆登记、移居地记录反推，但标为推测。
5. **证伪**：若“1880 年已在该地”的记录与“1890 年才出境”冲突，保留矛盾并列为待查假设，不悄悄改年份。
6. **隐私**：近年在世者的迁徙、难民、非法入境/逾期居留等记录必须 `private`、`sensitive: true`；公开分享前移除身份细节。

## 与时间线结合

`vault-template/Timeline.md` 或库内总时间线按年份列出：事件、日期原文、规范化日期、地点原文、来源、证据层级、状态。迁徙事件与出生、婚姻、死亡、职业、报刊报道、归化、兵役等一起看，才容易发现年龄矛盾、时间线不可能与同名混淆。

## 常见错误

- 把“南洋”直接填成“新加坡”（泛称不等于具体地点）。
- 把入境记录中的登记日期当作出生/出发日期。
- 把船单上的同行人自动当亲属（可能是同乡、契约同伴或陌生人）。
- 把“约 1938 年”转成 1938-01-01。
- 忽略返乡/再出洋，导致时间线“人同时出现在两地”。
- 用 21 世纪行政地图去套 19 世纪航线与港口名称。
- 在公开文件写入在世者护照号、签证号、住址或难民个案编号。

## 延伸

- [历史地名映射](historical-place-mapping.md) · [历法换算](calendar-conversion.md)
- [证据与置信度](evidence-and-confidence.md) · [来源引用](source-citation-zh.md)
- [工作流：迁徙时间线](../workflows/migration-timeline.md) · [海外反向寻根工作流](../workflows/overseas-chinese-reverse-tracing.md)
