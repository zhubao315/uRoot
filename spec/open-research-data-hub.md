# uRoot Open Research Data Hub 规格（0.1.0）

## 1. 目标与边界

uRoot 0.0.8 建立统一公开研究数据资产体系，0.1.0 在此基础上完成 Research Library 产品整合与工作台跨模块查询，把「研究工具 + 档案指南」升级为「研究工具 + 档案指南 + 可追踪的公开数据目录与文献索引」。核心不是增加功能菜单，而是建设四类资产：家谱与历史人物数据、DNA 与人口遗传学资料、历史迁徙与地理数据、原始文献与证据资源。

本规格**不修改** Vault Schema 1.0、GEDCOM 解析器、已有 DNA 确定性算法行为、24 篇原有档案指南与 MIT `LICENSE`。`data/calendar/`、`data/names/`、`data/places/` 原样保留，不覆盖。

## 2. 目录结构

```
data/registry/     sources.yml / licenses.yml / update-policy.yml
data/catalog/      datasets.yml（Source→Dataset→Record）
data/manifests/    dataset-lock.json / checksums.json
data/public/       仅 A/B/C 类小型可再发布结构化数据
data/derived/      归一化地名、共享 cM 参考派生说明等
data/fixtures/synthetic/  纯虚构样本（逐文件带 synthetic fictional 虚构 标记）
literature/        bibliography / collections / reviews / research-topics
```

大型 PDF、TIFF、原始测序文件与受版权保护影像**不因目录结构被默认收进 Git**；只保留官方原始链接、档案号、页码、哈希与授权允许的公开副本。

## 3. Source Registry 与 Dataset Manifest

每个外部来源在 `data/registry/sources.yml` 登记 `source_id`、`source_name`、`institution`、`official_url`、`api_url`、`api_version`、`region`、`language`、`resource_type`、`authentication`、`terms_url`、`license`、`attribution`、`reuse_class`、`allowed_operations`、`restricted_operations`、`privacy_class`、`last_checked`、`last_verified`、`update_frequency`、`contact`、`status`。

每个数据集在 `data/catalog/datasets.yml` 登记 `dataset_id`、`source_id`、`title`、`description`、`data_version`、`release_date`、`retrieved_at`、`license`、`citation`、`file_list`、`file_size`、`sha256`、`record_count`、`schema_version`、`transformation_history`、`source_record_range`、`pii_risk`、`permission_status`、`redistribution_status`。

`classify_operations()` 由 `reuse_class` 推导允许/禁止操作；显式列表只能收紧、不能放大权利。`data/public/` 下每个文件必须有 `public_allowed` 的 Manifest 支撑，否则 `data-registry-validate` 失败。

## 4. 许可分级 A–I 与红线

A `CC0` / Public Domain；B `CC BY`；C `CC BY-SA`；D `CC BY-NC-SA`；E `CC BY-ND`；F `Metadata Only`；G `Permission Required`；H `Link Only`；I `Restricted Personal / Genetic Data`。

- 仓库代码 MIT **不覆盖**第三方数据；授权未知只建索引，禁止下载、镜像、发布。
- 原始基因型（VCF/BAM/CRAM/FASTQ/FASTA/SAM/BED）、在世者资料与受限档案影像永不入库或公开。
- CBDB 仅保留单机版范围内 ID 外部关联，不提供公开记录级查询接口。
- 公开网站必须展示 NARA 非背书声明（如接入 NARA Catalog API）。

## 5. 来源追溯链

`Source → Dataset → Record → Document → Page → Evidence → Claim`。`raw` 与 `normalized` 分离；历史地名三层（原始 / 历史 / 现代）不覆盖原件；外部历史人物一律 `Candidate Identity`；AI 不得因同姓、同村或同堂号从目录记录生成祖先关系。

## 6. 连接器与更新机制

可插拔 Connector：API、CSV/TSV、JSON/JSON-LD、RDF/Turtle、XML/MARC/MODS、IIIF Manifest、DOI/Literature Metadata。支持速率限制、指数退避、ETag/Last-Modified、增量更新、SHA-256、去重、失败记录、断点恢复、来源版本追踪、API 密钥仅从环境变量读取。

CLI：`data-registry-validate`、`data-audit`、`data-fetch`、`data-update`、`data-report`。**默认离线，CI 不批量抓取远程数据**；`data-fetch` 仅在显式来源与已登记许可下输出离线计划，真实在线连接器未实现并如实标注。

## 7. 两个数据整改

1. DNA 匹配聚类连通分量统一标注「共享匹配关系群组」，禁止标注「已识别共同祖先」。
2. Shared cM 参考版本由无官方出处的 `isogg-shared-cm-screening-2024` 修正为 `uroot-internal-screening-envelope-v1`，附 provenance（Shared cM Project v4.0，2020-03，近 60,000 份提交），不伪造观察样本数与概率分布。
