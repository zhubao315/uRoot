# 03 · 数据集授权矩阵

> 核心原则：**数据文件必须保留各自来源许可证。仓库代码采用 MIT，绝不意味着第三方数据自动为 MIT。**
> 授权未知的数据：禁止自动下载、镜像与发布；只能建立资源索引（Link Only / Permission Required）。
> 本矩阵与 `data/registry/licenses.yml`、`data/registry/sources.yml` 同步维护。

## 1. 许可分级（A–I）

| 级别 | 标识 | 含义 | 允许操作 | 禁止操作 | 示例 |
|---|---|---|---|---|---|
| A | `CC0` / `Public Domain` | 公共领域奉献 | 下载、整理、再发布、商业使用（按适用法域） | 不得暗示原机构背书 | Wikidata 结构化数据、OpenAlex、AADR Harvard Dataverse 页所列 CC0 |
| B | `CC BY` | 署名 | 下载、整理、再发布、商业使用、衍生 | 必须署名 | GeoNames |
| C | `CC BY-SA` | 署名-相同方式共享 | 下载、整理、再发布、衍生 | 衍生须同许可、须署名 | 部分开放馆藏 |
| D | `CC BY-NC-SA` | 署名-非商业-相同方式共享 | 非商业整理与再发布（同许可） | 商业使用、改变许可 | CBDB 单机版当前发布日前且数据量范围内的数据 |
| E | `CC BY-ND` / 限制衍生 | 不得演绎 | 原文引用、链接 | 改编、衍生发布 | 部分博物馆/档案数字物件 |
| F | `Metadata Only` | 仅元数据可复用 | 书目/目录元数据、引用、外链 | 镜像全文、影像或记录级内容 | NARA、Chronicling America、NLB/NAS、CHGIS/TGAZ、IGSR、Crossref、PubMed、Europe PMC、Shared cM Project |
| G | `Permission Required` | 需书面授权 | 建立索引与授权申请指引 | 下载、镜像、公开再分发 | CADAL 侨批全文、受限馆藏影像、CBDB 超出单机版范围的新数据 |
| H | `Link Only` | 仅外链 | 记录官方 URL、档号、引用 | 保存副本、批量抓取 | 国家古籍库、台湾记忆、地方志、ISOGG、Archives NZ |
| I | `Restricted Personal / Genetic Data` | 受限个人与遗传数据 | 仅在用户本地授权范围内处理 | **永不入库、永不公开、禁止云端默认上传** | 原始 VCF/BAM/CRAM/FASTQ/FASTA/SAM/BED、在世者资料、身份号码、住址、DNA 原始基因型 |

## 2. reuse_class 与操作判定

`data/registry/sources.yml` 中每条来源使用以下字段描述治理结论：

- `reuse_class`：`open_redistributable` / `open_metadata_only` / `api_with_agreement` / `permission_required` / `link_only` / `prohibited`
- `allowed_operations`：`metadata_search`、`metadata_linking`、`external_link`、`citation_only`、`local_authorized_import`（仅限 I 类的用户本地授权处理）
- `forbidden_without_permission`：`bulk_mirror`、`digital_object_redistribution`、`full_text_reuse`、`public_record_query_api`、`commercial_reuse`、`derivative_dataset_release`
- `source_attribution_required`：布尔
- `last_checked` / `last_verified`：`last_checked` 为桌面核对日期；`last_verified` 仅在逐数据集完成授权/内容核验后填写，未核验保持 `null`

判定函数 `classify_operations()`（`scripts/uRoot/data_hub/registry.py`）依据 `reuse_class` 返回允许/禁止操作集合；`scripts/data-registry-validate` 会拒绝任何「授权未知却进入公开目录」的数据集。

## 3. 重点来源授权判定

### 3.1 CBDB（2026-08-20 新规，已在线抽查）

- 判定界限：以当前 CBDB 单机版**发布日期**及其**数据量**为界。
- 界内：CC BY-NC-SA 4.0（D 类），须署名、非商业、衍生同许可。
- 界外（发布日晚于单机版或超出其数据量）：CBDB 自订条款（G 类）——须署名并标明版本、非商业、不得演绎、**不得再分发或以任何形式使第三方得以存取，包括作为公开网站、应用或 API 的数据源**。
- 对 uRoot 的结论：保留 CBDB 人物 ID 与引用，采用外部来源链接；仅对允许的单机版数据按许可保存版本；**绝不把最新线上 CBDB API 包装成 uRoot 的公开人物查询接口**。

### 3.2 Shared cM Project（版本核实）

- 公开 Shared cM Project 页面列出最新项目文章为 v4.0（2020-03，近 60,000 份提交）。
- 0.0.7 代码中的 `isogg-shared-cm-screening-2024` 无对应官方数据集出处，须改为诚实版本标识（`uroot-internal-screening-envelope-v1`），并明确「非官方 2024 数据集」。
- 各关系观察样本数与概率分布若无原始表格支撑，禁止生成。

### 3.3 AADR / 1000 Genomes

- AADR：Harvard Dataverse 页列 CC0，但须引用 AADR 数据版本与每个样本对应的原始研究论文；仅保存样本元数据目录与引用，不保存原始测序数据。
- 1000 Genomes / IGSR：开放研究数据，逐数据集查看 reuse statement 并引用；样本匿名化，**不是**查询具体用户亲戚关系的家谱数据库，禁止与用户个人 DNA 混用。

### 3.4 上海图书馆开放数据

- 13 类数据集与家谱原文目录需注册 API Key 并遵守开发指南；**逐数据集**核验是否允许本地存储、索引与公开展示；不批量复制无授权全文。
- 登记表样例见 `data/registry/sources.yml`（`SHL-JIAPU-CATALOG`），状态 `needs_api_registration_and_rights_review`。

## 4. 中国资料的结构化目标

不简单增加 100 篇档案说明文章，而是把上海图书馆、地方志、国家图书馆、港澳台数字典藏、侨批转化为结构化「馆藏记录」。一条家谱目录至少包含：

```
书名 → 姓氏 → 祖籍地 → 修谱年代 → 编修者 → 堂号 → 卷数 → 版次 → 收藏机构 → 索书号 → 数字对象 → 授权状态
```

没有原始谱页或明确来源时，**不得自动补全世系**；禁止编造馆藏号、族谱版本和祖先关系。

## 5. 来源追溯链

所有数据统一建立：

```
Source → Dataset → Record → Document → Page → Evidence → Claim
```

- `Source`：机构与官方入口（登记于 `data/registry/sources.yml`）
- `Dataset`：具体数据集与 Manifest（登记于 `data/catalog/datasets.yml`、`data/manifests/`）
- `Record`：结构化记录（家谱目录、人物权威、迁徙、侨批、文献、古 DNA 样本等）
- `Document` / `Page`：原件、卷次、页码、图像坐标、SHA-256
- `Evidence`：姓名、关系、事件、地点、迁徙与来源依赖
- `Claim`：候选关系命题，附支持证据、反证及核验状态

**AI 不能因为两个人同姓、同村或同堂号，就从目录记录生成「祖先关系」。**
