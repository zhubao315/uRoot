---
title: "uRoot 1.0 · Prompt 12 验收报告（数据质量、安全与生产验收）"
created: 2026-12-31
updated: 2026-12-31
status: acceptance
version: "0.1.0"
tags:
  - roadmap
  - ancestry-platform
  - prompt-12
---

# 19 · Prompt 12 验收报告 · 数据质量、安全与生产验收（1.0）

> 定位：uRoot 1.0 路线图 13 组 Prompt（00–12）的收尾验收报告。状态使用严格枚举 `PASS / FAIL / PARTIAL / NOT IMPLEMENTED / NOT VERIFIED / BLOCKED BY LICENSE / BLOCKED BY SOURCE ACCESS`。
> 验收依据：本仓库真实文件、实跑命令与测试输出。范围依据 `07_IMPLEMENTATION_PHASES.md` 阶段 E「验收矩阵 + 测试 + CI」与 `08_ACCEPTANCE_MATRIX.md`。

## 1. 交付物清单

| 类别 | 文件 | 说明 |
|---|---|---|
| 质量与安全门禁 | `scripts/uRoot/data_hub/quality_gate.py` | 从真实 1.0 资产确定性复算质量门禁：13 个 ancestry schema（draft 2020-12 / title 标记 1.0）、117 个公开实体（10 类）必填字段、三条概念边界、唯一 `entity_id`、逐类型安全守卫、引用完整性、诚实统计（`indexed_items=323` / `real_external_dataset_records=0`）与 14 项 CI 完整性；不伪造在线接入、盲评、性能或真机成绩 |
| 校验入口 | `scripts/quality-gate`（含 `--check`） | 生成并幂等校验 `docs/data/quality-gate.json`；加入 `.github/workflows/validate.yml` 成为第 14 项 CI 校验 |
| 门禁报告 | `docs/data/quality-gate.json` | `uRoot/quality-gate/1.0`：`status=PASS`、`errors=[]`、`boundary_prefixes`、`ci_steps`（14）、`not_verified`（4 项如实标注）、`honesty_notes` |
| 验收矩阵更新 | `docs/roadmap/1.0-ancestry-platform/08_ACCEPTANCE_MATRIX.md` | 全量验收矩阵（Prompt 01–12）由预置「待实现」更新为 2026-12-31 实跑状态与依据；既有基线更新为 1.0 最终（14 项 CI、`items=323`、前端 51 tests）；§4 诚实边界同步 |
| 测试 | `scripts/tests/test_prompt12_quality_gate.py` | 8 项：报告一致与幂等、13 schema 合规与 18 个既有 schema 未改、117 实体与唯一 ID、三条概念边界（91 实体）、逐类型安全守卫、引用完整性、诚实统计与 14 项 CI、验收矩阵 1.0 状态收口 |

## 2. 验收矩阵（Prompt 12）

