---
synthetic: true
id: HYP0002
entity_type: hypothesis
title: 假设：虚构陈金木与另名新加坡商人 Tan Kim Bok 为同一人（虚构，已否决）
status: rejected
evidence_tier: speculative
created: '2026-12-24'
updated: '2026-12-24'
source_ids:
- SRC0003
privacy:
  level: family
  living: unknown
  sensitive: false
claim: 虚构陈金木与 1948 年新加坡另一位同名商人 Tan Kim Bok 是同一人。
supporting_evidence:
- source_id: SRC0003
  summary: 仅姓名罗马字拼写相同（虚构），可作为最初线索。
counter_evidence:
- source_id: SRC0002
  summary: 虚构口述称陈金木 1948 年仍在咖啡店任店员，与“1948 年已为商行东主”的设定冲突。
test_plan:
- 核对两位 Tan Kim Bok 的出生年、父母名、住址与商业登记
decision: 姓名拼写相同不足以合并；职业与年代线冲突，已否决并由 HYP0001 取代原名合并路径。
related_person_ids:
- P000009
related_family_ids:
- FAM000003
related_clan_ids:
- CLAN0001
related_place_ids:
- PLACE0005
---

# 假设：虚构陈金木与另名新加坡商人 Tan Kim Bok 为同一人（虚构，已否决）

> 虚构假设记录，用于演示支持证据、反证、检验计划与状态流转。

## 命题

虚构陈金木与 1948 年新加坡另一位同名商人 Tan Kim Bok 是同一人。

## 证据评估

- 支持：仅姓名罗马字拼写相同（虚构），可作为最初线索。
- 反证/局限：虚构口述称陈金木 1948 年仍在咖啡店任店员，与“1948 年已为商行东主”的设定冲突。
- 状态：`rejected` / `speculative`

## 判定与下一步

姓名拼写相同不足以合并；职业与年代线冲突，已否决并由 HYP0001 取代原名合并路径。

检验计划：
- 核对两位 Tan Kim Bok 的出生年、父母名、住址与商业登记

## 规则提示

- 姓名罗马字相近或汉字同音不能单独作为同一人依据。
- 每次新证据都更新本假设，不删除旧的反证；被否决的假设保留为 `rejected`，避免以后重复走错路。
