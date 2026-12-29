---
title: "Prompt 08 实仓审计与实现计划 · 公开研究资料中心与工作台产品整合"
created: 2026-12-30
updated: 2026-12-30
status: audit_approved_for_implementation
version_baseline: "0.0.8"
target_version: "0.1.0"
tags:
  - audit
  - prompt-08
  - research-library
  - static-index
  - github-pages
---

# Prompt 08 实仓审计与实现计划

> 定位：本文件是 0.1.0 线 Prompt 08 的**阶段一交付物**，对应「先提交审计和实现计划，再按阶段改造」。审计基于本地工作区 `ca85bfb`（0.0.8 已发布基线），远端 main `6209f2f0083d`、tag/Release `v0.0.8`。所有统计均来自实仓读取，不构造虚假数字，不把「规划」写成「已实现」。

## 1. 审计范围与基线

| 项 | 实测值 |
|---|---|
| 本地 HEAD | `ca85bfb docs(0.0.8): add release acceptance report` |
| 产品版本 | `0.0.8`（`scripts/uRoot/__init__.py`、`brand/tokens.json`、`apps/family-atlas/package.json` 一致） |
| Vault `SCHEMA_VERSION` | `"1.0"`（与产品版本解耦，保持不变） |
| 主站页面 | `docs/index.html`（373 行）、`docs/research-center.html`（149 行）、`docs/styles.css`（241 行）、`docs/tokens.css`（35 行） |
| 工作台 | `apps/family-atlas/src/main.tsx` 等 9 项导航；React 19.3.1 + Vite 8.4.6 + yaml 2.9.1 |

## 2. 真实资产盘点（实仓统计）

### 2.1 数据目录 `data/`（共 37 文件）

| 资产 | 真实量 | 状态与授权 |
|---|---|---|
| Source Registry（`data/registry/sources.yml`） | **29 个来源** | 除明确在线抽查条目外均 `desk_checked`；`last_verified: null` |
| Dataset Manifest（`data/catalog/datasets.yml`） | **5 个数据集** | 3 个未接入（`not_assumed` / `metadata_only`），2 个 `public_allowed`（均为 CC0） |
| 专题索引（`data/catalog/topics/`） | **14 个专题**（6 CG + 8 MG）+ `index.json` + `README.md` | 全部 `planned_index_only`，仅登记真实 `source_ids`、字段与红线 |
| 种子文献（`data/public/literature-seeds.json`） | **6 篇书目事实** | CC0，`abstract_rights: not_reproduced`，仅 DOI/题名/期刊/年份 |
| 校验清单（`data/manifests/checksums.json`） | **8 个文件 SHA-256** | 覆盖 public + synthetic 文件 |
| 派生数据（`data/derived/`） | **4 个文件** | `shared-cm-reference.json`、`shared-cm-citation-graph.json`、`aadr-sample-reference-catalog.json`（`sample_records: []`）、`normalized-places.yml`（3 条，`needs_verification`） |
| 提示表 | 纪年 **34 条**、方言罗马字 **96 条**、历史地名 **61 条** | 研究辅助表，非外部真实数据集记录 |
| 纯虚构结构样本（`data/fixtures/synthetic/`） | **6 个文件，每文件 1 条 records** | CC0，逐文件带 `synthetic / fictional / 虚构` 标记，**仅供结构测试，不得当作真实家谱/迁徙/DNA 数据展示** |

### 2.2 内容目录

| 目录 | 文件数 | 说明 |
|---|---|---|
| `archives/` | 46 | 45 篇档案指南 + README（含中国大陆 6 篇、中国港澳台 3 篇、海外华人 11 篇等） |
| `literature/` | 33 | 4 张 DOI 已核验稳定 ID 书目卡 + 14 主题（T01–T14）+ 12 集合（C01–C12）+ 说明与质量授权审阅 |
| `reference/` | 13 | 历法、命名与罗马字、OCR、证据置信度、历史地名映射、隐私等参考文档 |
| `schema/` | 18 | 含 4 个 `data-hub/*.schema.json` |
| `scripts/uRoot/data_hub/` | 7 模块 | `constants.py`、`registry.py`、`catalog.py`、`literature.py`、`document_pipeline.py`、`cli.py`、`__init__.py` |

### 2.3 关键结论：工具与治理已就绪，产品化尚未落地

