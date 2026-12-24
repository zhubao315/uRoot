# 工作流：证据复核（Evidence Review）

> 适用：定期复核库内记录的证据层级、研究状态、假设与反证；在分享/导出前做质量检查；审阅 AI 或他人的研究草稿。  
> 相关：[证据与置信度](../reference/evidence-and-confidence.md)、[提示词 08](../prompts/08-evidence-and-hypotheses.md)、[提示词 16](../prompts/16-same-name-disambiguation.md)、[复核卡 08](../review-cards/08-evidence-and-hypotheses.md)

## 输入

- 待复核的实体或记录集（人物、家庭关系、日期、地点、假设）。
- 相关来源与原文/原图。
- AI 草稿或他人研究（如有），及其提示词编号/版本。

## 步骤

1. **选取范围**：一次只复核一个小集合（如 1 个家庭 + 相关假设，或 1 个假设链）；记录复核人（可用化名/角色）与日期。
2. **原子化主张**：把“陈金木 1938 年从同安到新加坡并改名 Tan Kim Bok”拆成多条（出洋年份/起点/抵达记录/身份对应/职业），每条分别有来源、证据层级、状态。
3. **核对原始来源**：逐一打开原图/原件/官方目录；核对引文、页码、原文拼写、日期、关系类型、上下文。不能打开的，标“未见原件/待核”，不假设。
4. **判断独立性与层级**：
   - 同一族谱影印/转抄 = 1 个来源；口述若依据同一记录不是独立旁证；
   - 直接原始记录支持该主张 → `strong_signal`；二手/间接/部分 → `moderate_signal`；仅推测/AI/网络族谱/姓名相似 → `speculative`；
   - 身份对应（A = B）本身通常是 `moderate_signal`，即使两端记录各自是强证据。
5. **找反证**：年龄、时间线、地点、父母/配偶/兄弟名、方言群、职业是否矛盾；是否可能是同名不同人；是否只搜了支持自己的证据？
6. **AI 辅助（可选）**：用 [提示词 08](../prompts/08-evidence-and-hypotheses.md) 或 [提示词 16](../prompts/16-same-name-disambiguation.md) 列出支持/反证/待查字段；要求区分原文/转述/推断/未知，并给复核清单。按 [复核卡 08](../review-cards/08-evidence-and-hypotheses.md) 与 [验证 AI 发现清单](../checklists/verify-ai-findings.md) 自检；AI 意见不能作为来源。
7. **决定状态**（按硬规则）：
   - `verified`：`strong_signal` + 多源独立互证 + 人工复核 + 反证已处理；
   - `corroborated`：至少两个独立来源支持，但无 strong 或仍有未解反证；
   - `reviewed`：已人工核对来源，但证据仍有限；
   - `lead`/`transcribed`：尚未复核；
   - `rejected`：被证据否定或无法成立，必须写非空 `decision` 理由。
8. **更新假设**：写清支持/反证条目（合法 `source_id` + `summary`）、`test_plan`、`decision`；保留被拒绝的假设与理由，不删除。
9. **同名人物处理**：对候选只写 `hypothesis` 或“排除/待查”，**不合并人物记录**；保留各自 ID 与区别字段。
10. **运行校验与记录**：
    ```bash
    scripts/validate-vault /path/to/my-vault
    ```
    在 `Research_Log.md` 记录本次复核范围、变更、未决问题；如状态降级，写清原因。

## 人工复核检查点

- [ ] 每条主张有明确来源，且已核对原文/原件（或标明未见）？
- [ ] 证据层级与来源类型（reliability）没有混淆？
- [ ] “多源”是否真正独立？有没有同一抄本/同一口述循环？
- [ ] 是否考虑了反证与同名可能？
- [ ] `verified` 是否同时满足 strong + 多源互证 + 人工复核？不确定时是否保持 `corroborated`/`reviewed`？
- [ ] 非亲生关系是否有原文依据与 `note`？
- [ ] AI 生成的结论是否被当来源或直接升级？

## 输出

- 更新后的 `status`/`evidence_tier`、`hypothesis`、`source` 与复核日志。
- 未决问题与下一步查法清单。
- 若复审导致降级/否定，保留 `rejected` 记录与理由。

## 禁止事项

- 不把 AI 输出、网络族谱或同源转抄算作独立来源。
- 不为了“完成家谱”而升级状态、补全日期/人物或合并同名。
- 不删掉反证或被否定的假设。
- 不让复核流于形式：`reviewed_by` 必须对应真实人工核对。
