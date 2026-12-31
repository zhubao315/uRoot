# 更新日志 / CHANGELOG

本仓库遵循语义化版本，日期为 UTC 日期。产品版本从 `0.0.1` 起步；`1.0.0` 为 1.0 路线图（Ancestry Knowledge Platform，Prompt 00–12）全部交付后的正式版本（与 0.0.1 之前的内部预编号 1.0.0 草稿无关，该草稿已归并入 `0.0.1`）。Vault 数据模型版本 `SCHEMA_VERSION` 与 `_meta/uRoot-vault.yml` 的 `schema_version` 独立保持 `"1.0"`，不随产品版本号变化。所有 `fixtures/` 与 `examples/` 内容均为纯虚构示例。

## [1.0.0] — 2026-12-31

### 版本归一、仓库介绍与发布（1.0.0）

> 1.0 路线图 13 组 Prompt（00–12）全部交付后的正式版本。产品版本由 `0.1.0` 归一为 `1.0.0`；Vault `SCHEMA_VERSION` 保持 `"1.0"`、数据枢纽 schema 版本保持 `"1.0"`，与产品版本解耦。

- **版本归一**：`scripts/uRoot/__init__.py` `__version__`、`DATA_HUB_VERSION`、`SITE_INDEX_VERSION`、`DNA_ENGINE_VERSION`、`scripts/uRoot/dna/agents.py` `ENGINE_VERSION`、`brand/tokens.json`、`apps/family-atlas/package.json`（及 lock 根部）、`docs/index.html`、`docs/research-center.html`、`docs/library.css`、`scripts/build_*.py` 索引 `version`、`.github/workflows/pages.yml` smoke 断言统一为 `1.0.0`；重跑 6 个数据生成器与 `site-index-build` / `seo-build` / `quality-gate` 同步 `data/ancestry/*-index.yml` 与 `docs/data/*.json`。
- **仓库介绍**：`README.md` / `README_EN.md` 新增「uRoot 1.0 · 祖源知识平台」章节（6 个公开内容中心、工作台只读融合、资料中心就绪度门禁、SEO、质量门禁与 14 项 CI）、1.0 页面入口、仓库地图与 14 项校验链；`START_HERE.md` 增 1.0 入口；`AGENTS.md` 版本修正为 `1.0.0`。
- **文档与清理**：`docs/RELEASE_CHECKLIST.md` 更新为 14 项校验链与 51 项前端测试；`quality_gate.py` 清理冗余分支。
- **验收**：14 项校验全 PASS；相关 pytest（Prompt 12 8 项 + 既有 30 项）PASS；前端 `tsc --noEmit` / 51 tests / `vite build` PASS；`indexed_items=323`、`real_external_dataset_records=0`。发布 tag `v1.0.0` 与 GitHub Pages。
- **测试修复**：`scripts/tests/test_prompt09_entity_search.py` 中 `同安縣` 旧断言由 1 更新为 2（Prompt 07 新增 `HPL-TONGAN` 后公开索引命中 2 条），CI 全量 `pytest -q scripts/tests` 223 passed。


### uRoot 1.0 起步 · 审计基线与内容门户信息架构（Prompt 00–01）

> 按「每组独立执行、独立提交、独立测试」纪律启动 1.0 线；本组只新增审计文档与重构静态门户信息架构，未接入任何真实外部数据（`real_external_dataset_records` 仍为 0）。

#### Prompt 00 · 全仓库内容资产与产品架构再审计
- 新增 `docs/roadmap/1.0-ancestry-platform/00–08` 九份文档：当前状态审计、内容资产清单、产品缺口分析、数据模型扩展规划、信息架构、公开数据来源路线图、隐私与版权计划、实施阶段、验收矩阵。
- 全部结论以仓库文件为据（29 来源分层、226 条索引、`real_external_dataset_records=0`、6 个纯虚构样本），未修改任何既有代码或数据。

#### Prompt 01 · 内容门户与首页信息架构重构
- `docs/index.html` 顶栏重构为 `首页 / 祖源探索 / 姓氏 / 家族与家谱 / DNA 与 Y 树 / 祖源服务 / 公开资源中心` 七大导航；首屏改为「寻根，从认识自己的家族开始。」。
- 新增 `#explore`（入口卡片）、`#surnames`、`#clans`、`#y-dna`、`#migration`、`#services`、`#resources` 六个内容区块；保留原有研究方法、档案指南、GPS 证据、AI 研究引擎、快速开始等已实现能力说明。
- `docs/research-center.html` 顶栏同步 1.0 导航与页脚定位文案，保持 `test_main_site_topbar_and_footer_parity` 品牌一致性。
- `docs/sitemap.xml` 增加内容锚点路由；`scripts/tests/test_brand_sync.py` 新增 1.0 信息架构断言（12 passed）。

### Prompt 03 · 中国姓氏百科（uRoot 1.0）

> 1.0 阶段 B 第 1 组，按「每组独立执行、独立提交、独立测试」纪律交付。仅收录姓氏层面的源流说法与检索线索：同姓≠同宗；同宗说法≠已证血缘；史实确凿≠世系已证。公开实体永不自动写入私人 Vault。

#### 数据模型（新增公开实体）
- 新增 `schema/ancestry/surname-profile.schema.json`（`SurnameProfile`）与 `surname-origin-claim.schema.json`（`SurnameOriginClaim`），draft 2020-12，schema 版本 `1.0`。强制 `entity_id` / `rights_status` / `verification_status` / `candidate_identity=false` / `lineage_auto_completed=false`；`SurnameProfile` **无 `clan_id` 外键**；`SurnameOriginClaim.caveat` 常量 `同姓≠同宗`，`evidence_level` 最高 `moderate_signal`。
- 既有 18 个 schema 未修改；新增实体不并入 `research-record`，不写入 `dna` store。

#### 首批 20 个常见姓氏数据
- 新增 `scripts/build_surnames.py`（单一数据源复算）与 `data/ancestry/surnames/SURN-*.yml`（20 条 `SurnameProfile`）、`data/ancestry/claims/SURN-*.yml`（20 包共 60 条 `SurnameOriginClaim`，每姓氏 origin / migration / genealogy_school 各 1 条）、`data/ancestry/surnames-index.yml`。
- 首批 20 姓：陈 林 黄 王 李 张 刘 吴 杨 许 蔡 郑 谢 郭 梁 赵 周 徐 胡 何；`许=SURN-XU3` 与 `徐=SURN-XU2` 区分同拼写。方言罗马字复用 `data/names/dialect-romanizations.yml`，仅作检索线索。
- 每条说法均带 `caveat: 同姓≠同宗`、`verification_status: desk_checked`、`lineage_auto_completed=false`；不编造世系、堂号出处、馆藏号或人物。

#### 索引、页面与前端
- `scripts/uRoot/data_hub/site_index.py` 新增 `surname` category：`counts.surname_profiles=20`、`counts.surname_origin_claims=60`、`indexed_items=246`（原 226 + 20）；`generated_from` / `definitions` / `honesty_notes` 同步更新；`real_external_dataset_records` 保持 0。
- 新增 `docs/surnames.html` 中国姓氏百科页（三条概念边界、20 姓氏列表、数据与权利说明）；`docs/index.html#surnames` 升级为已上线并链接新页（保持 CRLF）；`docs/sitemap.xml` 增 `/surnames.html`。
- `docs/library.js` 与 `apps/family-atlas/src/public-research.ts` 的 `CATEGORY_LABELS` 新增 `surname: 姓氏百科`；`Chan` 搜索命中现在含 `SURN-CHEN`（2→3）。

#### 测试与验收
- 新增 `scripts/tests/test_prompt03_surnames.py`（6 项）；`test_site_index.py` 增姓氏计数断言；同步更新 `test_prompt09_studies.py`（indexed_items 246 / public_nodes 240）、`test_prompt09_workflow.py`（240 / 246）、`test_prompt09_entity_search.py`（Chan 3）、`public-research.test.ts`（246 / Chan 3）。
- 验收：`site-index-build --check` PASS（items=246）、9 项校验全 PASS、相关 pytest 72 passed、前端 `npm run build` PASS（46 tests + vite build）。
- 新增 `docs/roadmap/1.0-ancestry-platform/09_PROMPT03_RELEASE_ACCEPTANCE.md` 验收报告。源流说法为案头核对的传统源流学说，非一手谱页核证；外部在线核验待 Prompt 02。
- 未 push 远端。


### Prompt 04 · 宗族支派堂号郡望字辈（uRoot 1.0）

> 1.0 阶段 B 第 2 组，按「每组独立执行、独立提交、独立测试」纪律交付。堂号/郡望是文化标签，不是血缘事实；不采集活人族谱，不含在世者姓名；支派迁祖一律「待考」，不编造世系。

#### 数据模型（新增公开实体）
- 新增 `schema/ancestry/clan-record.schema.json`（`ClanRecord`）与 `clan-branch.schema.json`（`ClanBranch`），draft 2020-12，schema `1.0`。`ClanRecord` 强制 `living_person_excluded=true`、`lineage_auto_completed=false`、`concept_boundaries`（三条边界）；`ClanBranch` 强制 `caveat=同姓≠同宗`、`ancestor_note`。
- 既有 18 schema 与 Prompt 03 schema 不改结构；`SurnameProfile` 仍无 `clan_id` 外键（同姓≠同宗）。

#### 首批 10 个宗族文化标签数据
- 新增 `scripts/build_clans.py` 与 `data/ancestry/clans/CLAN-*.yml`（10 条 `ClanRecord`：陈 林 黄 王 李 张 刘 吴 杨 郭，各挂传统堂号/郡望文化标签并锚定 Prompt 03 `surname_id`）、`CLAN-*.branches.yml`（10 条 `ClanBranch`，`ancestor_note` 全为「待考」）、`data/ancestry/clans-index.yml`。
- 郡望/堂号标注 `hall_name_is_cultural_label=true` / `prefecture_is_cultural_label=true`；`zibei` 留空，仅记传统做法说明；`living_person_excluded=true`，无任何在世者姓名。

#### 索引、页面与前端
- `site_index.py` 新增 `clan` category：`counts.clan_records=10`、`counts.clan_branches=10`、`indexed_items 246→256`；`generated_from` / `definitions` / `honesty_notes` 同步；`real_external_dataset_records` 保持 0。
- 新增 `docs/clans.html`（三条概念边界 + 10 宗族文化标签 + 10 支派待考 + 数据与权利说明）；`docs/index.html#clans` 加「查看宗族与支派 →」链接（保持 CRLF）；`docs/sitemap.xml` 增 `/clans.html`。
- `docs/library.js` 与 `apps/family-atlas/src/public-research.ts` 的 `CATEGORY_LABELS` 新增 `clan: 宗族与支派`；`Chan` 搜索命中含 `CLAN-CHEN`（3→4）。