> 0.0.8 建成的是**数据治理与索引底座**（Registry / Manifest / 七层追溯链 / A–I 许可 / 14 专题 / 文献库 / 5 个治理 CLI），但 `docs/research-center.html` 目前只是一张**静态说明页**：只有四类资产卡片、许可说明与指向 GitHub 的外链，**没有**站内可检索资料库、真实统计、搜索、筛选、分类浏览或统一资源详情页。工作台 9 项导航也**没有**任何公开资料查询入口。

因此 Prompt 08 的核心不是「采集更多数据」，而是**把已真实存在的资产通过静态索引与浏览器本地检索变成用户能用的产品**，同时严格守住「无数据类别显示正在建设 / 真实 0」与「授权未知只建索引」的诚实边界。

## 3. 已存在 / 仅规划 / 受限 三态划分

| 能力 | 状态 | 依据与边界 |
|---|---|---|
| 29 来源登记、A–I 许可、5 Manifest、公开目录守卫 | **已存在** | `registry.py`、`data/registry/`、`data/catalog/datasets.yml`、`data-audit` PASS |
| 14 专题索引、33 文献 Markdown、6 种子书目、8 校验哈希 | **已存在** | `data/catalog/topics/`、`literature/`、`data/public/` |
| 45 篇档案指南、13 参考文档、34 纪年 / 96 罗马字 / 61 地名 | **已存在** | `archives/`、`reference/`、`data/{calendar,names,places}/` |
| 主站 `research-center.html` 静态说明页 | **已存在（非产品化）** | 仅卡片 + GitHub 外链 |
| 主站 Research Library、全局搜索、高级筛选、统一资源详情页 | **仅规划 → 本轮实现** | Prompt 08 阶段二、三 |
| 工作台跨模块公开资料查询入口 | **仅规划 → 本轮实现** | Prompt 08 阶段四 |
| 真实外部数据集记录（上图家谱目录、CBDB 人物、NARA 索引等） | **受限（未接入）** | 需 API Key / 逐数据集授权；`api_with_agreement` / `metadata_only` / `not_assumed`；无服务器密钥，禁止镜像或批量入库 |
| 真实 OCR/HTR 模型、外部在线查档、真实 AI Provider 网关 | **受限 / Planned** | 无后端与服务器 API Key；仅本地环境变量或用户主动授权连接器；标 `待验证 / Planned` |
| 私人研究数据（`/oc/private-family-vault`、在世者、原始基因型） | **永久隔离** | 不进入公开索引；与公开资料彻底分离 |

## 4. GitHub Pages 架构约束（设计红线）

1. **无后端数据库、无安全服务器 API Key**：站点为纯静态文件（`docs/` + `apps/family-atlas/dist/` 合并到 `_site/`）。
2. **公开资料检索优先静态索引 + 浏览器本地检索**：由 Python 从真实 `data/`、`literature/`、`archives/`、`reference/` 生成静态 JSON 索引（如 `docs/data/research-index.json` 与 `docs/data/research-stats.json`），前端载入后在本地过滤/匹配。
3. **需要密钥的外部 API 只能通过安全的本地服务或用户主动授权的连接器**：绝不把任何 API Key 写入 JS/HTML/Git/Pages 资源；`data-fetch` 默认离线。
4. **公开资料与私人研究数据彻底分离**：工作台中外部资料只能作为「候选 / 参考」，**不得自动写入正式 Vault**，须用户确认加入项目。
5. **不新建子品牌**：沿用单一品牌 uRoot 与 R Lettermark，不出现 "Research Atlas" 等独立品牌。

## 5. 真实统计口径（生成器必须遵守）

Prompt 08 阶段二的统计生成器只允许输出以下**可复算的真实数字**，其余类别显示「正在建设」或真实 `0`：

- 来源登记数：`29`（来自 `sources.yml`）
- 数据集登记数：`5`；可公开再发布数据集：`2`（`UROOT-SEED-BIBLIOGRAPHY`、`UROOT-SYNTHETIC-CATALOG-FIXTURES`）
- 专题索引数：`14`（家谱 6 + 迁徙 8）；文献主题 `14`、文献集合 `12`、稳定 ID 书目卡 `4`
- 种子文献书目记录：`6`；纯虚构结构样本：`6`（**必须单独标注「虚构结构样本」，绝不与真实记录混算**）
- 档案指南：`45`；参考文档：`13`
- 真实外部数据集记录数：`0`（尚未接入任何授权数据集）——如实展示
- 校验覆盖文件：`8`（SHA-256）

