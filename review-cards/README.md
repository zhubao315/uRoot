# 复核卡总索引 / Review Cards

每一份 AI 或研究者输出在进入主库、分享或发布前，都必须由人工按对应复核卡逐项检查。复核卡与 21 个编号提示词一一对应，包含四类判定：**合格输出**、**危险信号**、**人工复核** 与 **拒绝**。复核卡不是装饰性清单：任何“拒绝”项出现即整份输出作废；任何“危险信号”未澄清前不得升级证据层级或研究状态。

## 复核流程

1. 确认本次输出对应哪个提示词编号（00–20），打开对应复核卡。
2. 对照“合格输出”检查结构、来源、原文保留与不确定性标记。
3. 对照“危险信号”逐条排查，把发现的问题与位置写进研究日志。
4. 执行“人工复核”动作：访问原始来源/原图、核对关系与日期、检查隐私分级与分享范围。
5. 给出结论：通过 / 修订后通过 / 拒绝；记录复核者、日期、修改与未解缺口。
6. 如为隐私、GEDCOM 导出或发布前审查，必须附上相应脚本的实际运行结果，不得只写“已检查”。

## 21 张复核卡

| 编号与复核卡 | 对应提示词 |
|---|---|
| [00 · 研究启动与边界确认](00-start-research.md) | [prompts/00-start-research.md](../prompts/00-start-research.md) |
| [01 · 祖籍地与家族口述调查](01-ancestral-origin.md) | [prompts/01-ancestral-origin.md](../prompts/01-ancestral-origin.md) |
| [02 · 族谱扫描件分析与转录](02-jiapu-scan-analysis.md) | [prompts/02-jiapu-scan-analysis.md](../prompts/02-jiapu-scan-analysis.md) |
| [03 · 族谱世系表释读与人物关系录入](03-jiapu-lineage-reading.md) | [prompts/03-jiapu-lineage-reading.md](../prompts/03-jiapu-lineage-reading.md) |
| [04 · 中文姓名、字号与方言罗马字变体](04-chinese-name-variants.md) | [prompts/04-chinese-name-variants.md](../prompts/04-chinese-name-variants.md) |
| [05 · 历史地名与祖籍地定位](05-historical-place-resolution.md) | [prompts/05-historical-place-resolution.md](../prompts/05-historical-place-resolution.md) |
| [06 · 日期与历法换算](06-date-calendar-conversion.md) | [prompts/06-date-calendar-conversion.md](../prompts/06-date-calendar-conversion.md) |
| [07 · 迁徙事件与跨国时间线](07-migration-timeline.md) | [prompts/07-migration-timeline.md](../prompts/07-migration-timeline.md) |
| [08 · 证据分级与假设检验](08-evidence-and-hypotheses.md) | [prompts/08-evidence-and-hypotheses.md](../prompts/08-evidence-and-hypotheses.md) |
| [09 · 来源引用与检索记录](09-source-citation.md) | [prompts/09-source-citation.md](../prompts/09-source-citation.md) |
| [10 · 档案目录与在线馆藏检索](10-archive-catalog-search.md) | [prompts/10-archive-catalog-search.md](../prompts/10-archive-catalog-search.md) |
| [11 · 查档请求、到馆与回复跟进](11-archive-request-followup.md) | [prompts/11-archive-request-followup.md](../prompts/11-archive-request-followup.md) |
| [12 · 口述访谈设计、同意与匿名化](12-oral-history-interview.md) | [prompts/12-oral-history-interview.md](../prompts/12-oral-history-interview.md) |
| [13 · 海外华人反向寻根](13-overseas-reverse-tracing.md) | [prompts/13-overseas-reverse-tracing.md](../prompts/13-overseas-reverse-tracing.md) |
| [14 · 姓氏、郡望、堂号与字辈考证](14-surname-tanghao-zibei.md) | [prompts/14-surname-tanghao-zibei.md](../prompts/14-surname-tanghao-zibei.md) |
| [15 · 族谱 OCR 结果审核与纠错](15-ocr-review.md) | [prompts/15-ocr-review.md](../prompts/15-ocr-review.md) |
| [16 · 同名人物辨析与证据冲突处理](16-same-name-disambiguation.md) | [prompts/16-same-name-disambiguation.md](../prompts/16-same-name-disambiguation.md) |
| [17 · 在世者隐私与分享范围审查](17-privacy-sharing-review.md) | [prompts/17-privacy-sharing-review.md](../prompts/17-privacy-sharing-review.md) |
| [18 · GEDCOM 导出与完整性检查](18-gedcom-export-check.md) | [prompts/18-gedcom-export-check.md](../prompts/18-gedcom-export-check.md) |
| [19 · 研究缺口、未解问题与下一步计划](19-research-gaps-next-steps.md) | [prompts/19-research-gaps-next-steps.md](../prompts/19-research-gaps-next-steps.md) |
| [20 · 归档、更新日志与综合复核](20-archive-maintenance-review.md) | [prompts/20-archive-maintenance-review.md](../prompts/20-archive-maintenance-review.md) |

## 通用拒绝底线

- 编造人物、亲属关系、日期、地点、档号、馆藏、机构答复、引语或来源。
- 仅凭同名、罗马字相近、同乡、同堂号或字辈相同合并人物/宗支。
- 把 `jisi`、`adopted`、`step`、`foster`、`unknown` 等非亲生关系写成 `biological`。
- 把 `speculative` 或 `lead` 输出标成 `verified`，或伪造校验/复核/机构核验结果。
- 公开在世者或状态未知者的敏感个人资料，或绕过档案与隐私访问限制。

复核卡随提示词一起维护；修改提示词时必须同步检查对应复核卡是否仍然适用。