#### 测试与验收
- 新增 `scripts/tests/test_prompt04_clans.py`（5 项）；`test_site_index.py` 增 `clan` 计数断言；同步更新 `test_prompt09_studies.py`（indexed_items 256 / public_nodes 250）、`test_prompt09_workflow.py`（250 / 256）、`test_prompt09_entity_search.py`（Chan 4）、`public-research.test.ts`（256 / Chan 4）。
- 验收：`site-index-build --check` PASS（items=256）、9 项校验全 PASS、相关 pytest 52 passed（27 + 17 + 8）、前端 tsc/46 tests/vite build PASS；新增 `docs/roadmap/1.0-ancestry-platform/10_PROMPT04_RELEASE_ACCEPTANCE.md` 验收报告。
- 文化标签为案头核对的通行文化标签，非外部在线逐条核证（待 Prompt 02）；支派迁祖一律待考。未 push 远端。
### Prompt 05 · 家谱目录版本数字化中心（uRoot 1.0）

> 1.0 阶段 B 第 3 组，按「每组独立执行、独立提交、独立测试」纪律交付。只登记馆藏目录级信息（题名/藏所/版本/卷册），不发布谱页影像除非 `rights_verified`；不采集活人族谱，不含在世者姓名；目录号与索书号未核实前一律「待核」，不编造馆藏细节。

#### 数据模型（新增公开实体）
- 新增 `schema/ancestry/jiapu-catalog.schema.json`（`JiapuCatalog`）、`jiapu-edition.schema.json`（`JiapuEdition`）与 `jiapu-volume.schema.json`（`JiapuVolume`），均 1.0 / draft 2020-12；强制 `rights_status` / `verification_status` / `living_person_excluded=true` / `lineage_auto_completed=false`。
- `JiapuEdition.image_publication_allowed` 常量 `false`；`JiapuVolume.caveat` 常量「同姓≠同宗」、`digitized_url` 仅 `rights_verified` 时允许（当前 `null`）。既有 18 + Prompt 03/04 schema 不改结构。

#### 首批 10 个家谱馆藏目录级数据
- 新增 `scripts/build_jiapu.py` 与 `data/ancestry/jiapu/JIC-*.yml`（10 目录）+ `JIE-*.yml`（10 版本）+ `JIV-*.yml`（10 卷册占位）+ `data/ancestry/jiapu-index.yml`。
- 每条目录锚定 Prompt 03 `surname_id` 与 Prompt 04 `clan_id`；`catalog_ref: 待核`、`publish_era: 待考`、`page_range: 待考`、`digitization_status: metadata_only`、`evidence_fragment_ids: []`；检索路径引用 `archives/chinese/mainland/02-jiapu.md`。

#### 索引、页面与前端
- `site_index.py` 新增 `jiapu` category：`counts.jiapu_catalogs=10`、`jiapu_editions=10`、`jiapu_volumes=10`、`indexed_items=266`；`generated_from` / `definitions` / `honesty_notes` 同步更新。
- 新增 `docs/jiapu.html`（三条概念边界 + 10 目录 + 10 版本占位 + 数据与权利说明）；`docs/index.html#clans` 加「查看家谱目录与版本 →」链接（保持 CRLF）；`docs/sitemap.xml` 增 `/jiapu.html`。
- `docs/library.js` 与 `apps/family-atlas/src/public-research.ts` 的 `CATEGORY_LABELS` 新增 `jiapu: 家谱目录`。

#### 测试与验收
- 新增 `scripts/tests/test_prompt05_jiapu.py`（6 项）；`test_site_index.py` 增 `jiapu` 计数断言；同步更新 `test_prompt09_studies.py`（266/260）、`test_prompt09_workflow.py`（260/266）、`test_prompt09_entity_search.py`（Chan 4→5）、`apps/family-atlas/src/public-research.test.ts`（266 / Chan 5 / JIC-CHEN / jiapu label）。
- 验收：`site-index-build --check` PASS（items=266）、9 项校验全 PASS、相关 pytest 27 passed、前端 tsc/46 tests/vite build PASS。
- 新增 `docs/roadmap/1.0-ancestry-platform/11_PROMPT05_RELEASE_ACCEPTANCE.md` 验收报告。目录号与版本尚未逐条核验；不发布谱页影像、不伪造页码级证据。未 push 远端。


### Prompt 02 · 公开资料库与真实数据接入体系（uRoot 1.0）

> 1.0 阶段 B 治理组，按「每组独立执行、独立提交、独立测试」纪律交付。只建立 29 来源的运营状态枚举、接入优先级与前置条件及诚实报告；未实际调用任何外部 API 或抓取远程数据，`real_external_dataset_records` 保持诚实为 0。

#### 来源运营状态与校验收紧
- `data/registry/sources.yml` 29 来源逐条新增 `operational_status`（均 `desk_checked`）、`ingestion_priority`（P0=5/P1=6/P2=2/P3=2/unprioritized=14）与 `ingestion_prerequisites`；`last_verified` 未改。
- `scripts/uRoot/data_hub/constants.py` 新增 `OPERATIONAL_STATUSES`（7 值单向枚举）与 `INGESTION_PRIORITIES`；`registry.py::validate_source` 新增枚举校验及 `rights_verified`/`ingested` 须非空 `last_verified` 约束（只收紧）。

#### 治理报告与 CI
- 新增 `scripts/uRoot/data_hub/source_operations.py` 与 `scripts/source-operations-report`（生成 / `--check` 校验 `docs/data/source-operations.json`），纳入 `.github/workflows/validate.yml`。
- `site_index.py` 的 `counts` 新增 `sources_desk_checked=29`、`sources_ingested=0`；`docs/research-center.html#governance` 补充运营状态与报告链接（不动顶栏/页脚）。

#### 测试与验收
- 新增 `scripts/tests/test_prompt02_source_operations.py`（4 项）；相关 pytest 21 passed，全链 11 项校验 PASS。
- 新增 `docs/roadmap/1.0-ancestry-platform/12_PROMPT02_RELEASE_ACCEPTANCE.md` 验收报告。未接入真实外部记录；未 push 远端。


### Prompt 06 · Y-DNA 树 Explorer（uRoot 1.0）

> 1.0 阶段 B 第 5 组，按「每组独立执行、独立提交、独立测试」纪律交付。仅群体遗传学参考：`caveat` 常量「群体遗传≠个人家系」；不展示任何个人 DNA 结果或家系血缘结论；定义 SNP 标记以 ISOGG 外链为准，不镜像、不转录、不编造。

#### 数据模型（新增公开实体）
- 新增 `schema/ancestry/y-tree-node.schema.json`（`YTreeNode`）与 `y-tree-branch.schema.json`（`YTreeBranch`），均 1.0 / draft 2020-12；`caveat` 常量「群体遗传≠个人家系」、`candidate_identity=false`、`lineage_auto_completed=false`、`rights_status` 仅 `metadata_only | public_derived_reference | link_only`。
- 既有 18 + Prompt 03/04/05 schema 与 `schema/dna/` 层不改结构。

#### 首批 16 个主干单倍群参考节点
- 新增 `scripts/build_ytree.py` 与 `data/ancestry/ytree/YT-*.yml`（16 节点：A/BT/B/CT/C/D/E/F/IJK/K/NO/N/O/P/Q/R）、`ytree.branches.yml`（16 分支）、`data/ancestry/ytree-index.yml`。
- `defining_markers_note` 明示定义标记以 ISOGG 官网现行树为准（外链，禁止镜像）；`source_refs` 标 `ISOGG-Y-DNA` / `AADR` 仅作来源标注，未接入真实数据集；无任何个人基因型 / 终端 SNP / 置信度 / 检测机构字段。

#### 索引、页面与前端
- `site_index.py` 新增 `ytree` category：`counts.ytree_nodes=16`、`ytree_branches=16`、`indexed_items=282`；`generated_from` / `definitions` / `honesty_notes` 同步更新；`real_external_dataset_records` 保持 0。
- 新增 `docs/ytree.html`（hero 统计 16/16/0/0、四条边界含不镜像外部树、16 节点卡片、数据与权利说明、ISOGG 外链）；`docs/index.html#y-dna` 加「打开 Y-DNA 树 Explorer →」链接（保持 CRLF）；`docs/sitemap.xml` 增 `/ytree.html`。
- `docs/library.js` 与 `apps/family-atlas/src/public-research.ts` 的 `CATEGORY_LABELS` 新增 `ytree: Y-DNA 树`。

#### 测试与验收
- 新增 `scripts/tests/test_prompt06_ytree.py`（5 项）；`test_site_index.py` 增 `ytree` 计数断言；同步更新 `test_prompt09_studies.py`（282/276）、`test_prompt09_workflow.py`（276/282）、`test_prompt04_clans.py`、`test_prompt05_jiapu.py`、`test_prompt02_source_operations.py`、`public-research.test.ts`（282 / ytree label）。
- 验收：`site-index-build --check` PASS（items=282）、11 项校验全 PASS、相关 pytest 31 passed、前端 tsc/46 tests/vite build PASS。
- 新增 `docs/roadmap/1.0-ancestry-platform/13_PROMPT06_RELEASE_ACCEPTANCE.md` 验收报告。群体概略主干为 desk_checked 参考，非 ISOGG 逐节点实时核验；未接入真实外部记录；未 push 远端。


### Prompt 07 · 迁徙与历史地名内容中心（uRoot 1.0）

> 1.0 阶段 B 第 6 组，按「每组独立执行、独立提交、独立测试」纪律交付。只登记方向性迁徙线索与历史地名参考：`MigrationEvent` caveat「迁徙方向≠已证到达地」、`HistoricalPlace` caveat「历史地名≠唯一现代区划」；不指向个人，不编造日期/船名/港口/路线/同行人/原因/坐标。

#### 数据模型（新增公开实体）
- 新增 `schema/ancestry/migration-event.schema.json`（`MigrationEvent`）与 `historical-place.schema.json`（`HistoricalPlace`），均 1.0 / draft 2020-12；强制 `candidate_identity=false` / `lineage_auto_completed=false` / `living_person_excluded=true` / 三条概念边界。`MigrationEvent` 强制 `direction_only=true`、`destination_confirmed=false`、`ship_name=null`、`port_of_departure=null`、`travel_companions` 空数组；`HistoricalPlace` 强制 `coordinates=null`、`requires_verification=true`。既有 18 + Prompt 03–06 schema 不改结构。

