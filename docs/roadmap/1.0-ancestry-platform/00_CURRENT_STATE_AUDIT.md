---
title: "uRoot 1.0 · 当前状态审计"
created: 2026-12-30
updated: 2026-12-30
status: audit
version: "0.1.0"
tags:
  - audit
  - roadmap
  - ancestry-platform
---

# 00 · 当前状态审计（CURRENT_STATE_AUDIT）

> 定位：uRoot 1.0 路线图 Prompt 00 审计基线文档之一。全部结论以仓库文件与实际代码为依据；严格区分「已实现 / 部分实现 / 规划中 / 未验证 / 授权受限」。
> 本文件**不修改任何现有代码或数据**，仅记录现状。

## 1. 版本与基线（实测）

| 项 | 值 | 证据 |
|---|---|---|
| 产品版本 `__version__` | `0.1.0` | `scripts/uRoot/__init__.py` |
| 本地 head | `8eda7be`（style 0.1.0 统一品牌/导航/页脚） | `git log -1` |
| 已发布主线 | `v0.1.0`（main 已推送、tag/Release 存在） | 前序发布记录 |
| Vault `SCHEMA_VERSION` | `"1.0"`（与产品版本解耦） | `vault-template/` |
| Data Hub 资产版本 | `0.0.8` | `data/registry/sources.yml` `version: "0.0.8"` |
| DNA 引擎 / 算法版本 | `1.0` | `scripts/uRoot/dna/constants.py` |

## 2. 顶层仓库结构（实测文件数）

| 目录 | 文件数 | 说明 |
|---|---|---|
| `archives/` | 46 | 24 篇国际原有指南（逐字节保留）+ 21 篇华人指南 + README |
| `literature/` | 33 | 14 主题 T01–T14、12 集合 C01–C12、4 已核验 DOI 卡、README+review |
| `reference/` | 13 | 命名/方言/地名/历法/OCR/迁徙/证据/隐私/维护/数据模型/GEDCOM/引用/AI 边界 |
| `guides/` | 10 | 初学者指南与案例教程 |
| `prompts/` | 26 | 21 编号提示词 + 4 用户模板 + README |
| `review-cards/` | 22 | 21 复核卡 + README |
| `checklists/` | 7 | 第一周 / 加祖先 / 口述 / OCR / 查档 / 分享 / 核验 AI |
| `workflows/` | 10 | 端到端工作流 |
| `spec/` | 26 | 规格文档 |
| `examples/` | 4 | 3 个纯虚构案例 A/B/C + README |
| `fixtures/` | 91 | minimal-vault、demo-vault、golden-runs、ocr、dna、acceptance |
| `vault-template/` | 38 | Obsidian 研究库模板（14 类实体模板） |
| `reports/` | 27 | 实测报告与 data |
| `evals/` | 36 | 评测场景 |
| `data/` | 37 | 注册表 / 目录 / 派生 / 样本 / 清单 / 名称 / 地名 / 公开 |
| `schema/` | 18 | data-hub 4 + dna 9 + research 4 + frontmatter 1 |
| `scripts/` | 108 | 26 个入口脚本 + `uRoot/` 模块 + `tests/` |
| `apps/` | 1530 | `family-atlas` 工作台（含 node_modules） |
| `docs/` | 112 | 静态站点 + 路线图 |

## 3. 已实现能力（代码与文件为证）

### 3.1 研究引擎与 DNA（0.0.1 / 0.0.7）
- `scripts/uRoot/research/` **25 个模块**：Case、DAG 有界 4 线程并发、GPS 五级证据、来源独立性并查集、补丁审批/回滚、红队 9 字段、中文文献九层、HTR、Heritage 三格式脱敏。
- `scripts/uRoot/dna/` **10 个模块**：10 schema 之外的 9 个 `schema/dna/*.schema.json`、CSV/TSV 导入（拒绝原始基因型）、确定性 cM 筛查/聚类/片段重叠/三角验证、AES-256-GCM + PBKDF2、12 个纯虚构 DNA Evals。
- 8 角色 YAML、4 个 research schema、`scripts/validate-research` 与 `scripts/validate-dna` 纳入 CI。

