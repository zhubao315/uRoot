# uRoot 文献库 / Literature

> uRoot 0.0.8 · `local_deterministic_simulation` · 书目元数据优先，摘要与全文按各自版权处理。

## 目录

- `bibliography/`：稳定 ID 的种子文献 Markdown + YAML（含 DOI、PMID、来源、许可、检索时间与外链）。
- `collections/`：12 个专题文献集合，与 DNA 文献库统一主题 ID。
- `research-topics/`：14 个统一文献主题（T01–T14）。
- `reviews/`：文献质量分级与授权审阅说明。

## 检索策略

16 个检索主题：`Genealogy`、`Chinese genealogy`、`Chinese historical demography`、`Chinese diaspora`、`Chinese migration history`、`Overseas Chinese archives`、`Qiaopi`、`Ancient DNA East Asia`、`East Asian population genetics`、`Y-DNA`、`mtDNA`、`Genetic genealogy`、`Historical GIS`、`Historical gazetteers`、`Digital humanities`、`Historical OCR / HTR`

数据源：OpenAlex（CC0）、Crossref、PubMed、Europe PMC、PMC OAI-PMH、DataCite。DOI / PMID / PMCID 去重，支持 ORCID / ROR 关联与撤稿状态检查；不默认在 CI 抓取远程数据。

## 增量同步与引用完整性

- 离线查询计划由 `build_query_plan()` 生成，默认 `ci_default_fetch: False`，不发出网络请求；真实连接器须显式 `allow_network=True` 且 API Key 仅从环境变量读取。
- 增量更新以 `since` 日期、ETag / Last-Modified 与 DOI/PMID/PMCID 稳定 ID 去重为基础；采集结果先经 `check_citation_integrity()` 校验引用、摘要权利与开放许可声明，再进入 `bibliography/`。
- 质量分级由 `classify_quality_level()` 给出（Review / Preprint / Dataset Descriptor / Book / Thesis / Archive Finding Aid / Government Report / Peer-reviewed Article），见 [reviews/QUALITY_AND_RIGHTS.md](reviews/QUALITY_AND_RIGHTS.md)。
- 主题覆盖由 `topic_coverage()` 对照 14 个统一主题 T01–T14 统计；12 个专题集合 C01–C12 见 [collections/](collections/)。

## Obsidian 互操作

`export_obsidian_markdown()` 导出 Markdown + YAML frontmatter，保留稳定 `id`、归一化 DOI、来源/数据集 ID、许可、检索时间、外链与 `population_result_applied_to_modern_family: false`；仅写书目元数据，不内嵌 PDF 二进制。稳定 DOI 统一为小写规范形式（如 `10.1038/s41586-021-03336-2`），与去重键一致。

## 诚实边界

- 群体遗传与古 DNA 结果不能证明某个现代姓氏、宗族或个人的祖先身份。
- 不把 PDF 二进制无授权写入 Vault 或 Git；未接入的模型与未执行的在线检索标注 `Planned` / `待验证`。
