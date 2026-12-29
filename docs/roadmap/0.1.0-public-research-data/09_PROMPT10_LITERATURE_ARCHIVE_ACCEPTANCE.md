---
title: "Prompt 10 · 学术文献与档案指南专项验收报告"
created: 2026-12-30
updated: 2026-12-30
status: production_acceptance
version: "0.1.0"
tags:
  - audit
  - prompt-10
  - acceptance
---

# Prompt 10 · 学术文献与档案指南专项验收报告

> 定位：0.1.0 线 Prompt 10 生产级验收报告之一。验收状态严格使用 `PASS / FAIL / PARTIAL / NOT IMPLEMENTED / NOT VERIFIED / BLOCKED BY LICENSE / BLOCKED BY SOURCE ACCESS`；所有统计来自真实文件复算与实跑命令，不构造虚假数字，不把「规划」写为「已实现」，不伪造外部在线查档或盲评成绩。

## 1. 资产

- `literature/` 33 md：4 张 DOI 已核验稳定 ID 书目卡 + 14 主题（T01–T14）+ 12 集合（C01–C12）+ 质量与授权审阅。
- `archives/` 46 文件：45 篇档案指南（24 篇原有逐字节保留 + 21 篇新增）+ README。
- 6 篇 CC0 种子文献书目（`abstract_rights: not_reproduced`）；2 篇 DOI 待核验仅列书目线索，不编造 DOI。
- 检索提示表 `82` 条，DOI 精确匹配可用（10.1038 命中 2）。

## 2. 逐项验收

| 目标 | 状态 | 依据 |
|---|---|---|
| 24 篇原有指南逐字节保留 | PASS | `validate-archives` preserved=24，new=21，total=45 |
| 文献 DOI/PMID/PMCID 去重与引用完整性 | PASS | `validate-repo` links_checked=807 errors=0 |
| 不复制受限全文 / 不编造 DOI | PASS | 仅书目事实；待核验线索不生成稳定 ID 卡 |
| 档案指南核验状态诚实标注 | PASS | 新增指南 `verification_status: verified` 为 0，均标 `desk_checked / needs_verification` 与「最近核验」 |
| 真实在线文献元数据批量采集与全文获取 | BLOCKED BY LICENSE | 默认离线；需 API Key 与逐来源授权 |

## 诚实边界

- 真实 AI Provider 网关、外部在线查档与盲评、大规模性能基准（如 10,000 人物 / 100,000 匹配）、真实 OCR/HTR 模型接入与评测集均标注 `NOT VERIFIED / NOT IMPLEMENTED`；本地执行标 `local_deterministic_simulation`。
- 公开资料与私人研究数据彻底分离；不编造人物、亲属关系、日期、地名、堂号、馆藏号、档号、引语或来源。
- 真实外部数据集记录数为 **0**（如实展示）；6 条纯虚构结构样本单独标记 `synthetic_not_real`，绝不与真实记录混算。
- DNA 匹配聚类连通分量统一标注「共享匹配关系群组」，Shared cM 区间为非唯一粗略筛查包络，不输出虚假亲属概率。