统计 JSON 必须带 `generated_from`、`counted_at`、`definitions` 与 `honesty_notes`，禁止把「规划专题」「虚构样本」「提示表条目」计为「已核验真实家谱/迁徙/DNA 记录」。

## 6. 搜索匹配依据（透明化，不制造伪精确）

静态索引每条记录提供 `match_basis`（匹配依据）与 `authorization_status`：

- **中文简繁匹配**：内置简繁字符归一映射表（如 `順/顺`、`誌/志`、`譜/谱`）。
- **拼音候选**：对常见姓氏与地名提供拼音候选（基于 `data/names/dialect-romanizations.yml` 与 `data/places/historical-places.yml`），仅作检索线索，明确「不作为身份认定」。
- **历史地名别名匹配**：利用历史地名三层（原始 / 历史 / 现代）与 `normalized-places.yml` 的 `needs_verification` 状态展示别名候选。
- 结果卡片必须同时显示：`source_id`、`reuse_class` / `authorization_status`、`match_basis`、`candidate_identity`（外部历史人物一律 true）、`verification_status`。

## 7. 分阶段实现计划（Prompt 08 = 任务 #60–#64）

| 阶段 | 任务 | 交付物 | 验收 |
|---|---|---|---|
| 一（本文件） | #60 实仓审计与实现计划 | `00_PROMPT08_AUDIT_AND_PLAN.md` | 真实统计、三态划分、架构红线齐全 |
| 二 | #61 静态索引与真实统计生成器 | `scripts/uRoot/data_hub/site_index.py`、`scripts/site-index-build`、`site-index-build` 输出 `docs/data/research-index.json` + `docs/data/research-stats.json`；新增 `scripts/tests/test_site_index.py` | 索引仅含 `public_allowed` 与指南/参考；虚构样本单独标记；统计可复算；`data-audit` 仍 PASS |
| 三 | #62 主站研究资料库与分类页面 | 升级 `docs/research-center.html` 为 Research Library（总览真实统计、全局搜索、高级筛选、分类导航、统一资源详情页），沿用 `tokens.css` / `styles.css` 与 R 标志；新增 `docs/data/research-detail.html` 或模态详情；更新 `docs/sitemap.xml`、`pages.yml` smoke test | 纯静态、无外链密钥、移动端/桌面端适配、搜索与筛选本地运行 |
| 四 | #63 工作台跨模块资料查询入口 | `apps/family-atlas/src/` 新增公开资料查询模块（可复用生成的静态索引置于 `atlas/` 或相对路径），在工作台全局搜索、家族图谱/人物、历史档案中心、证据核验中心、DNA 假设等处提供「关联公开来源 / 候选」按钮；外部资料不自动写入 Vault，需用户确认 | `npm run build` PASS（typecheck + tests + vite build）；隐私边界测试通过 |
| 五 | #64 测试、版本归一与发布 | 全量 pytest、10+ 校验、Atlas build、CI / Pages HTTP Smoke Test；版本归一 `0.1.0`；更新 `README.md`、`README_EN.md`、`START_HERE.md`、`CHANGELOG.md`；按用户要求每组独立提交、测试通过后再进入下一组 | 全绿；Prompt 08 独立提交记录 |

## 8. 阶段执行纪律（用户明确要求）

- **每组独立执行、形成提交记录、运行测试后再进入下一组**；不把 01–10 一次性整体重构。
- 本轮仅执行 **Prompt 08**（阶段一至五）；Prompt 09（统一检索 / 知识关联 / AI 工作流）与 Prompt 10（生产级验收 13 份报告）在 Prompt 08 完成后各自独立启动。
- 每阶段先审计/生成，再改动页面；每处统计与索引均可用脚本复算，不写死未经核验的数字。
- 权限与隐私边界检查贯穿每阶段：公开资料不含在世者、原始基因型、身份号码、住址或受限档案影像。

## 9. 诚实边界声明

本文件与后续 Prompt 08 产物均遵守：真实 AI Provider 网关、外部在线查档与盲评、大规模性能基准、真实 OCR/HTR 模型接入与评测集标注「待验证 / Planned」；本地执行标 `local_deterministic_simulation`；不编造人物、亲属关系、日期、地名、堂号、馆藏号、档号、引语或来源；DNA 匹配聚类连通分量统一标注「共享匹配关系群组」，Shared cM 区间为非唯一粗略筛查包络，不输出虚假亲属概率。
