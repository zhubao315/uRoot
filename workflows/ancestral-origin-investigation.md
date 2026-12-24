# 工作流：祖籍地调查（Ancestral Origin Investigation）

> 适用：只知道“福建同安”“潮州澄海”“梅县”“台山”等口述/旧记录地名，或方言读音，想确定可查证的祖籍县/乡镇/村候选。  
> 相关：[提示词 01](../prompts/01-ancestral-origin.md)、[复核卡 01](../review-cards/01-ancestral-origin.md)、[用户模板：祖籍地调查](../prompts/user-templates/ancestral-origin-investigation.md)、[历史地名映射](../reference/historical-place-mapping.md)

## 输入

- 口述或文献中的地名原文（含异体/方言字/俗称/泛称）、出现语境与年代（谱序、墓碑、侨批、证件、口述）。
- 已知方言群、姓氏/字辈、祠堂/堂号/郡望（如有）、迁出年代、出发港口、侨居地。
- 已有来源（照片、族谱页、证件、信件）与已做的查证（没有就写无）。

## 步骤

1. **逐字固定原文**：在 `places/` 新建 `place` 草稿或在笔记写“地名原文卡”：原文、来源、日期、说话人/文件语境、繁体/异体字。不要先改成今地名。
2. **做口述追问**（可选但强烈建议）：读法、所属县/乡、附近河流/桥/庙/祠堂、赶集地点、邻村、迁出年代、方言群、是否写过其他字。见 [访谈清单](../checklists/interview-elders.md)。
3. **必要时提出给 AI**：使用 [用户模板：祖籍地调查](../prompts/user-templates/ancestral-origin-investigation.md) 或 [提示词 01](../prompts/01-ancestral-origin.md)，填入原文、已知上下文与来源列表；注明不要编造。要求输出：候选层级、依据、反证/风险、下一步查法。
4. **自检 AI 输出**：按 [复核卡 01](../review-cards/01-ancestral-origin.md) 与 [验证 AI 发现清单](../checklists/verify-ai-findings.md)：是否把泛称当具体地点？是否编造沿革？是否忽略同名？
5. **工具验证**：
   ```bash
   scripts/place_resolve "福建泉州府同安縣樟溪鄉"
   scripts/place_resolve "潮州府澄海县"
   ```
   工具只给保守线索与 `requires_verification: true`；不输出坐标，不改写原文。
6. **查历史与今地名**：
   - 用 [archives/chinese/mainland/03-gazetteers.md](../archives/chinese/mainland/03-gazetteers.md) 与 [02-jiapu.md](../archives/chinese/mainland/02-jiapu.md) 找府县志、地名志、族谱；
   - 列出同名县/村、撤并、迁治、方言近音字；记录阴性结果；
   - 对每个候选写出：历史层级、今可能位置、依据、反证、置信提示。
7. **写入 `place` 与关联实体**：保留 `names` 原文；`historical_hierarchy`；`modern_mapping` 标 `verification: needs_verification`；在 `person`/`migration`/`event` 的 place 字段保留 `raw` 并可引用 `place_id`。把未决问题写 `Open_Questions.md` 或 `hypothesis`。
8. **尝试互证**：族谱（堂号/字辈/支派）、墓碑（“某县某乡”）、侨批地址、祠堂/会馆记录、方志。至少两类独立线索支持前，不把候选当确定祖籍村。

## 人工复核检查点

- [ ] 原文地名逐字保留（含异体/俗写/繁体）？
- [ ] 区分了泛称（南洋、唐山、金山）、路线节点（厦门码头）与行政地名？
- [ ] 每个“今地名”都标了不确定性、依据与反证？
- [ ] 工具子串命中没有被误当精确匹配？
- [ ] 没有只凭一个网络族谱或 AI 说法确定祖籍村？

## 输出

- `place` 实体（保留原文 + 候选映射 + 依据/反证）。
- 口述追问记录与阴性检索记录。
- 更新后的 `Open_Questions.md`/`hypothesis` 与下一步来源清单（县/村/方志/族谱）。

## 禁止事项

- 不编造古地名沿革、撤并年份、坐标或“权威结论”。
- 不把方言近音字悄悄改成标准化地名。
- 不把“同安/澄海/台山”直接等同于某个具体村。
- 不在公开材料中写出在世者住址或可反推身份的地名组合（村+职业+年龄）。
