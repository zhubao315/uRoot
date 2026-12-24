# 工作流：日期与历法规范化（Date and Calendar Normalization）

> 适用：族谱、墓碑、户籍、侨批、报刊中出现年号纪年（光緒、民國）、干支、农历、公历，或只知“约某年”，需要记录原文并做保守换算。  
> 相关：[历法换算](../reference/calendar-conversion.md)、[提示词 06](../prompts/06-date-calendar-conversion.md)、[复核卡 06](../review-cards/06-date-calendar-conversion.md)、[年号表](../data/calendar/era-years.yml)

## 输入

- 日期原文（逐字，含“光緒”“民國”“閏”“約”“前後”等）与出处（卷页/碑刻/证件/口述）。
- 语境年份（人物年代、相邻事件、朝代、地点、同时出现的其他纪年）。
- 精度线索：只写年？写月？写日？是生日/忌日/立碑日期/登记日期？

## 步骤

1. **原文入档**：先写 `raw`（不改写、不简繁转换、不删“約”），记录 `calendar`（gregorian / lunar / regnal / republic / ganzhi / julian / unknown）与 `precision`（day/month/year/unknown）。若同时有多个历法线索，保留原文并在笔记说明。
2. **年号/民国换算**：
   ```bash
   scripts/calendar_convert --raw "光緒二十三年"
   scripts/calendar_convert --era 光緒 --era-year 23
   scripts/calendar_convert --republic-year 20
   ```
   核对工具输出：年号是否在表内且未超在位年数；民国年 + 1911；`gregorian.certainty: inferred` 且只到年。
3. **干支换算**：
   ```bash
   scripts/calendar_convert --ganzhi 丁酉 --near 1897
   scripts/calendar_convert --ganzhi 丁酉
   ```
   无 `--near` 时应返回多个候选（1644–2100 范围内），结合语境选择并在笔记写推理；不得直接选最熟悉的年份。
4. **农历/公历精确日**：
   ```bash
   scripts/calendar_convert --lunar-year 1897 --lunar-month 8 --lunar-day 15
   scripts/calendar_convert --gregorian 1897-09-11
   ```
   精确农历日换算需要可选 `lunardate`（1900+）；未安装或年份超出范围时工具返回警告，不猜日期。月/日别称（正月、端月、臘月、朔、望、既望、晦、上澣、下旬）需人工读原文并记下解释。
5. **必要时 AI 辅助**：把原文、出处、已知上下文、工具输出交给 [提示词 06](../prompts/06-date-calendar-conversion.md)；要求：区分原文/换算/推断、列不确定与候选、不编造精确日、不把农历当日公历。按 [复核卡 06](../review-cards/06-date-calendar-conversion.md) 检查。
6. **写入 vault-date**：
   - `precision: year` → `gregorian` 只填 `year`（或留空），绝无月日；
   - `precision: unknown` → 不填 `gregorian` 数值；
   - `certainty`：`exact`（仅完整合法公历日且确定）、`inferred`（由年号/民国/干支/年精度推得）、`range`（约数/跨年区间）、`unknown`；
   - 例：`光緒二十三年八月十五日` → `raw` 原样、`calendar: lunar`、`precision: day`、`lunar_year: 1897`、`lunar_month: 8`、`lunar_day: 15`；若用 `lunardate` 得出公历日则写 `gregorian` 并注明依赖/版本，无则留空。
7. **冲突处理**：不同来源给出不同年份/月日时，保留两条原文与来源，在正文/`hypothesis` 写冲突与可能解释（生日/忌日、登记日/事件日、记错、不同人）；不要静默取平均或选一个。
8. **校验**：`scripts/validate-vault /path/to/my-vault`；日期对象错误会指出字段名。

## 人工复核检查点

- [ ] `raw` 与原文逐字一致（包含“民國”“光緒”“閏”“約”等）？
- [ ] `calendar` 与 `precision` 正确，`gregorian` 没有越级补月/日？
- [ ] 年号在表内且未超在位年数？超范围时是否要求人工核对而非硬算？
- [ ] 干支是否列出了候选并结合上下文解释？
- [ ] 农历精确日是否注明依赖/来源，未假装换算成功？
- [ ] 多来源冲突是否保留，而不是静默选一？
- [ ] `certainty: exact` 是否只在完整合法公历日期使用？

## 输出

- 符合 `vault-date` 的日期字段（人物/家庭/事件/迁徙/族谱/访谈）。
- 换算笔记（工具输出、依赖、冲突、人工复核人/日期）。
- 待补（如“月日待查原图/历表”）。

## 禁止事项

- 不编造精确月日、农历闰月或时区。
- 不把“约/前后/未详”改成精确年。
- 不把农历直接当公历，或把年号年当公历年初。
- 不把 1582 年前的欧洲日期混用儒略历/格里高利历。
- 不删掉不同来源的冲突日期。
