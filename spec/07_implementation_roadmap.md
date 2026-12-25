# 07 · 实施路线图 / Implementation Roadmap

- 状态：`0.0.1` 已交付（2026-12-25）；以下为已交付范围、后续里程碑代号（M1–M4）与维护节奏
- 相关：[00 产品愿景](00_product_vision.md)、[spec/acceptance-report.md](acceptance-report.md)、[CHANGELOG.md](../CHANGELOG.md)

## 已完成：0.0.1（2026-12-25）

### 国际原有档案

- [x] 项目独立创建，未保留外部项目克隆。
- [x] 保留 24 篇国际原有档案指南与 `LICENSE`（原路径与内容不变）。
- [x] 建立新目录结构（独立项目结构）。
- [x] 新增 21 篇华人/海外华人档案指南（大陆 6、港澳台 3、海外 12），统一 19 个必需章、frontmatter、官方域名与 `desk_checked` 核验状态。
- [x] 重写 `archives/README.md`（international / chinese / diaspora 三入口）。

### 数据模型与模板

- [x] 14 类实体 Markdown/YAML 模型、稳定 ID、命名与目录规范。
- [x] 原始值/规范化值分离：日期、姓名、地名；姓名罗马字变体强制方言/拼写方案/variety。
- [x] 家庭非亲生关系类型与说明；家庭互反校验；隐私与合成规则。
- [x] `vault-template/`：首页、研究日志、未解问题、策略、来源登记、时间线、隐私与分享、14 个实体文件夹 README 与 `_templates/`、`_meta/uRoot-vault.yml`。
- [x] `schema/uRoot-frontmatter.schema.json`；`data/calendar/era-years.yml`、`data/names/dialect-romanizations.yml`、`data/places/historical-places.yml`。
- [x] `fixtures/minimal-vault` 与 `fixtures/demo-vault`（21 人、7 家庭、2 宗族、2 姓氏、2 族谱、5 地点、8 来源、2 文献、2 转录、3 迁徙、2 事件、1 查档请求、1 访谈、3 假设）。

### 提示词、复核卡、模板与文档

- [x] 21 个编号提示词（00–20）与七字段；21 张复核卡；4 个可复制用户模板。
- [x] 13 篇参考文献、10 个工作流、10 篇初学者指南与案例教程、7 份清单、3 个完整虚构验收案例。
- [x] 根文档：中文/英文 README、简体/繁体 START_HERE、AGENTS、CLAUDE、CHANGELOG、CONTRIBUTING、.gitignore；`spec/00`–`07` 与本验收报告。
- [x] 品牌资产 `assets/brand/`（深蓝/纸色/朱红/古金；无寺庙网站或机器人图标）。

### 工具、测试与发布

- [x] Python 工具：`validate-repo`、`validate-vault`、`validate-archives`、`validate-prompts`、`privacy-audit-repo`、`calendar_convert`、`name_match`、`place_resolve`、`ocr_pipeline`、`gedcom_export`、`gedcom_validate`、`quality-report`。
- [x] GEDCOM 7.0.18 与 5.5.1：中文姓名、罗马字变体、非亲生关系、来源、默认排除在世/未知、导出/校验/完整性报告。
- [x] OCR 先人工复核流程：mock/tesseract 后端、低置信度 `[?]`、草稿 `lead`、不覆盖。
- [x] pytest 测试模块；`fixtures/golden-runs`；`fixtures/acceptance/README.md`。
- [x] GitHub Actions：`validate.yml`（push/PR）与 `release.yml`（质量报告 + release 资产）。
- [x] 全部校验通过、质量报告生成、本地提交（不 push）。

### 0.0.1 交付范围：Global Genealogy AI Research Engine

- [x] `__version__ = "0.0.1"`（数据 schema `1.0` 解耦不变），8 个模型无关研究角色 YAML、4 个研究 JSON Schema、19 个 `scripts/uRoot/research/` 模块与 `scripts/research` / `scripts/validate-research` / `scripts/generate-research-reports` 入口。
- [x] GPS 五级证据评级与来源独立性并查集、Case 双模式与 7 个派生 CSV、断点恢复、Proposed Patch 审批/备份/回滚/撤销、Red Team 9 字段反证、DAG 有界真实并发与外部任务包诚实回传。
- [x] 中文文献九层分离、简繁异体归一、汉字禁模糊 HTR、竖排右起、查档草稿、Pillow 多页 PDF、Family Heritage 离线三格式与在世者全字段级脱敏。
- [x] 36 个虚构 Research Evals（0 fatal、7 类致命错误探测器自检全灵敏）、A/B/C 三虚构家族端到端实测、10 篇规格与 7 篇实测报告、`THIRD_PARTY_NOTICES.md`；顺带修复 `gedcom.py` 来源引文在世者姓名泄漏缺陷。
- [x] CI 安装 `pillow` 并加入 `scripts/validate-research`；全量校验与 pytest 通过，本地提交（不 push）。

## 后续路线（计划里程碑代号 M1–M4，非当前版本号）

### M1 — 地方馆藏、词典扩展与外部模型连接器（建议 2027 Q1）

> **进度注记（2026-12-25）**：数据表首批扩展已纳入 `0.0.1` 基线（年号表 14→34 含日治/康德公历纪年、罗马字表 21→25 组、历史地名表 17→23 条），新增 3 个 golden runs 与 `test_golden_runs.py` 自动重放测试；`last_checked` 未更新以反映未做在线核验。省级细分档案指南、数据表全量补全与机构入口在线复核仍待推进。

