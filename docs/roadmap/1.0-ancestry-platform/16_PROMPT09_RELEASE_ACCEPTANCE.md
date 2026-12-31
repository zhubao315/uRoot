---
title: "uRoot 1.0 · Prompt 09 验收报告（祖源服务中心）"
created: 2026-12-30
updated: 2026-12-30
status: acceptance
version: "0.1.0"
tags:
  - roadmap
  - ancestry-platform
  - prompt-09
---

# 16 · Prompt 09 验收报告 · 祖源服务中心（1.0）

> 定位：uRoot 1.0 阶段 C 第 2 组交付的验收记录。状态使用严格枚举 `PASS / FAIL / PARTIAL / NOT IMPLEMENTED / NOT VERIFIED / BLOCKED BY LICENSE / BLOCKED BY SOURCE ACCESS`。
> 验收依据：本仓库真实文件、实跑命令与测试输出。隐私与服务边界依据 `06_PRIVACY_AND_RIGHTS_PLAN.md §2.6`。

## 1. 交付物清单

| 类别 | 文件 | 说明 |
|---|---|---|
| Schema | `schema/ancestry/service-offering.schema.json` | `ServiceOffering`（`^SRV-[A-Z0-9]+$`），1.0 / draft 2020-12；强制 `promise_boundary`「不保证找到祖先」、`no_sensitive_collection=true`、`submission_privacy=default_private_explicit_opt_in_for_public`、`caveat`「服务协助≠已证祖源」与三条概念边界；`pricing_note` 禁止编造价格 |
| Schema | `schema/ancestry/consultation-stage.schema.json` | `ConsultationStage`（`^CST-[A-Z0-9]+$`），1.0 / draft 2020-12；同样强制服务/隐私边界与 `evidence_fragment_note`（引用既有 EvidenceFragment，不合并 schema） |
| 生成器 | `scripts/build_services.py` | 单一确定性数据源：生成 3 服务项目 + 5 咨询阶段 + 1 份 `EvidenceFragment` 服务化契约（契约一对一派生自既有 `schema/data-hub/evidence-fragment.schema.json` 的 required 字段与不变量） |
| 数据 | `data/ancestry/services/SRV-*.yml`（3）、`CST-*.yml`（5）、`evidence-fragment-service-contract.yml`（1）、`data/ancestry/services-index.yml` | 服务项目对齐 `docs/index.html#services` 三张起步卡；咨询阶段为只读流程；全部 `candidate_identity=false`、`lineage_auto_completed=false`、`living_person_excluded=true` |
| 索引 | `scripts/uRoot/data_hub/site_index.py`、`docs/data/research-index.json`、`docs/data/research-stats.json` | 新增 `service_offering`(3) / `consultation_stage`(5) 两个 category；`service_offerings=3`、`consultation_stages=5`、`indexed_items=323`、`real_external_dataset_records=0` |
| 静态页 | `docs/services.html` | 祖源服务中心页：hero 统计 3/5/0/0、服务与三条概念边界、3 服务卡、5 阶段卡、EvidenceFragment 服务化契约与数据权利说明；顶栏 7 项与既有专题页一致 |
| 站点同步 | `docs/index.html#services`、`docs/sitemap.xml`、`docs/library.js`、`apps/family-atlas/src/public-research.ts` | 首页新增「打开祖源服务中心 →」链接（保持 CRLF）；sitemap 增 `/services.html`；两处 `CATEGORY_LABELS` 增 `service_offering: 祖源服务` / `consultation_stage: 咨询流程` |
| 测试 | `scripts/tests/test_prompt09_services.py`、`apps/family-atlas/src/public-research.test.ts` 及 8 个既有计数断言文件 | 新增 7 项后端测试；前端计数 315→323 并补两项分类标签断言；同步 315→323 / 309→317 全部既有断言 |

## 2. 验收矩阵（Prompt 09）

