# 工作流：历史地名解析（Historical Place Resolution）

> 适用：把族谱、墓碑、侨批、户籍或海外记录中的旧地名/方言地名转成可检索的今地名候选，并保留原文与不确定性。  
> 相关：[reference/historical-place-mapping.md](../reference/historical-place-mapping.md)、[提示词 05](../prompts/05-historical-place-resolution.md)、[复核卡 05](../review-cards/05-historical-place-resolution.md)、[数据表](../data/places/historical-places.yml)

## 输入

- 地名原文与上下文（人物、年代、资料类型、出现位置）。
- 已知的府/县/乡/村、方言群、迁移路线或侨居地。
- 已查过的方志/地图/族谱线索与阴性结果。

## 步骤

1. **拆解原文结构**：识别层级与通名（省/府/州/厅/县/乡/都/图/里/保/村/墟/港/埠）；圈出异体字、俗写、方言字、疑似近音字。
2. **识别泛称/地标/路线节点**：如“南洋”“金山”“唐山”“厦门码头”“汕头港”“海峡殖民地”“荷属东印度”“法属印度支那”“日治州厅”——这些不能直接当现代行政区。
3. **运行保守工具**：
   ```bash
   scripts/place_resolve "福建泉州府同安縣樟溪鄉"
   scripts/place_resolve "廣東廣州府新寧縣"
   ```
   阅读输出：`matches`、`substring_matches`、`requires_verification`、`candidates[].certainty`/`mapping_type`；子串命中只作线索，`approximate/split/umbrella/uncertain` 必须人工核对。
4. **查权威沿革**：通过 [地方志指南](../archives/chinese/mainland/03-gazetteers.md) 找旧志、新志、地名志、区划沿革；对其他省份/地区参照对应指南或官方地名资料（不凭记忆断言）。
5. **列出候选与反证**：每个候选写：历史全称/层级、今可能位置（到县/区，能到镇/村则注明依据）、`mapping_type`、`certainty`、依据来源、反证（同名村/撤并/侨乡异地同名/方言近音）、下一步核对。
6. **AI 可选整理**：把已收集的候选、来源摘录与原文交给 [提示词 05](../prompts/05-historical-place-resolution.md)，要求列多候选、反证、引用，不得只给单一“正确答 案”；按 [复核卡 05](../review-cards/05-historical-place-resolution.md) 检查。
7. **互证**：墓碑（“某县某乡”）、族谱谱序、侨批地址、方志、祠堂碑、同乡会/会馆名册、家族口述。至少两类独立来源一致前，主库只保留候选。
8. **写入 `place` 与引用**：`names` 保留历史原文（`status: historical`）与今名（`status: current`，仅确定时）；`historical_hierarchy` 保留旧层级；`modern_mapping` 每项标 `verification: needs_verification` 或核对后状态与依据；不确定坐标写 `null`。人物/迁徙/事件 place 引用保留 `raw` 与可选 `place_id`。
9. **记录阴性结果与冲突**：查过却找不到的县/村名，以及不同来源地名不一致（同安 vs 厦门、澄海 vs 汕头），写入笔记/`hypothesis`。

## 人工复核检查点

- [ ] 原文是否逐字保留（含繁体/异体/俗字）？
- [ ] 是否把泛称、港口、租界、殖民地泛称误当具体县村？
- [ ] 子串命中是否被误当精确匹配？
- [ ] 是否列出同名/撤并/迁治/方言近音等反证？
- [ ] 今地名映射是否标了依据与不确定状态？
- [ ] 是否避免凭 AI/记忆编造沿革年份与坐标？

## 输出

- 更新后的 `place` 实体（原文 + 历史层级 + 候选今映射 + 来源 + 反证）。
- 地名候选比较表与下一步核查清单（具体志书/地图/档案目录）。
- 相关人物/迁徙记录的 `place` 引用更新（保留 `raw`）。

## 禁止事项

- 不用今地名覆盖或删掉原文地名。
- 不给不确定的村名填精确坐标或“祖籍村已确认”。
- 不编造行政区划沿革、撤并年份、志书引文或档号。
- 不因 AI “最可能”就排除其他候选。
