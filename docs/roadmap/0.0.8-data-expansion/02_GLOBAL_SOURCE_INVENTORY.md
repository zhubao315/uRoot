# 02 · 全球公开数据资源清单

> 本清单是 **Source Registry 的规划基线**，按用户审计材料与本次抽查整理；除已标明在线抽查的两项外，其余均为 `desk_checked`、`last_verified: null`。
> **严禁把网站公开浏览误认为数据可自由转载。** 每个来源的授权、下载、再分发与商业使用结论，以 [03_DATASET_LICENSE_MATRIX.md](03_DATASET_LICENSE_MATRIX.md) 与 `data/registry/sources.yml` 为准。
> 状态分类：`Open and Redistributable` / `Open Metadata Only` / `API with Agreement` / `Permission Required` / `Link Only` / `Prohibited / Not Suitable`。

## 1. 中国家谱、姓氏、人物与古籍

| 来源 | 官方 URL | 机构 | 资源类型 | 地域/时间 | 字段/规模线索 | 接入方式 | 授权与限制 | 状态 |
|---|---|---|---|---|---|---|---|---|
| 上海图书馆开放数据平台 | https://opendata.library.sh.cn/opendata/ | 上海图书馆 | 家谱目录、人名规范、姓氏、纪年、地名、机构、避讳字、刻工 | 中国大陆 | 13 类数据集：>10.5 万种家谱目录、135 万余条人名规范、约 10,000 条上海地名志、879 条纪年 | Linked Data / REST API，需注册 API Key | 逐数据集核验；不得批量镜像无授权全文 | API with Agreement |
| 上海图书馆数据 API | https://data.library.sh.cn/index | 上海图书馆 | 家谱原文目录、卷次页码索引 | 中国大陆 | 馆藏入口 | API | 遵守开发指南与单数据集许可 | API with Agreement |
| CBDB 中国历代人物传记数据库 | https://cbdb.hsites.harvard.edu/ | 哈佛大学等 | 历史人物、别名、亲属、社会关系、地址、任官、传记来源 | 7–19 世纪，约 657,909 人（2026-05 公开介绍） | `c_personid`、别名、亲属/社会关系、出处 | 单机版 / REST API `https://cbdb.fas.harvard.edu/cbdbapi/person` | **2026-08-20 生效**：单机版当前发布日前且数据量范围内 CC BY-NC-SA 4.0；超出禁止再分发、不得作为公开网站/应用/API 数据源；本次已在线抽查授权页 | Open Metadata Only（限定单机版范围内，禁止公开查询接口） |
| 国家图书馆中华古籍资源库 | https://read.nlc.cn/ | 中国国家图书馆 | 旧族谱、省府县志、地方人物传记、墓志碑刻、古籍版本 | 中国大陆 | 卷次、页码、版本、影像 | 馆藏目录 + 文献定位 + 人工摘录 + 原件引用 | 不使用脚本批量抓取整库；不复制受限影像 | Link Only |
| CADAL 侨批与百年家书 | https://www.cadal.edu.cn/ | CADAL 项目管理中心 | 侨批、家书、古籍 | 中国大陆/海外 | 历史竞赛页曾列约 50,065 条（仅历史线索，非当前可下载量） | 目录 + 检索入口 | 社会公众访问公有领域与授权用户访问受版权资源权限不同 | Permission Required |
| 台湾记忆 Taiwan Memory | https://tbmc.ncl.edu.tw/ | 台湾地区相关典藏机构 | 日治户籍文书、地方志、契约碑刻拓片、老照片 | 台湾地区 | 数字物件目录 | 索引 + 外链 | 按国家图书馆与合作机构版权规范申请，部分需书面授权 | Link Only |
| 香港政府档案处 | https://www.archives.gov.hk/ | 中国政府档案处（香港） | 商贸、移民、社团、人口、土地、港口与近代家族档案 | 香港及华南 | 档案系列、档号、时间、地点、中英文名 | 专题目录 | 记录访问限制与可引用范围 | Open Metadata Only |
| 各地地方志与档案馆 | 各省/市/县地方志办公室、档案馆官网 | 各级机构 | 地方志、人物志、金石 | 中国大陆 | 卷次页码、馆藏定位 | 目录 + 原件引用 | 逐馆核验 | Link Only / Permission Required |

## 2. 全球移民、海外华人与迁徙档案