- 增加省级细分档案指南（如福建、广东、浙江、山东、山西、四川、湖南、江西等侨乡与族谱重点省份），每篇仍按 19 章与 `desk_checked` 规则。
- 扩展 `era-years.yml`（补地方政权、日治/满洲国/汪伪等纪年，并逐条标来源）、`dialect-romanizations.yml`（补客家、海南、福州、潮州、台山等常见拼写与教会罗马字方案）。
- 历史地名表增加省级沿革与常见同名县列表，附来源链接与“仅线索”免责声明。
- 对 21 篇指南中可达的机构入口做一次在线复核，更新 `last_checked` 与 `## 最近核验`；真正核验的才升 `verified`。
- 增加 2–3 个方言姓名/历史地名/历法的可复现 golden runs。

### M2 — OCR、族谱版式与 GEDCOM 兼容（建议 2027 Q2）

- OCR：增加真实图像预处理（去噪、二值化、版面分析、竖排/双行小字/朱印检测）与 Tesseract/其他可插拔后端；输出逐字置信度与坐标，保留复核工作台。
- 族谱世系表结构化：房支、世次、行第、出继连线与页面坐标；仍坚持候选与人工复核。
- GEDCOM：增加 5.5.1/7.0.18 导入器（仅导入为候选草稿并标注来源）；增加与 Gramps、Ancestry、FamilySearch、MyHeritage 的字段映射说明与兼容性测试。
- 增加导出报告 HTML/PDF 模板（本地生成，无云端依赖）。
- 发布前 smoke test 在多个 GEDCOM 阅读器抽样检查。

### M3 — 协作、匿名化与社区（建议 2027 Q3）

- 家庭协作流程：分享令牌、字段级遮罩、匿名化导出、审阅记录与撤回；不依赖默认云端。
- 本地匿名化助手：对 Markdown/图片元数据自动建议遮蔽，人工确认后生成公开版。
- 社区贡献的档案核验队列：按机构分派、记录核验证据与日期、双人复核后才升级 `verified`。
- 多语言：繁体中文、英文、马来文/印尼文、西班牙文的模板与指南摘要（保持中文为母版）。

### M4 — 研究网络与长期保存（建议 2028）

- 可选只读研究索引/联邦检索（本地优先 + 明确授权），不集中存储真实在世者资料。
- 长期保存：内容寻址附件、导出包（BagIt/RO-Crate 风格）、校验和清单、迁移工具。
- 与档案馆/图书馆/宗亲会合作的标准交换格式（在隐私与版权许可范围内）。
- 独立的社区治理与伦理审查机制，尤其针对原住民、难民与敏感历史资料。

## 维护节奏

| 周期 | 任务 |
|---|---|
| 每次 PR/push | CI 运行全部校验与测试；隐私审计与档案校验必须通过 |
| 每月 | 抽样复核新增指南的 `official_domains` 可达性，并评估是否扩展指南 |
| 每季度 | 抽样复核 21 篇新增指南的 `official_domains` 可达性；更新 `last_checked`/`## 最近核验`，记录不可达原因 |
| 每半年 | 复核 `era-years.yml`、`place` 数据与测试 fixtures 的时效与准确性；发布 minor 版本 |
| 每年 | 隐私规则、GEDCOM 版本、CI 依赖与 Python 版本支持审查；发布路线图评估 |

## 版本与兼容性策略

- 语义化版本：`MAJOR` 破坏数据模型/ID/GEDCOM 语义；`MINOR` 新增指南、提示词主题、工具字段（向后兼容）；`PATCH` 修正文档、链接、测试与非破坏性 bug。
- 数据模型变更必须：更新 `schema_version`、JSON Schema、模板、校验器、fixtures、测试、迁移说明与本 spec 文档。
- 新增必需提示词模板/编号或改变七字段属于 `MINOR` 以上变更，需更新 `prompts.py` 与测试。
- 原有 24 篇指南不得被改写；如确需调整需单独处理并留痕。

## 验收标准（每个版本）

- 全部必需文件、指南、提示词、复核卡、模板、测试与 CI 存在并通过。
- `validate-repo`、`validate-vault`、`validate-archives`、`validate-prompts`、`privacy-audit-repo` 通过；pytest 全部通过；质量报告总体 PASS。
- 新增档案指南保持诚实核验状态；fixtures 与示例纯虚构并带标记；无真实 PII、密钥或受限影像。
- `CHANGELOG.md`、`spec/acceptance-report.md`、README 与质量统计一致。

## 风险登记

| 风险 | 影响 | 缓解 |
|---|---|---|
| 官网失效/改版/地域封锁 | 指南链接或入口过时 | `desk_checked` 诚实状态、每篇核验记录、季度抽样复核、优先链接稳定首页与目录 |
| AI 编造被误信 | 错误家系、错误档案号 | 提示词 Guard、复核卡、人工复核、AI 输出不入主库、测试与文档反复强调 |
| 在世者隐私泄露 | 不可逆伤害、法律风险 | 默认私有、GEDCOM 排除、PII 审计、合成标记、分享清单、人工确认 |
| 国/地区档案规则变化 | 申请资格、收费、开放年份变化 | 指南只描述类型与确认路径、不写具体金额、以机构最新答复为准 |
| 数据模型过度复杂 | 新手放弃 | 模板、5 分钟开始、三个案例、清单与工作流；默认只填最少字段 |
| 真实资料混入 fixtures | 仓库污染与隐私风险 | CI 隐私审计 + 每文件合成标记 + `fictional` 库元数据 + 贡献规则 |
| 原有指南被误改 | 原有国际指南内容被改写 | 保持原路径与内容不变，人工审查 |