#### 一对一派生的首批数据
- 新增 `scripts/build_migration.py`，严格一对一派生自既有资产：`data/ancestry/migration/MIG-*.yml`（10 条，来自首批 10 姓 `CLAIM-*-02` migration 说法，`migration_type=unknown`、`date_precision=imprecise`）+ `data/ancestry/places/HPL-*.yml`（23 条，来自 `data/places/historical-places.yml`，`coordinates=null`、年代口径待考）+ `migration-index.yml` 与 `places-index.yml`。不新增任何地名映射、沿革、坐标或事件细节。

#### 索引、页面与前端
- `site_index.py` 新增 `migration_event` / `historical_place` 两个 category：`counts.migration_events=10`、`historical_places=23`、`indexed_items=315`；`generated_from` / `definitions` / `honesty_notes` 同步更新；`real_external_dataset_records` 保持 0。
- 新增 `docs/migration.html`（hero 统计 10/23/0/0、四条边界、10 迁徙线索卡、23 历史地名卡、数据与权利说明）；`docs/index.html#migration` 加「打开迁徙与历史地名中心 →」链接（保持 CRLF 538）；`docs/sitemap.xml` 增 `/migration.html` 与 `/#migration`。
- `docs/library.js` 与 `apps/family-atlas/src/public-research.ts` 的 `CATEGORY_LABELS` 新增 `migration_event: 迁徙脉络`、`historical_place: 历史地名`。

#### 测试与验收
- 新增 `scripts/tests/test_prompt07_migration.py`（6 项）；同步 `test_site_index.py`、`test_prompt09_studies.py`（315/309）、`test_prompt09_workflow.py`（309/315，`同安縣` 命中 1→2）、`test_prompt04_clans.py`、`test_prompt05_jiapu.py`、`test_prompt06_ytree.py`、`test_prompt02_source_operations.py`、`public-research.test.ts`（315 / 两个 CATEGORY_LABELS / `同安縣` 命中 2）。
- 验收：`site-index-build --check` PASS（items=315）、11 项校验全 PASS、相关 pytest 54 passed、前端 tsc/46 tests/vite build PASS。
- 新增 `docs/roadmap/1.0-ancestry-platform/14_PROMPT07_RELEASE_ACCEPTANCE.md` 验收报告。具体港口/船单/侨批与地名沿革尚未核验；未接入真实外部迁徙数据集；未 push 远端。


### Prompt 08 · 家族树与 Obsidian 融合（uRoot 1.0）

> 1.0 阶段 C 第 1 组，按「每组独立执行、独立提交、独立测试」纪律交付。在工作台以只读方式把 1.0 姓氏 / 宗族 / 家谱三类公开实体按 `SURN-*` 检索锚点串联，严守保真与不自动写 Vault 边界；不凭姓氏/堂号自动合并人物或推断血缘。

#### 工作台只读融合
- 新增 `apps/family-atlas/src/ancestry-catalog.ts`：从 `PublicIndex` 提取 `surname`(20) / `clan`(10) / `jiapu`(10) 只读聚合为 `AncestryCluster`（姓氏 → 宗族文化标签 → 家谱目录），提供 `buildAncestryCatalog` / `queryAncestryCatalog` / `findAncestryCluster` / `surnameAnchorOf`；四条保真边界常量明示永不自动写入正式 Obsidian Vault、不改写原文地名、不合并人物。
- 新增 `apps/family-atlas/src/ancestry-catalog-view.tsx` 与 `modules.css` 样式：`ancestry` 视图支持域筛选、关键词检索、同姓只读关联面板、条目详情与「确认加入研究参考」（仅入会话清单，复用 `confirmPublicReference`）。
- `apps/family-atlas/src/main.tsx` 新增导航「姓氏与宗族」（`book` 图标）并接入该视图；不动品牌守卫（顶栏/页脚/logo/subtitle），不改任何 1.0 公开实体 Schema 或数据文件。

#### 测试与验收
- 新增 `apps/family-atlas/src/ancestry-catalog.test.ts`（5 项：三类数量、`SURN-CHEN` → `CLAN-CHEN` → `JIC-CHEN` 只读串联与许/徐分离、锚点提取、域/关键词检索、保真边界）。
- 验收：前端 `tsc --noEmit` / 51 tests（46 既有 + 5 新增）/ `vite build` PASS；`pytest` 品牌守卫与索引 24 passed；11 项校验全 PASS；`indexed_items` 保持 315，`real_external_dataset_records` 保持 0。
- 新增 `docs/roadmap/1.0-ancestry-platform/15_PROMPT08_RELEASE_ACCEPTANCE.md` 验收报告。未 push 远端。


### Prompt 12 · 数据质量、安全与生产验收（uRoot 1.0）

> 1.0 阶段 E 收尾组，按「每组独立执行、独立提交、独立测试」纪律交付。不编造真实接入或线上指标：`real_external_dataset_records` 保持诚实为 0，质量门禁仅覆盖离线资产与 CI 口径。

#### 质量与安全门禁
- 新增 `scripts/uRoot/data_hub/quality_gate.py` 与 `scripts/quality-gate`（含 `--check`）：从真实 1.0 资产确定性复算 `docs/data/quality-gate.json`（`uRoot/quality-gate/1.0`）；校验 13 个 ancestry schema（draft 2020-12 / title 标记 1.0）、117 个公开实体（10 类）必填字段、三条概念边界（91 实体）、唯一 `entity_id`、逐类型安全守卫（无个人 DNA、无谱页影像、无船名/港口/坐标、不收敏感信息、不排除活人、禁评分/评论/PII 键）、引用完整性（`surname_id`/`clan_id`/`catalog_id`/`edition_id`）、诚实统计（`indexed_items=323`、`real_external_dataset_records=0`）与 14 项 CI 完整性；`not_verified` 4 项如实标注。
- `.github/workflows/validate.yml` 新增 `scripts/quality-gate --check`（CI 校验链扩至 14 项）。

#### 验收矩阵收口
- 更新 `docs/roadmap/1.0-ancestry-platform/08_ACCEPTANCE_MATRIX.md`：全量验收矩阵 Prompt 01–12 由「待实现」更新为 2026-12-31 实跑状态与依据（15 行中 14 行 PASS、1 行诚实 `NOT IMPLEMENTED` 的真实记录接入）；既有基线更新为 1.0 最终（14 项 CI、`items=323`、前端 51 tests）；§4 诚实边界同步。

#### 测试与验收
- 新增 `scripts/tests/test_prompt12_quality_gate.py`（8 项）；既有 18 个 schema 未修改。
- 验收：14 项校验全 PASS、相关 pytest 38 passed（8 + 30）、前端 `tsc --noEmit` / 51 tests / `vite build` PASS；`indexed_items=323`、`real_external_dataset_records=0`。
- 新增 `docs/roadmap/1.0-ancestry-platform/19_PROMPT12_RELEASE_ACCEPTANCE.md`（1.0 生产验收总报告）。全量 pytest 在本机 Windows 沙箱受 safe-delete/超时干扰未跑完，须 CI 或本地终端复跑；未 push 远端。


### Prompt 11 · SEO 与内容发现（uRoot 1.0）

> 1.0 阶段 D 发现与增长组，按「每组独立执行、独立提交、独立测试」纪律交付。结构化数据、sitemap 与站内搜索全部由真实页面与真实静态索引确定性派生；无虚构评分、报价、个人 DNA 或真实外部数据记录，`real_external_dataset_records` 保持诚实为 0。依据 `07_IMPLEMENTATION_PHASES.md` 阶段 D。

#### 结构化数据与确定性生成器
- 新增 `scripts/uRoot/data_hub/seo.py` 与 `scripts/seo-build`（含 `--check`）：从真实 `docs/*.html` 的 `<title>`/`meta description`/`canonical`/`<h1>`、`research-stats.json`、`research-index.json` 确定性复算 schema.org `@graph` JSON-LD、sitemap、robots 与站内搜索发现数据；`FORBIDDEN_KEYS` 拒绝聚合评分、评论、报价、虚构联系方式与 `numberOfItems`，附三条概念边界与诚实说明。
- 新增 `docs/data/seo-structured-data.json`（站点级 + 9 页面各自 `@graph`）；8 个 `docs/*.html` 以 `<!-- uRoot:seo-jsonld:begin/end -->` 幂等注入 JSON-LD，保持 `index.html` CRLF 与其余 LF 行尾。

#### sitemap、robots 与站内搜索发现
- `docs/sitemap.xml` 确定性覆盖 9 页面 URL + 7 首页真实锚点（16 条），含 `<lastmod>`（取真实快照日期 `counted_at`，并在 `honesty_notes` 声明口径）；`docs/robots.txt` 指向 sitemap。
- `SearchAction` 指向 `research-center.html?q={search_term_string}`；`docs/library.js` 支持 `?q=` 深链；新增 `docs/data/search-discovery.json`（12 条真实索引派生检索建议 + 6 内容域入口计数），`docs/research-center.html` / `docs/library.js` / `docs/library.css` 增「快速发现」区；顶栏/页脚未改，品牌守卫不回归。

#### CI 与验收
- `.github/workflows/validate.yml` 新增 `scripts/seo-build --check`（CI 校验链扩至 13 项）；新增 `scripts/tests/test_prompt11_seo.py`（7 项）。
- 验收：13 项校验全 PASS、相关 pytest 37 passed（7 + 30）、前端 `tsc --noEmit` / 51 tests / `vite build` PASS、`node --check docs/library.js` PASS；`indexed_items=323`、`real_external_dataset_records=0`。
- 新增 `docs/roadmap/1.0-ancestry-platform/18_PROMPT11_RELEASE_ACCEPTANCE.md` 验收报告。未伪造线上 SEO 指标；未 push 远端。


### Prompt 10 · 公开研究资料中心升级（uRoot 1.0）

> 1.0 阶段 C 第 3 组，按「每组独立执行、独立提交、独立测试」纪律交付。不编造真实接入：把「真实数据接入 + 运营状态」落实为逐来源接入就绪度门禁、6 步合规接入清单与资料中心运营状态可视化，`real_external_dataset_records` 保持诚实为 0。依据 `05_PUBLIC_DATA_SOURCE_ROADMAP.md §4/§5`。

