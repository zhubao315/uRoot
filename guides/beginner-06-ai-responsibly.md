# 初学者 06：负责任地使用 AI（AI Responsibly）

> 适用：用 AI 助手（任何模型/平台）做转录、整理、列检索计划、翻译或写查档请求。  
> 相关：[什么是 AI 能做的与不能做的](../reference/what-ai-can-and-cannot-do.md)、[提示词索引](../prompts/README.md)、[复核卡索引](../review-cards/README.md)、[验证 AI 发现清单](../checklists/verify-ai-findings.md)

## 1. 记住一句话

**AI 是草稿助手，不是来源。** 它的输出只能放在 `lead`/`speculative` 或待复核清单，必须对照原图/原件/官方来源并由人复核后，才能进主库或升级状态。

## 2. 什么时候适合用 AI

- 把一页已核对或待核对的族谱 OCR 文本整理成“人物/关系候选表”，标出不确定字与缺页；
- 列出针对某国家/年代/方言的检索关键词（繁体/简体、罗马字、旧拼写、机构词）；
- 把一团口述/笔记整理成时间线草稿并指出矛盾（年龄、年份、地点）；
- 起草查档请求、访谈提纲、复核清单；
- 检查你的 YAML/引用格式是否齐全，或解释英文/殖民档案中的术语（仍需人工核对专名）。

## 3. 什么时候不要用 AI，或必须极度谨慎

- **不要**让 AI“补全”未知祖先、生卒、配偶、子女、字辈诗、堂号、迁徙路线、船名、档号、URL、费用或机构答复。
- **不要**把 AI 当作已核实的来源或写进 `source` 原件。
- **不要**用 AI 根据姓名相似合并人物或决定“这就是我祖先”。
- **不要**把在世者姓名/生日/住址/证件号/健康/DNA、未同意公开的口述全文、受限档案影像粘贴到外部 AI。
- **不要**用 AI 生成同意书、关系证明、伪造的“馆方确认”或绕过隐私/付费/登录。
- 涉及本地政策、法律、移民/国籍或 DNA 祖源：AI 不能给结论，请咨询相应专业人士和机构。

## 4. 正确的使用流程

```text
1. 先脱敏：去掉在世者/联系方式/证件号/受限内容；确认平台与数据政策可接受
2. 选提示词：从 prompts/00–20 或 prompts/user-templates/ 选对应任务，保留 Guard/Protocol
3. 输入信息：已知事实、原文摘录、来源清单、明确标注“未知/待核”
4. 拿草稿：要求分栏“原文/来源转述/推断/未知”，每项附来源或写未见来源
5. 自检：用对应 review-cards/NN 卡逐项检查“合格输出/危险信号/人工复核/拒绝”
6. 人工核对：打开原图/原件/官方目录逐条核实；无依据的删除或标 speculative
7. 再入库：只写已核对字段；未定内容写 hypothesis/lead；运行 validate-vault
8. 留痕：在 Research_Log.md 记用了什么提示词、模型（如知道）、日期、改了哪些
```

## 5. 提示词与复核卡怎么配合

