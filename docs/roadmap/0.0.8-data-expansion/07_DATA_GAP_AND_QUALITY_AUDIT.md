# 07 · 数据缺口与质量审计

> 依据 0.0.7 基线的真实读取结果；所有缺口以「现状 → 目标 → 判定标准」表述，避免把规划当作已实现。

## 1. 数据资产缺口

| 缺口 | 0.0.7 现状 | 0.0.8 目标 | 判定标准 |
|---|---|---|---|
| 统一数据集登记 | 无 `data/registry/` | `sources.yml`、`licenses.yml`、`update-policy.yml`、`datasets.yml` | 每个外部来源有 source_id、许可、reuse_class、allowed/forbidden operations、last_checked/last_verified |
| 数据 Manifest 与哈希 | 无 | `data/manifests/dataset-lock.json`、`checksums.json` | 每个数据集有 dataset_id、sha256、record_count、permission_status、redistribution_status |
| 家谱目录结构化 | 仅 `archives/chinese/mainland/02-jiapu.md` 指南 | `JiapuCatalog` 模型/Schema/纯虚构样本 | 字段齐全、无编造馆藏号、无自动补全世系 |
| 人物权威层 | 仅 `data/names/` 25 组姓氏提示 | `PersonAuthority` 模型/Schema/样本 | 外部人物严格 Candidate Identity，与自家祖先分离 |
| 迁徙与侨批结构化 | 仅 `reference/migration-events.md` 与 Vault 实体 | `MigrationEvent`、`QiaopiCatalog` 模型/Schema/样本 | 原始货币/日期保留、无原文不推测亲属关系 |
| DNA 文献与古 DNA | 仅 DNA 虚构夹具与算法 | `LiteratureRecord`、`AncientDNASampleReference`、14 主题、种子文献 | 样本绑定原始论文，群体结果不写进现代个人家谱 |
| 文献元数据采集 | 无 | 连接器抽象 + 去重 + 质量分级 + Obsidian 导出 | 不默认在 CI 抓取远程数据，DOI/PMID/PMCID 去重 |
| 页码级溯源 | 九层记录 + OCR manifest 已具备基础 | 统一 `EvidenceFragment` 字段 | 每条证据可回到 source_id/document_id/page_id/folio/bbox/artifact_sha256 |
| 公开资源中心 | 首页仅功能与指南入口 | `docs/research-center.html` + 首页入口 | 目录/专题/许可清晰，不展示虚构统计 |

## 2. 数据质量问题（需整改）

1. **Shared cM 版本引用不一致**（高优先级）：`isogg-shared-cm-screening-2024` 无官方出处；改为 `uroot-internal-screening-envelope-v1` 并附 provenance，禁止虚假概率。
2. **DNA 匹配聚类过度解释**（高优先级）：连通分量 ≠ 单一共同祖先支系；统一标注「共享匹配关系群组」。
3. **检索提示表被误当权威库的风险**（中）：`data/` 3 个 YAML 均非权威库，须在文档与登记表中明确 `requires_verification=true`，绝不因数据扩充而抬高 `last_checked`。
4. **第三方数据许可继承风险**（高）：仓库 MIT 不覆盖数据；`data/registry/licenses.yml` A–I 分级 + `data-registry-validate` 强制拒绝授权未知数据进入公开目录。
5. **虚构夹具与真实资料混淆**（高）：`data/fixtures/synthetic/` 与 `fixtures/` 均带 `synthetic fictional 虚构` 标记，隐私审计逐文件校验；公开页面不展示虚构统计。
6. **大规模性能未验证**（中）：DNA 虚构夹具约 5 匹配 6 片段；10,000 人物 / 100,000 匹配基准、前端 DNA Web Worker 迁移均标注「待验证 / Planned」。
7. **真实 OCR/HTR 模型未接入**（中）：`scripts/uRoot/ocr.py` 现仅 `mock` 与可选 `tesseract`；PaddleOCR / HTR 等模型与真实评测集标注 `Planned`，不写「已支持」。

## 3. 溯源链完整性

目标：`Source → Dataset → Record → Document → Page → Evidence → Claim`。

- 每条 `EvidenceFragment` 必须包含：`source_id`、`document_id`、`artifact_sha256`、`page_id`、`folio`、`page_number`、`bbox`、`original_text`、`transcription_text`、`correction_history`、`ocr_model`、`ocr_version`、`confidence`、`reviewer`、`review_status`、`rights_status`。
- 点击研究结论必须能返回具体原件页和区域；`AI` 只能生成候选结构与引用，不允许自动认定真实关系。

## 4. 授权与隐私质量门

- `scripts/data-registry-validate`：校验来源登记、Manifest、许可分级、`last_verified` 诚实性、禁止授权未知数据进入 `data/public/` 与 `data/catalog/`。
- `scripts/data-audit`：输出数据资产审计报告（记录量、许可分布、缺口清单、禁止项核查）。
- `scripts/privacy-audit-repo`：继续逐文件检查 PII 与虚构标记；`data/fixtures/synthetic/` 也纳入虚构标记要求。
- 原始基因型、在世者资料、受限档案影像永不入库/公开。

## 5. 诚实边界清单

以下在 0.0.8 报告中统一标注，不写成已通过：

- 真实 AI Provider 网关调用、外部在线查档与盲评；
- 10,000 人物 / 100,000 DNA 匹配大规模性能基准；前端 DNA Web Worker 迁移；
- 真实 OCR/HTR 模型接入与字符错误率/专名召回/人工修订率评测集；
- 上海图书馆、NARA、CADAL 等 API 的实际注册与增量同步；
- 真机与 Playwright 多视口回归。
