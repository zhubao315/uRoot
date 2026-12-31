---
title: "uRoot 1.0 · Prompt 02 验收报告（公开资料库与真实数据接入体系）"
created: 2026-12-30
updated: 2026-12-30
status: acceptance
version: "0.1.0"
tags:
  - roadmap
  - ancestry-platform
  - prompt-02
---

# 12 · Prompt 02 验收报告 · 公开资料库与真实数据接入体系（1.0）

> 定位：uRoot 1.0 阶段 B 治理组交付的验收记录。状态使用严格枚举 `PASS / FAIL / PARTIAL / NOT IMPLEMENTED / NOT VERIFIED / BLOCKED BY LICENSE / BLOCKED BY SOURCE ACCESS`。
> 验收依据：本仓库真实文件、实跑命令与测试输出。

## 1. 交付物清单

| 类别 | 文件 | 说明 |
|---|---|---|
| 数据 | `data/registry/sources.yml` | 29 来源逐条新增 `operational_status`（均 `desk_checked`）、`ingestion_priority`（P0–P3 / unprioritized）、`ingestion_prerequisites`（接入前置条件，如实）；`last_verified` 未改 |
| 常量 | `scripts/uRoot/data_hub/constants.py` | 新增 `OPERATIONAL_STATUSES` 7 值单向枚举与 `INGESTION_PRIORITIES` 5 值枚举 |
| 校验收紧 | `scripts/uRoot/data_hub/registry.py` | `validate_source` 增加 `operational_status` / `ingestion_priority` 枚举校验及 `rights_verified`/`ingested` 必须非空 `last_verified` 约束（只收紧，不削弱） |
| 治理模块 | `scripts/uRoot/data_hub/source_operations.py` | 由注册表复算运营状态报告，含诚实统计、策略摘要、`--check` 幂等比对；绝不联网抓取 |
| CLI | `scripts/source-operations-report` | 生成 / 校验 `docs/data/source-operations.json`，纳入 CI |
| 报告 | `docs/data/source-operations.json` | 29 来源运营状态、优先级与前置条件明细；`real_external_dataset_records=0` |
| CI | `.github/workflows/validate.yml` | 新增 `source-operations-report --check` 步骤 |
| 索引统计 | `scripts/uRoot/data_hub/site_index.py` | `counts` 新增 `sources_desk_checked=29`、`sources_ingested=0`；`definitions` 同步；`indexed_items` 仍 266 |
| 页面 | `docs/research-center.html#governance` | 补充 29 来源运营状态、真实记录 0 与报告链接（不动顶栏/页脚） |
| 测试 | `scripts/tests/test_prompt02_source_operations.py` | 4 项：29 来源枚举/前置条件、防伪造升级校验、报告诚实与落盘一致、site_index 统计 |

## 2. 验收矩阵（Prompt 02）

| 编号 | 验收项 | 状态 | 依据 |
|---|---|---|---|
| 02-1 | 29 来源运营状态枚举 | PASS | `sources.yml` 全部 `operational_status: desk_checked`，`data-registry-validate` PASS |
| 02-2 | 接入优先级与前置条件如实标注 | PASS | P0=5 / P1=6 / P2=2 / P3=2 / unprioritized=14，逐条 `ingestion_prerequisites` |
| 02-3 | 不把 `desk_checked` 写成 `rights_verified`/`ingested` | PASS | `validate_source` 强制 `rights_verified`/`ingested` 须非空 `last_verified`；测试验证收紧守卫 |
| 02-4 | 真实记录接入（诚实口径） | PASS | `real_external_dataset_records=0`、`ingested_sources=0`、`api_tested_sources=0`，未调用任何 API |
| 02-5 | 接入流程守卫（离线默认 / 密钥仅环境变量 / 授权未知禁入） | PASS | `update-policy.yml` 不变；`source_operations.py` 摘要 `ci_default_fetch=false`、`api_key_storage=environment_variable_only` |
| 02-6 | 既有 18 schema 与数据资产不回退 | PASS | 仅新增校验字段与治理模块，`data-audit` / `validate-dna` / `validate-research` 全 PASS |
| 02-7 | 既有测试不回归 | PASS | 见 §3 实跑记录 |

## 3. 实跑记录（2026-12-30）

| 检查 | 结果 |
|---|---|
| `scripts/source-operations-report` / `--check` | PASS（sources=29, desk_checked=29, ingested=0, real_external_records=0） |
| `scripts/data-registry-validate` / `data-audit` | PASS |
| `scripts/site-index-build` / `--check` | PASS（items=266, sources=29, real_external_records=0；sources_desk_checked=29, sources_ingested=0） |
| `scripts/validate-repo` | PASS（archives=45 prompts=21 links_checked=807 errors=0 warnings=2 既有 living_status WARN） |
| `scripts/validate-vault` / `validate-archives` / `validate-prompts` / `privacy-audit-repo` / `validate-research` / `validate-dna` | PASS（privacy scanned_files=813, denylist_terms=0） |
| `pytest test_prompt02_source_operations.py + test_site_index.py + test_brand_sync.py` | PASS（21 passed） |

## 4. 诚实边界与待验证

- **未实际接入任何真实外部数据集**：本组建立的是运营状态与接入流程治理体系，未调用任何外部 API、未抓取远程数据，`real_external_dataset_records=0` 如实保留。
- **29 来源均为 `desk_checked`**：仅 `UROOT-DERIVED-RESEARCH` 与 `UROOT-SYNTHETIC` 两条内部自产来源有 `last_verified`（2026-12-29）；其余 27 条 `last_verified: null`，不把桌面核对写成在线核验或许可核实。
- **受阻项**：SHL-OPEN-DATA 与 NARA-CATALOG 需 API Key 与逐数据集许可，CADAL-QIAOPI 需机构登录，属 `BLOCKED BY LICENSE / SOURCE ACCESS`；按优先级与前置条件推进，未经授权不进入 `data/public/`。
- **未推送远端**：本次 commit 仅本地提交，未 push；待用户指示后统一推送。

## 5. 下一步

- Prompt 06：Y-DNA 树 Explorer（`YTreeNode` / `YTreeBranch`，caveat「群体遗传≠个人家系」）。
