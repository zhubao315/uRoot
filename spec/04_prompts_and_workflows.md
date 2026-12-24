# 04 · 提示词、复核卡与工作流 / Prompts, Review Cards and Workflows

- 状态：v1.0 已实现（21 提示词、21 复核卡、4 模板、10 工作流）
- 相关：[prompts/README.md](../prompts/README.md)、[review-cards/README.md](../review-cards/README.md)、[workflows/](../workflows/getting-started.md)

## 设计目标

1. 让普通家庭研究者能直接复制使用，不需要学习提示词工程。
2. 让 AI 代理按固定步骤产出可检查的草稿，而不是自由编写“家族故事”。
3. 把每个提示词绑定到一张复核卡：没有人工复核，输出不得进入主库或升级状态。
4. 覆盖华人寻根的核心难点：中文姓名与方言罗马字、历史地名、历法、族谱世系与非亲生关系、跨国两端证据、同名辨析与隐私。

## 七字段结构

每个 `prompts/NN-slug.md` 含 frontmatter：`prompt_id`（`00`–`20`）、`title`、`audience: [human, agent]`、`language: zh-CN`、`updated`。正文必须按以下顺序包含七个 `##` 字段：

| 字段 | 作用 | 校验要点 |
|---|---|---|
| `Goal` | 这次任务要解决什么 | 非空、≥20 字符 |
| `Metric` | 合格输出的可检查标准 | 给出结构化产出与至少一个量化/枚举要求 |
| `Direction` | 方法取向、语言与价值边界 | 中文优先、原始值优先、两端并进等 |
| `Verify` | 如何核验与自检 | 要求落到具体来源/字段/工具 |
| `Guard` | 禁止事项 | ≥60 字符，含“不得编造”“人工复核” |
| `Iterations` | 最多几轮、每轮目标 | 限制轮次并允许保留缺口 |
| `Protocol` | 可执行步骤 | 必须有编号或项目符号列表 |

校验器 `scripts/validate-prompts` 还检查：恰好 21 个编号文件、无重复/越界编号、`不得编造` 与 `人工复核` 出现在正文、`Protocol` 有步骤、无 `{{`、`TODO`、`TBD` 等未解决占位符。

## 21 个编号提示词

| 编号 | 文件 | 目标 | 复核卡 |
|---|---|---|---|
| 00 | `00-start-research.md` | 研究启动、研究问题、隐私边界与首周行动 | `review-cards/00-start-research.md` |
| 01 | `01-ancestral-origin.md` | 祖籍地候选与口述/文献地名 | `review-cards/01-ancestral-origin.md` |
| 02 | `02-jiapu-scan-analysis.md` | 族谱扫描件与 OCR 草稿逐页分析 | `review-cards/02-jiapu-scan-analysis.md` |
| 03 | `03-jiapu-lineage-reading.md` | 世系表释读、人物与家庭候选、非亲生关系 | `review-cards/03-jiapu-lineage-reading.md` |
| 04 | `04-chinese-name-variants.md` | 中文名、字号、谱名、方言罗马字变体 | `review-cards/04-chinese-name-variants.md` |
| 05 | `05-historical-place-resolution.md` | 历史县府州村与今地名映射、同名反证 | `review-cards/05-historical-place-resolution.md` |
| 06 | `06-date-calendar-conversion.md` | 年号/民国/干支/农历换算与精度 | `review-cards/06-date-calendar-conversion.md` |
| 07 | `07-migration-timeline.md` | 迁徙事件、路线与跨国时间线 | `review-cards/07-migration-timeline.md` |
| 08 | `08-evidence-and-hypotheses.md` | 证据分级、支持/反证与假设检验 | `review-cards/08-evidence-and-hypotheses.md` |
| 09 | `09-source-citation.md` | 来源记录、中文引用与阴性检索记录 | `review-cards/09-source-citation.md` |
| 10 | `10-archive-catalog-search.md` | 档案目录检索、关键词与候选档号 | `review-cards/10-archive-catalog-search.md` |
| 11 | `11-archive-request-followup.md` | 查档请求草稿、联系核实与回复跟进 | `review-cards/11-archive-request-followup.md` |
| 12 | `12-oral-history-interview.md` | 口述访谈提纲、同意、匿名化与创伤伦理 | `review-cards/12-oral-history-interview.md` |
| 13 | `13-overseas-reverse-tracing.md` | 海外记录与祖籍地记录的跨海证据矩阵 | `review-cards/13-overseas-reverse-tracing.md` |
| 14 | `14-surname-tanghao-zibei.md` | 姓氏、郡望、堂号、字辈诗考证 | `review-cards/14-surname-tanghao-zibei.md` |
| 15 | `15-ocr-review.md` | OCR 结果审核、纠错建议与不确定性保留 | `review-cards/15-ocr-review.md` |
| 16 | `16-same-name-disambiguation.md` | 同名/近音人物辨析，防止误合并 | `review-cards/16-same-name-disambiguation.md` |
| 17 | `17-privacy-sharing-review.md` | 在世者、敏感内容与分享范围审查 | `review-cards/17-privacy-sharing-review.md` |
| 18 | `18-gedcom-export-check.md` | GEDCOM 7.0.18/5.5.1 导出、校验与完整性 | `review-cards/18-gedcom-export-check.md` |
| 19 | `19-research-gaps-next-steps.md` | 研究缺口盘点与下一步优先级 | `review-cards/19-research-gaps-next-steps.md` |
| 20 | `20-archive-maintenance-review.md` | 校验、更新日志、人工复核与发布决定 | `review-cards/20-archive-maintenance-review.md` |

