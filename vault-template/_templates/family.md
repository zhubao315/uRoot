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
id: FAM000001
entity_type: family
title: 家庭：示例（模板）
partners:
- person_id: P000001
  role: husband
  note: ''
relationship_type: unknown
residence_type: unknown
marriage_date: null
marriage_place: null
children:
- person_id: P000002
  relation_type: unknown
  birth_order: null
  note: 非亲生关系必须写明依据；unknown 也要写待查说明
---

# 家庭

## 关系说明

- `partners` 至少一项；单人父系/母系家庭可以只列一位伴侣。
- `children[].relation_type` 可用 `biological`、`adopted`、`step`、`foster`、`jisi`、`lineage_designated`、`unknown`。
- 凡非 `biological`，必须填写 `note` 说明文献依据（如“嗣子，据谱卷三”）。
- 不要用本记录默默表示“确认亲生”；证据不足时用 `unknown` 并写待查说明。
