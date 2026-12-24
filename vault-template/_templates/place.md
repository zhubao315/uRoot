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
id: PLACE0001
entity_type: place
title: 地点：历史地名（模板）
place_type: village
names:
- text: 历史地名原文
  language: zh-Hant
  status: historical
  source_ids: []
historical_hierarchy:
- 历史省/府/县/乡/村
modern_mapping:
- modern_name: 今地名（待核）
  verification: needs_verification
  note: 映射必须给出处
coordinates: null
---

# 历史地名

历史地名 → 今地名是研究线索，不是自动结论。行政区划变迁、同名异地、侨乡俗称都需要逐条核实。

## 使用要点

- `names` 保留历史原文（繁体/异体/俗字），不要用今地名覆盖。
- `historical_hierarchy` 按原文层级拆写；`modern_mapping` 每项给出依据并标 `needs_verification` 或已核对状态。
- 不确定的位置不填坐标（`coordinates: null`）；泛称（南洋、金山、唐山）和港口/路线节点不要当具体县村。
- 至少两类独立来源互证后，才把“今地名/祖籍村”写入正文并升级相关人物/地点的证据层级。
