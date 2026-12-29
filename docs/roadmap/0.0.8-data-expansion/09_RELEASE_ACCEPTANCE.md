# 09 · 0.0.8 发布验收报告

> 日期：2026-12-29（UTC）· 本地执行口径：`local_deterministic_simulation`
> 本报告只记录实际运行过的校验与线上检查；未执行的外部在线查档、真实 OCR/HTR 模型与评测集、真实 AI 网关、大规模性能基准、真机与 Playwright 多视口回归均标注「待验证 / Planned」。

## 1. 版本与发布标识

| 项 | 值 |
|---|---|
| Kit version | `0.0.8`（`scripts/uRoot/__init__.py`） |
| Vault `SCHEMA_VERSION` | `1.0`（与产品版本解耦，未改动） |
| Data Hub version | `0.0.8`（`data_hub/constants.py`） |
| DNA engine version | `0.0.8`（`scripts/uRoot/dna/constants.py`） |
| 本地 commit | `beeec90`（功能 `1b07ef2` + 脚本权限修复 `beeec90`） |
| 远端 main | `5d22df6c8ba86b78b62b3d6f1d5dabf767cc40db` |
| Tag / Release | `v0.0.8`，Release notes 为 `quality-report.md`（`Kit version: 0.0.8`） |
| 仓库 | `https://github.com/zhubao315/uRoot` |

## 2. 自动化验收（本地实跑）

| 检查 | 结果 | 说明 |
|---|---|---|
| `pytest -q scripts/tests` | **141 passed** | 0.0.7 基线 126 + 0.0.8 Data Hub 15 |
| `validate-repo` | PASS | 0 errors，2 warnings（`living_status unknown` 预期提示），803 links checked |
| `validate-vault` | PASS | minimal-vault + demo-vault，2 条预期 WARN |
| `validate-archives` | PASS | preserved=24，new=21，total=45（24 篇原有指南逐字节不变） |
| `validate-prompts` | PASS | numbered_prompts=21，review_cards=21，user_templates=4 |
| `privacy-audit-repo` | PASS | scanned_files=651，skipped_preserved=24，denylist_terms=0；虚构标记逐文件校验 |
| `validate-research` | PASS | version=0.0.8，roles=8，schemas=4 |
| `validate-dna` | PASS | schemas=9，evals=12/12 |
| `data-registry-validate` | PASS | version=0.0.8，sources=29，datasets=5，许可 A–I 强制，公开目录守卫 |
| `data-audit` | PASS | checksum_files=8 |
| `data-update` | PASS | planned_requests=80，`local_deterministic_simulation`，无远程抓取 |
| `quality-report` | PASS | `Kit version: 0.0.8 · schema 1.0`，Overall status PASS |
| `npm run build`（Atlas） | PASS | typecheck + 42 tests + vite build 成功 |

## 3. CI 与线上验收

| 检查 | 结果 |
|---|---|
| GitHub Actions `validate` | success（含新增 `validate-dna`、`data-registry-validate`、`data-audit`） |
| GitHub Actions `uRoot Workbench CI` | success |
| GitHub Actions `Deploy Pages`（含 `research-center.html` smoke test） | success |
| GitHub Actions `release`（idempotent，生成 `quality-report.md`） | success |
| <https://zhubao315.github.io/uRoot/> | HTTP 200，含 `0.0.8` 与 `research-center.html` 入口 |
| <https://zhubao315.github.io/uRoot/atlas/> | HTTP 200 |
| <https://zhubao315.github.io/uRoot/research-center.html> | HTTP 200，含公开资源中心、A–I 许可、`planned_index_only` |
| `sitemap.xml` / `tokens.css` / `styles.css` | HTTP 200 |
| Release `v0.0.8` | 已发布，notes 中 `Kit version: 0.0.8` |

## 4. Prompt 01–07 交付对照

| Prompt | 交付 | 验收 |
|---|---|---|
| 01 | `docs/roadmap/0.0.8-data-expansion/` 8 份文档 | 实际审计 + 外部来源分类 + 两项数据整改方案 |
| 02 | `scripts/uRoot/data_hub/` 6 模块、5 CLI、`data/registry/`、`data/catalog/datasets.yml`、`data/manifests/`、`data/public/`、`data/derived/`、`data/fixtures/synthetic/`、`schema/data-hub/` 4 Schema | `data-registry-validate` PASS；授权未知禁止进入公开目录；离线默认 |
| 03 | `JiapuCatalog`、`PersonAuthority`、`gazetteer_entry` + 6 中国专题 CG01–CG06 + 纯虚构样本 | 无编造馆藏号/祖先关系；外部人物 `Candidate Identity` |
| 04 | `MigrationEvent`、`QiaopiCatalog` + 8 迁徙专题 MG01–MG08 + 历史地名三层 | 原始货币/日期保留；地图线路有来源或标假设；在世者信息不公开 |
| 05 | `LiteratureRecord`、`AncientDNASampleReference`、14 主题 T01–T14、6 篇种子文献、`aadr-sample-reference-catalog.json`、`shared-cm-citation-graph.json` | 样本绑定原始论文；Shared cM 版本与聚类解释整改；群体结果不写进现代个人家谱 |
| 06 | 6 连接器抽象、16 检索主题、DOI/PMID/PMCID 去重、质量分级、12 集合 C01–C12、Obsidian Markdown+YAML 导出、增量同步策略 | 不默认 CI 抓取；引用完整性检查；稳定 DOI 归一 |
| 07 | `document_pipeline.py`、16 字段 `EvidenceFragment`、中文专项、AI 候选边界、Planned 评测 | 页码级溯源；未接入模型标 Planned；与 `ocr.py` / `docintel.py` 分工明确 |

## 5. 两项数据整改确认

1. **Shared cM 版本**：`RELATIONSHIP_REFERENCE_VERSION` 从无官方出处的 `isogg-shared-cm-screening-2024` 改为 `uroot-internal-screening-envelope-v1`，附 `RELATIONSHIP_REFERENCE_PROVENANCE`（上游 Shared cM Project v4.0，2020-03，近 60,000 份提交）；保留 `unique: False` 与现有区间数值，不伪造观察样本数与概率。
2. **DNA 聚类解释**：连通分量统一标注「共享匹配关系群组」（`CLUSTER_INTERPRETATION_LABEL`），禁止标注「已识别共同祖先」；界面、规格与测试同步。

## 6. 诚实边界（未执行，待验证）

- 真实 AI Provider 网关调用、外部在线查档与盲评；
- 上海图书馆 / CBDB / NARA / CADAL 等 API 的实际注册与增量同步；
- 真实 OCR/HTR 模型接入与字符错误率 / 专名召回 / 人工修订率评测集；
- 10,000 人物 / 100,000 DNA 匹配大规模性能基准、前端 DNA Web Worker 迁移；
- 真机与 Playwright 多视口回归。

详见 [07_DATA_GAP_AND_QUALITY_AUDIT.md](07_DATA_GAP_AND_QUALITY_AUDIT.md) 与 [08_IMPLEMENTATION_ROADMAP.md](08_IMPLEMENTATION_ROADMAP.md)。
