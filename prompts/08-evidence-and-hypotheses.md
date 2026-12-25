---
prompt_id: 08
title: 证据分级与假设检验
audience:
- human
- agent
language: zh-CN
updated: '2026-12-24'
---

# 08 · 证据分级与假设检验

> 本提示词可同时供人阅读与 AI 代理执行；默认输出中文，面向全球寻根研究库。执行前先读相关人物、来源与假设记录，输出只作为草稿或建议，不自动覆盖主数据。

## Goal

把研究主张拆分为可检验假设，分别列出支持证据、反证、来源、证据层级与下一步检验，严格区分 lead、moderate 与 verified。

## Metric

每个假设至少含 claim、status、evidence_tier、supporting_evidence、counter_evidence（可为空但需说明已找过）、test_plan、decision；禁止把 speculative 假设标为 corroborated 或 verified。

## Direction

采用强信号/中等信号/推测三层证据与 lead/transcribed/reviewed/corroborated/verified/rejected 状态；优先寻找独立来源与原始文献，主动收集反证，不因“看起来合理”升级证据。

## Verify

检查每个主张的来源是否独立、是否同源转抄、是否真的支持该结论；verified 必须至少一个 strong_signal 且有多源互证；rejected 必须写明决定与理由；使用 validate-vault 检查 evidence_tier 与 status 组合。

## Guard

不得编造证据、来源、页码、档案或证人；不得隐藏反证或删除已否决假设；不得把口述、网络族谱或 AI 推断升级为强信号而不说明理由；所有证据分级与状态变更必须人工复核。

## Iterations

最多 4 轮：第 1 轮拆问题与证据，第 2 轮找反证与独立来源，第 3 轮评估层级并给出决定，第 4 轮记录未解问题；证据不足就停在 lead 或 speculative。

## Protocol

1. 把当前主张写成一句可证伪的假设，拆出主体、时间、地点、关系与动作。
2. 逐条列出来源及其直接支持的字段，标明原始/二手/衍生来源、独立性与可能偏见。
3. 主动搜索反证与替代解释（同名、年龄冲突、地点不符、时间线矛盾），写入 counter_evidence。
4. 依据证据层级与规则评估 status；只有达到 strong_signal 且多源互证才可考虑 verified。
5. 写出下一步检验计划、负责人/机构与停止条件；状态变更前由人工复核并记录更新日志。