#### 就绪度门禁与校验入口
- 新增 `scripts/uRoot/data_hub/data_center.py`：从 `sources.yml` / `datasets.yml` / `update-policy.yml` / Prompt 02 运营报表确定性复算就绪度报告；6 类互斥 `READINESS_GATES`（`keyless_open_candidate` / `rights_review_required` / `username_required` / `api_key_required` / `institution_login_required` / `link_only_no_ingest`）由真实 `reuse_class` / `license` / `authentication` 派生，29 来源分布 5/14/1/2/1/6；全部来源 `can_ingest_offline=false`、`real_records_ingested=0`；6 步合规接入清单对齐路线图 §4。
- 新增 `scripts/data-center-readiness`（含 `--check`）生成并幂等校验 `docs/data/data-center-readiness.json`；`.github/workflows/validate.yml` 新增该步骤，CI 校验链扩至 12 项。

#### 资料中心前端升级
- `docs/research-center.html` / `docs/library.js` / `docs/library.css` 新增 `#readiness`（来源运营状态与接入就绪度：6 统计、门禁与优先级筛选、29 来源逐项门禁/前置条件）与 `#compliance`（6 步合规接入清单），读取第三个静态 JSON；顶栏与页脚未改，`test_brand_sync.py` PASS。

#### 测试与验收
- 新增 `scripts/tests/test_prompt10_data_center.py`（6 项）；`indexed_items` 保持 323、`real_external_dataset_records` 保持 0、既有 18 schema 与 `sources.yml` 未改。
- 验收：12 项校验全 PASS、相关 pytest 34 passed（6 + 28）、前端 `tsc --noEmit` / 51 tests / `vite build` PASS、`node --check docs/library.js` PASS。
- 新增 `docs/roadmap/1.0-ancestry-platform/17_PROMPT10_RELEASE_ACCEPTANCE.md` 验收报告。未调用任何外部 API 或接入真实记录；未 push 远端。


### Prompt 09 · 祖源服务中心（uRoot 1.0）

> 1.0 阶段 C 第 2 组，按「每组独立执行、独立提交、独立测试」纪律交付。服务承诺不越界（不保证找到祖先），不收集身份证件号、住址等敏感信息，用户提交材料默认私有、公开前须显式授权；依据 `06_PRIVACY_AND_RIGHTS_PLAN.md §2.6`。

#### 数据模型（新增公开实体）
- 新增 `schema/ancestry/service-offering.schema.json`（`ServiceOffering`）与 `consultation-stage.schema.json`（`ConsultationStage`），均 1.0 / draft 2020-12；强制 `promise_boundary`「不保证找到祖先」、`no_sensitive_collection=true`、`submission_privacy=default_private_explicit_opt_in_for_public`、`caveat`「服务协助≠已证祖源」及三条概念边界；禁止编造价格、案例与成功率；既有 18 个 schema 未修改。

#### 数据、契约与索引
- 新增 `scripts/build_services.py`（单一数据源）与 `data/ancestry/services/SRV-*.yml`（3 服务项目，对齐首页三张起步卡）、`CST-*.yml`（5 咨询阶段）、`evidence-fragment-service-contract.yml`（1 份服务化契约，一对一派生自既有 `schema/data-hub/evidence-fragment.schema.json` 的 required 与 `ai_confirmed_relationship=false` / `original_text_preserved=true`，通过 `fragment_id` 引用而不合并）及 `data/ancestry/services-index.yml`。
- `scripts/uRoot/data_hub/site_index.py` 新增 `service_offering`(3) / `consultation_stage`(5) 两个 category；`indexed_items=323`（315 + 8）、`service_offerings=3`、`consultation_stages=5`、`real_external_dataset_records` 保持 0；`generated_from` / `definitions` / `honesty_notes` 同步更新。

#### 页面与前端同步
- 新增 `docs/services.html` 祖源服务中心页（3/5/0/0 统计、服务与三条概念边界、3 服务卡、5 阶段卡、契约与权利说明，顶栏 7 项一致）；`docs/index.html#services` 增「打开祖源服务中心 →」链接（保持 CRLF）；`docs/sitemap.xml` 增 `/services.html`；`docs/library.js` 与 `apps/family-atlas/src/public-research.ts` 的 `CATEGORY_LABELS` 增两项。

#### 测试与验收
- 新增 `scripts/tests/test_prompt09_services.py`（7 项）；全仓库旧计数断言同步 315→323 / 309→317；前端 `public-research.test.ts` 计数 323 并补两项分类标签断言。
- 验收：11 项校验全 PASS、相关 pytest 56 passed（7 + 25 + 24）、前端 `tsc --noEmit` / 51 tests / `vite build` PASS；`indexed_items=323`，`real_external_dataset_records=0`。
- 新增 `docs/roadmap/1.0-ancestry-platform/16_PROMPT09_RELEASE_ACCEPTANCE.md` 验收报告。无在线表单与后端收集，未接入真实客户/服务数据；未 push 远端。

## [0.1.0] — 2026-12-30

### Prompt 08 · 公开研究资料中心与工作台产品整合

> 按「每组独立执行、形成提交记录、运行测试后再进入下一组」的纪律，本版仅交付 Prompt 08（阶段一审计与实现计划 → 阶段五测试、版本归一与发布）；Prompt 09（统一检索/知识关联/AI 工作流）与 Prompt 10（生产级验收 13 份报告）后续独立启动。GitHub Pages 为纯静态站点：无后端数据库、无安全服务器 API Key；公开资料检索采用静态索引 + 浏览器本地检索；公开资料与私人研究数据彻底分离。

#### 阶段一 · 实仓审计与实现计划
- 新增 `docs/roadmap/0.1.0-public-research-data/00_PROMPT08_AUDIT_AND_PLAN.md`：基于 0.0.8 基线实仓统计，明确「已存在 / 仅规划 / 受限」三态、GitHub Pages 架构红线、真实统计口径与分阶段计划；不构造虚假统计。

#### 阶段二 · 静态搜索索引与真实统计生成器
- 新增 `scripts/uRoot/data_hub/site_index.py`、`scripts/site-index-build`（`--check` 校验模式）、`scripts/tests/test_site_index.py`（5 项），纳入 `.github/workflows/validate.yml`。
- 仅从真实 `data/`、`literature/`、`archives/`、`reference/` 生成 `docs/data/research-index.json`（226 条：29 来源、5 数据集、14 专题、45 档案指南、6 种子书目、14 文献主题、12 专题集合、82 条检索提示表、13 参考文档、6 虚构结构样本）与 `docs/data/research-stats.json`（真实统计 + definitions + honesty_notes，`real_external_dataset_records: 0`）。
- 虚构结构样本单独标记 `synthetic: true` / `synthetic_not_real`，默认不展示、绝不与真实记录混算；无任何私有路径、在世者或原始基因型数据。

#### 阶段三 · 主站研究资料库
- 升级 `docs/research-center.html` 为 Research Library，新增 `docs/library.css`、`docs/library.js`：真实统计条、全局搜索、高级筛选（分类/授权/核验/来源 ID/虚构样本开关）、分类导航、统一资源详情抽屉、匹配依据透明化（简繁匹配 / 拼音候选 / 同拼写多姓须复核 / 历史地名别名）。沿用单一品牌 uRoot 与 R Lettermark、tokens.css 设计系统，适配桌面多栏与移动端。
- 匹配候选采用 OR 语义（同拼写多姓如 Chan → 陈/曾 不会误做 AND 合并），`#vocab` 明示「仅作检索线索，不作为身份认定」。`.github/workflows/pages.yml` smoke test 覆盖新增静态资源。

#### 阶段四 · 工作台跨模块资料查询入口
- 新增 `apps/family-atlas/src/public-research.ts`、`public-research-view.tsx`、`public-research.test.ts`（4 项）与 `.pr-*` 样式，保留既有 9 项导航：全局搜索追加「公开资料」候选、历史档案中心内联查询面板、人物档案与证据核验中心「关联公开来源」入口；统一详情与「确认加入研究参考」按钮。
- 外部资料仅作候选，须用户显式确认才记入会话参考清单，**绝不自动写入正式 Vault**；`/atlas/` 通过相对路径 `../data/research-index.json` 复用主站静态索引。

#### 测试、版本归一与验收
- 全量 `pytest` 146 passed（141 + 5 新增 `test_site_index.py`）；前端 `npm run build` PASS（typecheck + 46 tests + vite build，42 既有 + 4 新增）；10 项校验全 PASS。
- 产品版本、Data Hub、DNA 引擎、品牌 tokens、前端 package、主站与文档统一归一至 `0.1.0`（Vault `SCHEMA_VERSION` 仍 `"1.0"`；数据资产版本保持 `0.0.8`）。
- 真实 AI Provider 网关、外部在线查档与盲评、真实 OCR/HTR 模型、大规模性能基准仍标注「待验证 / Planned」。

### Prompt 09 · 统一全局检索、知识关联与 AI 研究工作流

> 在 Prompt 08 发布后独立启动，沿用「每组独立执行、形成提交记录、运行测试后再进入下一组」纪律。与 Prompt 08 一样遵守 GitHub Pages 纯静态架构（无后端数据库、无安全服务器 API Key）、公开资料与私人研究数据彻底分离、真实统计不构造虚假数字。

#### 阶段一 · 实仓审计与实现计划
- 新增 `docs/roadmap/0.1.0-public-research-data/02_PROMPT09_AUDIT_AND_PLAN.md`：逐项三态审计（已存在 / 仅规划 / 受限）、设计红线、核心数据结构草案与 5 阶段计划。

#### 阶段二 · 统一引用、实体消歧与统一检索服务
- 新增 `scripts/uRoot/research/entity_link.py`：`ExternalResourceRef`（安全引用公开资料条目）、`ResearchEntityLink`（`candidate_identity` / `reviewer_required` / `auto_confirmed=false` / `match_features` / `contradictory_features` / `supporting_sources` / `missing_fields` / `alternative_candidates`）、`build_disambiguation_record()` 确定性消歧档案、敏感词过滤（私有路径/原始基因型/凭据）。
- 新增 `scripts/uRoot/research/research_search.py`：`ResearchSearchService` 统一检索静态索引、Case 记录与证据网络节点；匹配依据透明化，沿用 token 内 OR / token 间 AND 与简繁/拼音候选/历史地名/DOI 语义；`real_external_dataset_records=0`。
- 新增 `scripts/tests/test_prompt09_entity_search.py`（10 项）。

#### 阶段三 · 公开证据轨与 17 步工作流
- 新增 `scripts/uRoot/research/unified_evidence_network.py`：`extend_with_public_track()` 将公开资料索引作为 `public` 轨候选节点与 `dashed / candidate` 关联边并入既有证据网络（220 公开节点，排除 6 虚构样本）；`build_17_step_plan()` 在 T01–T08 主干上扩展 T09–T17 九个跨模块子任务，保持 DAG 无环且不破坏既有编排器。
- 新增 `scripts/tests/test_prompt09_workflow.py`（5 项）。

