# 05 · 工具、校验与测试 / Tooling and Validation

- 状态：v1.0 已实现
- 相关：[02 数据模型](02_data_model.md)、[spec/acceptance-report.md](acceptance-report.md)、[scripts/](../scripts/validate-repo)

## 运行时与依赖

- **Python 3.11+**（在 Python 3.14.4 上验证）。
- **必需**：PyYAML（frontmatter 与数据表）、标准库。
- **测试**：pytest（在 9.2.0 上验证）。
- **可选**：`lunardate`（仅 1900 年以后的农历精确日换算；源码延迟导入，未安装时给出明确提示）；`tesseract`（`ocr_pipeline --backend tesseract` 时使用；默认 `mock` 后端用于可复现测试与演示）。
- 不依赖 Node.js、Ruby、云服务、数据库或外部 API。所有工具可离线运行。

## 架构

```text
scripts/
  validate-repo / validate-vault / validate-archives / validate-prompts / privacy-audit-repo
  calendar_convert / name_match / place_resolve
  ocr_pipeline / gedcom_export / gedcom_validate / quality-report
  uRoot/
    constants.py   路径、ID 模式、枚举、实体目录
    frontmatter.py YAML frontmatter 读取与日期类型
    vault.py       库加载与 validate-vault 规则
    dates.py       年号/民国/干支/农历换算
    names.py       中文姓名与方言罗马字候选比较（永不自动合并）
    places.py      历史地名线索检索（保守、仅提示）
    archives.py    24 篇哈希 + 21 篇新指南结构与 URL 校验
    prompts.py     21 提示词 / 21 复核卡 / 4 模板校验
    privacy.py     PII 规则、denylist、fixtures 合成标记检查
    gedcom.py      GEDCOM 7.0.18 与 5.5.1 导出、校验、完整性报告
    ocr.py         先人工复核的 OCR 流程（mock/tesseract）
    repo.py        仓库级校验（文件、链接、许可、模板、CI 等）
    quality.py     发布质量报告
    cli.py         命令行实现
  tests/           pytest 测试模块
```

每个 `scripts/<name>` 是可执行入口（shebang + `chmod +x`），把参数转交 `scripts/uRoot/cli.py`。包内模块从 `.constants` 导入 `ROOT`，`__init__` 仅导出 `__version__` 与 `SCHEMA_VERSION`。

## 命令参考

### 校验

| 命令 | 作用 | 关键规则 |
|---|---|---|
| `scripts/validate-repo [--json] [--no-links] [--no-privacy]` | 仓库级总校验 | 必需文件、LICENSE 哈希、模板、档案（原有 24 篇 + 新增 21 篇）、提示词、fixtures、JSON Schema、YAML 数据、脚本可执行性、≥5 个测试模块、CI 引用、演示库 14 类实体、相对链接、隐私审计 |
| `scripts/validate-vault [vault...] [--json]` | 研究库校验，默认 `fixtures/minimal-vault` 与 `fixtures/demo-vault` | frontmatter 必填键、ID 与文件名、实体引用、家庭互反、非亲生关系说明、日期结构、姓名罗马字字段、隐私级别、附件路径、合成库规则 |
| `scripts/validate-archives [--root] [--json]` | 档案校验 | 原有 24 篇路径、21 篇路径、19 个二级标题、frontmatter、域名在正文出现、URL、≥1800 字符、`verified` 需 `last_verified` |
| `scripts/validate-prompts [--root] [--json]` | 提示词、复核卡与模板校验 | 见 [04 规格](04_prompts_and_workflows.md) |
| `scripts/privacy-audit-repo [--format text\|json] [--denylist FILE] [--no-fixtures]` | PII 与合成标记审计 | 见 [06 规格](06_privacy_safety_and_ethics.md) |

退出码：`0` 通过；`1` 校验失败；参数/输入错误时 `2`（子命令另有说明）。

### 辅助工具

```bash
scripts/calendar_convert --raw "光緒二十三年"
scripts/calendar_convert --era 光緒 --era-year 23
scripts/calendar_convert --republic-year 20
scripts/calendar_convert --ganzhi 丁酉 --near 1897
scripts/calendar_convert --lunar-year 1897 --lunar-month 8 --lunar-day 15   # 精确日需可选 lunardate（1900+）
scripts/calendar_convert --gregorian 1897-09-11

scripts/name_match --a "陳永福" --b "陈永福"
scripts/name_match --a "Tan Eng Hock" --b "Chen Yongfu"
scripts/name_match --vault fixtures/demo-vault --person-a P000009 --person-b P000017

scripts/place_resolve "福建泉州府同安縣樟溪鄉"
```

- `calendar_convert` 保留原文、历法、精度与 `warnings/notes`；无法确定时返回候选/说明而不是猜测。年号表在 `data/calendar/era-years.yml`；农历日精确换算仅在安装 `lunardate` 且年份 ≥1900 时尝试。
- `name_match` 输出 `candidate_level`（`strong_candidate` / `moderate_candidate` / `weak_candidate` / `none`）、理由与证据字段，并始终返回 `auto_merge_allowed: false`、`can_merge_people: false`；仅罗马字匹配最多 `moderate_candidate`。
- `place_resolve` 仅从 `data/places/historical-places.yml` 与内置保守规则给线索；不编造坐标或唯一祖籍村。

### 族谱 OCR（先人工复核）

