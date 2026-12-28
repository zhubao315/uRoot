# uRoot 首页信息架构 / Information Architecture（0.0.4）

| 序 | 区块 | 职责 |
|---|---|---|
| 01 | Hero 品牌首屏 | 定位、主标题、双 CTA、可信原则、核心能力指标、原创研究场景插画 |
| 02 | 产品入口 | Family Atlas 为主入口，兼顾全球档案指南、Obsidian 知识库、AI 引擎 |
| 03 | 研究流程 | 线索 → 检索 → 采集 → 分析 → 核验 |
| 04 | 核心能力 | GPS、GEDCOM 保真、Obsidian、中文文献、AI 引擎、隐私 |
| 05 | 全球档案资源 | 中国大陆、港澳台、海外华人、国际原有指南 |
| 06 | GPS 证据治理 | 五级专属色 + 图标 + 文字说明 + 阶梯图 |
| 07 | AI Research Engine | 六层架构图 + 四项要点 |
| 08 | 快速开始（三类用户分流） | 普通研究者 / 已有 GEDCOM 或 Obsidian 数据 / AI 与开发者 |
| 09 | 隐私与真实性原则 | 诚实边界四条 |
| 10 | 文档与开源入口 | GitHub / START_HERE / 档案指南 / 路线图 / 更新日志 / MIT |

## 指标口径
保留有用户价值的指标（45 档案指南、8 AI 角色、6 引擎层、14 知识库实体类、5 GPS 证据等级、0 自动合并人物），移除纯开发测试数量作为品牌卖点。

## 版本与信息源
- 品牌元数据唯一源：`brand/tokens.json`（`brand.version`）。
- 颜色/字体/间距/证据状态：`scripts/sync-brand.py` 生成 `docs/tokens.css` 与 `apps/family-atlas/src/tokens.css`。
- 所有数量来自现有文档，避免版本更新后首页失真。
