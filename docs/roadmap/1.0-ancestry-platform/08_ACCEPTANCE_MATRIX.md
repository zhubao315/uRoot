---
title: "uRoot 1.0 · 验收矩阵（ACCEPTANCE_MATRIX）"
created: 2026-12-30
updated: 2026-12-31
status: audit
version: "0.1.0"
tags:
  - audit
  - roadmap
  - ancestry-platform
---

# 08 · 验收矩阵（ACCEPTANCE_MATRIX）

> 定位：uRoot 1.0 路线图 Prompt 00 审计基线文档之一。为 Prompt 00–12 预置验收口径；状态一律使用严格枚举 `PASS / FAIL / PARTIAL / NOT IMPLEMENTED / NOT VERIFIED / BLOCKED BY LICENSE / BLOCKED BY SOURCE ACCESS`。
> 本文件不修改任何代码与数据。

## 1. Prompt 00 本组验收

| # | 验收项 | 状态 | 依据 |
|---|---|---|---|
| 00-1 | 9 份审计文档已产出 | PASS | `docs/roadmap/1.0-ancestry-platform/00`–`08` |
| 00-2 | 结论有仓库文件/代码依据 | PASS | 文档逐项标注文件路径 |
| 00-3 | 严格区分五类状态 | PASS | 全文使用枚举 |
| 00-4 | 未重复创建已有 Schema/模板 | PASS | 仅规划未建文件 |
| 00-5 | 未修改现有代码/数据 | PASS | 仅新增 `docs/roadmap/1.0-ancestry-platform/` |
| 00-6 | 未伪造真实数据 | PASS | `real_external_dataset_records = 0` 如实 |
| 00-7 | 给出排序执行计划 | PASS | `07_IMPLEMENTATION_PHASES.md` |

## 2. 全量验收矩阵（Prompt 00–12，1.0 实跑状态）

> 状态列由预置「待实现」更新为 2026-12-31 的实跑验收状态；依据为各组验收报告（`09`–`19`）、本地提交与 CI 校验链。未验证项不在此表写成 PASS。

| 组 | 验收项 | 状态 | 依据（提交 / 文件 / 校验） |
|---|---|---|---|
| 01 | 首页六大导航 + 首屏文案 | PASS | `9c1c1f7`；`docs/index.html`；`test_brand_sync.py` |
| 01 | 品牌/导航/页脚与 research-center/工作台对齐 | PASS | `test_main_site_topbar_and_footer_parity`（`test_brand_sync.py`） |
| 02 | 29 来源运营状态枚举 | PASS | `68e3251`；`data-registry-validate`；`sources.yml` 全 `desk_checked` |
| 02 | 真实记录接入 | NOT IMPLEMENTED（按设计诚实为 0） | `research-stats.json`：`real_external_dataset_records=0`、`ingested_sources=0`、`api_tested_sources=0`；未调用任何外部 API |
| 03 | 首批 20 姓氏百科 | PASS | `286c4ed`；20 `SURN-*` + 60 claim；`docs/surnames.html`；`test_prompt03_surnames.py` |
| 03 | `SurnameProfile` / `SurnameOriginClaim` schema | PASS | `schema/ancestry/surname-*.schema.json`；`09_PROMPT03_RELEASE_ACCEPTANCE.md` |
| 04 | 宗族支派堂号郡望字辈 | PASS | `2467be1`；10 `CLAN-*` + 10 支派；`docs/clans.html`；`test_prompt04_clans.py` |
| 05 | 家谱目录版本数字化 | PASS（仅馆藏目录级，不发布谱页影像） | `0187f40`；10 `JIC-*` + 10 `JIE-*` + 10 `JIV-*`；`docs/jiapu.html`；`test_prompt05_jiapu.py` |
| 06 | Y-DNA 树 Explorer | PASS（群体遗传元数据级，无个人 DNA） | `0c43aa1`；16 `YT-*` + 16 分支；`docs/ytree.html`；`test_prompt06_ytree.py` |
| 07 | 迁徙内容中心 | PASS（方向性线索 + 历史地名，不编造细节） | `766189a`；10 `MIG-*` + 23 `HPL-*`；`docs/migration.html`；`test_prompt07_migration.py` |
| 08 | 工作台融合 surnames/clans/jiapu | PASS（只读；不写 Vault、不合并人物） | `9db2956`；`ancestry-catalog.ts` / `ancestry-catalog-view.tsx`；`ancestry-catalog.test.ts` |
| 09 | 祖源服务中心 | PASS（服务边界 + 契约；无在线表单、不收敏感信息） | `a52869c`；3 `SRV-*` + 5 `CST-*` + 1 EvidenceFragment 契约；`docs/services.html`；`test_prompt09_services.py` |
| 10 | 资料中心升级 | PASS（就绪度门禁 + 合规清单；无真实接入） | `e071c0b`；`data-center-readiness.json`；`research-center.html` `#readiness`/`#compliance`；`test_prompt10_data_center.py` |
| 11 | SEO 与内容发现 | PASS | `5d852a2`；`seo-structured-data.json`、`sitemap.xml`(16)、`robots.txt`、`search-discovery.json`；`test_prompt11_seo.py` |
| 12 | 数据质量/安全/生产验收 | PASS | 本组提交；`quality-gate.json`（13 schema / 117 实体 / 14 项 CI）；`test_prompt12_quality_gate.py`（8 项）；`19_PROMPT12_RELEASE_ACCEPTANCE.md` |

