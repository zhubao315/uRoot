---
title: "uRoot 1.0 · Prompt 10 验收报告（公开研究资料中心升级）"
created: 2026-12-30
updated: 2026-12-30
status: acceptance
version: "0.1.0"
tags:
  - roadmap
  - ancestry-platform
  - prompt-10
---

# 17 · Prompt 10 验收报告 · 公开研究资料中心升级（1.0）

> 定位：uRoot 1.0 阶段 C 第 3 组交付的验收记录。状态使用严格枚举 `PASS / FAIL / PARTIAL / NOT IMPLEMENTED / NOT VERIFIED / BLOCKED BY LICENSE / BLOCKED BY SOURCE ACCESS`。
> 验收依据：本仓库真实文件、实跑命令与测试输出。合规与接入路径依据 `05_PUBLIC_DATA_SOURCE_ROADMAP.md §4/§5`。

## 1. 交付物清单

| 类别 | 文件 | 说明 |
|---|---|---|
| 就绪度门禁模块 | `scripts/uRoot/data_hub/data_center.py` | 从 `sources.yml` / `datasets.yml` / `update-policy.yml` / Prompt 02 运营报表确定性复算就绪度报告；6 类互斥 `READINESS_GATES`（`keyless_open_candidate` / `rights_review_required` / `username_required` / `api_key_required` / `institution_login_required` / `link_only_no_ingest`）由真实 `reuse_class` / `license` / `authentication` 派生；6 步合规接入清单；全部来源 `can_ingest_offline=false`、`real_records_ingested=0` |
| 校验入口 | `scripts/data-center-readiness`（含 `--check`） | 生成并幂等校验 `docs/data/data-center-readiness.json`；加入 `.github/workflows/validate.yml` 成为第 12 项 CI 校验 |
| 数据资产 | `docs/data/data-center-readiness.json` | 29 来源逐项门禁 + 5 数据集 manifest 门禁 + 统计分布 + 合规步骤 + 诚实说明 |
| 前端升级 | `docs/research-center.html`、`docs/library.js`、`docs/library.css` | 新增 `#readiness`（来源运营状态与接入就绪度：6 统计、门禁/优先级筛选、29 来源逐项门禁与前置条件）与 `#compliance`（6 步合规接入清单）；读取第三个静态 JSON；顶栏/页脚未改，品牌守卫不回归 |
| 测试 | `scripts/tests/test_prompt10_data_center.py` | 6 项：报告诚实与幂等、逐来源门禁派生、门禁分类规则、数据集 manifest 门禁、索引与 CI 不回归、前端升级与品牌对齐 |

## 2. 验收矩阵（Prompt 10）

| 编号 | 验收项 | 状态 | 依据 |
|---|---|---|---|
| 10-1 | 资料中心呈现 29 来源运营状态与 P0–P3 优先级 | PASS | `#readiness` 面板 + `data-center-readiness.json`；`by_operational_status` / `by_ingestion_priority` 复算自真实字段 |
| 10-2 | 逐来源接入就绪度门禁与前置条件 | PASS | 6 类门禁互斥覆盖 29 来源（5 无密钥候选 / 14 许可待核 / 1 username / 2 API Key / 1 机构登录 / 6 仅外链）；`ingestion_prerequisites` 直接引用运营报表 |
| 10-3 | 真实数据接入合规门禁（6 步） | PASS | `COMPLIANCE_STEPS` 对齐 `05_PUBLIC_DATA_SOURCE_ROADMAP.md §4`；`#compliance` 面板可见 |
| 10-4 | `real_external_dataset_records` 诚实为 0 | PASS | 无密钥候选仅表「无密钥/许可障碍」，未调用任何 API，`ingested_sources=0`、`can_ingest_offline=false`、`real_records_ingested=0`、`real_external_dataset_records=0` |
| 10-5 | 不修改既有 schema / 不升级运营状态 | PASS | 既有 18 个 schema 与 `sources.yml` 未改；29 来源仍 `desk_checked`，`validate_source` 收紧保持 |
| 10-6 | 品牌守卫与索引计数不回归 | PASS | `test_brand_sync.py` PASS；`indexed_items=323`；`data-registry-validate` / `data-audit` / `site-index-build --check` PASS |
| 10-7 | CI 校验链纳入就绪度幂等校验 | PASS | `.github/workflows/validate.yml` 新增 `scripts/data-center-readiness --check`（12 项） |

## 3. 实跑记录（2026-12-30）

| 检查 | 结果 |
|---|---|
| `scripts/data-center-readiness` + `--check` | PASS（sources=29, datasets=5, keyless_candidates=5, ingested_sources=0, real_external_records=0） |
| 12 项校验链（`validate-repo` / `validate-vault` / `validate-archives` / `validate-prompts` / `privacy-audit-repo` / `validate-research` / `validate-dna` / `data-registry-validate` / `data-audit` / `source-operations-report` / `data-center-readiness` / `site-index-build --check`） | 全 PASS（privacy scanned_files=901 denylist_terms=0；validate-dna evals=12/12；items=323） |
| `pytest test_prompt10_data_center.py` | PASS（6 passed） |
| `pytest test_prompt02_source_operations.py + test_prompt09_services.py + test_site_index.py + test_brand_sync.py` | PASS（28 passed） |
| 前端 `tsc --noEmit` / `tsx --test src/*.test.ts` / `vite build` | PASS（51 passed）；`node --check docs/library.js` PASS |

## 4. 诚实边界与待验证

- **无真实接入**：本组是治理与资料中心展示升级，未调用任何外部 API、未抓取任何远程数据、未写入 `data/public/`；`real_external_dataset_records` 保持 0。5 个 `keyless_open_candidate`（WIKIDATA / AADR / OPENALEX / UROOT-DERIVED-RESEARCH / UROOT-SYNTHETIC）仅表示无密钥与许可障碍，须经逐数据集在线核验与合规清单第 1–6 步后方可实际接入。
- **自产种子书目**：5 个 dataset manifest 中 `UROOT-SEED-BIBLIOGRAPHY` 为 uRoot 自产 CC0 书目事实（6 条，`public_allowed`），不计入外部真实数据集记录；其余 4 个外部数据集 `record_count=0`。
- **凭证与隐私**：API Key / username 仅从环境变量提供、禁止落盘；CI 默认离线不批量抓取；公开资料与私人研究数据彻底分离；不凭姓氏/堂号合并人物。
- **未验证**：真实在线接入、逐数据集 `rights_verified` 与外部在线查档均待授权后执行；本组不伪造 `online_verified` / `api_tested` / `rights_verified` / `ingested` 状态。
- **未推送远端**：本次 commit 仅本地提交，未 push；待用户指示后统一推送。

## 5. 下一步

- Prompt 11：SEO 与内容发现（结构化数据 / sitemap / 站内搜索）。