| 来源 | 官方 URL | 机构 | 价值 | 接入方式 | 授权与限制 | 状态 |
|---|---|---|---|---|---|---|
| NARA Catalog API | https://catalog.archives.gov/ | 美国国家档案馆 | 排华法案 1882–1943、移民身份审查、船舶旅客名单、旧金山入境、华人商户家庭、口供证词 | API（需 Key，默认每月 10,000 次） | 必须展示 NARA 非背书声明；不得影响目录性能或绕过限制 | API with Agreement |
| Library of Congress Chronicling America | https://chroniclingamerica.loc.gov/ | 美国国会图书馆 | 华侨社团、商号、婚丧讣告、移民新闻、港口船期 | OCR 批次索引、页 URL、SHA-256 校验 | 2026 年已迁移新站并扩充批次 OCR；图像与 OCR 转载权逐来源核对 | Open Metadata Only |
| 新加坡 NLB / NAS / NewspaperSG | https://search.nlb.gov.sg/ | 新加坡国家图书馆 / 国家档案馆 | 1831–2009 报纸、记录、文件、地图、口述历史 | 记录目录、检索链接、引用信息 | 部分仅元数据在线；报纸全文与口述历史有馆内/版权限制 | Open Metadata Only |
| CADAL 侨批（见上） | https://www.cadal.edu.cn/ | CADAL | 汇款家书、寄/收件人关系、日期地点 | 目录 + 字段 | 全文须先获授权 | Permission Required |
| Archives New Zealand Passenger Lists | https://www.archives.govt.nz/ | 新西兰档案馆 | 1838–1973 抵达旅客名单；>100 年记录可经 FamilySearch 查阅 | 专题目录 | 早期名单不完整，1910 年前有缺口 | Link Only |
| National Archives of Australia | https://www.naa.gov.au/ | 澳大利亚国家档案馆 | 入境与移民档案 | 目录 + 外链 | 逐系列核验 | Link Only / Open Metadata Only |
| Library and Archives Canada | https://www.bac-lac.gc.ca/ | 加拿大图书馆与档案馆 | 人头税、铁路华工、移民记录 | 目录 + 外链 | 逐系列核验 | Link Only / Open Metadata Only |
| Open Archives / A2A | https://www.openarchieven.nl/ | Open Archives | 民事登记结构化数据，支持 A2A/CSV/XML/N-Triples/OAI-PMH；目录列 212 个机构 | 统一人物/事件/关系/档案引用 | 部分机构要求不公开再分发，逐数据集处理 | Open Metadata Only / API with Agreement |

## 3. 历史地名与全球地理数据

| 来源 | 官方 URL | 许可 | 价值 | 建议接入方式 | 状态 |
|---|---|---|---|---|---|
| China Historical GIS / CHGIS | https://sites.fas.harvard.edu/~chgis/ | 学术研究用途，不允许商业、转售或再分发 | 221 BCE–1911 CE 中国历史行政区划时间序列 | 历史地名参照与链接 | Open Metadata Only（非商业） |
| Temporal Gazetteer / TGAZ | https://sites.fas.harvard.edu/~chgis/ | 学术研究用途 | 中文/藏文/俄文及罗马字历史地名查询 | 优先研究 API | Open Metadata Only |
| GeoNames | https://www.geonames.org/ | CC BY（署名，按原样提供） | 全球多语言地名与别名 | 可按许可保存与归一化 | Open and Redistributable |
| Wikidata | https://www.wikidata.org/ | CC0 | 人物、地点、历史事件与外部权威 ID | 选择性关联，遵守 API 规范 | Open and Redistributable |

## 4. DNA、古 DNA 与人口遗传学资料

