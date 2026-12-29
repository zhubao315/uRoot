# 08 · 0.0.8 实施路线图

> 阶段主题：**uRoot 0.0.8 — Open Research Data Hub & Historical Knowledge Expansion**
> 依据《uRoot 深度审计与公开资料建设方案》Prompt 01–07。核心是把 uRoot 从「能处理用户提供的家谱数据」升级为「能持续挖掘全球公开历史资料、构建家族知识网络、辅助遗传谱系研究、每条结论都能回到原始来源」的研究平台。
> 不增加空页面、不重写 Vault Schema 1.0、不改 GEDCOM 解析器、不改现有 DNA 确定性算法、不删 24 篇原有指南与 MIT LICENSE。

## 1. 分阶段交付

| 阶段 | 对应 Prompt | 交付 | 验收 |
|---|---|---|---|
| S1 审计规划 | 01 | `docs/roadmap/0.0.8-data-expansion/` 8 份文档 | 实际读取仓库 + 外部来源分类 + 两项整改方案 |
| S2 数据治理底座 | 02 | `data/registry/`、`data/catalog/`、`data/manifests/`、`data/public/`、`data/derived/`、`data/fixtures/synthetic/`、`literature/`；`scripts/uRoot/data_hub/`；5 个 CLI | `data-registry-validate` PASS；授权未知数据不得进入公开目录 |
| S3 中国家谱资料 | 03 | `JiapuCatalog`、`PersonAuthority`、古籍地方志目录模型 + 6 专题 + 纯虚构样本 | 无编造馆藏号/祖先关系；外部人物标 Candidate Identity |
| S4 迁徙与侨批 | 04 | `MigrationEvent`、`QiaopiCatalog` + 8 专题 + 历史地名三层 + 纯虚构样本 | 原始货币/日期保留；地图线路有来源或标假设 |
| S5 DNA 文献与古 DNA | 05 | `LiteratureRecord`、`AncientDNASampleReference`、14 主题、6 篇种子文献；Shared cM 版本与聚类解释整改 | `validate-dna` PASS；不伪造概率与样本数 |
| S6 文献发现与知识库 | 06 | 连接器抽象、DOI/PMID/PMCID 去重、质量分级、12 专题、Obsidian Markdown+YAML 导出、增量同步 | 不默认 CI 抓取；引用完整性检查 |
| S7 原始文献流水线 | 07 | `DocumentIntelligencePipeline` 端到端字段、中文专项、`EvidenceFragment` 页码级溯源、AI 候选结构、Planned 标注 | 点击结论回到原件页与 bbox；未接入模型标 Planned |
| S8 归一发布 | — | 版本 0.0.8、README/CHANGELOG/START_HERE/首页资源中心、全量测试、CI、tag/Release、线上验收 | 126+ pytest、7+ 校验、CI 全绿、Pages HTTP 200 |

## 2. 数据目录治理规则

- `data/registry/`：来源、许可、更新策略（治理元数据，可版本化）。
- `data/catalog/`：数据集清单与 Source→Dataset→Record 关系。
- `data/manifests/`：dataset-lock.json、checksums.json（哈希、记录量、权限状态）。
- `data/public/`：仅 A/B/C 类小型可再发布结构化数据；**不含**虚构人物冒充真实，不含受限全文与影像。
- `data/derived/`：归一化地名、别名索引、迁徙路线、研究索引（派生，标注来源与核验状态）。
- `data/fixtures/synthetic/`：纯虚构样本，逐文件带 `synthetic fictional 虚构` 标记。
- `literature/`：bibliography、collections、reviews、research-topics；每篇文献稳定 ID + DOI/PMID/许可/检索时间/外链。
- **不覆盖**已有 `data/calendar/`、`data/names/`、`data/places/`。大型 PDF/TIFF/测序文件不因目录结构被默认收进 Git。

## 3. 连接器与更新机制

可插拔 Source Connector：API、CSV/TSV、JSON/JSON-LD、RDF/Turtle、XML/MARC/MODS、IIIF Manifest、DOI/Literature Metadata。

必须支持：速率限制、重试与退避、ETag/Last-Modified、增量更新、SHA-256、去重、失败记录、断点恢复、来源版本追踪、API 密钥安全管理。

CLI：`scripts/data-registry-validate`、`scripts/data-audit`、`scripts/data-fetch`、`scripts/data-update`、`scripts/data-report`。**不得默认在每次 CI 中批量抓取远程数据**；`data-fetch` 仅在显式参数与已登记许可下工作，未授权来源返回拒绝并写失败记录。

## 4. 来源状态分类（贯穿全部文档与登记表）

`Open and Redistributable` / `Open Metadata Only` / `API with Agreement` / `Permission Required` / `Link Only` / `Prohibited / Not Suitable`。

## 5. 第一阶段建议实际接入清单

1. 上海图书馆家谱目录元数据（先 API Key + 逐数据集许可审核）。
2. CBDB 单机版范围内人物 ID 外部关联（不提供公开记录级查询）。
3. NARA Catalog API 专题目录（先 Key + NARA 非背书声明）。
4. OpenAlex / Crossref / PubMed / Europe PMC / DataCite 文献元数据（按主题增量）。
5. GeoNames / Wikidata 历史地名参照（按许可归一化）。
6. AADR 与 6 篇东亚古 DNA 种子文献目录。
7. Shared cM Project v4.0 出处核验与本地 cM 参考版本归一。

## 6. 不可突破的红线

- 不编造人物、亲属关系、日期、地名、堂号、馆藏号、档号、引语或来源。
- 不把网站公开浏览误认为数据可自由转载；许可未知只建索引。
- 原始基因型与在世者资料永不入库/公开；AI 不自动写库、合并或确认亲属关系。
- 本地执行标 `local_deterministic_simulation`；未运行校验不写「通过」，未核验链接不写「已读」。
- 不削弱任何既有校验规则或删测试；24 篇原有指南与 LICENSE 逐字节不变。
