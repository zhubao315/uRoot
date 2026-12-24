# 历法换算 / Calendar Conversion

> 适用：族谱、墓碑、户籍、侨批、报刊、契约中的年号、民国纪年、干支、农历与公历日期。  
> 相关：[年号表](../data/calendar/era-years.yml)、`scripts/calendar_convert`、[提示词 06](../prompts/06-date-calendar-conversion.md)

## 核心原则

1. **原文不丢**：`raw` 永远保留（如“光緒二十三年八月十五日”“民國九年”“丁酉年”）。
2. **历法单独记**：`calendar`: `gregorian` | `lunar` | `regnal` | `ganzhi` | `republic` | `julian` | `unknown`。
3. **精度不放大**：原文只有“年”，就填 `precision: year`，**绝不**生成月/日；原文“约”“前后”“未详”不得变成确定年份。
4. **换算只是视图**：`gregorian` 是可选换算结果，带 `certainty`；校验器不要求必须存在，也不会替你补造。
5. **冲突并列**：不同来源给出不同年份时，都保留并写冲突说明，不悄悄选一个。
6. **谨慎处理 1912 年前中国日期**：中国传统历法日期与现代公历的对应需要精确历表；年号年与农历年只能确定到年/大致范围。1582 年 10 月前后格里高利历（gregorian）与儒略历（julian）不同，欧洲档案需注明历法。

## 日期对象格式

```yaml
date:
  raw: 民國九年                    # 必填
  calendar: republic               # 必填
  precision: year                  # day | month | year | unknown（必填）
  era: 光緒                        # regnal 必填
  era_year: 23                     # regnal 必填
  republic_year: 9                 # republic 必填（民国元年 = 1912）
  ganzhi_year: 丁酉                 # ganzhi 必填
  lunar_year: 1897
  lunar_month: 8
  lunar_day: 15
  leap_month: false
  gregorian:                       # 可选
    year: 1920
    month: null
    day: null
    certainty: inferred            # exact | inferred | range | unknown
  near_year: 1920                  # 可选：给干支/约数提供上下文
```

- `precision` 为 `year` 时，`gregorian.month` 与 `day` 必须为空；`unknown` 时不应有 `gregorian` 数值。
- `gregorian.certainty: exact` 要求年、月、日齐全且为合法日历日期（由校验器检查）；`inferred` 用于年号/民国/干支等换算；`range` 用于约数范围；`unknown` 用于不明。
- 日期范围可用 `year_start`/`year_end` 或正文说明；不要用 `gregorian.year` 假装精确。
- 可读日期字符串另存（如 `date_text`）时仍以 `raw` 为准。

## 年号纪年（regnal）

- 元年 = 该年号第一年；换算公式：`公历年份 = era.start + (era_year - 1)`，其中 `era.start` 来自 [data/calendar/era-years.yml](../data/calendar/era-years.yml)。
- 例：光緒二十三年 → 1875 + 22 = 1897；宣統三年 → 1909 + 2 = 1911。
- 年号只在位年数内有效；超出范围（如“康熙七十年”）应报错/警告并人工核对。
- 表中 `aliases` 处理简繁（光緒/光绪）。
- 年号年对应农历年，公历年份通常跨两个公历年；仅有年号年时只能定位到该年号年开始的公历年份，**月/日需精确历表**。
- 表目前覆盖清、明主要年号（順治、康熙、雍正、乾隆、嘉慶、道光、咸豐、同治、光緒、宣統、洪武、永樂、萬曆、崇禎等）。其他年号或地方/农民政权纪年需人工核对后扩展表并注明来源，不要凭记忆猜起点。

## 民国纪年（republic）

- 公式：民国年份 + 1911 = 公历年份；民国元年 = 1912。
- 例：民國九年 → 1920；民國二十年 → 1931；民國三十八年 → 1949。
- 民国纪年使用公历，但月份/日期仍需看原文；台湾日治/战后文件可能同时出现明治/大正/昭和、民国与公历。

## 干支纪年（ganzhi）