#### 阶段四 · 五个跨模块示例与统一研究报告
- 新增 `scripts/uRoot/research/cross_module_studies.py`：5 个纯虚构跨模块研究示例（家谱/迁徙/DNA/文献/档案 + 公开资料），全部 `synthetic_not_real`、`candidate_identity`、`reviewer_required`、`auto_confirmed=false`；统一研究报告生成器合并真实统计、17 步工作流、公开轨与诚实边界。
- 新增 `scripts/tests/test_prompt09_studies.py`（2 项）。

#### 测试与验收
- 全量 `pytest` 163 passed（146 既有 + 17 新增）；10 项校验全 PASS（`validate-repo` links_checked=807 errors=0、`privacy-audit-repo` denylist_terms=0、`validate-research`、`validate-dna`、`site-index-build --check` 等）；验收报告见 `docs/roadmap/0.1.0-public-research-data/03_PROMPT09_RELEASE_ACCEPTANCE.md`。
- 真实 AI Provider 网关、外部在线查档与盲评、真实 OCR/HTR 模型、大规模性能基准仍标注 `NOT VERIFIED / Planned`；Prompt 10（生产级验收 13 份报告）后续独立启动。

### Prompt 10 · 数据质量、安全、性能、兼容性与生产验收

> 在 Prompt 09 发布后独立启动。对全量代码与 Open Research Data Hub 做生产级验收，输出 `docs/roadmap/0.1.0-public-research-data/` 下 13 份报告（04–16），验收状态严格使用 `PASS / FAIL / PARTIAL / NOT IMPLEMENTED / NOT VERIFIED / BLOCKED BY LICENSE / BLOCKED BY SOURCE ACCESS` 单一枚举，所有统计实仓复算。

- 新增 `scripts/generate_prompt10_reports.py`（从真实统计与实跑命令结果生成 13 份报告，不构造虚假数字）与 13 份报告：全量代码审计、数据质量、家谱/迁徙/DNA/文献档案专项、隐私安全、性能、前端跨设备回归、GitHub Pages 与 CI/CD、文档版本管理、未完成与受限清单、生产验收总矩阵。
- 自动化验收：163 pytest passed、前端 `npm run build` PASS（46 tests）、`validate-repo` links_checked=807 errors=0、`privacy-audit-repo` denylist_terms=0、`validate-dna` 12/12、`site-index-build --check` items=226 / real_external_records=0、CI `validate` / `Deploy Pages` 全 success、Pages 7 资源 HTTP 200、Release `v0.1.0` `Kit version: 0.1.0`。
- 诚实边界：真实外部数据集记录 0；外部记录级接入 `BLOCKED BY LICENSE / BLOCKED BY SOURCE ACCESS`；真实 AI Provider 网关与真 OCR/HTR 标 `NOT IMPLEMENTED`；大规模性能基准、真机视觉回归、在线查档与盲评、渗透测试标 `NOT VERIFIED`。0.1.0 生产级静态能力全部 `PASS`，不升级候选结论、不伪造成绩。

### 三入口品牌与导航统一（index / research-center / atlas）

> 沿用 `0.1.0`，仅做视觉与信息架构一致性收敛，不改变产品版本、数据模型或研究结论。

- 品牌标志唯一源：`docs/index.html`、`docs/research-center.html` 顶栏均引用完整花体 R `assets/brand/logo-symbol.svg`，页脚均引用反白花体 R `assets/brand/logo-symbol-white.svg`；工作台 `/atlas/` 侧栏以同一花体 R 反白版替代旧内联简化 R。新增 `scripts/sync-brand.py` 的 `PUBLIC_LOGOS` 将 `logo-symbol-white.svg` 按 SHA-256 校验同步至 `apps/family-atlas/public/`。
- 统一品牌副标题 `GLOBAL GENEALOGY &amp; GENETIC RESEARCH`；主站两页顶栏（7 项导航 + `aria-current="page"` 高亮 + 双按钮）、页脚（白色花体 R + 6 链接）结构完全对齐；`.github/workflows/pages.yml` smoke test 覆盖新增资源与统一文案。
- 工作台保留 9 项侧栏导航，侧栏品牌区链接指向主站首页，并新增「主站首页 / 公开资源中心 / GitHub」站点导航区；页脚副标题与主站对齐。
- 更新 `scripts/tests/test_brand_sync.py` 以断言三入口共享单一品牌资产与统一文案；全量 163 pytest passed、Atlas `npm run build` PASS、10 项校验全 PASS、本地 Pages 合并 smoke test 与桌面/移动端三页截图核对通过。

## [0.0.8] — 2026-12-29

### Open Research Data Hub & Historical Knowledge Expansion（Prompt 01–07）

> 依据《uRoot 深度审计与公开资料建设方案》实施。核心判断：uRoot 已具备完整产品架构与研究工具，下一阶段不继续大量增加功能菜单，而重点建设四类有规模、有来源、有版权记录、能持续更新的公开研究资料资产。不改 Vault Schema 1.0、GEDCOM 解析器、既有 DNA 确定性算法行为，不删 24 篇原有指南与 MIT `LICENSE`，不覆盖 `data/calendar/`、`data/names/`、`data/places/`。

#### Prompt 01 · 全仓库内容审计与外部公开数据资源调查
- 新增 `docs/roadmap/0.0.8-data-expansion/` 8 份文档：实际审计 0.0.7 基线（`data/` 仅 3 个提示表、45 篇档案指南、无 `literature/`、无外部 API 客户端、无第三方数据集入库），明确「工具走在资料库前面」的核心短板；列出全球公开来源状态分类、A–I 许可矩阵、中国家谱/迁徙/DNA 来源计划、缺口与质量审计、S1–S8 实施路线图。
- 在线抽查 CBDB 授权页（2026-08-20 生效条款）与 Shared cM Project v4.0（2020-03，近 60,000 份提交）事实。

#### Prompt 02 · 统一公开数据目录、授权与来源注册中心
- 新增 `scripts/uRoot/data_hub/` 6 个模块（`constants`、`registry`、`catalog`、`literature`、`document_pipeline`、`cli`）与 5 个 CLI（`data-registry-validate`、`data-audit`、`data-fetch`、`data-update`、`data-report`），纳入 `.github/workflows/validate.yml`。
- 新增 `data/registry/`（`sources.yml` 29 个来源、`licenses.yml` A–I 分级、`update-policy.yml`）、`data/catalog/datasets.yml`（5 个 Dataset Manifest）、`data/manifests/`（`checksums.json`、`dataset-lock.json`）、`data/public/`、`data/derived/`、`data/fixtures/synthetic/`（6 个纯虚构样本，逐文件带 `synthetic fictional 虚构` 标记）、`schema/data-hub/` 4 个 JSON Schema。
- `classify_operations()` 由 `reuse_class` 推导允许/禁止操作，显式列表只能收紧不能放大权利；`data/public/` 下每个文件必须有 `public_allowed` 的 Manifest 支撑。仓库代码 MIT **不覆盖**第三方数据；授权未知只建索引，禁止下载、镜像、发布。
- 默认离线、CI 不批量抓取远程数据；`data-fetch` 显式 `--allow-network` 返回诚实状态码 2（真实在线连接器未实现），API Key 仅从环境变量读取。

#### Prompt 03–04 · 中国家谱与全球迁徙专题索引
- 新增 `data/catalog/topics/` 14 个专题与 `index.json`：中国家谱 CG01–CG06（家谱目录、姓氏方言罗马字、人物权威、地方志古籍、宗族堂号字辈祠堂、碑刻墓志）与全球迁徙 MG01–MG08（下南洋、美国、加拿大、澳洲金山、新加坡、港澳台、侨批家书、战争难民跨境），全部 `planned_index_only`。
- 模型 `JiapuCatalog`、`PersonAuthority`、`gazetteer_entry`、`MigrationEvent`、`QiaopiCatalog` 分离 `raw`/`normalized`，固定 `lineage_auto_completed: false`、`candidate_identity: true`、`original_overwritten: false`、`map_line_drawn_without_source: false`、`recipient_kinship_inferred: false`、`original_amount_and_date_preserved: true`。地图线路必须来自真实记录或标研究假设；不公开在世者完整个人移民信息。

#### Prompt 05–06 · DNA 文献库、古 DNA 与统一文献知识库
- 新增 `literature/` 33 个 Markdown：4 张 DOI 已核验书目卡（2 篇 DOI 待核验只在 `bibliography/README.md` 列为待核验线索，不编造 DOI）、14 个统一主题 T01–T14、12 个专题集合 C01–C12、质量与授权审阅；`data/public/literature-seeds.json` 6 篇东亚古 DNA 种子文献书目事实（`abstract_rights: not_reproduced`）。
- 新增 `AncientDNASampleReference` 与 `data/derived/aadr-sample-reference-catalog.json`（字段与绑定规则，零编造样本行，`population_level_only: true`、`inferred_modern_surname_or_clan_ancestry: false`）；`data/derived/shared-cm-citation-graph.json` 记录 Shared cM 参考引用图谱。
- 6 个文献连接器抽象（OpenAlex/Crossref/PubMed/Europe PMC/PMC OAI/DataCite）、16 个检索主题、DOI/PMID/PMCID 去重、质量分级、引用完整性检查、Obsidian Markdown+YAML 导出（DOI 归一小写稳定 ID，不内嵌 PDF 二进制）。

#### Prompt 07 · 历史原始文献数字化与证据提取
- 新增 `scripts/uRoot/data_hub/document_pipeline.py` 与 `spec/document-intelligence-pipeline.md`：确定性编排 + `EvidenceFragment` 16 字段页码级溯源（含 `artifact_sha256`、`page_id`、`folio`、`page_number`、`bbox`、`original_text`、`transcription_text`、`correction_history`、`ocr_model`、`ocr_version`、`confidence`、`reviewer`、`review_status`、`rights_status`），中文文献专项（繁简/异体/避讳/竖排/多栏/传统纪年），AI 仅生成候选结构与引用（`relationships_confirmed: 0`）。
- 与 `scripts/uRoot/ocr.py`（仅 `mock` 与可选 `tesseract`）、`scripts/uRoot/research/docintel.py` 明确分工；PaddleOCR/PaddleHTR/TrOCR 与评测集标注 **Planned**，不填写自造分数。

