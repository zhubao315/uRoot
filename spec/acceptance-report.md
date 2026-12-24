# 验收报告 · huaren-roots

> **纯虚构说明**：本报告只记录工具与虚构示例的实际验证结果；所有人物、宗族、机构、馆藏、档号与事件均为虚构示例，不对应任何真实个人或机构。

生成时间：2026-12-24（仓库使用环境日期）

## 1. 总体结论

- 仓库校验 `validate-repo`：PASS（0 errors；2 条设计内 advisory warnings：`fixtures/minimal-vault` 与 `fixtures/demo-vault` 中 `living_status: unknown` 的虚构人物会因默认分享导出排除而提示，属预期行为，不视为错误）
- 提示词校验：21 个编号提示词、21 张复核卡、4 个用户模板，全部通过（`validate-prompts` PASS）。
- demo vault：`validate-vault` PASS，共 61 个实体，覆盖全部 14 类实体。
- GEDCOM 导出：7.0.18 与 5.5.1 均校验通过；默认导出 18 人、7 家庭、8 来源，排除在世/未知状态者。
- 隐私审计：`audit_repo` ok，0 条 PII 命中，0 个 fixture 缺合成标记。
- 测试模块：6 个（`scripts/tests/`）。

上游 24 篇 `archives/*.md` 逐字节保留（SHA-256 基线见 `spec/upstream_archives_sha256.txt`）；新增 21 篇均为 `desk_checked`，`last_verified: null`，没有声称逐馆实测。

## 2. 上游审计

| 项目 | 结果 |
|---|---|
| 上游仓库 | `mattprusak/autoresearch-genealogy`（remote `upstream`） |
| 上游 HEAD | `33da6f18e1458fb27d92d2e3ea9c53a14642cb75` |
| 保留上游文件 | LICENSE + 24 篇 `archives/*.md` |
| LICENSE SHA-256 | `3fdc90d2fa46e6412b9e612fb7ada2e1365882570d12747b82a26fb5c1e5af79` |
| 基线 manifest | `spec/upstream_archives_sha256.txt`（2149 字节） |
| 上游指南校验 | 24/24 字节一致，0 错误 |
| 新增指南 | 21/21，`verification_status: desk_checked`，`last_verified: null` |
| 总指南数 | 45/45（`validated_new_guides=0`） |

## 3. 交付清单

| 目录 | 数量 | 说明 |
|---|---|---|
| 顶层文档（README 等 + LICENSE + .gitignore） | 12 | 见 `REQUIRED_TOP` |
| spec 文档 | 8 | 00–07 规格 + acceptance-report + hash 基线 |
| reference 文档 | 13 | 13 篇 |
| workflow 文档 | 10 | 10 个端到端工作流 |
| guide/教程 | 10 | 初学者 6 篇 + 无 Obsidian + 3 个虚构教程 |
| checklist | 7 | 7 个 |
| example | 4 | 三个虚构案例 + README |
| prompt | 21 | 编号提示词 00–20 |
| review 卡 | 21 | 与每个提示词 1 张 |
| user 模板 | 4 | copy-ready |
| 新增档案指南 | 21 | 大陆 6、港澳台 3、海外总论 + 11 分国 |
| 测试模块 | 6 | 见下节 |
| golden 输出 | 10 | 名称候选/历法/地名/OCR 清单/GEDCOM 7.0.18/5.5.1/库校验 |
| 品牌资产 | 4 | `assets/brand/`（README、palette.yaml、logo.svg、brand.md） |

## 4. 校验器结果

| 检查 | 结果 | 详情 |
|---|---|---|
| `validate-repo` | PASS | 顶层文档、模板、16 个 spec、13 reference、10 workflow、10 guide、7 checklist、4 example、12 script、2 CI、5 fixture 资产、≥5 测试模块、链接检查 |
| `validate-archives` | PASS | upstream=24, new=21, total=45, verified_new=0 |
| `validate-prompts` | PASS | numbered_prompts=21, review_cards=21, user_templates=4 |
| `validate-vault`（demo-vault） | PASS | 61 实体；person=21, family=7, clan=2, surname=2, jiapu=2, place=5, source=8, document=2, transcription=2, migration=3, event=2, archive_request=1, interview=1, hypothesis=3 |
| `validate-vault`（minimal-vault） | PASS | person=1, family=1, source=1 |
| `privacy-audit-repo` | PASS | scanned=284, pii_findings=0, fixture_missing_marker=0 |
| GEDCOM 7.0.18（demo） | PASS | 18 人、7 家庭、8 来源；606 行；`SCHMA` 含 `_HRPL/_HRRL/_HRPT`；`PEDI BIRTH` 与 `PEDI OTHER`（jisi）并存 |
| GEDCOM 5.5.1（demo） | PASS | 18 人、7 家庭、8 来源；534 行；`CHAR UTF-8`；CRLF；无 `SCHMA` |
| 默认导出排除 | 通过 | 排除 P000011（在世）、P000020（在世）、P000021（living_status: unknown） |