```bash
scripts/ocr_pipeline --input fixtures/ocr/sample_pages.json \
  --output /tmp/uRoot-ocr-out --backend mock --synthetic \
  --document-id DOC0001 --start-id TRN0001
```

- 输入：JSON 页清单（顶层 `engine`、`engine_version`、`pages`；每页 `page`、可选 `image`，以及 `tokens`（每项 `text`、`confidence`）或整页 `text`）。`mock` 后端按给定置信度处理；`tesseract` 后端把输入当作图像目录，对每张图运行外部 Tesseract（`--tesseract-lang`，默认 `chi_tra+eng`，可用时）。
- 输出目录：`raw/`（原始 OCR）、`marked/`（低置信度 token 后加 `[?]`）、`transcriptions/`（每页 Markdown 草稿）与 `manifest.json`（输入与各页 SHA-256、低置信度 token、状态）。草稿 frontmatter `entity_type: transcription`、`status: lead`、`evidence_tier: speculative`、`ocr_generated: true`、`reviewed_by: null`、`uncertainty_markers`（低置信度 token 对应的 `[?]` 标记会列出）；原件/原始 OCR 与草稿分离保存；不修改输入文件；重复运行会覆盖同一输出目录中的派生文件，建议每次用新目录或另存人工复核稿；不自动升级、不自动写入主库。
- 低于阈值（`--threshold`，默认 0.8）的 token 后加 `[?]` 并记录；只生成 `lead`，人工对照原图后才能进入 `transcribed`/`reviewed`。

### GEDCOM 导出与校验

```bash
scripts/gedcom_export fixtures/demo-vault --version 7.0.18 -o /tmp/demo-7.ged
scripts/gedcom_export fixtures/demo-vault --version 5.5.1 -o /tmp/demo-5.ged
scripts/gedcom_export fixtures/demo-vault --version 7.0.18 --include-living -o /tmp/demo-private.ged
scripts/gedcom_validate /tmp/demo-7.ged --completeness-vault fixtures/demo-vault
```

- 支持版本：`7.0.18`（默认）、`5.5.1`；输出 UTF-8。
- 中文主名写成 `/中文姓/名` 并附 `GIVN`/`SURN`；罗马字变体保留完整文本，不臆造姓氏边界；原始日期/地名与说明写入 NOTE。
- 非亲生关系按 `relation_type` 使用对应 `PEDI`（`step`/`jisi`/`lineage_designated`/`unknown` 为 `PEDI OTHER` 并写 `PHRASE`）；`step`/`jisi`/`lineage_designated`/`unknown` 同时带自定义 `_HRRL` 与 NOTE；`adopted`/`foster` 用 `PEDI ADOPTED`/`PEDI FOSTER` 且不带 `_HRRL`；不得写成 `birth`。
- 默认排除 `living_status` 非 `deceased` 或 `privacy.living` 非 `false` 的人物；`--include-living` 仅用于明确授权的本地私有副本。孤立/悬空家庭引用会被处理并报告，不静默生成假亲属。
- `gedcom_export` 输出 JSON 报告（导出信息、验证结果、完整性）；`gedcom_validate` 可独立校验结构与完整性。
- 完整性检查报告缺失的日期、地点、来源、父母等，仅作提示，**绝不补造**。

### 质量报告

```bash
scripts/quality-report --out quality-report.md
```

汇总 `validate-repo`、`validate-archives`、`validate-prompts`、`validate-vault`（两个 fixture 库）、GEDCOM 两版本导出/校验、隐私审计、演示库实体计数、工具链版本与剩余错误/警告。任一必需项失败则总体为 FAIL（退出码非 0）。

## 测试策略

`scripts/tests/` 下至少 5 个 pytest 模块：

- `test_vault.py`：demo/minimal 库通过；负例（坏 ID、悬空来源、非亲生关系缺说明、隐私违规、坏日期、罗马字变体缺字段、家庭互反失败）失败。
- `test_calendar_names_places.py`：年号/民国/干支/农历边界、精度保留、`name_match` 永不合并且仅罗马字不高于 `moderate_candidate`、地名线索不越界。
- `test_gedcom.py`：7.0.18 与 5.5.1 导出、校验、排除在世/未知者、`--include-living`、非亲生关系标记、中文姓名、完整性报告。
- `test_ocr_privacy_archives_prompts.py`（或多个文件）：OCR 草稿/低置信度 `[?]`/不覆盖；隐私 PII 规则（测试字符串用拼接构造，避免测试文件本身被审计拦截）；原有 24 篇与新增 21 篇指南；提示词/复核卡/模板规则。

测试只在临时目录写文件；每个测试模块自包含；fixtures 中的 PII 测试不写入真实值。

## CI

- `.github/workflows/validate.yml`：每次 push 与 pull request 运行 `validate-repo`、`validate-vault`、`validate-archives`、`validate-prompts`、`privacy-audit-repo` 与 pytest（Python 3.12/3.13 或 3.14 矩阵；安装 PyYAML、pytest；可选安装 lunardate 不阻断）。
- `.github/workflows/release.yml`：标签/手动触发；运行测试与校验，执行 `scripts/quality-report` 生成报告，并作为 release 资产附加（含校验和）。

## 失败处理原则

- 校验失败先修数据/实现，不删规则、不降低标准；如规则本身有缺陷，修改规则、规格与测试并在 PR 说明。
- 不把“未安装可选依赖”伪装成通过：相关换算返回不可用说明并保留原历法字段。
- 不把网络可达性测试当作档案核验；两者分别记录。
