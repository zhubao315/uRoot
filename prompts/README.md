# 21 个编号提示词与 4 个可复制模板 / Prompts

本目录包含 21 个编号提示词（00–20），每个都包含七个固定字段：`Goal`、`Metric`、`Direction`、`Verify`、`Guard`、`Iterations`、`Protocol`。提示词中文优先，面向中国大陆、港澳台与海外华人寻根；它们可被人阅读，也可由 AI 代理按步骤执行。每个提示词都对应 `review-cards/` 下的一张复核卡，输出必须经人工复核后才能写入或升级为已确认事实。

## 使用原则

- **先读库再执行**：运行前先看 `vault-template/` 的字段、`AGENTS.md` 的规则与研究日志，不要把提示词当作脱离来源的写作任务。
- **只产出草稿**：提示词输出不得自动覆盖主数据、不得自动升级证据层级或研究状态、不得自动合并人物。
- **七字段含义**：`Goal` 要解决什么；`Metric` 合格产出的可检查标准；`Direction` 方法取向；`Verify` 如何核验；`Guard` 禁止事项；`Iterations` 最多几轮及每轮目标；`Protocol` 具体步骤。
- **复核卡优先**：任何输出先对照对应复核卡的“合格输出/危险信号/人工复核/拒绝”。

## 编号提示词（00–20）

| 编号 | 提示词 | 用途 | 复核 |
|---|---|---|---|
| 00 | [研究启动与边界确认](00-start-research.md) | 项目启动、研究章程、首周行动 | 复核卡 00 |
| 01 | [祖籍地与家族口述调查](01-ancestral-origin.md) | 祖籍地候选、口述与文献地名 | 复核卡 01 |
| 02 | [族谱扫描件分析与转录](02-jiapu-scan-analysis.md) | 族谱扫描件与 OCR 草稿分析 | 复核卡 02 |
| 03 | [族谱世系表释读与人物关系录入](03-jiapu-lineage-reading.md) | 世系表释读、人物与家庭候选 | 复核卡 03 |
| 04 | [中文姓名、字号与方言罗马字变体](04-chinese-name-variants.md) | 字号、谱名、方言罗马字变体 | 复核卡 04 |
| 05 | [历史地名与祖籍地定位](05-historical-place-resolution.md) | 历史县府州村与今地名映射 | 复核卡 05 |
| 06 | [日期与历法换算](06-date-calendar-conversion.md) | 年号、民国、干支、农历换算 | 复核卡 06 |
| 07 | [迁徙事件与跨国时间线](07-migration-timeline.md) | 迁徙事件与跨国时间线 | 复核卡 07 |
| 08 | [证据分级与假设检验](08-evidence-and-hypotheses.md) | 证据分级、假设与反证 | 复核卡 08 |
| 09 | [来源引用与检索记录](09-source-citation.md) | 来源记录与中文引用 | 复核卡 09 |
| 10 | [档案目录与在线馆藏检索](10-archive-catalog-search.md) | 档案目录检索与日志 | 复核卡 10 |
| 11 | [查档请求、到馆与回复跟进](11-archive-request-followup.md) | 致档案馆/社团的查档请求 | 复核卡 11 |
| 12 | [口述访谈设计、同意与匿名化](12-oral-history-interview.md) | 口述访谈提纲、同意与匿名化 | 复核卡 12 |
| 13 | [海外华人反向寻根](13-overseas-reverse-tracing.md) | 海外家族反向追溯祖籍地 | 复核卡 13 |
| 14 | [姓氏、郡望、堂号与字辈考证](14-surname-tanghao-zibei.md) | 郡望、堂号、字辈诗考证 | 复核卡 14 |
| 15 | [族谱 OCR 结果审核与纠错](15-ocr-review.md) | OCR 结果人工审核与纠错 | 复核卡 15 |
| 16 | [同名人物辨析与证据冲突处理](16-same-name-disambiguation.md) | 同名人物辨析与防误合 | 复核卡 16 |
| 17 | [在世者隐私与分享范围审查](17-privacy-sharing-review.md) | 在世者隐私与分享范围审查 | 复核卡 17 |
| 18 | [GEDCOM 导出与完整性检查](18-gedcom-export-check.md) | GEDCOM 7.0.18/5.5.1 导出检查 | 复核卡 18 |
| 19 | [研究缺口、未解问题与下一步计划](19-research-gaps-next-steps.md) | 研究缺口与下一步优先级 | 复核卡 19 |
| 20 | [归档、更新日志与综合复核](20-archive-maintenance-review.md) | 归档、更新日志与综合复核 | 复核卡 20 |

## 4 个可复制用户模板

以下模板可直接复制粘贴给任意 AI 助手，含 `{{占位符}}` 与“不得编造 / 人工复核”护栏：

| 模板 | 使用场景 |
|---|---|
| [祖籍地调查可复制提示词](user-templates/ancestral-origin-investigation.md) | 从口述/旧地名/侨批线索列祖籍候选、反证与下一步 |
| [族谱扫描件分析可复制提示词](user-templates/jiapu-scan-analysis.md) | 对族谱扫描件/OCR 做保守逐页转录与关系候选 |
| [海外华人反向寻根可复制提示词](user-templates/overseas-chinese-reverse-tracing.md) | 从海外英文/方言姓名、社团、墓碑反向追溯祖籍地 |
| [姓氏、郡望、堂号与字辈考证可复制提示词](user-templates/surname-tanghao-junwang-zibei.md) | 核对郡望/堂号说法与字辈诗，区分本支证据与通用附会 |

## 目录校验

运行 `scripts/validate-prompts` 会检查：21 个编号提示词齐全且编号 00–20、七字段顺序与长度、`不得编造`/`人工复核` 护栏、Protocol 含可执行步骤、无残留占位符、每张复核卡的四类判定与字数、4 个模板的 frontmatter/代码块/占位符/护栏，以及本 README 是否链接全部文件。

## 常见误用

- 把提示词要求 AI “补全”缺失世系或“润色”成完整家族史：禁止，缺失就保留缺口。
- 只执行 `Metric` 而不执行 `Guard`：任何“拒绝”项出现即输出作废。
- 把 AI 给出的馆藏/网址/档号直接当事实：必须由人打开官网或原始来源核实，并记录核验日期。
- 未获授权把在世者信息或受限档案图像粘贴到外部 AI 服务：应先在本地匿名化，或仅提供不含个人识别信息的摘要。
