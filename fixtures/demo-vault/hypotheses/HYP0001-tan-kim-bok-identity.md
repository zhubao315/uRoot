---
synthetic: true
id: HYP0001
entity_type: hypothesis
title: 假设：虚构陈金木即新加坡入境条目中的 Tan Kim Bok（虚构）
status: corroborated
evidence_tier: moderate_signal
created: '2026-12-24'
updated: '2026-12-24'
source_ids:
- SRC0001
- SRC0002
- SRC0003
privacy:
  level: family
  living: unknown
  sensitive: false
claim: 虚构人物陈金木（族谱载 1920 年生，1938 年由樟溪出洋）与虚构新加坡入境条目中的 Tan Kim Bok 为同一人。
supporting_evidence:
- source_id: SRC0002
  summary: 口述称金木公约 1938 年从樟溪下南洋，与条目年份、拼写和出发地吻合（虚构）。
- source_id: SRC0003
  summary: 虚构入境条目载 Tan Kim Bok，1938 年抵新加坡，籍贯栏写同安（虚构）。
counter_evidence:
- source_id: SRC0001
  summary: 族谱确认陈金木为陈永福长子，但未载其出洋后英文名（反证/局限：不能单独证明同一人）。
test_plan:
- 调阅虚构入境档案原件核对出生年、父母名与同行人
- 寻找 1938 年前后侨批或书信中的 Tan Kim Bok 署名
decision: 两条来源相互支持但缺少原件与出生年字段，保持 corroborated，不提升为 verified。
related_person_ids:
- P000009
- P000011
related_family_ids:
- FAM000003
related_clan_ids:
- CLAN0001
related_place_ids:
- PLACE0001
- PLACE0005
---

# 假设：虚构陈金木即新加坡入境条目中的 Tan Kim Bok（虚构）

> 虚构假设记录，用于演示支持证据、反证、检验计划与状态流转。

## 命题

虚构人物陈金木（族谱载 1920 年生，1938 年由樟溪出洋）与虚构新加坡入境条目中的 Tan Kim Bok 为同一人。

## 证据评估

- 支持：口述称金木公约 1938 年从樟溪下南洋，与条目年份、拼写和出发地吻合（虚构）。
- 反证/局限：族谱确认陈金木为陈永福长子，但未载其出洋后英文名（反证/局限：不能单独证明同一人）。
- 状态：`corroborated` / `moderate_signal`

## 判定与下一步

两条来源相互支持但缺少原件与出生年字段，保持 corroborated，不提升为 verified。

检验计划：
- 调阅虚构入境档案原件核对出生年、父母名与同行人
- 寻找 1938 年前后侨批或书信中的 Tan Kim Bok 署名

## 规则提示

- 姓名罗马字相近或汉字同音不能单独作为同一人依据。
- 每次新证据都更新本假设，不删除旧的反证；被否决的假设保留为 `rejected`，避免以后重复走错路。