| 编号 | 验收项 | 状态 | 依据 |
|---|---|---|---|
| 12-1 | 1.0 公开数据质量门禁（schema / 实体 / 字段） | PASS | 13 个 ancestry schema 全为 draft 2020-12 且 title 含 `(1.0)`；117 个实体按各 schema `required` 校验必填字段，唯一 `entity_id`，`verification_status=desk_checked`、`lineage_auto_completed=false` |
| 12-2 | 三条概念边界全覆盖 | PASS | 8 个在 schema 中要求 `concept_boundaries` 的类型共 91 个实体（SurnameProfile 20 / ClanRecord 10 / JiapuCatalog 10 / JiapuEdition 10 / MigrationEvent 10 / HistoricalPlace 23 / ServiceOffering 3 / ConsultationStage 5）全部含三条边界前缀；其余类型以各自 `caveat` 守卫 |
| 12-3 | 安全与隐私守卫逐类型生效 | PASS | YTreeNode 无 `defining_markers`、`metadata_only`；MigrationEvent 无船名/出发港/同行人；HistoricalPlace `coordinates=null`；JiapuEdition `image_publication_allowed=false`、JiapuVolume `digitized_url=null`、`catalog_ref=待核`；Service 不保证找到祖先/不收敏感信息/默认私有；禁用键（身份证号、住址、电话、个人 DNA、评分、评论）零出现 |
| 12-4 | 公开实体引用完整性 | PASS | 117 个实体逐项校验 `surname_id` / `clan_id` / `catalog_id` / `edition_id` 均指向真实锚点（20 姓氏 / 10 宗族 / 10 目录 / 10 版本），无悬挂引用 |
| 12-5 | 诚实统计与 CI 链完整 | PASS | `indexed_items=323`、`real_external_dataset_records=0`；`.github/workflows/validate.yml` 含全部 14 项校验；`not_verified` 4 项如实列出，不写成 PASS |
| 12-6 | 验收矩阵更新为 1.0 实际状态 | PASS | `08_ACCEPTANCE_MATRIX.md` 组 01–12 行全部收口（15 行中 14 行 PASS、1 行为诚实 `NOT IMPLEMENTED` 的真实记录接入）；0.1.0 旧基线（`items=226`、`163 passed`）已移除 |
| 12-7 | 1.0 全链不回归 | PASS | 14 项校验全 PASS（`quality-gate --check`、`site-index-build --check` items=323、`seo-build --check`、`data-center-readiness --check`、`source-operations-report --check`、privacy 0、validate-dna 12/12、validate-repo links 807/0）；前端 `tsc --noEmit` + 51 tests + `vite build` PASS |
| 12-8 | 未伪造外部接入/线上指标 | PASS | 未调用任何外部 API；`real_external_dataset_records=0`；未宣称搜索引擎收录、Rich Results、性能压测、真机回归、在线查档或客户服务记录；未 push 远端 |

## 3. 1.0 全量交付总览（Prompt 00–12）

| 组 | 内容 | 提交（本地，未 push） | 状态 |
|---|---|---|---|
| 00 | 全仓库内容资产与产品架构审计（9 份基线文档） | `cd060c1` | PASS |
| 01 | 内容门户与首页信息架构重构（六大导航） | `9c1c1f7` | PASS |
| — | CHANGELOG（Prompt 00–01） | `29164e7` | PASS |
| 03 | 中国姓氏百科：`SurnameProfile`/`SurnameOriginClaim`，20 `SURN-*` + 60 claim | `286c4ed` | PASS |
| 04 | 宗族支派：`ClanRecord`/`ClanBranch`，10 `CLAN-*` + 10 支派 | `2467be1` | PASS |
| 05 | 家谱目录：`JiapuCatalog`/`Edition`/`Volume`，10 `JIC-*`+10 `JIE-*`+10 `JIV-*` | `0187f40` | PASS |
| 02 | 来源运营治理：29 来源运营状态枚举 + 接入治理 | `68e3251` | PASS（真实记录接入按设计 `NOT IMPLEMENTED`，统计诚实为 0） |
| 06 | Y-DNA 树 Explorer：`YTreeNode`/`YTreeBranch`，16 节点 + 16 分支 | `0c43aa1` | PASS |
| 07 | 迁徙与历史地名：`MigrationEvent`/`HistoricalPlace`，10 线索 + 23 地名 | `766189a` | PASS |
| 08 | 工作台只读融合：按 `SURN-*` 锚点串联姓氏/宗族/家谱，不写 Vault、不合并人物 | `9db2956` | PASS |
| 09 | 祖源服务中心：`ServiceOffering`/`ConsultationStage`，3 服务 + 5 阶段 + EvidenceFragment 服务化契约 | `a52869c` | PASS |
| 10 | 资料中心升级：逐来源就绪度门禁 + 6 步合规接入清单 + 运营视图 | `e071c0b` | PASS（无真实接入） |
| 11 | SEO 与内容发现：JSON-LD、确定性 sitemap/robots、`?q=` 深链与真实建议词 | `5d852a2` | PASS |
| 12 | 数据质量、安全与生产验收：质量门禁 + 验收矩阵收口 + CI 第 14 项 | 本组提交 | PASS |

**1.0 累计资产**：13 个 ancestry schema（draft 2020-12 / 1.0）、117 个公开实体（10 类）、`indexed_items=323`、`real_external_dataset_records=0`、14 项 CI 校验、前端 51 tests。

