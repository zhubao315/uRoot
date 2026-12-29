# 0.1.0 / 0.0.7 Release Audit

> 版本产品线 `0.0.7`，路线图目录沿用 `0.1.0-genetic-genealogy/`。
> 状态标注遵循：Implemented / Partially Implemented / Planned / Not Implemented；未实际验证项一律标注「待验证」。

## 版本与一致性

| 项 | 值 |
|---|---|
| 产品版本 `__version__` | `0.0.7` |
| Vault Schema `SCHEMA_VERSION` | `1.0`（与产品版本解耦，未改） |
| DNA Research Data Layer `DNA_SCHEMA_VERSION` | `1.0` |
| DNA 算法版本 `ALGORITHM_VERSION` | `1.0` |
| brand/tokens.json `brand.version` | `0.0.7` |
| apps/family-atlas/package.json `version` | `0.0.7` |
| pages.yml smoke test 版本 | `0.0.7` |
| CHANGELOG 首版条目 | `[0.0.7]` |

## 交付清单与状态

| 模块 | 状态 | 证据 |
|---|---|---|
| 审计与 DNA 融合架构规划（8 份文档） | Implemented | `docs/roadmap/0.1.0-genetic-genealogy/` |
| DNA 数据模型与 9 个 JSON Schema | Implemented | `scripts/uRoot/dna/models.py`、`schema/dna/` |
| DNA CSV/TSV 导入适配器与原始基因型拒绝 | Implemented | `scripts/uRoot/dna/importers.py` |
| 确定性 cM 筛查 / 聚类 / 片段重叠 / 三角验证 / 质量标记 | Implemented | `scripts/uRoot/dna/analysis.py` |
| DNA 加密、同意与云端摘要边界 | Implemented | `scripts/uRoot/dna/privacy.py`、`store.py` |
| DNA AI 编排 13 步、16 字段假说、Prompt Injection 防护 | Implemented | `scripts/uRoot/dna/agents.py` |
| 统一证据网络与冲突检测 | Implemented | `scripts/uRoot/dna/evidence_network.py`、`apps/family-atlas/src/evidence.ts` |
| 8 角色扩展 DNA 能力与禁止动作 | Implemented | `agents/roles/*.yaml`、`scripts/uRoot/research/validate.py` |
| React 工作台 9 项导航 + DNA 9 子页 + 首次引导 + 全局搜索 + 移动端底部导航 | Implemented | `apps/family-atlas/src/` |
| 12 个纯虚构 DNA Evals | Implemented | `scripts/uRoot/dna/agents.py::dna_evals` |
| 规格、用户指南、隐私安全文档 | Implemented | `spec/dna-*.md` |
| DNA 架构图 | Partially Implemented | 六层引擎架构图保留；DNA 四轨道示意见 `PRODUCT_ARCHITECTURE.md` |
| 真实 AI Provider 网关（Tool Calling / 结构化输出 / 费用统计 / 任务恢复） | Planned | 0.0.8+，未实现 |
| 外部在线查档与真实盲评 | Not Implemented | 诚实边界，不伪造成绩 |
| 大规模性能基准（10,000 人物 / 100,000 匹配） | Not Implemented | 待验证 |
| 真机与 Playwright 多视口回归 | Not Implemented | 待真机验证 |
| 可选 VCF/SNP 本地解析 | Planned | 0.0.8+，第一阶段明确拒绝原始基因型 |

## 不变量检查（禁止事项）

- 不删除现有工作台功能：Implemented（原有 GEDCOM/Vault/ZIP/加密备份/时间线/迁徙/故事全部保留）
- 不重写 GEDCOM 解析器：Implemented（`gedcom.ts` 未改）
- 不改 Vault Schema 1.0 语义：Implemented
- 不把 DNA 字段塞进 Person/Family：Implemented（独立 `dna-research/` 扩展目录）
- 不破坏 IndexedDB 与加密备份：Implemented
- 不把 DNA 匹配直接等同确定亲属关系：Implemented（`unique: False` + 免责声明）
- 不把 DNA 数据写入公开 Pages：Implemented（仅 `fixtures/dna/` 纯虚构标记样例）
- 不把 AI 生成关系写入正式家谱：Implemented（`proposed_patches=[]`）
- 不引入无合法授权数据源：Implemented

## 结论

核心 DNA 数据层、确定性算法、AI 编排、证据网络与工作台升级均已实现并通过自动化校验；真实 AI 网关、外部查档、大规模性能与真机多视口回归如实标注为待验证 / Planned / Not Implemented，不构成已完成声明。
