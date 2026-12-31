---
title: "uRoot 1.0 · 产品差距分析（PRODUCT_GAP_ANALYSIS）"
created: 2026-12-30
updated: 2026-12-30
status: audit
version: "0.1.0"
tags:
  - audit
  - roadmap
  - ancestry-platform
---

# 02 · 产品差距分析（PRODUCT_GAP_ANALYSIS）

> 定位：uRoot 1.0 路线图 Prompt 00 审计基线文档之一。逐项对照「当前 0.1.0 产品」与「uRoot 1.0 · 全球华人祖源与家族历史研究平台」目标，标出差距与状态。
> 本文件不修改任何代码与数据。

## 1. 定位差距

| 维度 | 0.1.0 现状 | 1.0 目标 | 差距 |
|---|---|---|---|
| 品牌定位 | 全球家族谱系与基因溯源**研究平台 / 工具箱** | 全球华人**祖源与家族历史研究平台** | 需重构定位表述（不拆两套品牌） |
| 首页叙事 | 以「研究工作台/引擎/GPS/六层架构」为主 | 以「寻根，从认识自己的家族开始。」为入口 | 首屏与导航需重构 |
| 公开内容 | 资料中心（索引/文献/指南） | 姓氏百科 / 宗族 / 家谱 / Y 树 / 迁徙 / 服务 | 六大内容域缺失 |
| 用户路径 | 研究工具导向（面向研究者） | 发现 → 教育 → 引导 → 研究 | 缺少内容发现与学习路径 |

## 2. 信息架构差距（对照 Prompt 01）

| 目标导航 | 0.1.0 现状 | 差距 |
|---|---|---|
| 祖源探索 | 仅 `#workflow` 锚点 | 无独立入口 |
| 姓氏 | 无 | 整个一级导航缺失 |
| 家族与家谱 | 仅 `#archives` + 工作台 | 无公开内容页 |
| DNA 与 Y 树 | 仅工作台 DNA 子页 | 无公开 Y 树 Explorer |
| 祖源服务 | 无 | 整个一级导航缺失 |
| 研究资源 | `research-center.html` | 入口不统一，未成一级导航 |

**导航现状**（`docs/index.html` 实测）：`首页 / 公开资源中心 / 研究方法 / 档案资源 / AI 研究引擎 / 证据治理 / 快速开始` —— 7 项，无任何姓氏 / 祖源 / 服务入口。

## 3. 内容域差距（对照 Prompt 02–07、09–10）

| 内容域 | 目标 | 现状 | 状态 |
|---|---|---|---|
| 姓氏百科 | 首批 20 姓氏 + `SurnameProfile` / `SurnameOriginClaim` | 无 | `NOT IMPLEMENTED` |
| 宗族支派堂号郡望字辈 | `ClanRecord` / `ClanBranch` | 无（仅模板） | `NOT IMPLEMENTED` |
| 家谱目录版本数字化 | `JiapuCatalog` / `JiapuEdition` / `JiapuVolume` | 仅 1 synthetic 样本 | `NOT IMPLEMENTED` |
| Y-DNA 树 Explorer | `YTreeNode` / `YTreeBranch` | 仅外部链接 + 工作台子页 | `NOT IMPLEMENTED` |
| 迁徙内容中心 | `MigrationEvent` / `HistoricalPlace` | 仅 synthetic 样本 | `NOT IMPLEMENTED` |
| 祖源服务 | 服务中心流程 + `EvidenceFragment` | 仅 schema 与占位 | `NOT IMPLEMENTED` |
| 公开研究资料中心升级 | 真实数据接入 + 运营状态 | 29 来源但真实记录 0 | `PARTIAL` |

## 4. 数据模型差距（对照 Prompt 03–07）

现有 schema（18 个）覆盖：data-hub 4（source-registry / dataset-manifest / research-record / evidence-fragment）、dna 9、research 4、frontmatter 1。
**尚不存在的公开实体模型**：

