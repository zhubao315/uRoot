# 04 · 中国家谱、姓氏、人物与古籍来源计划

> 目标：从「家谱研究指南」升级为可搜索、可定位、可引用的结构化资料系统。
> 红线：不编造馆藏号、族谱版本、祖先关系；外部历史人物只能是 `Candidate Identity`，不能自动写入正式家谱；历史名人记录与用户自己的祖先人物记录严格分开。

## 1. 上海图书馆优先接入（P0）

接入对象：开放数据平台、家谱目录、人名规范库、华人姓氏、中国历史纪年、地理名词表、收藏机构名录、避讳字知识库、古籍刻工、上海地名志、家谱原文目录。

- 通过正式 API Key 与开发者指南接入（https://opendata.library.sh.cn/opendata/ 、https://data.library.sh.cn/index）。
- 先读授权政策，确认是否允许本地存储、索引与公开展示；**不批量复制无授权全文**。
- 重点建设：家谱目录元数据、家谱姓氏与祖籍地索引、人名规范记录、历史地名与机构权威记录、家谱原文馆藏入口/卷次/页码索引。
- 登记表样例：`data/registry/sources.yml` 的 `SHL-JIAPU-CATALOG`，`status: needs_api_registration_and_rights_review`。

## 2. CBDB 接入（高价值，授权受限）

- 严格区分当前 standalone release 范围与超出其范围的新数据（详见 [03_DATASET_LICENSE_MATRIX.md](03_DATASET_LICENSE_MATRIX.md) 第 3.1 节）。
- 建立：CBDB ID 关联、别名/字/号/异名、生卒时间、籍贯与活动地、官职与科举、亲属及社会关系引用、原始书目来源。
- 对不允许公开访问或衍生的数据，不在 uRoot 公开页面提供记录级查询。

## 3. 核心数据模型

### 3.1 JiapuCatalog（家谱目录）

字段：`jiapu_id`、`title`、`surname`、`hall_name`、`ancestral_place`、`compilation_date`、`dynasty`、`compiler`、`edition`、`volume_count`、`repository`、`collection_id`、`call_number`、`digital_object_url`、`source_url`、`language`、`rights_status`、`citation`、`verification_status`。

同时支持：族谱版本、重修/续修记录、支派、堂号、字辈、祖籍村落、迁徙路线。**没有原始谱页或明确来源时，不能自动补全世系。**

### 3.2 PersonAuthority（中国历史人物权威层，独立）

字段：中文简繁姓名、异体字、字/号、别名、方言罗马字、生卒日期、历史地名、人物活动、亲属关系来源、文献引用、权威机构 ID。

- 与外部历史人物记录区分：外部人物只是 `Candidate Identity`，须经人工复核才能进入研究命题；不得自动写入正式家谱。
- 与用户自己的祖先人物记录严格分离（Vault Schema 1.0 不变）。

### 3.3 古籍与地方志目录索引

字段：书名、朝代、修纂者、刻印年代、版本、卷次、页码、收藏机构、索书号、影像链接、数字权利、原始引用、研究主题。重点覆盖福建、广东、江西、浙江、江苏、山东、河南、安徽、湖南、湖北、海南及海外华侨原籍地区。

## 4. 第一阶段六个专题

1. **中国家谱目录资源专题**：以 `JiapuCatalog` 结构化馆藏记录为目标；样本存 `data/fixtures/synthetic/genealogy/`（纯虚构，带 `synthetic fictional 虚构` 标记）。
2. **中国姓氏和方言罗马字专题**：扩充 `data/names/dialect-romanizations.yml`（现有 25 组），强调「同拼写多姓」风险，仅作检索线索。
3. **中国历史人物资料专题**：以 `PersonAuthority` 为目标，CBDB ID 外部关联，不公开受限记录级查询。
4. **地方志和古籍检索专题**：馆藏目录 + 文献定位 + 人工摘录 + 原件引用；不脚本批量抓整库。
5. **宗族、堂号、字辈、祠堂资料专题**：与 `archives/chinese/mainland/05-clans-ancestral-halls.md` 指南对应，转为结构化索引。
6. **碑刻和墓志资料专题**：与 `archives/chinese/mainland/06-epigraphy-tombstones.md` 对应，记录拓片/释文/馆藏定位与数字权利。

所有记录必须有真实来源 URL 或馆藏定位；`data/public/` 只放可再发布的小型结构化数据，大型 PDF/TIFF/受限影像仅保留官方链接、档号、页码与哈希。

## 5. 实施边界

- 0.0.8 建立模型、Schema、登记表、纯虚构样本与测试；**不**批量下载上海图书馆/CBDB/国家图书馆数据。
- 实际接入须先完成：API Key 注册、逐数据集许可审核、速率限制与增量同步策略、`data/manifests/` 校验。