## 3. 既有基线验收（1.0 最终，不得回归）

| 项 | 状态 | 依据（2026-12-31 实跑） |
|---|---|---|
| `validate-repo` | PASS | `archives=45 prompts=21 links_checked=807 errors=0 warnings=2` |
| `validate-vault` | PASS | fixtures 两库 |
| `validate-archives` | PASS | preserved=24 |
| `validate-prompts` | PASS | 21+21+4 |
| `privacy-audit-repo` | PASS | `scanned_files=909 skipped_preserved=24 denylist_terms=0` |
| `validate-research` | PASS | roles=8 schemas=4 |
| `validate-dna` | PASS | schemas=9 evals=12/12 |
| `data-registry-validate` | PASS | 29 来源 |
| `data-audit` | PASS | checksums 8/8 |
| `source-operations-report --check` | PASS | 幂等；29 来源运营状态一致 |
| `data-center-readiness --check` | PASS | 幂等；6 类门禁 5/14/1/2/1/6，全来源 `can_ingest_offline=false` |
| `site-index-build --check` | PASS | `indexed_items=323`、`real_external_dataset_records=0` |
| `seo-build --check` | PASS | pages=9、sitemap_urls=16、suggestions=12 |
| `quality-gate --check` | PASS | 13 schema / 117 实体 / 0 错误 / 14 项 CI |
| pytest | PASS（分组实跑；全量由 CI 复跑） | 见 `19_PROMPT12_RELEASE_ACCEPTANCE.md`；本机 Windows 沙箱全量 pytest 受 safe-delete/超时干扰，须 CI 或本地终端复跑 |
| 前端构建 | PASS | `tsc --noEmit` + 51 tests + `vite build` |
| 品牌守卫 | PASS | `test_brand_sync.py` 顶栏（除 `aria-current`）与页脚一致 |

## 4. 诚实边界

- 上表 PASS 仅表示本仓库离线校验、测试与静态资产实跑通过；不代表线上流量、搜索引擎收录、外部在线查档或真实客户服务成绩。
- 1.0 全组实施后已重跑校验链；后续任何改动须保持 14 项 CI 校验与前端构建不回归。
- 不伪造外部在线查档、盲评、大规模性能或真机回归成绩。
- 公开资料与私人研究数据彻底分离；不编造人物、亲属关系、日期、地名、堂号、郡县、字辈、馆藏号、档号、引语或来源。