#### 两项 DNA 数据整改
- `scripts/uRoot/dna/constants.py`：`RELATIONSHIP_REFERENCE_VERSION` 由无官方出处的 `isogg-shared-cm-screening-2024` 修正为 `uroot-internal-screening-envelope-v1`，附 `RELATIONSHIP_REFERENCE_PROVENANCE`（上游 Shared cM Project v4.0，2020-03，~60,000 submissions）；保留 `unique: False` 与现有区间数值，不伪造观察样本数与概率。同步规格、派生参考、界面与工作台版本。
- DNA 匹配聚类连通分量统一标注「共享匹配关系群组」（`CLUSTER_INTERPRETATION_LABEL`），禁止标注「已识别共同祖先」；间接连接、内婚制与家谱坍缩为已知局限。

#### 公开资源中心、版本归一与验收
- 新增 `docs/research-center.html` + 首页/导航/站点地图/Pages smoke test 入口；README / README_EN / START_HERE / brand/tokens.json / 前端 package 与工作台版本统一归一至 `0.0.8`（Vault `SCHEMA_VERSION` 仍 `"1.0"`）。
- 自动化：`pytest` 141 passed（126 既有 + 15 Data Hub）、`validate-repo`、`validate-vault`、`validate-archives`、`validate-prompts`、`privacy-audit-repo`、`validate-research`、`validate-dna`、`data-registry-validate`、`data-audit`、`data-update` 全 PASS。
- **诚实边界**：真实 AI Provider 网关、外部在线查档与盲评、上海图书馆/NARA/CADAL API 实际注册与增量同步、真实 OCR/HTR 模型与评测集、10,000 人物/100,000 匹配性能基准、真机与 Playwright 多视口回归均未执行，标注「待验证 / Planned」；本地执行一律标 `local_deterministic_simulation`。

## [0.0.7] — 2026-12-29

### 从简单家族图谱升级为「AI + 基因 + 档案」寻根研究平台（Prompt 01–09）

> 依据《uRoot：从简单家族图谱，升级为 AI + 基因 + 档案的寻根研究平台》实施。品牌定位扩展为 `uRoot · Global Genealogy & Genetic Research Platform` / 中文「全球家族谱系与基因溯源研究平台」，核心 `Evidence · Heritage · Connection`；**不建立 Family Atlas 或 DNA Atlas 等新品牌**。四类证据轨道（家谱 / DNA / 档案 / AI 分析）相互关联但绝不混为一谈；DNA 只支持生物学亲缘研究命题，不覆盖或自动改写家谱、法律、收养、继亲、嗣承关系。不改 Vault Schema 1.0 语义、不改 GEDCOM 解析器、不把 DNA 字段塞进 Person/Family、不删除现有工作台功能。

#### Prompt 01 · 审计与 DNA 融合架构规划
- 新增 `docs/roadmap/0.1.0-genetic-genealogy/` 八份文档：`CURRENT_PRODUCT_AUDIT.md`、`PRODUCT_ARCHITECTURE.md`、`DNA_CAPABILITY_SPEC.md`、`DNA_DATA_MODEL.md`、`WORKBENCH_INFORMATION_ARCHITECTURE.md`、`AI_RESEARCH_INTEGRATION.md`、`PRIVACY_THREAT_MODEL.md`、`MIGRATION_ROADMAP.md`。

#### Prompt 03–05 · DNA Research Data Layer 与确定性算法（Python）
- 新增 `scripts/uRoot/dna/` 10 个模块：`constants`、`models`、`privacy`、`importers`、`analysis`、`store`、`evidence_network`、`agents`、`cli`、`__init__`；入口 `scripts/dna-research`、校验 `scripts/validate-dna`。
- 9 个 dataclass 模型（ConsentRecord / DNAProfile / DNAMatch / DNASegment / HaplogroupObservation / DNACluster / DNATriangulation / DNAClaim / ImportReport）与 `schema/dna/` 9 个 JSON Schema；独立 `dna-research/` 扩展目录，UTF-8 确定性 YAML，不改 Vault Schema 1.0。
- 第一阶段只导入用户授权导出的 CSV/TSV 摘要表（uroot / AncestryDNA / 23andMe / MyHeritage / FamilyTreeDNA / generic 适配器）；明确拒绝 VCF/BAM/CRAM/FASTQ/FASTA/SAM/BED 原始基因型文件；直接标识符脱敏与去重键 `(profile_id, external_match_id)`。
- 确定性算法（算法版本 1.0）：版本化粗略 cM 筛查区间 `isogg-shared-cm-screening-2024` 永远 `unique: False`；共享匹配并查集聚类；同染色体同 `genome_build` 片段重叠（跨 build 禁止直接比较）；≥3 人真实片段坐标重叠的三角验证候选；12 类质量标记；Y-DNA 只父系、mtDNA 只母系的谱系证据范围。
- 加密：`DNAVaultStore` 采用 AES-256-GCM + PBKDF2-SHA256（310,000 次迭代），无口令不落未加密 IndexedDB；云端 AI 摘要须显式 opt-in、仅输出脱敏聚合统计并二次校验，禁止医疗/疾病/保险/执法用途。

#### Prompt 06–08 · DNA 工作区、AI 编排与统一证据网络
- 新增 `apps/family-atlas/src/` 模块：`dna.ts`（TS 版 DNA 类型/CSV 导入/确定性算法/云端摘要边界）、`dna-store.ts`（加密本地库）、`evidence.ts`（统一证据网络与全局搜索）、`icons.tsx`、`overview.tsx`、`dna-view.tsx`（DNA 9 个二级页）、`evidence-view.tsx`、`settings-view.tsx`、`modules.css`；`main.tsx` 从 1044 行单文件拆分为 9 项统一导航（研究总览 / 研究项目 / 家族图谱 / DNA 亲缘研究 / 历史档案中心 / 证据核验中心 / 时间线与迁徙地图 / 家族研究报告 / 数据与隐私设置）、首次使用 5 种引导（不自动载入虚构样例、无数据不显示虚构统计）、全局搜索、PC 左导航+中工作区+右详情 / 平板两栏 / 手机底部导航+抽屉；正文关键控件字号 ≥11px。
- AI 编排 `run_dna_research_cycle()` 标注 `local_deterministic_simulation`，13 步工作流、16 字段假说（最高 `possible`/`unresolved`）、Prompt Injection 检测、档案研究计划、`proposed_patches=[]`、`auto_merge_allowed=False`、`requires_human_review=True`；12 个纯虚构 DNA Evals（`DNA-E01`…`DNA-E12`）。
- 8 个既有模型无关角色扩展 `genetic_capabilities` 与 DNA 禁止动作及 DNA 工具，**不新增用户可见品牌角色**；`validate-research` 纳入 DNA 规格与报告。
- `build_evidence_network()` 生成家谱/档案/遗传/AI 假说/命题/冲突六轨节点与边，按生物/收养/继亲/嗣承等关系线型区分；`detect_conflicts()` 输出待研究命题；`generate_evidence_report()` / `generate_dna_report()` 严格分段（事实 / DNA 观察 / 假说 / 冲突 / 边界）。

#### 规格、测试与诚实边界
- 新增 `spec/dna-research-data-model.md`、`spec/dna-research-engine.md`、`spec/dna-privacy-and-consent.md`、`reports/dna-research-test.md`、`fixtures/dna/`（含 `synthetic fictional 虚构` 标记）、`scripts/tests/test_dna_research.py`。
- 自动化：`validate-dna` PASS（schemas=9, evals=12/12）、`validate-research` PASS、`validate-repo` PASS、`privacy-audit-repo` PASS、Atlas `npm run build` PASS（typecheck + 42 tests + vite build）。
- **诚实边界**：真实 AI Provider 网关、外部在线查档与盲评、大规模性能基准（10,000 人物 / 100,000 匹配）、真机与 Playwright 多视口回归均未执行，标注「待验证」；本地执行一律标 `local_deterministic_simulation`，不伪造外部成绩。

## [0.0.6] — 2026-12-28

### 品牌标志升级：定制花体大写 R（R Lettermark）

> 依据品牌标志升级方案，将品牌标志从旧版 U 型根脉图形彻底调整为**原创定制花体大写 R**（取自 Root）。只替换品牌 Logo 系统，不重新命名 uRoot、不改变产品定位、不改动 GEDCOM / Vault 数据模型 / AI Research Engine / IndexedDB / PWA 数据存储兼容逻辑；功能性家族树图标、关系节点与研究流程插画不属于品牌 Logo，保持独立。

#### 唯一品牌源：R 字形家族
- `brand/assets/logo/logo-symbol.svg`：完整花体 R（斜主干 + 书法字碗 + 舒展长尾），原创路径绘制、不依赖字体。
- `brand/assets/logo/logo-symbol-small.svg`：小尺寸简化 R（加粗笔画、更大字腔、去细线），与完整 R 同一字形家族，用于 favicon / App 图标与 ≤48px。
- 新增/更新资产：`logo-symbol-white.svg`、`logo-symbol-blue.svg`、`logo-symbol-small-white.svg`、`logo-symbol-small-blue.svg`、`logo-blue.svg`、`app-icon-maskable.svg`、`logo-preview.svg`；重绘 `logo-horizontal.svg`、`logo-stacked.svg`、`logo-white.svg`、`logo-dark.svg`、`favicon.svg`、`app-icon.svg`、`og-image.svg`。
- 多尺寸 PNG 导出：`brand/assets/logo/png/`（navy 16/24/32/48/64/128/192/512 + white/blue 32/64）；预览图 `docs/assets/brand/logo-preview.png`。

#### 同步脚本改造（唯一栅格化链路）
- `scripts/sync-brand.py` 移除 Pillow 手绘旧 U 图标逻辑，改为使用 **resvg-py 从 SVG 源统一栅格化** PWA PNG（icon-192/512、maskable-192/512、apple-touch-icon）与多尺寸导出。
- 缺少 `resvg-py` 时明确报错并退出（exit 1），不再静默保留旧图标；同步后执行 SHA-256 副本校验与 PNG 尺寸校验；新增 `apps/family-atlas/public/og-image.svg` 同步。
- `requirements.txt` 与 `.github/workflows/validate.yml` / `release.yml` 增加 `resvg-py>=0.6`。