## 4. 实跑记录（2026-12-31）

| 检查 | 结果 |
|---|---|
| `scripts/quality-gate` + `--check` | PASS（`schemas=13, entities=117, boundaries=91, guards=117, ci=14, items=323, real_external_records=0`，幂等 `written=0`） |
| 14 项校验链（validate-repo / validate-vault / validate-archives / validate-prompts / privacy-audit-repo / validate-research / validate-dna / data-registry-validate / data-audit / source-operations-report / data-center-readiness / site-index-build / seo-build / quality-gate） | 全 PASS（validate-repo `archives=45 prompts=21 links_checked=815 errors=0`；privacy `scanned_files=911 skipped_preserved=24 denylist_terms=0`；validate-dna `evals=12/12`；source-operations `desk_checked=29 ingested=0`；data-center-readiness `keyless_candidates=5 ingested_sources=0`；site-index `items=323`；seo `pages=9 sitemap_urls=16 suggestions=12`） |
| `pytest test_prompt12_quality_gate.py` | PASS（8 passed） |
| `pytest test_brand_sync.py + test_prompt11_seo.py + test_prompt10_data_center.py + test_site_index.py` | PASS（30 passed） |
| 前端 `tsc --noEmit` / `tsx --test src/*.test.ts` / `vite build` | PASS（51 passed；vite build 成功） |
| 全量 `pytest -q scripts/tests` | 本机 Windows 沙箱受 safe-delete/超时干扰未完整跑完；已由 GitHub Actions `validate` 在 CI 实跑：首轮 1 failed / 222 passed，暴露 `test_prompt09_entity_search.py` 中 `同安縣` 旧断言（Prompt 07 新增 `HPL-TONGAN` 后应为 2），修正后 **223 passed** |

## 5. 诚实边界与未验证项

- **不编造真实接入**：`real_external_dataset_records` 如实为 0；Prompt 10 的「就绪度门禁 + 合规清单」只描述接入前置条件，不代表任何来源已接入或已 `rights_verified`。
- **门禁只覆盖离线资产**：`quality-gate.json` 的 PASS 仅表示离线 schema、数据质量、安全守卫与 CI 口径达标，不代表线上 SEO 收录、Rich Results 展示、性能压测、真机回归、外部在线查档或真实客户服务记录。
- **未验证项（`not_verified`，4 项）**：真实外部在线数据集接入与 `rights_verified`；真实搜索引擎收录与 Rich Results 展示；大规模性能压测与真机回归；外部在线查档、专家盲评与真实客户服务记录。
- **既有 18 个 schema 未修改**：本次仅新增 `schema/ancestry/` 13 个 schema，未改 `schema/data-hub`、`schema/dna`、`schema/research` 与顶层 `uRoot-frontmatter.schema.json`。
- **公开/私人彻底分离**：不自动写 Vault、不凭姓氏或堂号合并人物、不发布未核权谱页影像、不镜像 ISOGG 定义标记、不含个人 DNA 结果。

## 6. 发布与推送状态

- 1.0 本地提交链（15 个提交：`8eda7be` 基线 → `cd060c1` → … → `39cbccb` → `1d3e603`）已通过 GitHub Git Data REST API 重放到远端 `main`（`ef503e3a08`，最终文件树 1004 个 blob 与本地 `1d3e603` 逐一校验一致），并创建 tag `v1.0.0`。
- 推送触发 `validate`、`release`、`Deploy Pages` 与 `uRoot Workbench CI`：首轮 `validate` / `release` 因全量 pytest 中 1 项旧断言失败（`同安縣` 1 vs 2）；修正后重新运行并通过，Release `v1.0.0` 与 GitHub Pages 已发布。
- CI 校验链 14 项；`08_ACCEPTANCE_MATRIX.md` 已作为 1.0 验收基线收口。
- 后续建议：待具备授权后按 Prompt 10 的 6 步合规清单逐来源推进真实数据接入，并同步更新 `real_external_dataset_records` 与 `08_ACCEPTANCE_MATRIX.md`。