## 复核卡（Review Cards）

每张 `review-cards/NN-slug.md` 含：

- 对应提示词编号/文件名、复核重点与使用方式；
- **合格输出**：可检查的结构、来源、原文保留与不确定性要求；
- **危险信号**：编造、无来源精确值、错误升级、隐藏反证等；
- **人工复核**：逐项抽查原始来源/原图、关系类型、日期精度、姓名变体与隐私；
- **拒绝**：出现任一底线违规即任务作废并重做。

校验器要求每张卡含 `合格输出`、`危险信号`、`人工复核`、`拒绝`、≥350 字符、引用对应提示词编号，并在 `review-cards/README.md` 中被链接。

## 4 个可复制用户模板

位于 `prompts/user-templates/`，均可直接复制给任意 AI 助手：

| 文件 | 场景 | 关键设计 |
|---|---|---|
| `ancestral-origin-investigation.md` | 祖籍地调查 | 多候选、保留原文/方言地名、反证与下一步来源 |
| `jiapu-scan-analysis.md` | 族谱扫描件/OCR 分析 | 逐页版式、`[?]` 不确定标记、关系候选、不得升级草稿 |
| `overseas-chinese-reverse-tracing.md` | 海外华人反向寻根 | 海外/祖籍地证据矩阵、姓名变体、至少两项独立信息 |
| `surname-tanghao-zibei.md` | 姓氏/郡望/堂号/字辈考证 | 逐字字辈诗、本支 vs 通用、拒绝网络附会 |

每个模板 frontmatter 含 `copy_ready: true`、`template_id`、`title`、`use_case`、`updated`；正文含 `## 使用方法`、`## 可复制提示词`，代码块 ≥250 字符并含 `{{`/`}}`、`不得编造`、`人工复核`；并在 `prompts/README.md` 中被链接。

## 工作流（10 个）

工作流把提示词、模板、工具、校验器与人工检查点串成端到端流程：

1. [getting-started.md](../workflows/getting-started.md)
2. [ancestral-origin-investigation.md](../workflows/ancestral-origin-investigation.md)
3. [jiapu-scan-analysis.md](../workflows/jiapu-scan-analysis.md)
4. [overseas-chinese-reverse-tracing.md](../workflows/overseas-chinese-reverse-tracing.md)
5. [surname-tanghao-zibei.md](../workflows/surname-tanghao-zibei.md)
6. [historical-place-resolution.md](../workflows/historical-place-resolution.md)
7. [date-calendar-normalization.md](../workflows/date-calendar-normalization.md)
8. [evidence-review.md](../workflows/evidence-review.md)
9. [migration-timeline.md](../workflows/migration-timeline.md)
10. [archive-request-and-follow-up.md](../workflows/archive-request-and-follow-up.md)

每个工作流包含：适用场景、输入、步骤（含对应提示词/模板）、工具命令、人工复核检查点、输出与禁止事项。

## 执行模型

```text
用户/代理 → 读库与提示词 → 按 Protocol 产出草稿 → 对应复核卡自检
         → 人工对照原始来源复核 → 通过才写入/升级 → validate-vault
```

- **Iterations** 是上限，不是必须用完；证据不足时允许保留 gap 与多候选。
- AI 不直接改主数据；写入由用户或经人工确认的代理执行，并记录变更。
- 任何“拒绝”项出现，输出作废；不得通过润色绕过。

## 新增与修改提示词

- 编号固定 00–20；如需新主题，先建新编号提案并更新 spec、README、复核卡与测试，不占用已有编号。
- 修改提示词后同步检查复核卡是否仍适用；运行 `scripts/validate-prompts`。
- 用户模板新增须在 `prompts/README.md` 链接，并更新校验器/测试中的必需模板列表。
