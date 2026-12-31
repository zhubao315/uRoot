<p align="center"><img src="brand/assets/logo/logo-horizontal.svg" alt="uRoot · 全球家族谱系与基因溯源研究平台" width="280"></p>

# uRoot · 全球家族谱系与基因溯源研究平台

> 让每一条家族线索，都有迹可循。
> uRoot · Global Genealogy & Genetic Research Platform · Evidence · Heritage · Connection

> 一个中文优先、国际兼容、本地优先、Obsidian 原生、AI 辅助的全球寻根研究工具箱。  
> 覆盖中国大陆、香港、澳门、台湾与全球华人社群；**不编造祖先，不凭罗马字相同合并人物，不把 AI 输出当作已证事实。**

[![validate](https://github.com/zhubao315/uRoot/actions/workflows/validate.yml/badge.svg)](https://github.com/zhubao315/uRoot/actions/workflows/validate.yml) [![version](https://img.shields.io/badge/version-1.0.0-14243B)](CHANGELOG.md) [![license](https://img.shields.io/badge/license-MIT-39816F)](LICENSE)

> **项目主页 / Landing Page**：<https://zhubao315.github.io/uRoot/> · **uRoot 研究工作台（PWA）**：<https://zhubao315.github.io/uRoot/atlas/> · **公开资源中心**：<https://zhubao315.github.io/uRoot/research-center.html> · 源码与静态页均在本仓库（`docs/` 与 `apps/family-atlas/`，兼容路径 `/atlas/` 保留）。
>
> **1.0 公开内容中心**：[姓氏百科](https://zhubao315.github.io/uRoot/surnames.html) · [宗族与支派](https://zhubao315.github.io/uRoot/clans.html) · [家谱目录](https://zhubao315.github.io/uRoot/jiapu.html) · [Y-DNA 树](https://zhubao315.github.io/uRoot/ytree.html) · [迁徙与历史地名](https://zhubao315.github.io/uRoot/migration.html) · [祖源服务中心](https://zhubao315.github.io/uRoot/services.html)

## 这是什么

`uRoot` 把“找祖先”从零散搜索变成可复核的研究流程。它提供：

- **45 篇档案指南**：24 篇国际原有指南逐字节保留，21 篇新增华人档案指南（大陆 6、香港/澳门/台湾 3、海外华人总论与 11 个分国/区域指南）。
- **一个 Markdown/YAML 研究库模型**：14 类实体、稳定 ID、原始值与规范化值分离、证据三级、研究状态六级、明确的非亲生关系类型。
- **21 个编号提示词 + 21 张复核卡 + 4 个可复制用户模板**：覆盖研究启动、祖籍地、族谱释读、姓名变体、历史地名、历法换算、迁徙、证据、引用、查档、口述、海外反向寻根、姓氏堂号字辈、OCR 审核、同名辨析、隐私、GEDCOM、缺口盘点与归档。
- **可运行的工具与校验**：JSON Schema、历法/姓名/地名辅助、族谱 OCR 流程、GEDCOM 7.0.18 与 5.5.1 导出与校验、隐私审计、仓库/库/档案/提示词校验器。
- **uRoot 研究工作台（本地可视化模块）**：`apps/family-atlas`（0.0.2 作为 PWA 正式发布到 `/atlas/`，0.0.3 新增移动端手势与缩放）——本地只读导入 GEDCOM、Vault Markdown 或 ZIP，浏览家族树、人物档案、来源、时间线、迁徙记录与家族故事草稿；默认不上传，支持 192/512 图标安装到主屏幕、离线启动、Light/Dark 设计系统、移动端底部导航、触摸捏合缩放/平移/双击复位；可选 Web Crypto AES-GCM 本地加密、多研究项目与带版本的 `.uroot` 加密备份（详见 `apps/family-atlas/README.md` 与 `docs/roadmap/`）。
- **可复现的验收**：三个完整虚构案例（大陆宗族、新加坡海外华人、大陆—香港—台湾跨境）与 `fixtures/` 测试库。
- **诚实的边界**：新增档案指南为 `desk_checked`（桌面核对），`last_verified: null`，不声称已经逐馆实测。

## uRoot 1.0 · 祖源知识平台（1.0.0）

1.0 以「Ancestry Knowledge Platform」为主题，用 13 组独立交付（Prompt 00–12，见 [docs/roadmap/1.0-ancestry-platform/](docs/roadmap/1.0-ancestry-platform/) 与 [验收矩阵](docs/roadmap/1.0-ancestry-platform/08_ACCEPTANCE_MATRIX.md)）把分散的寻根工具扩展为可浏览、可检索、可校验的公开祖源知识层。全部公开实体只作研究线索，遵守三条概念边界——**同姓≠同宗；同宗说法≠已证血缘；史实确凿≠世系已证**——并附各自科学边界；不自动写入 Vault、不合并人物、不编造细节。

**公开内容中心（静态页，GitHub Pages）**

- [姓氏百科](https://zhubao315.github.io/uRoot/surnames.html)：首批 20 个常见姓氏、60 条源流说法（`SURN-*` / `CLAIM-*`），许/徐等易混姓氏分列。
- [宗族与支派](https://zhubao315.github.io/uRoot/clans.html)：10 个宗族文化标签与 10 个支派（`CLAN-*`）；堂号、郡望标注为文化标签而非血缘结论，`living_person_excluded=true`。
- [家谱目录](https://zhubao315.github.io/uRoot/jiapu.html)：10 部家谱的馆藏目录级记录、版本与卷册（`JIC-*` / `JIE-*` / `JIV-*`）；目录号/索书号标「待核」，未核权不发布谱页影像。
- [Y-DNA 树](https://zhubao315.github.io/uRoot/ytree.html)：16 个群体遗传主干节点 + 16 条分支（`YT-*`）；定义标记以 ISOGG 外链为准且禁止镜像，不含个人 DNA 结果。
- [迁徙与历史地名](https://zhubao315.github.io/uRoot/migration.html)：10 条方向性迁徙线索（`MIG-*`）+ 23 条历史地名（`HPL-*`）；不编造船名、出发港或经纬度。
- [祖源服务中心](https://zhubao315.github.io/uRoot/services.html)：3 项服务项目 + 5 个咨询阶段（`SRV-*` / `CST-*`）+ 1 份 `EvidenceFragment` 服务化契约；承诺不越界（不保证找到祖先）、不收集身份证件号/住址等敏感信息、提交材料默认私有。

**工作台与资料中心**

- 工作台新增只读「姓氏与宗族」视图（`apps/family-atlas/src/ancestry-catalog.ts` / `ancestry-catalog-view.tsx`），按 `SURN-*` 锚点串联姓氏、宗族、家谱；外部条目仅可「确认加入研究参考」（会话内），永不自动写入正式 Vault、不合并人物。
- [公开资源中心](https://zhubao315.github.io/uRoot/research-center.html) 新增 `#readiness` 与 `#compliance`：29 个来源的逐来源接入就绪度门禁（6 类：`keyless_open_candidate` 5 / `rights_review_required` 14 / `username_required` 1 / `api_key_required` 2 / `institution_login_required` 1 / `link_only_no_ingest` 6）与 6 步合规接入清单；**不编造真实接入**，`real_external_dataset_records` 保持 0。
- SEO 与内容发现：`scripts/seo-build` 从真实页面与索引确定性生成 schema.org JSON-LD（9 页）、`sitemap.xml`（16 条）与 `robots.txt`；`SearchAction` 指向 `research-center.html?q=` 深链，并提供 12 条真实索引派生检索建议与 6 个内容域入口。

**数据资产与质量门禁**

- `schema/ancestry/` 新增 13 个 draft 2020-12 / 1.0 JSON Schema（既有 18 个 schema 未修改）；`data/ancestry/` 收录 117 个公开实体（10 类）。
- 静态索引 `indexed_items = 323`（含 1.0 新增 91 条公开实体与 6 个虚构结构样本），全部由真实文件复算。
- `scripts/quality-gate` 生成 `docs/data/quality-gate.json`：校验 13 个 schema、117 个实体的必填字段、三条概念边界（91 实体）、逐类型安全守卫与引用完整性；CI 校验链扩至 14 项（`.github/workflows/validate.yml`）。

## Global Genealogy AI Research Engine（0.0.1；0.0.3 补强互操作保真与证据台账）

在工具箱之上，0.0.1 交付了完整的多角色寻根研究引擎（六层架构、8 个模型无关角色、GPS 五级证据评级、来源独立性、Case/断点恢复、人工审批补丁、红队反证、中文文献专项与离线家族成果报告）：

- `scripts/research`：Case 建立、DAG 规划与有界并发执行、外部任务包导出/回传、断点恢复、GPS 评级、补丁审批/撤销、Heritage 报告与评测入口。
- `scripts/validate-research`：角色目录与 Schema、版本与文档齐备性校验；`scripts/generate-research-reports`：基于真实运行生成 7 篇实测报告。
- 关键规格：[agentic-research-architecture.md](spec/agentic-research-architecture.md)、[research-orchestrator.md](spec/research-orchestrator.md)、[gps-evidence-framework.md](spec/gps-evidence-framework.md)、[research-case-data-model.md](spec/research-case-data-model.md)、[agent-evaluation-framework.md](spec/agent-evaluation-framework.md)、[family-report-generation.md](spec/family-report-generation.md)；第三方声明见 [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md)。
- **诚实边界**：本地执行为确定性规则模拟（`local_deterministic_simulation`），未经人工审批 AI 不写主库；外部任务包可接入真实模型执行并强制 `execution_attestation` 与 `needs_review` 人工审核；外部盲评未执行，不伪造外部在线检索或盲评成绩。

## DNA 亲缘研究（0.0.7 起）

`uRoot` 1.0.0 把「家谱 + DNA + 档案 + AI 分析」整合为四类互相关联但绝不混为一谈的证据轨道。DNA 只支持**生物学亲缘研究命题**，不能覆盖或自动改写家谱、法律、收养、继亲、嗣承关系；原始基因型文件（VCF/BAM/CRAM/FASTQ/FASTA/SAM/BED）禁止入库或发布到 Pages。

- `scripts/dna-research`：仅导入用户授权导出的 CSV/TSV 摘要表（匹配 / 共享匹配 / 片段 / Y-DNA / mtDNA / uRoot 自定义模板），确定性计算 cM 粗略筛查区间、共享匹配聚类、同染色体同参考基因组版本的片段重叠与 ≥3 人三角验证候选、12 类质量标记与谱系证据范围。
- `scripts/validate-dna`：9 个 `schema/dna/*.schema.json`、4 份必需文档、夹具导入冒烟、store 往返与 12 个纯虚构 DNA Evals 校验。
- **工作台 DNA 九个子页**：DNA 概览、亲缘匹配、共享匹配、匹配聚类、染色体浏览器、Y-DNA、mtDNA、祖源分析、研究假设与报告；统一证据网络关联家谱与 DNA 节点，并把冲突输出为待研究命题。
- **隐私与安全**：DNA 本地库必须设置加密口令（AES-256-GCM + PBKDF2，310,000 次迭代）；云端 AI 默认关闭，仅显式 opt-in 后发送脱敏聚合摘要；禁止医疗/疾病/保险/执法用途；删除边界如实说明。详见 [spec/dna-privacy-and-consent.md](spec/dna-privacy-and-consent.md) 与 [docs/roadmap/0.1.0-genetic-genealogy/PRIVACY_THREAT_MODEL.md](docs/roadmap/0.1.0-genetic-genealogy/PRIVACY_THREAT_MODEL.md)。
- **诚实边界**：本地执行标注 `local_deterministic_simulation`，假说最高 `possible`/`unresolved`，不自动写库、不自动合并人物、不自动确认亲子关系；共享 cM 不能唯一确定亲属称谓或编造概率，没有 DNA 匹配不能证明家谱关系不存在。真实 AI Provider 网关、外部在线查档与大规模性能基准待验证。
- 规格与测试：[spec/dna-research-data-model.md](spec/dna-research-data-model.md)、[spec/dna-research-engine.md](spec/dna-research-engine.md)、[reports/dna-research-test.md](reports/dna-research-test.md)。

## Open Research Data Hub（0.1.0 起；1.0.0 增运营状态与就绪度门禁）

0.1.0 不继续增加功能菜单，而是重点建设四类有来源、有版权记录、可追溯的公开研究资产：家谱与历史人物、DNA 与人口遗传文献、历史迁徙与地理、原始文献与证据片段。

- **来源与许可治理**：`data/registry/`（`sources.yml` 29 个来源、`licenses.yml` A–I 分级、`update-policy.yml`）、`data/catalog/datasets.yml`（Dataset Manifest）、`data/manifests/`（SHA-256 与数据集锁）；`data/public/` 下每个文件必须有 `public_allowed` 的 Manifest 支撑。仓库代码 MIT **不覆盖**第三方数据；授权未知只建索引，禁止下载、镜像、发布。
- **14 个专题索引**：`data/catalog/topics/`（中国家谱 CG01–CG06、全球迁徙 MG01–MG08，附 `index.json`）；`literature/` 含 14 个统一文献主题 T01–T14、12 个专题集合 C01–C12、DOI 已核验书目卡与 Obsidian Markdown+YAML 导出。
- **5 个治理 CLI**：`scripts/data-registry-validate`、`scripts/data-audit`、`scripts/data-fetch`、`scripts/data-update`、`scripts/data-report`；默认离线、CI 不批量抓取远程数据，真实 API Key 仅从环境变量读取。
- **页码级证据与两个数据整改**：`EvidenceFragment` 16 字段（含 `artifact_sha256`、`page_id`、`folio`、`bbox`、`review_status`、`rights_status`）；DNA 匹配聚类连通分量统一标注「共享匹配关系群组」，Shared cM 参考版本由无官方出处的 `isogg-shared-cm-screening-2024` 修正为 `uroot-internal-screening-envelope-v1`（附上游 Shared cM Project v4.0 2020-03 provenance，不输出虚假概率）。
- **公开研究资料库（Prompt 08，0.1.0）**：[公开资源中心](https://zhubao315.github.io/uRoot/research-center.html) 提供基于静态索引的浏览器本地全局搜索、高级筛选、分类浏览与统一资源详情；匹配依据透明化（简繁匹配 / 拼音候选 / 同拼写多姓须复核 / 历史地名别名），统计由真实文件复算，已接入外部真实记录如实显示 0。工作台在全局搜索、历史档案中心、人物档案与证据核验中心提供关联公开来源入口，外部资料仅作候选、须用户确认才记入参考清单，绝不自动写入正式 Vault。
- **静态索引生成器**：`scripts/site-index-build`（`--check` 校验）从真实资产生成 `docs/data/research-index.json` 与 `docs/data/research-stats.json`，纳入 CI；无后端数据库与服务器 API Key，需要密钥的外部 API 仅可通过安全本地服务或用户主动授权连接器。
- **规格与审计**：[spec/open-research-data-hub.md](spec/open-research-data-hub.md)、[spec/document-intelligence-pipeline.md](spec/document-intelligence-pipeline.md)、[docs/roadmap/0.0.8-data-expansion/](docs/roadmap/0.0.8-data-expansion/) 9 份文档与 [docs/roadmap/0.1.0-public-research-data/](docs/roadmap/0.1.0-public-research-data/)；在线查档、真实 OCR/HTR 模型与评测集、真实 AI 网关均标注「待验证 / Planned」。

## 先读哪一篇

| 你是谁 | 从这里开始 |
|---|---|
| 第一次接触寻根 | [START_HERE.md](START_HERE.md) |
| 繁体中文读者 | [START_HERE.zh-TW.md](START_HERE.zh-TW.md) |
| 英语读者 | [README_EN.md](README_EN.md) |
| 想立刻建库 | [vault-template/README.md](vault-template/README.md) |
| 想直接用 AI | [prompts/README.md](prompts/README.md) 与 [review-cards/README.md](review-cards/README.md) |
| 想查档案 | [archives/README.md](archives/README.md) |
| 研究者/维护者 | [spec/01_scope_and_principles.md](spec/01_scope_and_principles.md) 与 [spec/02_data_model.md](spec/02_data_model.md) |
| AI 代理 | [AGENTS.md](AGENTS.md) |
| AI Research Engine 架构 | [spec/agentic-research-architecture.md](spec/agentic-research-architecture.md) 与 [spec/research-orchestrator.md](spec/research-orchestrator.md) |
| 想看 1.0 祖源内容 | [姓氏](https://zhubao315.github.io/uRoot/surnames.html) · [宗族](https://zhubao315.github.io/uRoot/clans.html) · [家谱](https://zhubao315.github.io/uRoot/jiapu.html) · [Y-DNA 树](https://zhubao315.github.io/uRoot/ytree.html) · [迁徙](https://zhubao315.github.io/uRoot/migration.html) · [祖源服务](https://zhubao315.github.io/uRoot/services.html) |
| 想看 1.0 路线图与验收 | [docs/roadmap/1.0-ancestry-platform/](docs/roadmap/1.0-ancestry-platform/) 与 [08_ACCEPTANCE_MATRIX.md](docs/roadmap/1.0-ancestry-platform/08_ACCEPTANCE_MATRIX.md) |
| 想看数据质量门禁 | [docs/data/quality-gate.json](docs/data/quality-gate.json) 与 [公开资源中心 · 运营状态](https://zhubao315.github.io/uRoot/research-center.html#readiness) |

## 快速开始

### 1. 建一个自己的研究库

把 `vault-template/` 整个复制到私有目录（不要直接在模板里写真实资料）：

```bash
cp -r vault-template ~/Documents/my-roots
cd ~/Documents/my-roots
```

用 Obsidian 打开副本；没有 Obsidian 也可以直接用 VS Code / 任意文本编辑器，见 [guides/no-obsidian-setup.md](guides/no-obsidian-setup.md)。

### 2. 先定边界，再添加第一位祖先

按 [checklists/first-week.md](checklists/first-week.md) 填写 `Research_Strategy.md`、`Privacy_and_Sharing.md`、`Open_Questions.md`，然后再从 `_templates/` 复制实体模板。**不要先建一棵看起来很完整的树，再去找来源。**

### 3. 校验你的库

```bash
scripts/validate-vault ~/Documents/my-roots
```

校验器会检查 frontmatter、ID、引用、家庭互反关系、非亲生关系说明、日期结构、附件路径与隐私规则。它**不会**替你补全日期、合并人物或把状态升级。

### 4. 需要时导出 GEDCOM

```bash
scripts/gedcom_export ~/Documents/my-roots --version 7.0.18 -o family-private.ged
scripts/gedcom_export ~/Documents/my-roots --version 5.5.1 -o family-55.ged
scripts/gedcom_validate family-private.ged --completeness-vault ~/Documents/my-roots
```

默认导出会**排除在世者与生死状态未知者**，并保留中文姓名、方言罗马字变体、来源与非亲生关系（`PEDI OTHER` / 自定义 `_HRRL` 标记 + NOTE）。需要本地私有导出时才使用 `--include-living`，并自行承担隐私责任。

### 5. 用 AI 时先读复核卡

从 [prompts/README.md](prompts/README.md) 选一个编号提示词或 4 个可复制模板之一；把输出当草稿，逐项对照 [review-cards/](review-cards/README.md) 与原始来源，再决定是否写入主库。

## 仓库地图

```text
apps/family-atlas/          uRoot 研究工作台（PWA，构建到 Pages /atlas/）
archives/                  24 篇国际原有指南（不可改写）+ 21 篇新增指南 + README.md
data/                      年号表、方言罗马字表、历史地名线索；data/ancestry/ 1.0 公开实体（117 条）；data/registry/ 来源注册
docs/                      静态站点：首页、公开资源中心、1.0 内容中心、sitemap/robots 与静态 JSON 索引
examples/                  三个完整虚构验收案例（A 大陆宗族 / B 新加坡 / C 跨境）
fixtures/                  minimal-vault、demo-vault、golden-runs、ocr 样例、acceptance 说明
guides/                    初学者指南与案例教程
checklists/                第一周、加祖先、口述、扫描 OCR、查档、分享、核验 AI
prompts/                   21 个编号提示词 + README + user-templates/
review-cards/              21 张复核卡 + README
reference/                 13 篇参考：命名、方言、地名、历法、OCR、迁徙、证据、隐私、维护、数据模型、GEDCOM、引用、AI 边界
schema/                    uRoot-frontmatter.schema.json；schema/ancestry/ 13 个 1.0 公开实体 Schema
scripts/                   校验器、1.0 数据生成器（build_*）、静态索引 / SEO / 质量门禁、GEDCOM、OCR、质量报告
spec/                      00–07 规格与 acceptance-report
vault-template/            可复制的 Obsidian 研究库模板
workflows/                 10 个端到端工作流
```

## 核心设计

### 原始值优先，规范化值另存

日期保存为 `raw` + `calendar` + `precision` + 可选历法字段 + 可选 `gregorian: {year, month, day, certainty}`；地名、姓名同理。缺月缺日就让它缺着，校验器不会“帮忙”补全。详见 [reference/vault-data-model.md](reference/vault-data-model.md)。

### 证据与状态是两件事

- 证据层级：`strong_signal` / `moderate_signal` / `speculative`。
- 研究状态：`lead` → `transcribed` → `reviewed` → `corroborated` → `verified`；不成立的进入 `rejected` 并保留理由。
- `verified` 必须是 `strong_signal`；`speculative` 不得写成 `corroborated` 或 `verified`。

### 关系不默认亲生

家庭记录中的子女关系类型包括 `biological`、`adopted`、`step`、`foster`、`jisi`（嗣子）、`lineage_designated`（承祧/指定继承）、`unknown`。非亲生类型必须写说明。GEDCOM 导出不会把 `jisi` 伪装成亲生。详见 [reference/evidence-and-confidence.md](reference/evidence-and-confidence.md) 与 [reference/gedcom-chinese-export.md](reference/gedcom-chinese-export.md)。

### 姓名匹配永远不自动合并

`scripts/name_match` 只给候选（`strong_candidate` / `moderate_candidate` / `weak_candidate`），固定返回 `auto_merge_allowed: false`、`can_merge_people: false`。仅罗马字匹配最多到 `moderate_candidate`。同音、同名、同乡、同堂号都不是合并依据。详见 [reference/chinese-naming-and-romanization.md](reference/chinese-naming-and-romanization.md)。

### 隐私默认从严

`living_status` 为 `living` 或 `unknown` 的人物不得设为 `public`；敏感记录必须 `private`；默认 GEDCOM 排除在世/未知者；仓库有 PII 审计与虚构标记检查。详见 [reference/privacy-and-living-persons.md](reference/privacy-and-living-persons.md)。

## 档案覆盖

- **国际（原有 24 篇，逐字节保留）**：欧洲 14 篇、美洲 8 篇、大洋洲与跨国 2 篇。原始入口见 [archives/README.md](archives/README.md)。
- **中国大陆 6 篇**：综合档案馆、族谱收藏、地方志、户籍/民事/公证、宗族祠堂侨乡社团、碑刻墓碑。
- **港澳台 3 篇**：香港、澳门、台湾（含日治户籍）。
- **海外华人 12 篇**：总论、新加坡、马来西亚、印度尼西亚、泰国、菲律宾、越南与柬埔寨、美国、加拿大、澳大利亚、欧洲、拉丁美洲与加勒比。

> **核验声明**：新增 21 篇全部为 `verification_status: desk_checked`、`last_verified: null`。测试环境常无法访问部分官网（DNS、403、超时），各指南在 `## 最近核验` 中如实记录了测试情况与未验证事项。费用、账号、复制许可、开放年份与地方馆藏必须以机构最新答复为准。指南不构成法律意见。

## 安装与环境

- 最低 Python **3.10**（CI 使用 3.14）；核心依赖见 `requirements.txt`：`pyyaml`、`pytest`、`pillow`。
- 一键安装：`python -m pip install -r requirements.txt`
- 可选：`lunardate` 仅用于 1900 年以后的农历精确日期换算（延迟导入，非必需依赖）。
- 也可直接 clone 后用 `scripts/*` 入口（脚本自带 `sys.path` bootstrap，无需安装包）。

## 校验与质量报告

```bash
scripts/validate-repo             # 全套仓库校验（含链接、隐私、模板、提示词、档案）
scripts/validate-vault            # 默认检查 fixtures 两个库
scripts/validate-archives         # 原有 24 篇 + 21 篇新指南规则
scripts/validate-prompts          # 21 提示词 + 21 复核卡 + 4 模板
scripts/privacy-audit-repo        # PII 规则 + fixtures 虚构标记
scripts/validate-research         # 研究引擎角色与 Schema
scripts/validate-dna              # 9 个 DNA schema + 12 个纯虚构 Evals
scripts/data-registry-validate    # 29 个来源与 A–I 许可分级
scripts/data-audit                # 数据集清单与 SHA-256 校验
scripts/source-operations-report --check
scripts/data-center-readiness --check
scripts/site-index-build --check  # indexed_items=323 与诚实统计
scripts/seo-build --check         # JSON-LD / sitemap / robots / 搜索发现
scripts/quality-gate --check      # 13 schema / 117 实体 / 逐类型安全守卫
python3 -m pytest -q scripts/tests
scripts/quality-report --out quality-report.md
```

14 项校验链与 `pytest` 在 CI（`.github/workflows/validate.yml`）中运行；工作台 `apps/family-atlas` 另有 `tsc --noEmit`、51 项 `tsx --test` 与 `vite build`。

`quality-report.md` 为生成物（已在 `.gitignore` 中），发布时由 CI 重新生成；其中 2 条 `living_status unknown` 警告属预期提示（默认排除于可分享 GEDCOM），非错误。

## 贡献

- 贡献规则见 [CONTRIBUTING.md](CONTRIBUTING.md)。
- 变更记录见 [CHANGELOG.md](CHANGELOG.md)。

## 许可

本仓库保留 MIT `LICENSE` 原文。新增内容同样按 MIT 许可发布；引用第三方网页、档案影像与出版物时请遵守各自版权与机构条款。

## 重要限制

- 本工具箱**不能**保证找到你的祖先，也不能替代档案机构、法律或专业历史研究。
- 所有 `examples/`、`fixtures/` 中的人物、宗族、档案号、机构、事件与日期均为**纯虚构示例**，不对应任何真实个人、家族或馆藏。
- AI 输出可能错误、遗漏或自信地编造。任何提示词输出都必须人工复核原始来源后才能写入主库或升级状态。
- 新增档案指南尚未经过逐馆在线/实地验证；请以机构官网、书面答复与当地法律为准。
- 1.0 公开实体（姓氏源流、宗族文化标签、家谱馆藏目录、Y-DNA 树、迁徙线索、历史地名、祖源服务）均为离线 `desk_checked` 参考线索；`real_external_dataset_records` 如实为 0；不保证找到祖先，不构成血缘、法律或专业历史结论。
