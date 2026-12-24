---
prompt_id: '06'
title: 日期与历法换算
audience:
- human
- agent
language: zh-CN
updated: '2026-12-24'
---

# 06 · 日期与历法换算

> 本提示词可同时供人阅读与 AI 代理执行；默认输出中文，面向华人寻根研究库。执行前先读相关人物、来源与假设记录，输出只作为草稿或建议，不自动覆盖主数据。

## Goal

对族谱、墓碑、户籍、报刊与口述中的中文日期做保守换算：保留原文、历法、精度、换算依据与不确定性，不把约年补成完整日期。

## Metric

每个日期输出 raw、calendar、precision、必要历法字段（era/era_year、republic_year、ganzhi 等）、gregorian 换算结果与 certainty；年精度日期不得生成月/日。

## Direction

区分年号纪年、民国纪年、干支、农历、公历与日占/殖民纪年；中国古代年号使用 data/calendar/era-years.yml 与历史年表，农历月日只在有可靠历表时换算，无法换算则保留原历。

## Verify

核对年号起点、跨年、民国元年为 1912、干支 60 年循环与年份边界；用 calendar_convert 工具验证，检查精确日期与儒略/公历差异；对冲突年份列出多个来源。

## Guard

不得编造日期、闰月、月日或换算结果；不得把“约”“前后”“生年未详”等原文强行精确化；不得用现代农历表反推古代日期；所有换算须人工复核，不确定的保持 range/unknown 并说明。

## Iterations

最多 3 轮：第 1 轮记录原文与历法线索，第 2 轮换算并标注精度与 certainty，第 3 轮核对冲突与缺口；无法确定时保留原文和候选。

## Protocol

1. 逐条摘录日期原文、来源与语境，判断是纪年、干支、农历、公历、殖民纪年还是约数。
2. 拆解年/月/日与历法字段，使用项目年表与 calendar_convert 计算公历年份或日期。
3. 按原文精度填写 precision（year/month/day/unknown）与 gregorian.certainty；缺失月日留空，不补造。
4. 对跨年号、跨朝代、民国纪年与农历闰月做边界检查，列出候选与冲突。
5. 输出日期换算表与待核验项目；写入记录时保留 raw 与 gregorian 分开，交由人工复核。