#### 全站引用替换
- 主站 `docs/index.html` 顶部导航内联完整 R；工作台 `apps/family-atlas/src/main.tsx` 侧栏内联简化 R；`apps/family-atlas/public/og-image.svg` 更新为 R 版。
- `README.md` / `README_EN.md` 顶部新增横版 R 品牌图（`brand/assets/logo/logo-horizontal.svg`）。
- PWA 图标、Favicon、Apple Touch Icon 全部按 R 源重新生成；manifest 的 `id`/`start_url`/`scope` 保持 `"./"` 不变。
- `brand/BRAND_GUIDELINES.md`、`docs/brand/VISUAL_ASSET_INVENTORY.md`、`docs/brand/DESIGN_SYSTEM_SPEC.md` 更新为 R Lettermark 规范；新增 `docs/brand/LOGO_R_LETTERMARK_MIGRATION.md` 迁移交付报告；0.0.4 历史审计文档保留原样。
- 全仓库用户界面不再引用旧 U 型品牌路径（`M16 14 V36` / `M32 52 V34` 0 命中）。

#### 自动化测试
- `scripts/tests/test_brand_sync.py` 扩展：R 字形源校验、旧 U 型不再被界面/资产引用、PWA PNG 与 SVG 源逐像素一致、多尺寸 PNG 尺寸校验、16–48px 小尺寸覆盖率（非空白/非糊块）、manifest/favicon/apple-touch 一致性、同步脚本幂等、版本与 SEO。
- Pages smoke test 增加 `logo-preview.svg` / `logo-symbol-small.svg` 校验，版本校验更新为 `0.0.6`。

#### 诚实边界
- 真机（iPhone / iPad / Android / PC）截图回归：**待真机验证**；已生成本地无头 Chrome 桌面 1440px 与移动 390px 截图（`docs/brand/screenshots/`）。
- 品牌标志由手工路径设计并经 resvg 渲染检查；非外部图像生成模型产物，无第三方字体或图标版权依赖。

## [0.0.5] — 2026-12-28

### 单一品牌与研究工作台命名收敛（Prompt 01 + Prompt 02）

> 依据《uRoot 下一阶段：从"主站 + Atlas"收敛为一个完整的 AI 寻根研究平台》实施。核心决策：**只保留一个品牌 `uRoot`、一个产品「uRoot 全球寻根研究平台」、一个工作台「uRoot 研究工作台」**。保留 `/atlas/` 兼容路径，不重定向；不做不加区分的全局字符串替换；历史 CHANGELOG 与 0.0.2–0.0.4 审计文档保留真实历史。

#### Prompt 01 · 全产品架构审计
- 新增 `docs/roadmap/0.0.5/` 六份审计文档：`PRODUCT_CONVERGENCE_AUDIT.md`、`CURRENT_CAPABILITY_MATRIX.md`、`ROUTE_AND_NAMING_INVENTORY.md`、`AI_INTEGRATION_GAP_ANALYSIS.md`、`TARGET_ARCHITECTURE.md`、`MIGRATION_AND_ROLLOUT_PLAN.md`。
- 全量盘点 `Family Atlas` / `family-atlas` / `/atlas/` 引用，区分用户可见名称、技术目录、兼容路径与历史记录。
- 诚实标注 AI 边界：本地执行为 `local_deterministic_simulation`，外部任务包需 `execution_attestation` + `needs_review`；引擎内真实 AI 调用与 Local Research Runtime 尚未实现（0.0.6+ 规划）。

#### Prompt 02 · 品牌 / 名称 / URL / PWA 收敛
- 主站 `docs/index.html`：Title / Description / OG / Twitter 统一为「uRoot · 全球寻根研究平台」；产品入口段改为「一个平台，一个研究工作台」；全部用户可见 `Family Atlas` 改为「uRoot 研究工作台」；版本 0.0.5。
- 工作台 `apps/family-atlas/index.html`：`<title>` 统一为 `uRoot · 全球寻根研究平台`，`apple-mobile-web-app-title` 改为 `uRoot`，meta description 统一。
- PWA `manifest.webmanifest`：`name` → `uRoot · 全球寻根研究平台`、`short_name` → `uRoot`、`description` 统一；**`id` / `start_url` / `scope` 保持 `"./"` 不变**，保护已安装 PWA 身份。
- `apps/family-atlas/src/main.tsx`：9+ 处用户可见文案与 aria-label（sidebar、breadcrumb、eyebrow、save-dialog、footer、迁徙说明等）统一为「uRoot 研究工作台」；技术变量与 `AtlasData` 类型名保留。
- `docs/assets/architecture.svg`：第 05 层 `Family Atlas Bridge` → `uRoot Workbench Bridge`。
- `README.md` / `README_EN.md` / `apps/README.md` / `apps/family-atlas/README.md`：门面称谓统一，修正 `README_EN.md` 过时的「IndexedDB copies are unencrypted」描述。
- `brand/tokens.json`：`brand.chinese` → 「全球寻根研究平台」、`brand.version` → `0.0.5`，重跑 `scripts/sync-brand.py`。
- `.github/workflows/family-atlas.yml` `name` → `uRoot Workbench CI`；`pages.yml` step 名统一，保留 `_site/atlas` 合并路径与 smoke test `atlas/` 断言，版本校验更新为 `0.0.5`。
- 保留 `/atlas/` 兼容路径、IndexedDB 数据库与工作区结构、`.uroot` AES-GCM + PBKDF2 加密备份格式、Service Worker 缓存策略、GEDCOM 契约测试与 24 篇保留指南 sha256。

#### 诚实边界
- 真机（iPhone/iPad/Android/PC）与 Playwright 多视口截图回归：**待真机验证**。
- 真实 AI 调用、Local Research Runtime、多模态档案与证据知识图谱：**尚未实现（0.0.6+ 规划）**。

## [0.0.4] — 2026-12-28

### 品牌视觉升级与网站全面改版

> 依据《uRoot 品牌视觉升级与网站全面改版方案》实施。定位正式统一为 **uRoot · Global Genealogy Research Platform（全球寻根研究与家族记忆平台）**。建立唯一品牌资源源，主站与 Family Atlas 共享同一设计系统；不改动 GEDCOM、Vault Schema 与研究引擎业务逻辑，不提交真实个人资料。

#### P0 · 统一品牌资产与 Design Tokens
- 新增唯一品牌源 `brand/tokens.json` 与 `brand/assets/logo/`（U 型根脉标志：横版/竖版/图形标/纯白反色/单色/favicon/app-icon + OG 社交图）。
- 新增 `scripts/sync-brand.py`：从单一源生成 `docs/tokens.css`、`apps/family-atlas/src/tokens.css` 并同步 Logo 与重绘 PWA PNG 图标；禁止手工维护多套配色与 Logo。
- 新增 `brand/BRAND_GUIDELINES.md` 与 `docs/brand/` 全套 8 份审计/规范/验收文档。

#### P0 · 主站首页全面改版
- 按十段信息架构重写 `docs/index.html` + `docs/styles.css`：统一 Deep Navy `#14243B` / Cool White `#F7F9FC` / Archive Blue `#3474B8` / Heritage Green `#39816F`，移除纸色与古铜色。
- 汉堡菜单 + 三断点（≤640 / 641–1024 / ≥1025）+ 320px 保护 + Safe Area + Reduced Motion；快速开始按三类用户分流；移除纯开发测试数作为品牌卖点。
- 补齐 SEO（Title/Description/OG/Twitter/Canonical/`sitemap.xml`/`robots.txt`）；统一版本 0.0.4。

#### P0 · 插画与 Family Atlas 品牌统一
- 重绘 `hero-roots.svg`（原创研究场景）、`architecture.svg`（六层架构）、`gps-ladder.svg`（五级颜色+图标+文字），全部纯虚构、统一 token 色值。
- Atlas 接入统一 U 型根脉 Symbol 与 tokens 别名；最小字号 7–9px 提升至 10–11px；保留全部功能与业务红线。
- Pages smoke test 增加品牌资产、tokens、sitemap、robots 与版本 0.0.4 校验。

#### 诚实边界
- Playwright 多视口截图回归与真机验收（iPhone/iPad/Android/PC）标注「待真机验证」，不虚报为已通过。

## [0.0.3] — 2026-12-28

### 专业研究基础设施补强与发布工程修复

> 依据《GitHub 开源家谱与 AI 寻根项目全景调研》编制逐功能对标矩阵（`docs/roadmap/0.0.3-COMPETITIVE_MATRIX.md`）；借鉴设计而非复制代码，维持 MIT 许可与 Markdown/YAML 正式数据体系，不削弱任何现有校验、不提交真实家庭资料。

#### P0 · 发布工程
- 修复 `release.yml` 幂等性：创建 GitHub Release 前先 `gh release view` 检测，已存在则 `gh release edit` 更新说明，消除重复标签导致的 HTTP 422 失败。

#### P0 · GEDCOM 互操作保真矩阵（调研方向 1）
- 新增 `scripts/uRoot/research/interop.py`：`roundtrip_fidelity()` 审计解析→重序列化→再解析后的记录数、自定义 `_XXX` 标签、不确定日期（ABT/EST/BEF/AFT/CAL/INT/FROM/TO）、非亲生关系（PEDI OTHER/ADO/FOSTER）与来源引文保留；`version_header_check()` 校验 7.0.18 / 5.5.1 版本头不变量；`interop_matrix()` 输出 5 种格式能力对照，Gramps XML 诚实标注 `planned`。
- 新增 `scripts/tests/test_interop.py`（6 项）。

#### P0 · 证据与档案图像台账（调研方向 4）
- 新增 `scripts/uRoot/research/evidence_ledger.py`：`register_evidence_image()` 绑定原始图像 sha256、页码定位、归一化 bbox、转录文本、OCR/HTR 方法与人工校验状态；哈希不匹配或越界 bbox 拒绝绑定；`negative_search_record()` 显式标注 absence is not disproof；`historical_place_timeline()` 历史地名沿革；复用 `docintel` 繁简/重音归一检索。
- 新增 `scripts/tests/test_evidence_ledger.py`（11 项）。

#### P0 · 移动端手势与缩放（调研方向 3）
- 新增 `apps/family-atlas/src/gestures.ts`：纯函数手势状态机（捏合缩放、平移、长按/双击判定、边界约束）；接入 `FamilyTree` 缩放控件与触摸手势；PWA Service Worker 缓存版本升级 `v3`。
- 新增 `apps/family-atlas/src/gestures.test.ts`（5 项）；Atlas typecheck + 27 tests + build 全绿。多点触控真机体验待真机验证。

#### 诚实边界
- 端到端云同步、原生 App、Gramps XML 双向、真实 OCR/HTR 引擎、多 Agent 任务锁均标注「尚未实现 / 后续版本」，未虚报。

## [0.0.2] — 2026-12-28

### 多端产品化：Family Atlas 正式发布、PWA 与数据安全

