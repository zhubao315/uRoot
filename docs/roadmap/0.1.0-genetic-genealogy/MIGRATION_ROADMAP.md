# 迁移与实施路线图（MIGRATION_ROADMAP）

## 一、总体策略

保持现有技术架构：React + TypeScript 统一工作台、Python 研究计算、Markdown/YAML 正式知识库、可插拔 Gateway。不重写 Rust，不先上复杂云端数据库；不一次性建设完整基因组分析平台，先以用户授权导出的 DNA 匹配数据做出有实用价值的研究闭环。

## 二、阶段划分

| 阶段 | 内容 | 优先级 | 状态（0.0.7） |
|---|---|---|---|
| 阶段一：统一产品体验 | 研究总览、家族图谱优化、研究项目中心、统一导航与页面结构 | P0 | Implemented（工作台） |
| 阶段二：DNA 数据基础 | 独立 DNA Schema、CSV/TSV 导入、匹配者列表、共享 cM 分析 | P0 | Implemented |
| 阶段三：专业基因研究 | 匹配聚类、片段分析、染色体浏览器、Y-DNA / mtDNA | P1 | Implemented（祖源分析仅说明） |
| 阶段四：AI 联合研究 | 共同祖先假设、家谱与 DNA 对照、档案研究计划、冲突分析、研究报告 | P1 | Implemented（本地确定性模拟；真实 AI 网关 Planned） |
| 阶段五：完整研究网络 | 家族图谱叠加 DNA 证据、迁徙与支系网络、证据知识图谱、多项目成果管理 | P2 | Partially Implemented（联合图谱与证据网络已有；地理迁徙与跨项目成果管理待后续） |

## 三、0.0.7 已落地清单

- `docs/roadmap/0.1.0-genetic-genealogy/` 八份审计/规格文档。
- `scripts/uRoot/dna/`：模型、导入、确定性分析、存储加密、隐私、AI 编排、证据网络、CLI；`scripts/dna-research`、`scripts/validate-dna`。
- `schema/dna/` 9 个 JSON Schema；`fixtures/dna/` 纯虚构夹具；`scripts/tests/test_dna_research.py` 22 项测试；12 个 DNA Evals。
- 工作台：研究总览与首次引导、DNA 工作区（9 子页）、证据核验中心、联合图谱、全局搜索、移动端底部导航；`dna.ts` / `dna-store.ts` / `dna-view.tsx` / `overview.tsx` / `evidence.ts` / `evidence-view.tsx` 模块拆分。
- 品牌与版本：中文定位「全球家族谱系与基因溯源研究平台」，英文 `GLOBAL GENEALOGY & GENETIC RESEARCH`，版本 `0.0.7`；`/atlas/` 兼容路径保留。

## 四、兼容与数据迁移

- **不修改** Vault Schema 1.0 语义；DNA 数据为独立 `dna-research/` 扩展层。
- **不修改** GEDCOM 解析器与 `Person`/`Family` 原始字段；DNA 通过稳定 ID 关联。
- 现有 IndexedDB 工作区与 `.uroot` 加密备份保持兼容；DNA 数据使用独立密文命名空间，不写入明文家谱记录。
- 旧版单工作区 `current` 记录继续无损迁移；DNA 数据缺失时不影响旧项目打开。
- 删除/脱离 DNA 数据不破坏家谱主库。

## 五、后续版本路线（0.1.0 目标）

1. **Local Research Runtime**：本地服务桥把 React 工作台与 Python 引擎连通（任务队列、运行状态、报告回传），仍不把 Key 放前端。
2. **真实 AI Provider 网关**：Tool Calling、结构化输出、多模态档案理解、模型路由、费用统计、超时重试、任务恢复、执行轨迹；外部任务包需 `execution_attestation` + `needs_review`。
3. **性能与规模**：10,000 人物 / 100,000 DNA 匹配 / 大量片段 / 多项目隔离的真实基准与索引优化；未实测前不得宣称可处理超大规模真实数据。
4. **多模态档案与混合检索**：档案影像、OCR/HTR、页码与 bbox 台账、跨文档检索。
5. **证据知识图谱增强**：地理迁徙节点（有来源与精度才绘制）、多项目研究成果管理、冲突工作流。
6. **真机与视觉回归**：Playwright 多视口基线 + iPhone/iPad/Android/PC 真机验收。
7. **可选高级基因数据**：评估本地解析 VCF/原始 SNP；FASTQ/BAM/CRAM 不作为普通用户功能。
8. **合规审查**：按实际业务范围完成中国人类遗传资源、个人信息保护、GDPR 与跨境传输法律评估。

## 六、验收与诚实边界

- 未实际运行/未访问/未真机验证的项目一律标注「待验证」。
- 真实 AI 调用、Local Research Runtime、地理编码、祖源百分比、VCF 解析、大规模性能实测均为 **Planned / Not Implemented**，不得在界面或文档写成已完成。
- 所有测试数据纯虚构；不使用真实家庭 DNA 数据作为仓库测试材料。
