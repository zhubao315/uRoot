---
title: "uRoot 1.0 · Prompt 08 验收报告（家族树与 Obsidian 融合）"
created: 2026-12-30
updated: 2026-12-30
status: acceptance
version: "0.1.0"
tags:
  - roadmap
  - ancestry-platform
  - prompt-08
---

# 15 · Prompt 08 验收报告 · 家族树与 Obsidian 融合（1.0）

> 定位：uRoot 1.0 阶段 C 第 1 组交付的验收记录。状态使用严格枚举 `PASS / FAIL / PARTIAL / NOT IMPLEMENTED / NOT VERIFIED / BLOCKED BY LICENSE / BLOCKED BY SOURCE ACCESS`。
> 验收依据：本仓库真实文件、实跑命令与测试输出。

## 1. 交付物清单

| 类别 | 文件 | 说明 |
|---|---|---|
| 纯逻辑 | `apps/family-atlas/src/ancestry-catalog.ts` | 从 `PublicIndex` 只读提取 `surname` / `clan` / `jiapu` 三类公开实体，按 `SURN-*` 检索锚点串联为 `AncestryCluster`（姓氏 → 宗族文化标签 → 家谱目录）；提供 `buildAncestryCatalog` / `queryAncestryCatalog` / `findAncestryCluster` / `surnameAnchorOf`；四条保真边界常量 |
| 视图 | `apps/family-atlas/src/ancestry-catalog-view.tsx` | 工作台「姓氏 · 宗族 · 家谱 融合目录」视图：域筛选、关键词检索、同姓只读关联面板、条目详情与「确认加入研究参考」入口；只读、不写 Vault |
| 样式 | `apps/family-atlas/src/modules.css` | 新增 `.ac-boundaries` / `.ac-anchor-note` / `.ac-cluster-grid` / `.ac-cluster-col` 样式，移动端单列适配 |
| 导航接入 | `apps/family-atlas/src/main.tsx` | `View` 与 `views` 新增 `ancestry`（「姓氏与宗族」，`book` 图标），渲染 `AncestryCatalogView`；复用 `confirmPublicReference` 会话参考清单；不动品牌守卫（顶栏/页脚/logo/subtitle） |
| 测试 | `apps/family-atlas/src/ancestry-catalog.test.ts` | 5 项：三类公开域数量（20/10/10）、`SURN-CHEN` → `CLAN-CHEN` → `JIC-CHEN` 只读串联与许/徐分离、锚点提取、域与关键词检索、保真边界 |

## 2. 验收矩阵（Prompt 08）

| 编号 | 验收项 | 状态 | 依据 |
|---|---|---|---|
| 08-1 | `surnames/clans/jiapu` 三类 1.0 公开实体接入工作台 | PASS | `ancestry` 视图展示 20 姓氏 / 10 宗族 / 10 家谱目录（由真实 `research-index.json` 复算） |
| 08-2 | 按 `surname_id` 只读串联，不凭姓氏/堂号自动合并人物或推断血缘 | PASS | `test_surname_anchor_links_surname_to_clan_to_jiapu_as_read_only_clue_not_lineage`；`SURN-XU3`/`SURN-XU2` 分离 |
| 08-3 | 公开资料永不自动写入正式 Obsidian Vault | PASS | `ANCESTRY_FUSION_NOTICE` 与四条边界明示；「确认加入研究参考」仅入会话清单（`confirmPublicReference`），与 `onConfirmReference` 同边界；无 Vault 写入 API 调用 |
| 08-4 | 保真：保留原文地名/姓名，不自动改写 | PASS | `ANCESTRY_BOUNDARIES` 声明「不改写原文地名」；纯只读模块不接触 `vault-import.ts` 解析对象 |
| 08-5 | 三条概念边界 + 文化标签非血缘 + 家谱目录级无谱页影像 | PASS | `ANCESTRY_BOUNDARIES` 四条 + `test_fidelity_boundaries_forbid_auto_writing_vault_and_auto_merging_people` |
| 08-6 | 与既有公开研究查询面板、全局检索、参考清单协同 | PASS | 复用 `PublicIndex` / `CATEGORY_LABELS` / `isSafePublicItem` / `confirmPublicReference` |
| 08-7 | 品牌守卫与既有导航/测试不回归 | PASS | `test_brand_sync.py` PASS；前端 51 tests PASS；主站顶栏/页脚未改 |
| 08-8 | `real_external_dataset_records` 保持诚实为 0 | PASS | `docs/data/research-stats.json` = 0；本组不新增任何外部记录 |

## 3. 实跑记录（2026-12-30）

| 检查 | 结果 |
|---|---|
| 前端 `tsc --noEmit` | PASS |
| 前端 `tsx --test src/*.test.ts` | PASS（51 passed：46 既有 + 5 新增 `ancestry-catalog.test.ts`） |
| 前端 `vite build` | PASS |
| `pytest test_brand_sync.py + test_site_index.py + test_prompt09_studies.py + test_prompt09_workflow.py` | PASS（24 passed） |
| `scripts/site-index-build --check` | PASS（items=315, sources=29, real_external_records=0） |
| `scripts/validate-repo` | PASS（archives=45 prompts=21 links_checked=807 errors=0 warnings=2 既有 living_status WARN） |
| `scripts/privacy-audit-repo` | PASS（scanned_files=881, denylist_terms=0） |
| `scripts/source-operations-report --check` / `validate-vault` / `validate-archives` / `validate-prompts` / `validate-research` / `validate-dna` / `data-registry-validate` / `data-audit` | 全 PASS（validate-dna evals=12/12, scanned_files=971） |

## 4. 诚实边界与待验证

- **只读融合**：本组在工作台内以只读方式串联既有 1.0 公开内容域，不新增、不修改任何公开实体 Schema 或数据文件；`indexed_items` 保持 315，`real_external_dataset_records` 保持 0。
- **不写 Vault**：所有公开条目仅作会话参考候选，永不自动写入正式 Obsidian Vault，不自动改写 Vault 原文地名/姓名，不按姓氏或堂号自动合并家族树人物或生成亲属关系。
- **锚点非血缘**：`SURN-*` 是检索线索锚点，同姓≠同宗；同宗说法≠已证血缘；史实确凿≠世系已证。堂号/郡望为文化标签，家谱目录仅目录级登记、不发布谱页影像。
- **未验证**：公开内容与私人 Vault 的逐案人工核对仍由用户在会话中完成；真实外部数据集接入与在线查档仍待后续组推进。
- **未推送远端**：本次 commit 仅本地提交，未 push；待用户指示后统一推送。

## 5. 下一步

- Prompt 09：祖源服务中心（服务项目 + 咨询流程 + `EvidenceFragment` 服务化）。