### 3.2 公开研究数据治理（0.0.8 / 0.1.0）
- `data/registry/sources.yml` **29 个来源**；`licenses.yml` A–I 九级许可；`update-policy.yml`。
- `data/catalog/datasets.yml` **5 个 Dataset Manifest**；`data/catalog/topics/` **14 个专题**（CG01–06、MG01–08，全部 `planned_index_only`）。
- `data/manifests/checksums.json` 8 文件、`dataset-lock.json` 5 数据集。
- `data/fixtures/synthetic/` **6 个纯虚构样本**（authority / evidence / genealogy / genetics / migration / qiaopi）。
- 5 个治理 CLI：`data-registry-validate`、`data-audit`、`data-fetch`、`data-update`、`data-report`（离线、CI 不抓远程）。

### 3.3 静态门户与检索（0.1.0 Prompt 08–10）
- `docs/data/research-index.json`：`uroot-research-site-index/1`，`items=226`，10 个 category，`match_vocab` 含简繁表 / 罗马字组 / 历史地名别名。
- `docs/data/research-stats.json`：`real_external_dataset_records = 0`（如实），`synthetic_fixture_records = 6`，`indexed_items = 226`。
- `docs/research-center.html` + `library.css` + `library.js`：浏览器本地检索/筛选/详情/匹配依据透明化。
- `scripts/site-index-build --check` 纳入 CI 守卫。

### 3.4 前端工作台（0.0.2 → 0.1.0）
- `apps/family-atlas`（PWA）：9 项侧栏导航（研究总览 / 研究项目 / 家族图谱 / DNA 亲缘研究 / 历史档案中心 / 证据核验中心 / 时间线与迁徙地图 / 家族研究报告 / 数据与隐私设置）。
- DNA 九子页：概览 / 亲缘匹配 / 共享匹配 / 匹配聚类 / 染色体浏览器 / Y-DNA / mtDNA / 祖源分析 / 研究假设与报告。
- 静态站点与工作台品牌/导航/页脚已于 `8eda7be` 统一。

## 4. 部分实现 / 诚实缺口（严格标注）

| 缺口 | 现状 | 状态 |
|---|---|---|
| 真实外部数据集记录 | `real_external_dataset_records = 0` | `BLOCKED BY LICENSE / SOURCE ACCESS` |
| 真实 AI Provider 网关 | 仅确定性编排 + 外部任务包诚实回传 | `NOT IMPLEMENTED` |
| 真实 OCR / HTR 模型 | 仅有流程与 schema，无模型接入 | `NOT IMPLEMENTED` |
| 外部在线查档 / 盲评 | 未执行 | `NOT VERIFIED` |
| 大规模性能基准 | 未跑 10,000 人物 / 100,000 匹配 | `NOT VERIFIED` |
| 真机视觉回归 / a11y / 渗透测试 | 未执行 | `NOT VERIFIED` |
| 多语言文档覆盖 | 中文为主，EN 有 README_EN | `PARTIAL` |

## 5. 文档与校验现状

- `scripts/tests/` 24 个测试文件，163 pytest passed（Prompt 10 记录）。
- CI `validate.yml`：11 个步骤（validate-repo / vault / archives / prompts / privacy / research / dna / data-registry / data-audit / site-index-build / pytest）。
- `reports/` 8 篇实测报告；`docs/roadmap/0.1.0-public-research-data/` 17 份验收文档。

## 6. 结论

uRoot 0.1.0 是一个**已发布、可复现、诚实标注边界**的寻根研究平台与数据治理底座：
- 强项：证据治理、隐私与许可纪律、本地优先、可复现校验链；
- 弱项：**真实内容资产为 0**（无姓氏百科、无宗族/堂号/郡望/字辈库、无家谱目录版本数据、无 Y 树数据、无迁徙内容中心、无祖源服务流程）；
- 1.0 的核心任务不是加更多引擎，而是把「公开内容资产」与「信息架构」补齐成可发现、可学习、可引流的平台。

## 诚实边界

- 本文全部数字来自仓库文件复算（`research-stats.json`、`sources.yml`、`git log`、目录计数），未构造任何虚假馆藏量、人物量或迁徙记录。
- 未运行过的大规模基准、真机回归、外部盲评一律标 `NOT VERIFIED`，不写成通过。
- 公开资料与私人研究数据严格分离；不编造人物、亲属关系、日期、地名、堂号、郡县、字辈、馆藏号、档号、引语或来源。
