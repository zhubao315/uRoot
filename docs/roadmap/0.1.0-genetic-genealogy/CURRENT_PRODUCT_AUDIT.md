# 当前产品深度审计（0.0.6 基线 → 0.1.0 规划）

> 审计对象：`zhubao315/uRoot` 实际代码（主站 `docs/`、工作台 `apps/family-atlas/`、研究引擎 `scripts/uRoot/research/`、角色 `agents/roles/`、Schema `schema/`、规格 `spec/`、测试与 CI、品牌 `brand/`）。
> 状态口径：**Implemented（已实现）/ Partially Implemented（部分实现）/ Planned（已规划未实现）/ Not Implemented（未实现）**。

## 一、现状结论

0.0.6 已具备：统一 R 品牌、主站与工作台、GEDCOM/Vault 导入、多工作区加密备份、家族树/人物档案/时间线/迁徙/档案来源/家族故事、Python 六层研究引擎与 8 个模型无关角色、GPS 五级、Proposed Patch 人工审批链、36 个 Evals。**但工作台仍主要是导入后的浏览与展示工具**，未形成「家谱 + DNA + 档案 + AI」联合研究闭环。

## 二、能力盘点

| 能力 | 状态 | 证据 / 缺口 |
|---|---|---|
| 主站与研究平台定位 | Implemented | `docs/index.html` 十段信息架构、R Lettermark、SEO |
| 工作台家族树（上下代） | Implemented | `main.tsx` FamilyTree，以选中人物为中心 |
| 人物档案与来源展示 | Implemented | `PersonProfile`、`SourcesView` |
| 时间线 / 迁徙 | Partially Implemented | 时间线可读；迁徙页明确未绘制地理节点（无地理编码依据） |
| 家族故事 | Partially Implemented | `story.ts` 规则草稿，**非真实大模型** |
| 研究项目与加密备份 | Implemented | `workspaces.ts` IndexedDB + AES-GCM + `.uroot`；项目模型尚未包含 DNA/档案/证据/任务 |
| 研究总览首页 | **Not Implemented**（0.0.6） | 启动即载入虚构 GEDCOM 样例，无真实数据驱动总览 |
| 首次使用引导 | **Not Implemented**（0.0.6） | 无「创建项目/导入 GEDCOM/Vault/DNA/演示」分流 |
| 全局搜索 | Partially Implemented | 仅人物搜索；无 DNA 匹配/来源/证据/地名统一搜索 |
| DNA 研究数据层 | **Not Implemented**（0.0.6） | 无 DNA 对象、无扩展目录、无 Schema |
| DNA 导入（CSV/TSV） | **Not Implemented**（0.0.6） | 0.0.7 新增 `scripts/uRoot/dna/` 与工作台 `dna.ts` |
| 匹配表 / 共享匹配 / 聚类 | **Not Implemented**（0.0.6） | 0.0.7 实现确定性连通分量聚类 |
| 染色体浏览器 / 三角验证 | **Not Implemented**（0.0.6） | 0.0.7 实现片段轨道与候选三角验证 |
| Y-DNA / mtDNA | **Not Implemented**（0.0.6） | 0.0.7 实现单倍群导入、汇总与边界提示 |
| 证据核验中心 / 冲突发现 | Partially Implemented | 研究引擎有 GPS 与证据模型；工作台无统一证据中心与冲突列表 |
| 联合证据图谱（双轨） | **Not Implemented**（0.0.6） | 0.0.7 新增证据网络与线型图例 |
| AI Research Engine 与前端联动 | **Not Implemented** | Python 引擎独立 CLI；React 前端未调用；引擎内真实 AI Provider 调用未实现 |
| DNA AI Agent / DNA Evals | **Not Implemented**（0.0.6） | 0.0.7 新增 DNA 工作流、假说、12 个 Evals |
| 隐私 / 安全 / 删除边界 | Partially Implemented | 已有仓库 PII 审计与工作台加密；DNA 专项同意、云端摘要边界、删除边界 0.0.7 补齐 |
| 品牌与 PWA | Implemented | R Lettermark、manifest、Service Worker；`apps/family-atlas` 技术目录保留 |

## 三、关键短板（按优先级）

1. **首页不是研究总览**：默认加载虚构树，无法回答「当前项目进展、待核验命题、DNA 匹配归组」。
2. **DNA 完全缺位**：无数据结构、无导入、无算法、无可视化、无隐私边界。
3. **证据与关系未打通**：人物关系、来源、DNA 观察、研究命题未形成可回溯的统一 ID 网络。
4. **AI 引擎与界面断层**：Python 研究引擎只能 CLI 运行，工作台没有研究任务/假说/审批视图。
5. **项目模型不完整**：现有 workspace 只保存 `AtlasData`，未包含 DNA 数据集、证据命题、任务日志、审批记录与报告。
6. **首次使用与移动端导航**：缺少引导流程与移动端底部主导航。

## 四、0.0.7 实施范围（本次）

- 交付 0.1.0 路线图八份审计/规格文档。
- Python DNA 数据层（9 Schema、模型、导入适配器、确定性分析、存储加密、隐私、证据网络、AI 编排、12 Evals）。
- React 工作台：研究总览、DNA 亲缘研究（概览/匹配/共享匹配/聚类/染色体浏览器/Y-DNA/mtDNA/研究假设）、证据核验中心、联合证据图谱、首次使用引导、全局搜索、移动端导航。
- 品牌定位扩展为「全球家族谱系与基因溯源研究平台」，版本号 0.0.7；真实 AI Provider、性能大规模验收等诚实标注未完成。