- 60 年一循环；本工具以 1984 年 = 甲子年为锚点，`ganzhi_year_candidates()` 默认列出 1644–2100 年候选。
- 仅有干支（如“丁酉年”）时不能自动选定年份：必须结合上下文（人物年代、其他事件年份、近邻年号）或 `--near`/`near_year` 过滤。
- 例：丁酉年候选包括 1897（光緒二十三年）、1957 等；若上下文在 19 世纪末，可选 1897，但应记录推理。
- 干支也用于月、日、时与命理，族谱/碑刻中可能不是年；先读上下文再换算。

## 农历（lunar）

- **年精度**：农历 1897 年的大部分落在公历 1897 年初至 1898 年初；若原文只记“农历丁酉年”或“光緒二十三年”，可记 `gregorian.year: 1897` 且 `certainty: inferred`，但不要编造月日。
- **月/日精度**：需要农历库。`lunardate` 为**可选**依赖（1900 年以后，且其范围有限）；工具延迟导入并在不可用时给出明确警告，不会猜日期。
- 农历闰月用 `leap_month: true` 记录；`raw` 中保留“閏”字。
- 古籍/族谱中的月份别称（正月、端月、冬月、臘月、上澣、下旬等）与日期别称（朔、望、既望、晦、初吉等）需人工对读；工具只处理数字/中文数字日期。
- 节气日期、生日与忌日（阴历）应保持农历与原文，不宜强行换算为公历以比较先后；如需比较，同时记录两套。

## 公历/格里高利与儒略历

- 中国近现代档案通常用格里高利历（公历）；民国纪年与日治/殖民记录也常用公历。
- 欧洲早期档案（如 1582 年前，或英国 1752 年改历前）可能用儒略历（`julian`）或双重日期；本工具不自动换算儒略历，需注明原历法并借助专业历表。
- 不要把 `julian` 与 `gregorian` 混为同一日期精度。

## 工具用法

```bash
scripts/calendar_convert --raw "光緒二十三年"
scripts/calendar_convert --era 光緒 --era-year 23
scripts/calendar_convert --republic-year 20
scripts/calendar_convert --ganzhi 丁酉 --near 1897
scripts/calendar_convert --lunar-year 1897 --lunar-month 8 --lunar-day 15
scripts/calendar_convert --gregorian 1897-09-11
```

输出字段：

- `input` / `raw_preserved`：原输入与原文；
- `normalized`：`gregorian`（如可推导）或 `null`；
- `warnings` / `notes`：缺失、不可用依赖、冲突、边界提示；
- `era_conversion` / `republic_conversion` / `ganzhi_candidates`：相应候选与范围。

若 `lunardate` 未安装，`--lunar-year ... --lunar-month ... --lunar-day ...` 会返回警告并仅保留年/月/日原文，不会假装换算成功。

## 录入检查清单

- [ ] `raw` 与原始文献逐字一致（包含“民國”“光緒”“閏”等）？
- [ ] `calendar` 正确？年号/民国/干支对应的必填字段齐全？
- [ ] `precision` 与原文一致，没有为求完整补月日？
- [ ] 年号是否在表内且在位年数有效？超出是否提示人工核对？
- [ ] 干支是否使用上下文或列出多个候选？
- [ ] `gregorian` 仅在能确定时填写，且 `certainty` 合理？
- [ ] 多来源冲突是否记录在正文/假设中，而不是静默选一个？
- [ ] 农历精确日是否注明依赖/来源（如 `lunardate` 版本或权威历表）？

## 常见误区

- 把“民國九年”当成 1911+9=1920 以外的错误算式（记住 +1911）。
- 把干支“丁酉”直接定为 1897 而不看上下文（也可能是 1957、1837 等）。
- 把“光緒二十三年”直接写成“1897-01-01”或编造月日。
- 把农历八月十五直接当作公历 9 月某日而不查历表。
- 把不同来源的年份差异（如墓碑与族谱差一年）抹平。
- 把“約生於光緒二十年”写成 `precision: day` 或 `certainty: exact`。
- 在 1582 年前欧洲档案中忽略儒略历/格里高利历差异。