| 编号 | 验收项 | 状态 | 依据 |
|---|---|---|---|
| 09-1 | 新增 `ServiceOffering` / `ConsultationStage` 两个公开实体 Schema | PASS | 均 1.0 / draft 2020-12；未修改既有 18 个 schema |
| 09-2 | 服务承诺不越界（不保证找到祖先） | PASS | `promise_boundary` 常量「不保证找到祖先」；`pricing_note` 禁编造价格/案例/成功率 |
| 09-3 | 不收集身份证件号、住址等敏感信息 | PASS | `no_sensitive_collection` 常量 `true`；`input_note` / `privacy_rule` 明示仅登记材料类型 |
| 09-4 | 用户提交材料默认私有，公开前须显式授权 | PASS | `submission_privacy` 常量 `default_private_explicit_opt_in_for_public`；`never_auto_write_vault=true` |
| 09-5 | `EvidenceFragment` 服务化且不合并 schema | PASS | 契约一对一派生自既有 `required` 与 `ai_confirmed_relationship=false`、`original_text_preserved=true`；通过 `fragment_id` 引用 |
| 09-6 | 三条概念边界 + 服务协助≠已证祖源 | PASS | 每项 `concept_boundaries`（同姓≠同宗 / 同宗说法≠已证血缘 / 史实确凿≠世系已证）+ `caveat`「服务协助≠已证祖源」 |
| 09-7 | 静态页、首页入口、sitemap、分类标签同步 | PASS | `docs/services.html`、`docs/index.html#services`、`docs/sitemap.xml`、`docs/library.js`、`apps/family-atlas/src/public-research.ts` |
| 09-8 | 计数断言与品牌守卫不回归 | PASS | 全仓库旧计数 315/309 清零；`test_brand_sync.py` PASS；前端 51 tests PASS |
| 09-9 | `real_external_dataset_records` 保持诚实为 0 | PASS | `docs/data/research-stats.json` = 0；未接入真实客户/服务数据 |

## 3. 实跑记录（2026-12-30）

| 检查 | 结果 |
|---|---|
| `scripts/build_services.py` | PASS（wrote 3 services, 5 consultation stages, 1 evidence-fragment contract） |
| 11 项校验链（`validate-repo` / `validate-vault` / `validate-archives` / `validate-prompts` / `privacy-audit-repo` / `validate-research` / `validate-dna` / `data-registry-validate` / `data-audit` / `source-operations-report` / `site-index-build --check`） | 全 PASS（items=323, sources=29, real_external_records=0；privacy scanned_files=897 denylist_terms=0；validate-dna evals=12/12） |
| `pytest test_prompt09_services.py` | PASS（7 passed） |
| `pytest` 受影响既有测试（组一：02/04/05/06/07 + 组二：09_studies/09_workflow/site_index/brand_sync） | PASS（25 passed + 24 passed） |
| 前端 `tsc --noEmit` / `tsx --test src/*.test.ts` / `vite build` | PASS（51 passed） |

## 4. 诚实边界与待验证

- **纯静态公开参考**：本组仅交付服务项目与咨询流程的公开参考条目，无在线提交表单、无后端收集、无真实客户记录、无报价与成功承诺；`indexed_items` 由 315 增至 323（+3 服务 +5 阶段），`real_external_dataset_records` 保持 0。
- **证据不合并**：服务流程通过 `fragment_id` 引用既有 `EvidenceFragment`，保留 `artifact_sha256` 与 `page_id`，原文不改写、`ai_confirmed_relationship=false`，不把 AI 输出当作已证事实。
- **隐私边界**：不采集身份证件号、住址等敏感信息；用户提交材料默认私有，公开或再分发须显式授权并遵守来源许可；永不自动写入正式 Obsidian Vault，不凭姓氏或堂号自动合并人物。
- **未验证**：真实服务履约、价格与服务条款由后续实际运营与法务流程确定；真实外部数据集与在线查档仍待 Prompt 10 推进。
- **未推送远端**：本次 commit 仅本地提交，未 push；待用户指示后统一推送。

## 5. 下一步

- Prompt 10：公开研究资料中心升级（真实数据接入 + 运营状态）。