| 实体 | 用途 | 目标 Prompt |
|---|---|---|
| `SurnameProfile` | 姓氏百科主档 | 03 |
| `SurnameOriginClaim` | 姓氏源流说法（独立于事实） | 03 |
| `ClanRecord` | 宗族/支派记录 | 04 |
| `ClanBranch` | 支派分支 | 04 |
| `JiapuCatalog` | 家谱目录 | 05 |
| `JiapuEdition` | 版本 | 05 |
| `JiapuVolume` | 卷册 | 05 |
| `YTreeNode` | Y 树节点 | 06 |
| `YTreeBranch` | Y 树分支 | 06 |
| `MigrationEvent` | 迁徙事件 | 07 |
| `HistoricalPlace` | 历史地名 | 07 |
| `EvidenceFragment` | 页码级证据（已存在 schema） | 09 服务化 |

## 5. 技术/工程差距

| 维度 | 现状 | 1.0 要求 | 状态 |
|---|---|---|---|
| 真实外部数据 | `real_external_dataset_records = 0` | Prompt 02 接入体系 | `BLOCKED BY LICENSE / SOURCE ACCESS` |
| 真实 AI 网关 | 未实现，仅确定性编排 | 保持不变或有条件接入 | `NOT IMPLEMENTED` |
| SEO | 仅 `robots.txt` + 基础 `sitemap.xml` | Prompt 11 内容发现 | `PARTIAL` |
| 生产验收 | 有 17 份报告 | Prompt 12 新数据质量/安全/验收 | `PARTIAL` |
| 工作台融合 | 9 项导航 + 公开搜索入口 | Prompt 08 接入 surnames/clans/jiapu | `PARTIAL` |
| 真实 OCR/HTR | 未接入模型 | 视需要 | `NOT IMPLEMENTED` |

## 6. 优先级判断（按价值 / 成本 / 依赖 / 风险）

| 排序 | 能力 | 价值 | 成本 | 依赖 | 风险 |
|---|---|---|---|---|---|
| 1 | **Prompt 00 审计**（本组） | 高 | 低 | 无 | 低 |
| 2 | **Prompt 01 首页与导航重构** | 高 | 中 | 00 | 低（纯静态） |
| 3 | **Prompt 03 姓氏百科** | 高 | 中 | 00/01 | 中（来源合规） |
| 4 | **Prompt 04 宗族支派堂号** | 高 | 中高 | 00/01 | 中高（来源/隐私） |
| 5 | **Prompt 05 家谱目录版本** | 高 | 高 | 00/01 | 高（授权受限） |
| 6 | **Prompt 02 公开资料库接入** | 高 | 高 | 00 | 高（许可/API Key） |
| 7 | **Prompt 06 Y-DNA 树** | 中高 | 中 | 00/01 | 中（科学表述边界） |
| 8 | **Prompt 07 迁徙内容中心** | 中高 | 中 | 00/01 | 中（地名考据） |
| 9 | **Prompt 08 工作台融合** | 中 | 中 | 03/04/05 | 中（保真） |
| 10 | **Prompt 09 祖源服务** | 中 | 中 | 03–07 | 中（服务流程） |
| 11 | **Prompt 10 资料中心升级** | 中 | 中 | 02/03–07 | 中 |
| 12 | **Prompt 11 SEO 与发现** | 中 | 低中 | 01/03–10 | 低 |
| 13 | **Prompt 12 质量安全验收** | 高 | 中 | 全部 | 低 |

## 7. 三条不可逾越的概念边界（1.0 必须写进每个内容页）

1. **同姓 ≠ 同宗**：姓氏页面只能陈述姓氏源流学说，不能暗示某个家族。
2. **同宗说法 ≠ 已证血缘**：宗族/堂号/郡望/字辈是文化线索，非生物学证明。
3. **史实确凿 ≠ 世系已证**：家谱目录/版本存在 ≠ 世系正确，`lineage_auto_completed=false`。

## 诚实边界

- 差距判断全部基于仓库文件（`docs/index.html`、`data/registry/sources.yml`、`docs/data/research-stats.json`、`schema/` 目录），未虚构任何外部数据。
- 各缺口的状态严格使用 `NOT IMPLEMENTED / PARTIAL / BLOCKED BY LICENSE / BLOCKED BY SOURCE ACCESS / NOT VERIFIED`。
- 公开资料与私人研究数据彻底分离；不编造人物、亲属关系、日期、地名、堂号、郡县、字辈、馆藏号、档号、引语或来源。