> 依据全仓库深度审计（`docs/roadmap/`）实施；保留 Python 研究引擎与 Markdown/YAML 正式数据体系，不重写、不削弱任何校验、不提交真实家庭资料。

#### P0 · 应用正式发布
- Family Atlas 构建产物发布到 `/atlas/`，主站（`docs/`）增加「进入研究工作台」入口、PWA 安装引导与多端说明；统一 GitHub Actions Pages 发布流程与部署后 smoke test。

#### P1 · PWA 与响应式
- 补齐 192×192 / 512×512 PNG、maskable 与 Apple Touch Icon，`viewport-fit=cover`、完整 Manifest、安装提示与 iOS/Android 安装引导；Service Worker 增加更新提示与版本管理。
- 建立下一代设计系统（Deep Navy `#14243B` / Cool White `#F7F9FC` / Archive Blue `#3474B8` / Heritage Green `#39816F`），支持 Light / Dark / 系统模式；修复 `min-width:360px`，320px 起无横向溢出，移动端底部导航，触控目标 ≥44px。

#### P2 · 跨端文件交换
- 新增 ZIP 导入导出：ZIP 保留原始目录结构与文件内容，可恢复完整 Vault；含 ZIP Slip、路径穿越、解压炸弹、重复 ID、数量/大小限制防护与导入预览报告；移动端不依赖 `showDirectoryPicker()`。

#### P3 · 本地数据安全
- 多研究项目工作区（独立 ID、名称、数据版本、加密状态、备份状态）；Web Crypto AES-GCM + PBKDF2 本地加密（每备份随机 salt、每次加密随机 IV，密钥不明文存储）；带版本的 `.uroot` 加密备份格式、完整性校验与失败恢复；兼容 `schemaVersion:1` 无损迁移。

#### P4 · 产品能力升级
- 家族树多代视图（祖先/后代/人物中心/缩放聚焦），迁徙记录视图按证据模型呈现（不绘制无依据坐标），人物档案增强与 Family Story（史实/传说分区，AI 生成内容只进草稿、须人工审核）。

#### P5 · 契约与质量
- Python 与 TypeScript 共享契约校验脚本与 Golden Fixtures；版本校验改为动态比对 `__version__` 与 CHANGELOG 首版；审计文档 `docs/roadmap/` 7 篇；全量测试、构建、CI 与 Pages 验收。

### 诚实边界
- 未在真机（iPhone / iPad / Android）实际运行的验收一律标注「待真机验证」，模拟器/构建测试不冒充真机结果。
- 端到端加密云同步与 Capacitor 原生封装为后续阶段，本版仅实现本地加密与同步接口规格。

## [0.0.1] — 2026-12-25

### 首次发布：全球寻根研究工具箱 + Global Genealogy AI Research Engine

#### 基础工具箱与数据模型（原内部预编号 1.0.0 + 1.1 数据表扩展归入本版）

- 项目独立创建，品牌统一为 `uRoot`：Python 包 `scripts/uRoot/`、JSON Schema `schema/uRoot-frontmatter.schema.json`、模板与 fixtures 的 `_meta/uRoot-vault.yml`、演示元数据同步迁移；保留 24 篇国际原有档案指南逐字节不变与 MIT `LICENSE` 原文，其余内容由本项目单独建立。
- 完整性校验改为在 `scripts/uRoot/archives.py` 内嵌 SHA-256 表核对（移除 `UPSTREAM.md` 与 `spec/upstream_archives_sha256.txt` 外部基线文件，不削弱校验规则）。
- 新增 21 篇中文优先档案指南：中国大陆 6 篇、香港 1、澳门 1、台湾 1、海外华人总论 1、分国/区域 11 篇，总计 45 篇；重写 `archives/README.md` 为国际/中国/海外华人三入口。
- 新增 14 类实体的 Markdown/YAML 研究库模型与 `vault-template/`：稳定 ID、原始值/规范化值分离、证据三级、研究状态六级、七种子女关系类型与必要说明、隐私与合成规则。
- 新增 JSON Schema、年号表、方言罗马字表、历史地名线索；新增 21 个编号提示词（`prompts/00`–`20`）、21 张复核卡、4 个可复制用户模板；新增 13 篇参考文献、10 个工作流、10 篇初学者指南与案例教程、7 份清单、3 个完整虚构验收案例。
- 新增工具：`validate-repo`、`validate-vault`、`validate-archives`、`validate-prompts`、`privacy-audit-repo`、`calendar_convert`、`name_match`（永不自动合并）、`place_resolve`、`ocr_pipeline`、`gedcom_export` / `gedcom_validate`（7.0.18 与 5.5.1；默认排除在世/未知者；`PEDI OTHER`/`_HRRL` 保留非亲生关系）、`quality-report`。
- 数据表首批扩展：`data/calendar/era-years.yml` 14→34 个年号（含日治公历改元纪年与康德纪年）、`data/names/dialect-romanizations.yml` 21→25 组、`data/places/historical-places.yml` 17→23 条；新增 3 个 golden runs 与 `scripts/tests/test_golden_runs.py` 自动重放（9 个纯函数 golden）。
- 新增可选本地可视化模块 `apps/family-atlas`（Family Atlas MVP，React + Vite + TypeScript）：只读导入 GEDCOM 或 uRoot/Obsidian Vault，浏览家族树、人物档案、来源、时间线与迁徙记录端点；不凭姓名合并人物、不补造事实、不做地图地理编码；IndexedDB 离线副本为需主动确认的未加密选项，默认不上传、刷新即清除；独立 CI `family-atlas.yml`。

#### Global Genealogy AI Research Engine（六层架构与 8 角色）

- 新增 `scripts/uRoot/research/` 子包（19 个模块）与可执行入口 `scripts/research`、`scripts/validate-research`、`scripts/generate-research-reports`：实现 01 Family Knowledge Intake / 02 AI Research Orchestrator（寻根智能研究中心）/ 03 Evidence & Proof Engine / 04 Research Knowledge Base / 05 Family Atlas 衔接 / 06 Family Heritage Deliverables 六层架构。
- 新增 8 个模型无关角色 YAML（`agents/roles/*.yaml`，T01–T08，含 system instructions、输入输出 Schema、允许工具、禁止操作、引用要求、完成条件，`model_agnostic: true`、`can_modify_master_vault: false`）与 4 个 JSON Schema（`schema/research/`：task 精确 25 字段、claim、proposed-patch、red-team-report 精确 9 字段）。
- GPS 五级 `Proven/Probable/Possible/Unresolved/Disproven` 只对 Claim 与 Relationship 分别评级，不给人物打总分；Proven 必须五要素齐全且至少一条原件/原件影像/官方副本级已核验来源；支持 `independence_group` + `derived_from` 传递链 + 相同 `sha256` 并查集归并、派生环检测与 12 字段来源契约。
- Research Case 双模式（Light Mode 不建工作流；Case Mode 建完整目录树、`PROCESS.md`、`research-state.md`、`research-log.md`、7 个可再生派生 CSV）；8 个内部状态与展示态映射、DAG 拓扑分层、默认 4 线程真实有界并发、查询签名去重、`save_checkpoint`/`resume_case` 断点恢复。
- Proposed Patch 5 类动作风险分级、证据门槛、人工审批（拒绝角色名与 AI 作 approver）、before/after diff、写前备份、写后 `validate_vault` 失败自动回滚、`revert_patch` 防盲覆盖、`merge_persons` 永不自动执行并出人工核对清单；AI 未经人工审批不得写主库。
- Red Team 独立反证精确 9 字段（`assessment` 五档）、只写 `agents/red-team/`、不改 Vault；`missing_records` 明示「空白不等于否定」。
- 文献工具：`hash_artifact`、`scan_montage`、`evidence_crop`、`scan_log_update`、`register_search`、`htr_search`（汉字仅精确/繁简异体归一、禁拉丁式模糊匹配；拉丁有界 ≤1 编辑距离）、中文九层分离 + 简繁异体表 + 竖排右起排序、`gedcom_check`、`archive_request_draft`（`draft_only/not_sent`，档号不预填）、Pillow 多页 PDF + `*-text.txt` 伴随文件。
- Research Evals：36 个纯虚构案例 + 7 类 fatal 失败硬判与探测器灵敏度自检 + 版本对照接口 + 只产出未执行包的外部盲评诚实机制；A/B/C 三虚构家族端到端实测与样本落盘 `reports/data/samples/`。
- Family Heritage 离线自包含 HTML / Markdown / PDF：字段级在世者全文本脱敏、非亲生关系标签、未确认关系标待考、点击人物与证据溯源、默认隐藏在世者、史实与传说分区、不依赖在线 API/CDN。
- 顺带修复原 `scripts/uRoot/gedcom.py` 在 `include_living=False` 时来源引文可能含在世者姓名的真实隐私缺陷（结构/数量不变，回归测试通过）。
- 新增 10 篇研究引擎规格（`spec/*.md`）、7 篇基于真实运行的报告（`reports/*.md`）与 `THIRD_PARTY_NOTICES.md`（独立自研声明 + 保留 `Stas Kulesh`、`Matt Prusak` 的 MIT 版权行）；CI `.github/workflows/validate.yml` 安装 `pillow` 并加入 `scripts/validate-research` 步骤。

### 已知限制

- 21 篇新增档案指南为 `desk_checked`，`last_verified: null`，未逐馆实测在线检索、登录、预约、收费与复制许可；数据表新增条目未逐页核对原书并已在表内注明。
- 农历精确日期换算依赖可选 `lunardate`（1900 年以后）；未安装时仅做年/月级保守换算。
- OCR 流程默认 `mock` 后端；本版本未捆绑大规模离线中文古籍 HTR 模型权重，`[?]` 与未复核转录强制 `draft`/`lead`。
- 本地多 Agent 执行为确定性规则模拟（`local_deterministic_simulation`），不等于已经在线访问档案馆或运行外部大模型；外部模型执行需通过 `export-packages` / `ingest-result` 接入并保留 `execution_attestation` 与 `needs_review` 人工关卡。外部盲评未执行，`build_blind_review_pack` 仅产出未执行材料包。
- Heritage PDF 使用 Pillow 位图渲染保证中文显示与分页稳定，PDF 内文字非矢量文本对象，另附同内容 `*-text.txt` 供全文检索与自动化核验。
- GEDCOM 导出面向华人姓名与非亲生关系保留，不保证与所有第三方族谱软件私有扩展兼容；不含真实在世者资料或受限档案影像，真实使用由使用者自行承担隐私、版权与合规责任。
