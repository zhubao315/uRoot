# 目标产品架构（uRoot 0.1.0）

## 一、产品定位

- 品牌：**uRoot**（唯一品牌，不建立 Family Atlas / DNA Atlas 子品牌）。
- 英文：**uRoot · Global Genealogy & Genetic Research Platform**。
- 中文：**全球家族谱系与基因溯源研究平台**。
- 核心：Evidence · Heritage · Connection。
- 一句话：让传统家谱、历史档案、DNA 亲缘数据与 AI 研究引擎在同一个项目中相互验证，形成有来源、有证据、有置信边界的家族关系网络。

## 二、四类证据轨道

| 轨道 | 回答的问题 | 数据 | 边界 |
|---|---|---|---|
| 家谱轨 | 家族记录中谁与谁有关系？ | GEDCOM、Vault、口述 | 保留 `biological/adopted/foster/step/jisi/lineage_designated/unknown` |
| DNA 轨 | 哪些人可能存在生物学亲缘？ | cM、匹配、片段、单倍群 | 只作为遗传观察；不能覆盖家谱关系 |
| 档案轨 | 历史文献能证明什么？ | 族谱、地方志、户籍、档案影像 | 原始/派生/索引区分；索引封顶 possible |
| AI 分析轨 | 证据之间有何关联或矛盾？ | 候选假说、聚类、反证、研究计划 | 最高 possible/unresolved，人工审批后才可写库 |

## 三、技术架构（保持既有技术栈）

```text
┌──────────────────────────────────────────────────────────────┐
│ React + TypeScript 统一工作台（apps/family-atlas，兼容 /atlas/）│
│ 研究总览 · 项目 · 家族图谱 · DNA 工作区 · 档案 · 证据 · 报告   │
│ 本地存储：IndexedDB（家谱/项目） + AES-GCM 密文（DNA 数据）     │
└───────────────┬──────────────────────────────────────────────┘
                │ 本地文件 / 导出包（不默认联网）
┌───────────────▼──────────────────────────────────────────────┐
│ Python 研究内核（scripts/uRoot/research + scripts/uRoot/dna）   │
│ 8 角色 · GPS · Proposed Patch · DNA 数据层 · 导入 · 确定性算法  │
│ DNA 存储：<vault>/dna-research/（YAML，schema 1.0，独立扩展）   │
│ 原始基因型：独立本地加密存储，禁止进入 Git / Pages              │
└───────────────┬──────────────────────────────────────────────┘
                │ 可插拔 Model Gateway（本地/外部；Key 仅本地服务）
┌───────────────▼──────────────────────────────────────────────┐
│ 正式知识库：Markdown + YAML（Vault Schema 1.0 语义不变）        │
│ GEDCOM 仅承载谱系；DNA 通过稳定 ID 关联，不修改 Person/Family   │
└──────────────────────────────────────────────────────────────┘
```

## 四、模块边界

- `apps/family-atlas/src/dna.ts`：DNA 类型、CSV/TSV 解析、关系范围、聚类、片段重叠、三角验证、冲突检测（纯函数，可单测）。
- `apps/family-atlas/src/dna-store.ts`：DNA 数据本地加密存储（复用 `crypto.ts`，仅密文，口令不落盘）。
- `apps/family-atlas/src/dna-view.tsx`：DNA 工作区组件（9 个子页）。
- `apps/family-atlas/src/overview.tsx`：研究总览与首次使用引导。
- `apps/family-atlas/src/evidence.ts` / `evidence-view.tsx`：证据核验中心与联合图谱。
- `scripts/uRoot/dna/`：Python DNA 数据层（`models/importers/analysis/store/privacy/agents/evidence_network/cli`）。
- `schema/dna/*.schema.json`：9 个 JSON Schema。
- `agents/roles/*.yaml`：8 个角色扩展 `genetic_capabilities` 与 DNA 禁止动作，不新增用户可见品牌角色。

## 五、数据流

1. 用户授权导出匹配/片段/单倍群 CSV → 工作台本地解析预览 → 用户确认 → 密文保存（DNA 数据）或仅内存。
2. Python 引擎可对同一导出包做确定性分析、生成报告与假说。
3. 家谱（GEDCOM/Vault）与 DNA 数据通过稳定人物 ID 关联，形成联合证据网络。
4. 冲突/假说进入待研究命题 → 人工复核 → 若需改正式库，必须走 Proposed Patch 审批链。
5. 正式库变更前备份、变更后校验、失败回滚；DNA 永不自动改写 GEDCOM/Vault。

## 六、明确未实现（0.1.0 后续）

- 真实大模型 Provider 网关、Tool Calling、多模态文档理解与费用统计。
- Local Research Runtime 与工作台到 Python 引擎的本地服务桥。
- VCF/原始 SNP 解析、FASTQ/BAM/CRAM 测序文件处理。
- 端到端云同步、原生 App、大规模性能实测。
