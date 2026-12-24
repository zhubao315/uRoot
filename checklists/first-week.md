# 清单：第一周（First Week）

> 目标：一周内建立可用的库、明确隐私边界、完成第一次口述与来源登记。每天 20–40 分钟即可。  
> 相关：[工作流：开始使用](../workflows/getting-started.md)、[提示词 00](../prompts/00-start-research.md)、[BEGINNER 01](../guides/beginner-01-what-is-root-tracing.md)

## Day 1：建库与边界（30 分钟）

- [ ] 复制 `vault-template/` 到私人目录，改名；**不**在仓库模板/示例里写真实资料。
- [ ] 编辑 `_meta/huaren-vault.yml`：`title`、`vault_id`；真实库保持 `fictional: false`、`synthetic_marker: ""`。
- [ ] 读 [隐私与在世者](../reference/privacy-and-living-persons.md) 前两节；写下一句话隐私规则（例如：“在世者与收养/过继信息一律 private，不贴外部 AI”）。
- [ ] 在 `Privacy_and_Sharing.md` 写下分享边界：什么只自己看、什么可家庭分享、什么绝不公开。

## Day 2：问题与策略（20 分钟）

- [ ] 在 `Open_Questions.md` 写最多 3 个可回答问题（具体到人物/年代/地点/关系）。
- [ ] 在 `Research_Strategy.md` 写下已知 vs 未知（3–5 条即可）。
- [ ] 浏览 [archives/README.md](../archives/README.md)，收藏 1–2 篇与祖籍地/侨居地相关的指南；注意其核验状态。
- [ ] （可选）用提示词 00 起草首周计划，并按复核卡 00 自检。

## Day 3：第一次口述（30 分钟）

- [ ] 联系 1 位长辈，说明用途、是否记录、可拒答与隐私范围；约 20–30 分钟。
- [ ] 只问 3–5 个问题（地名怎么念？旧物件？谁出洋/哪年？字辈？祠堂/祖坟？）。
- [ ] 记录原话与不确定性，不争辩不诱导；事后 24 小时内整理摘要（见 [访谈清单](interview-elders.md)）。
- [ ] 在 `interviews/` 建 `INT0001`（化名/同意/关键主张 `moderate_signal`）。

## Day 4：登记第一批来源（30 分钟）

- [ ] 收集/翻拍 1–3 件物件或文件（旧照片、证件、族谱页、信件、墓碑），**不**损坏原件。
- [ ] 在 `sources/` 建 `SRC0001`…（无 URL 写 `null`；不编造馆藏号/日期）。
- [ ] 在 `Source_Register.md` 登记来源总表。
- [ ] 若有扫描/照片，在 `documents/` 建 `DOC0001`，附件放 `attachments/originals/`（相对路径）。

## Day 5：建立最小人物/家庭（20 分钟）

- [ ] 在 `people/` 建 1 位**已故**祖先 `P000001`（`status: lead`、`evidence_tier: speculative` 或按实际），填姓名原文/主名/生卒原文（日期用 vault-date，不硬凑公历）。
- [ ] 在 `families/` 建对应家庭；子女写 `relation_type`；非亲生写 `note`；确保 `family_ids` 与家庭互反。
- [ ] 在 `places/` 建祖籍地 `PLACE0001`（保留原文；今映射标待核）。
- [ ] 运行 `scripts/validate-vault /path/to/my-vault`，修完报错（不知道的留空/`null`，不补造）。

## Day 6：学一个工具/工作流（20 分钟）

- [ ] 选一个：日期换算（`calendar_convert`）、姓名候选（`name_match`）、地名线索（`place_resolve`）、OCR 草稿（`ocr_pipeline`）。
- [ ] 跑一次示例命令；阅读对应 reference 与工作流。
- [ ] 把结果里**不确定/待核**的写进 `Open_Questions.md`，不急着升级状态。

## Day 7：回顾与下一步（20 分钟）

- [ ] 在 `Research_Log.md` 写本周完成、未决、下周 1–3 件事。
- [ ] 检查隐私：库内没有真实 PII 写入公开位置；在世者 `private`；口述同意范围已记。
- [ ] 再跑一次 `scripts/validate-vault`。
- [ ] 选择下一条主路径：[祖籍地调查](../workflows/ancestral-origin-investigation.md) / [族谱扫描分析](../workflows/jiapu-scan-analysis.md) / [海外反向寻根](../workflows/overseas-chinese-reverse-tracing.md)。

## 完成标准（做到这些就算成功的一周）

- [ ] 有可运行的库并通过 `validate-vault`。
- [ ] 有 1 个以上真实来源、1 个以上已故人物与家庭、至少 1 次口述记录。
- [ ] 知道哪些是已知、哪些是线索/未知，没有编造。
- [ ] 知道下周要查的 1–3 个具体事情。