| 你想做什么 | 提示词 | 复核卡 | 模板/工作流 |
|---|---|---|---|
| 启动研究、列问题与隐私边界 | [00](../prompts/00-start-research.md) | [00](../review-cards/00-start-research.md) | [工作流：开始](../workflows/getting-started.md) |
| 从口述/旧记录查祖籍地 | [01](../prompts/01-ancestral-origin.md) | [01](../review-cards/01-ancestral-origin.md) | [祖籍地模板](../prompts/user-templates/ancestral-origin-investigation.md)、[工作流](../workflows/ancestral-origin-investigation.md) |
| 分析族谱扫描/OCR | [02](../prompts/02-jiapu-scan-analysis.md)、[15](../prompts/15-ocr-review.md) | [02](../review-cards/02-jiapu-scan-analysis.md)、[15](../review-cards/15-ocr-review.md) | [族谱扫描模板](../prompts/user-templates/jiapu-scan-analysis.md)、[工作流](../workflows/jiapu-scan-analysis.md) |
| 读世系、同名辨析 | [03](../prompts/03-jiapu-lineage-reading.md)、[16](../prompts/16-same-name-disambiguation.md) | [03](../review-cards/03-jiapu-lineage-reading.md)、[16](../review-cards/16-same-name-disambiguation.md) | [证据复核工作流](../workflows/evidence-review.md) |
| 姓名/罗马字、地名、日期、字辈 | [04](../prompts/04-chinese-name-variants.md)、[05](../prompts/05-historical-place-resolution.md)、[06](../prompts/06-date-calendar-conversion.md)、[14](../prompts/14-surname-tanghao-zibei.md) | 对应卡 | [姓氏模板](../prompts/user-templates/surname-tanghao-junwang-zibei.md) |
| 海外反向寻根 | [13](../prompts/13-overseas-reverse-tracing.md) | [13](../review-cards/13-overseas-reverse-tracing.md) | [海外模板](../prompts/user-templates/overseas-chinese-reverse-tracing.md)、[工作流](../workflows/overseas-chinese-reverse-tracing.md) |
| 证据/假设、引用 | [08](../prompts/08-evidence-and-hypotheses.md)、[09](../prompts/09-source-citation.md) | [08](../review-cards/08-evidence-and-hypotheses.md)、[09](../review-cards/09-source-citation.md) | [证据复核](../workflows/evidence-review.md) |
| 档案检索、请求、口述 | [10](../prompts/10-archive-catalog-search.md)、[11](../prompts/11-archive-request-followup.md)、[12](../prompts/12-oral-history-interview.md) | 对应卡 | [查档工作流](../workflows/archive-request-and-follow-up.md) |
| 隐私审查、GEDCOM、缺口、维护 | [17](../prompts/17-privacy-sharing-review.md)、[18](../prompts/18-gedcom-export-check.md)、[19](../prompts/19-research-gaps-next-steps.md)、[20](../prompts/20-archive-maintenance-review.md) | 对应卡 | [分享前清单](../checklists/share-safely.md) |

## 6. 识别 AI 编造的红旗

- 给出你从未提供的精确日期、船名、档号、卷页、人名、地址、机构邮箱或“馆方回复”。
- 把所有候选确定为一个（尤其“你祖先就是某名人/某支派”）。
- 用“显然/肯定/众所周知”掩盖无来源；不写“不确定/未见来源”。
- 忽略你给的反证或把它改成支持结论。
- 引用格式看起来完整但你打不开/查不到；链接是编造的或指向首页/无关页。
- 把不同人的信息混在一个“故事”里；世系世代数或年龄明显矛盾。
- 提示词要求“保留缺口”，它却给出了完整无缺的家族树。

## 7. 出现错误怎么办

1. 回退受影响记录到 `lead`/`speculative`；如假设被证伪，改 `rejected` 并写 `decision`。
2. 保留原 AI 输出与更正说明在 `Research_Log.md`（注明提示词编号、日期、错误类型）。
3. 回原始来源重新核对；不要只让 AI“再改一版”。
4. 更新 `Open_Questions.md` 与下一步来源；必要时在复核卡/提示词反馈中提出改进（走 [CONTRIBUTING.md](../CONTRIBUTING.md)）。

## 8. 对低龄/非技术用户的一句话建议

如果你不确定该不该把某段内容给 AI：**先当作不能给**。去掉在世者姓名、电话、住址、证件、健康、私密家庭故事，只给“已故祖先 + 历史背景 + 已公开来源”；拿不准就先问家人或只自己按提示词清单做。

延伸：[用户模板](../prompts/README.md) · [验证 AI 发现清单](../checklists/verify-ai-findings.md) · [现代场景提示词 17](../prompts/17-privacy-sharing-review.md)
