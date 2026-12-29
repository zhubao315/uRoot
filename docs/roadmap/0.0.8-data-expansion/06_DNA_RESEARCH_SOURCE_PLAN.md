# 06 · DNA 学术文献库与古 DNA 研究数据中心计划

> 必须明确区分四类资料，**不得互相替代**：
> ① 用户个人 DNA 匹配资料（本地加密，永不入库/公开）；
> ② 现代人群遗传学研究；
> ③ 古代人类基因组研究；
> ④ 父系/母系单倍群参考资料。
> 古代样本的群体遗传结果**不能**直接证明某个现代姓氏、宗族或个人的祖先身份。

## 1. 接入资源

| 来源 | 用途 | 许可/约束 |
|---|---|---|
| IGSR / 1000 Genomes | 现代群体遗传学参考 | 逐数据集 reuse statement；样本匿名化，不是家谱亲戚查询库 |
| Allen Ancient DNA Resource (AADR) / Harvard Dataverse | 古 DNA 研究目录 | Dataverse 页列 CC0；须引用 AADR 版本与每样本原始论文 |
| Shared cM Project | 已知亲属共享 cM 观察 | 公开最新版本 v4.0（2020-03，近 60,000 份提交）；逐项对照原始表格 |
| ISOGG Y-DNA Tree | Y-DNA 单倍群参考 | 文献入口 |
| PubMed / Europe PMC / Crossref / OpenAlex | 论文发现与元数据 | 按各自许可处理摘要与全文 |
| 中国及东亚古 DNA 论文 | 第一批种子文献 | 见 [02_GLOBAL_SOURCE_INVENTORY.md](02_GLOBAL_SOURCE_INVENTORY.md) 第 5 节 |

## 2. 十四个文献主题（与 Prompt 06 统一 ID）

`T01` 东亚人口形成、`T02` 中国南北人群交流、`T03` 黄河流域古 DNA、`T04` 长江流域古 DNA、`T05` 华南古人群、`T06` 东南沿海和海岛迁徙、`T07` 南岛语系和台湾史前迁徙、`T08` 中亚/河西走廊/丝绸之路、`T09` 中国历史时期人口交流、`T10` Y-DNA 父系谱系、`T11` mtDNA 母系谱系、`T12` 常染色体 IBD 和亲缘推断、`T13` 内婚制与 Pedigree Collapse、`T14` 古 DNA 采样与研究伦理。

## 3. 核心模型

### 3.1 LiteratureRecord

`literature_id`、`doi`、`pmid`、`pmcid`、`title`、`title_zh`、`authors`、`journal`、`publication_date`、`abstract`、`abstract_rights`、`open_access_status`、`full_text_url`、`license`、`dataset_refs`、`sample_count`、`geographic_scope`、`temporal_scope`、`population_groups`、`research_methods`、`main_findings`、`limitations`、`references`、`citation`、`retrieved_at`、`metadata_provider`。

摘要和全文必须按各自版权与开放许可处理；付费或受限论文只存 DOI、摘要（仅允许时）、引用和外链。

### 3.2 AncientDNASampleReference

`sample_id`、`dataset_id`、`aadr_version`、`archaeological_site`、`archaeological_culture`、`region`、`latitude`、`longitude`、`dating_raw`、`date_start`、`date_end`、`reference_genome`、`haplogroup_y`、`haplogroup_mt`、`sample_quality`、`original_study_doi`、`archive_url`、`data_license`。

样本元数据必须与原始论文绑定；不得仅凭考古文化或古代单倍群推断现代某姓氏、宗族或具体家庭的祖先身份。

## 4. Shared cM 参考数据整改（0.0.8 必做）

### 4.1 问题

0.0.7 `scripts/uRoot/dna/constants.py`：
- `RELATIONSHIP_REFERENCE_VERSION = "isogg-shared-cm-screening-2024"`；
- `RELATIONSHIP_REFERENCE_SOURCE = "ISOGG Autosomal DNA statistics / Shared cM Project approximate ranges (screening envelope only; overlapping ranges are not probabilities)"`。

该版本名把自行整理的区间冠以「官方 2024 数据集」之名，与公开事实不符（Shared cM Project 最新项目文章仍为 v4.0，2020-03）。

### 4.2 修正

- 版本标识改为 `uroot-internal-screening-envelope-v1`，附 `RELATIONSHIP_REFERENCE_PROVENANCE`：记录 Shared cM Project v4.0（2020-03，~60,000 submissions）、统计口径、逐项对照原始表的要求、非唯一关系声明。
- 保留 `unique: False` 与 `RELATIONSHIP_DISCLAIMER`；不伪造各关系观察样本数、概率分布或「官方 2024」出处。
- 保留现有区间数值与 `relationship_ranges()` 行为，不破坏 0.0.7 测试与 DNA 数据层兼容性。

### 4.3 DNA 聚类解释整改

`cluster_matches()` 的连通分量统一标注「共享匹配关系群组」，禁止标注「已识别共同祖先」；间接连接、内婚制与家谱坍缩是已知局限（见 [01_REPOSITORY_CONTENT_AUDIT.md](01_REPOSITORY_CONTENT_AUDIT.md) 4.1）。

## 5. 第一阶段成果

- 东亚古 DNA 文献目录（6 篇种子文献 + `literature/bibliography/`）
- 中国南北人群迁徙文献目录（`literature/collections/`）
- Y-DNA / mtDNA 参考资料（`literature/research-topics/`）
- AADR 样本元数据目录（字段与 Schema，样本须绑定原始论文）
- 亲缘关系统计参考资料（`data/derived/shared-cm-reference.json`）
- DNA 研究论文引用图谱（`literature/` 与 `data/derived/`）

**原始基因型数据和个人 DNA 数据绝不进入公开数据仓库。**