| 来源 | 官方 URL | 价值 | 许可/限制 | 状态 |
|---|---|---|---|---|
| IGSR / 1000 Genomes | https://www.internationalgenome.org/ | 现代群体遗传学参考；样本匿名化，非查询具体亲戚的家谱库 | 逐数据集 reuse statement，须引用相关研究 | Open Metadata Only |
| Allen Ancient DNA Resource (AADR) | https://dataverse.harvard.edu/ | 古代人类基因组统一数据集 | Harvard Dataverse 页列 CC0，仍须引用版本与每样本原始研究论文 | Open and Redistributable（元数据/引用） |
| Shared cM Project | https://www.sharedcmresources.com/ | 已知亲属关系的共享 cM 观察 | 公开最新版本 v4.0，2020-03，近 60,000 份提交（本次在线抽查线索）；逐项对照原始表，不把自整理区间当官方 2024 数据集 | Open Metadata Only |
| ISOGG Y-DNA Tree | https://isogg.org/tree/ | Y-DNA 单倍群参考 | 文献入口 | Link Only |
| PubMed | https://pubmed.ncbi.nlm.nih.gov/ | 遗传学/考古学论文 | 书目元数据 E-utilities | Open Metadata Only |
| Europe PMC | https://europepmc.org/ | 生命科学元数据与开放全文 | 按许可检索开放全文 | Open Metadata Only / Open and Redistributable（OA 全文） |
| Crossref | https://www.crossref.org/ | >1.85 亿条 DOI 元数据 | 书目元数据大多可自由再利用；摘要可能受版权保护 | Open Metadata Only |
| OpenAlex | https://openalex.org/ | 论文/作者/机构/主题/引用关系，CC0；2026-10 快照约 5.86 亿条 | 不下载全量快照，按主题/年份/地区筛选 | Open and Redistributable |
| DataCite | https://datacite.org/ | 数据集 DOI 与元数据 | 书目元数据 | Open Metadata Only |
| PubMed Central OAI-PMH | https://pmc.ncbi.nlm.nih.gov/ | 允许再利用的开放全文 | 仅经指定 API 自动获取；非所有文章可用于文本挖掘或全文再利用 | Open and Redistributable（按许可） |

## 5. 第一批种子文献（可直接入目录，不必等待数据库建设）

| 题名 | 年份/期刊 | DOI | 主题 |
|---|---|---|---|
| Genomic insights into the formation of human populations in East Asia | 2021 · Nature | 10.1038/s41586-021-03336-2 | 东亚人口形成（166 古代个体、46 现代群体） |
| East Asian gene flow bridged by northern coastal populations over past 6000 years | 2025 · Nature Communications | 10.1038/s41467-025-56555-w | 黄河流域/山东沿海（85 个体） |
| Ancient DNA reveals the population interactions and a Neolithic patrilineal community in Northern Yangtze Region | 2025 · Nature Communications | 待按 DOI 核验 | 长江中游北部（58 个体） |
| East and West admixture in eastern China of Tang Dynasty inferred from ancient human genomes | 2025 · Communications Biology | 待按 DOI 核验 | 山东傅大门墓地唐代（17 个体） |
| Ancient DNA unveils distinctive ancestries in the Bronze and Iron Ages of East Tianshan | 2026 · Science | 10.1126/science.adv1295 | 东天山/丝绸之路（135 个体） |
| 古DNA解析东亚南北方人群的迁徙与演化历史 | 2025 · 《遗传》47(1) | 10.16288/j.yczz.24-224 | 中文入门综述 |

> 特别提醒：古代样本的群体遗传结果**不能**直接证明某个现代姓氏、宗族或个人的祖先身份；只作为「群体历史研究资料」，不得写进现代个人家谱关系。

## 6. 状态汇总与第一阶段接入建议

- **Open and Redistributable**：GeoNames、Wikidata、OpenAlex、AADR（元数据/引用）、PMC OA（按许可）→ 仅保存小型结构化元数据并建立 Manifest。
- **Open Metadata Only**：CBDB 单机版范围内、NARA、Chronicling America、NLB/NAS、CHGIS/TGAZ、IGSR、Shared cM Project、Crossref/PubMed/Europe PMC/DataCite → 建立目录与外链，不镜像数据。
- **API with Agreement**：上海图书馆开放数据、NARA Catalog API → 先完成 Key 注册与许可审核，再按速率限制增量同步。
- **Permission Required**：CADAL 侨批全文、受限馆藏影像 → 只登记元数据与授权状态。
- **Link Only**：国家古籍库、台湾记忆、地方志、ISOGG、Archives NZ 等 → 建立馆藏定位与引用。
- **Prohibited / Not Suitable**：原始基因型、在世者资料、受限 DNA 数据、商业家谱平台受限数据 → 永不入库或公开。

**第一阶段实际接入**：上海图书馆家谱目录元数据（待 API Key 与许可审核）、CBDB 单机版范围内人物 ID 关联（禁止公开记录级查询）、NARA Catalog API 专题目录（待 Key）、OpenAlex/Crossref/PubMed/Europe PMC 文献元数据、GeoNames/Wikidata 历史地名参照、AADR 与 6 篇种子文献目录、Shared cM Project v4.0 出处核验。
