---
status: lead
evidence_tier: speculative
created: '2026-12-24'
updated: '2026-12-24'
source_ids: []
privacy:
  level: private
  living: unknown
  sensitive: false
synthetic: false
id: P000001
entity_type: person
title: 人物：姓名（示例模板）
name:
  raw: 原始谱名
  primary: 规范名
  simplified: 简体
  traditional: 繁体
  surname: 姓
  given: 名
  variants:
  - text: Romanized Name
    type: romanized
    dialect: 闽南语
    romanization_scheme: 白话字
    variety: 新加坡
    note: 罗马字仅作检索线索
gender: unknown
birth_date:
  raw: 原文日期
  calendar: unknown
  precision: unknown
  gregorian: null
death_date: null
birth_place:
  raw: 原文地点
  place_id: null
death_place: null
residence_places: []
occupation: null
living_status: unknown
family_ids: []
clan_ids: []
---

# 人物

## 核对清单

- [ ] 原文姓名、规范名、繁体/简体、罗马字已分开记录
- [ ] 生卒日期保留原文；换算结果只放在 `gregorian` 并注明确定性
- [ ] `living_status` 与 `privacy.living` 一致
- [ ] 加入的家庭 ID 已在家庭记录中互为成员
- [ ] 每条事实能追到 `sources/` 中的来源