## 5. GEDCOM 与非亲生关系

- 中文主名：`1 NAME /陈/永福`，另有 `2 TYPE BIRTH`、`2 GIVN`/`2 SURN`；原繁体原文另起 `1 NAME 陳永福` 与 `2 TYPE OTHER` + `PHRASE raw_form`。
- `jisi`（如 P000004 在 FAM000001）导出为 `2 PEDI OTHER`、`3 PHRASE jisi, ritual heir (嗣子)`、`2 _HRRL jisi` 与说明 NOTE；生父家庭中为 `2 PEDI BIRTH`。
- `adopted`（如 P000018 在 FAM000006）导出为 `2 PEDI ADOPTED` 与 NOTE，无 `_HRRL`。
- 5.5.1 使用兼容写法（`PEDI birth`/`PEDI adopted` 风格）；7.0.18 使用 GEDCOM 7.0 大写值。

## 6. 测试

- `test_calendar_names_places.py`
- `test_gedcom.py`
- `test_ocr.py`
- `test_privacy.py`
- `test_repo_archives_prompts.py`
- `test_vault.py`

覆盖：vault 校验（demo/minimal 与非法 ID 负例）、历法/姓名/地名模块、`name_match` 永不自动合并、`resolve_place` 保守子串线索、GEDCOM 7.0.18/5.5.1 与排除规则、OCR mock 管线（lead 草稿、`[?]` 标记）、隐私审计与 PII 构造字符串、archive/prompt/repo 校验器。

## 7. 隐私与合成标记

- PII 规则命中：0（扫描 0 条）
- fixture 缺合成标记：0 个
- fixture meta 错误：0 个
- 被排除（默认 GEDCOM）：P000011, P000020, P000021

## 8. 架构

- 母版：Markdown + YAML frontmatter（`schema/huaren-frontmatter.schema.json`）；Obsidian 只是编辑器/查看器，不改变母版。
- 包 `scripts/huaren/`：vault、日期、姓名、地名、GEDCOM、OCR、隐私、提示词、档案与仓库校验模块；入口脚本在 `scripts/`。
- 证据三级 `strong_signal` / `moderate_signal` / `speculative`；状态六级 `lead` → `transcribed` → `reviewed` → `corroborated` → `verified`，另有 `rejected`。
- 14 类实体、稳定 ID（`P000001`、`FAM000001`、`CLAN0001`、`JIAPU0001`、`PLACE0001`、`SRC0001`、`DOC0001`、`TRN0001`、`MIG0001`、`EVT0001`、`SUR0001`、`REQ0001`、`INT0001`、`HYP0001`）。
- 关系不默认亲生：子女关系类型含 `biological`、`adopted`、`step`、`foster`、`jisi`、`lineage_designated`、`unknown`；非亲生类型必须写 `note`。
- 日期保存 `raw` + `calendar` + `precision` + 可选 `gregorian`；缺失不补。

## 9. 已知风险与验证限制

1. **外部档案站点不可达**：测试环境 DNS/防火墙/403/超时导致部分官网不可达（如 `jiapu.library.sh.cn` HTTP 412、`nlc.gov.cn` DNS 失败）。因此新增 21 篇指南的核验状态为 `desk_checked` / `last_verified: null`，费用、账号、复制许可、开放年份与馆藏未经逐馆实测。
2. **新增指南未逐馆验证**：`verified_new_guides=0`；使用任何馆藏号、费用、账号规则时以机构最新公开说明或人工答复为准。
3. **网络/AI 输出不是来源**：`name_match` 永不自动合并；AI 输出只能以 `speculative`/`lead` 处理并人工复核。
4. **本报告验证的是虚构示例与工具行为**，不是真实家族结论。

## 10. 复现命令

```bash
scripts/validate-repo
scripts/validate-vault
scripts/validate-archives
scripts/validate-prompts
scripts/privacy-audit-repo
python3 -m pytest -q scripts/tests
scripts/quality-report --out quality-report.md
```

## 附：关键数字

- demo vault 实体总数：{d['demo_vault']['stats']['total_entities']}（person=21, family=7, clan=2, surname=2, jiapu=2, place=5, source=8, document=2, transcription=2, migration=3, event=2, archive_request=1, interview=1, hypothesis=3）
- GEDCOM 7.0.18：{d['gedcom_7.0.18']['lines']} 行，sha256={d['gedcom_7.0.18']['sha256']}
- GEDCOM 5.5.1：{d['gedcom_5.5.1']['lines']} 行，sha256={d['gedcom_5.5.1']['sha256']}
- 测试模块：{len(d['test_modules'])}

