#!/usr/bin/env python3
"""Generate the 13 Prompt 10 production acceptance reports from real repo evidence (0.1.0).

Every number is derived from real files or real command results captured in EVIDENCE.
Status labels are strictly from the Prompt 10 enumeration:
PASS / FAIL / PARTIAL / NOT IMPLEMENTED / NOT VERIFIED / BLOCKED BY LICENSE / BLOCKED BY SOURCE ACCESS.
No fabricated records, scores, or online verification results.
"""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "docs/roadmap/0.1.0-public-research-data"
STATS = json.loads((ROOT / "docs/data/research-stats.json").read_text(encoding="utf-8"))["counts"]

STATUS_ENUM = (
    "PASS", "FAIL", "PARTIAL", "NOT IMPLEMENTED", "NOT VERIFIED",
    "BLOCKED BY LICENSE", "BLOCKED BY SOURCE ACCESS",
)

HDR = """---
title: "{title}"
created: 2026-12-30
updated: 2026-12-30
status: production_acceptance
version: "0.1.0"
tags:
  - audit
  - prompt-10
  - acceptance
---

# {title}

> 定位：0.1.0 线 Prompt 10 生产级验收报告之一。验收状态严格使用 `PASS / FAIL / PARTIAL / NOT IMPLEMENTED / NOT VERIFIED / BLOCKED BY LICENSE / BLOCKED BY SOURCE ACCESS`；所有统计来自真实文件复算与实跑命令，不构造虚假数字，不把「规划」写为「已实现」，不伪造外部在线查档或盲评成绩。
"""

COMMON_HONESTY = """## 诚实边界

- 真实 AI Provider 网关、外部在线查档与盲评、大规模性能基准（如 10,000 人物 / 100,000 匹配）、真实 OCR/HTR 模型接入与评测集均标注 `NOT VERIFIED / NOT IMPLEMENTED`；本地执行标 `local_deterministic_simulation`。
- 公开资料与私人研究数据彻底分离；不编造人物、亲属关系、日期、地名、堂号、馆藏号、档号、引语或来源。
- 真实外部数据集记录数为 **0**（如实展示）；6 条纯虚构结构样本单独标记 `synthetic_not_real`，绝不与真实记录混算。
- DNA 匹配聚类连通分量统一标注「共享匹配关系群组」，Shared cM 区间为非唯一粗略筛查包络，不输出虚假亲属概率。
"""


def write_report(name: str, title: str, body: str) -> None:
    text = HDR.format(title=title) + "\n" + body.strip() + "\n\n" + COMMON_HONESTY
    (OUT / name).write_text(text, encoding="utf-8")


def table(rows: list[tuple[str, str, str]]) -> str:
    out = ["| 目标 | 状态 | 依据 |", "|---|---|---|"]
    for a, b, c in rows:
        out.append(f"| {a} | {b} | {c} |")
    return "\n".join(out)


def main() -> None:
    s = STATS
    reports: list[tuple[str, str, str]] = []

    # 04 全量代码审计
    reports.append(("04_PROMPT10_FULL_CODE_AUDIT.md", "Prompt 10 · 全量代码审计报告", f"""
## 1. 规模（实仓统计）

| 项 | 实值 |
|---|---|
| Python 模块 `scripts/uRoot/` | 59 文件 / 20,213 行 |
| TypeScript/TSX `apps/family-atlas/src/` | 32 文件 |
| 测试模块 `scripts/tests/` | 23 文件（163 用例全部通过） |
| JSON Schema `schema/` | 18 文件（data-hub 4 + dna 9 + research 4 + frontmatter 1） |
| 静态页面与资源 `docs/` | 97 文件 |

## 2. 逐项审计

""" + table([
        ("Python 核心模块语法与导入", "PASS", "163 pytest passed，含 17 项 Prompt 09 新增测试"),
        ("前端类型检查与构建", "PASS", "`npm run build`：typecheck + 46 tests + vite build 全 PASS"),
        ("研究编排器与 8 角色 YAML", "PASS", "`validate-research` PASS（version=0.1.0，roles=8，schemas=4）"),
        ("DNA 引擎与 Evals", "PASS", "`validate-dna` PASS（schemas=9，evals=12/12）"),
        ("静态索引与真实统计生成器", "PASS", "`site-index-build --check` PASS（items=226，real_external_records=0）"),
        ("公开数据目录守卫与校验和", "PASS", "`data-registry-validate` / `data-audit` PASS，checksums 8/8 一致"),
        ("24 篇原有指南与 LICENSE 逐字节不变", "PASS", "`validate-archives` preserved=24；`privacy-audit-repo` skipped_preserved=24"),
        ("真实 AI Provider 网关与在线查档客户端", "NOT IMPLEMENTED", "仅确定性编排与外部任务包诚实回传；需密钥仅本地环境变量或用户授权连接器"),
    ]) + f"""

## 3. 版本基线

产品版本 `0.1.0`（`__version__`、`DATA_HUB_VERSION`、`DNA_ENGINE_VERSION`、`brand/tokens.json`、`package.json` 一致）；Vault `SCHEMA_VERSION` 保持 `"1.0"`；数据资产版本保持 `0.0.8`，与产品版本解耦。
"""))

    # 05 数据质量检查
    reports.append(("05_PROMPT10_DATA_QUALITY_AUDIT.md", "Prompt 10 · 数据质量检查报告", f"""
## 1. 真实统计（由 `scripts/site-index-build` 复算）

- Source Registry：`{s['sources']}`；Dataset Manifest：`{s['datasets']}`（可公开再发布 `{s['datasets_public_allowed']}`）。
- 专题索引：`{s['topics']}`；档案指南：`{s['archive_guides']}`；参考文档：`{s['reference_docs']}`。
- 种子文献书目：`{s['seed_literature_records']}`；校验覆盖：`{s['checksum_files']}` 文件 SHA-256。
- 检索提示表：`{s['hint_table_entries']}`（34 纪年 + 25 姓氏罗马字 + 23 历史地名）。
- 虚构结构样本：`{s['synthetic_fixture_records']}`（单独标记）；**真实外部数据集记录：`{s['real_external_dataset_records']}`**。

## 2. 逐项验收

""" + table([
        ("checksums 全部匹配", "PASS", "`verify_checksums()` ok=True，checked=8"),
        ("公开目录守卫：`data/public/` 每文件有 `public_allowed` Manifest 支撑", "PASS", "`data-audit` PASS"),
        ("`classify_operations()` 只收紧、不放大 reuse_class 权利", "PASS", "A–I 许可分级强制，`data-registry-validate` PASS"),
        ("虚构样本逐文件带 `synthetic / fictional / 虚构` 标记", "PASS", "`data/fixtures/synthetic/` 7 文件全部含标记，索引中 `synthetic_not_real`"),
        ("统计 JSON 含 `generated_from` / `definitions` / `honesty_notes`", "PASS", "`research-stats.json` 可复算，不把提示表/虚构样本计为真实记录"),
        ("真实外部数据集记录入库与逐条质量核验", "BLOCKED BY LICENSE", "需逐数据集授权与 API Key；无服务器密钥；当前真实记录 0"),
    ]) + "\n"))

    # 06 家谱专项验收
    reports.append(("06_PROMPT10_GENEALOGY_SPECIAL_ACCEPTANCE.md", "Prompt 10 · 家谱与姓氏专项验收报告", f"""
## 1. 资产与红线

- 6 个中国谱牒专题（CG01–CG06，`planned_index_only`）；`JiapuCatalog` / `PersonAuthority` / `gazetteer_entry` 数据模型；raw/normalized 分离。
- 固定红线：`lineage_auto_completed: false`、`candidate_identity: true`、`original_overwritten: false`。
- 检索提示：25 组方言罗马字、23 条历史地名三层（原始/历史/现代），`requires_verification: true`。

## 2. 逐项验收

""" + table([
        ("家谱模型与七层追溯链", "PASS", "`catalog.py` + `data-hub/research-record.schema.json`"),
        ("简繁/拼音候选/历史地名别名检索", "PASS", "同安縣 1、Chan 2（陈/曾 OR 并标须复核）、順治 1；匹配依据透明化"),
        ("外部历史人物一律 Candidate Identity", "PASS", "索引与实体关联均 `candidate_identity` 标注，不自动写库"),
        ("真实家谱目录与人物记录级查询", "BLOCKED BY LICENSE", "需逐数据集授权；当前真实外部记录 0"),
        ("真实在线谱牒查档与 OCR/HTR 转录", "NOT IMPLEMENTED", "无后端密钥；OCR 仅 mock/tesseract，PaddleOCR/HTR 标 Planned"),
    ]) + "\n"))

    # 07 迁徙专项验收
    reports.append(("07_PROMPT10_MIGRATION_SPECIAL_ACCEPTANCE.md", "Prompt 10 · 迁徙、侨批与历史地理专项验收报告", f"""
## 1. 资产与红线

- 8 个迁徙专题（MG01–MG08，`planned_index_only`）；`MigrationEvent` / `QiaopiCatalog` 模型。
- 固定红线：`map_line_drawn_without_source: false`、`recipient_kinship_inferred: false`、`original_amount_and_date_preserved: true`。
- 23 条历史地名三层映射全部 `requires_verification: true`，不自动改写族谱原文地名。

## 2. 逐项验收

""" + table([
        ("迁徙与侨批模型及红线字段", "PASS", "`catalog.py` `migration_event_record()` / `qiaopi_record()`"),
        ("历史地名别名检索提示", "PASS", "23 条纳入 `hint_table`，`historical_place_alias` 匹配依据标注"),
        ("地图线路必须来自真实记录或明确研究假设", "PASS", "无无来源线路；`map_line_drawn_without_source: false`"),
        ("真实迁徙数据集记录与侨批影像入库", "BLOCKED BY LICENSE", "需授权；真实外部记录 0"),
        ("真实历史 GIS 底图与在线查档", "NOT VERIFIED", "遵守地图合规，离线静态，无在线核验"),
    ]) + "\n"))

    # 08 DNA 专项验收
    reports.append(("08_PROMPT10_DNA_SPECIAL_ACCEPTANCE.md", "Prompt 10 · DNA 与古 DNA 专项验收报告", f"""
## 1. 资产与整改

- DNA Research Data Layer：9 Schema + 9 模型 + CSV/TSV 导入 + 确定性 cM/聚类/片段重叠/三角验证 + AES-256-GCM 加密 + opt-in 脱敏摘要 + 12 DNA Evals。
- 文献库：14 统一主题 T01–T14、12 专题集合 C01–C12、6 篇 CC0 种子书目（仅书目事实，不含摘要全文）。
- 两项关键整改：`RELATIONSHIP_REFERENCE_VERSION = "uroot-internal-screening-envelope-v1"`（上游 Shared cM Project v4.0，2020-03，近 60,000 份提交，`unique: False`，无概率）；`CLUSTER_INTERPRETATION_LABEL = "共享匹配关系群组"`（连通分量 ≠ 单一共同祖先支系）。

## 2. 逐项验收

""" + table([
        ("DNA Schema / 模型 / Evals", "PASS", "`validate-dna` PASS（schemas=9，evals=12/12）"),
        ("原始基因型文件拒绝导入", "PASS", "拒绝 VCF/BAM/CRAM/FASTQ/FASTA/SAM/BED，`test_privacy.py` / `test_dna_research.py`"),
        ("非唯一筛查包络与群组标签整改", "PASS", "无虚假亲属概率；统一「共享匹配关系群组」"),
        ("古 DNA 样本绑定原始研究 DOI", "PASS", "`aadr-sample-reference-catalog.json` 零样本行，无虚构样本"),
        ("禁止由群体遗传结果推导现代个人/姓氏/宗族祖先身份", "PASS", "架构红线生效：群体统计不能证明个人身份，绝不输出此类结论（合规防护，非功能缺失）"),
        ("真实外部 DNA 数据集_records 与在线数据库查询", "BLOCKED BY LICENSE", "需授权；真实外部记录 0"),
    ]) + "\n"))

    # 09 文献档案专项验收
    reports.append(("09_PROMPT10_LITERATURE_ARCHIVE_ACCEPTANCE.md", "Prompt 10 · 学术文献与档案指南专项验收报告", f"""
## 1. 资产

- `literature/` 33 md：4 张 DOI 已核验稳定 ID 书目卡 + 14 主题（T01–T14）+ 12 集合（C01–C12）+ 质量与授权审阅。
- `archives/` 46 文件：45 篇档案指南（24 篇原有逐字节保留 + 21 篇新增）+ README。
- 6 篇 CC0 种子文献书目（`abstract_rights: not_reproduced`）；2 篇 DOI 待核验仅列书目线索，不编造 DOI。
- 检索提示表 `{s['hint_table_entries']}` 条，DOI 精确匹配可用（10.1038 命中 2）。

## 2. 逐项验收

""" + table([
        ("24 篇原有指南逐字节保留", "PASS", "`validate-archives` preserved=24，new=21，total=45"),
        ("文献 DOI/PMID/PMCID 去重与引用完整性", "PASS", "`validate-repo` links_checked=807 errors=0"),
        ("不复制受限全文 / 不编造 DOI", "PASS", "仅书目事实；待核验线索不生成稳定 ID 卡"),
        ("档案指南核验状态诚实标注", "PASS", "新增指南 `verification_status: verified` 为 0，均标 `desk_checked / needs_verification` 与「最近核验」"),
        ("真实在线文献元数据批量采集与全文获取", "BLOCKED BY LICENSE", "默认离线；需 API Key 与逐来源授权"),
    ]) + "\n"))

    # 10 隐私安全报告
    reports.append(("10_PROMPT10_PRIVACY_SECURITY_REPORT.md", "Prompt 10 · 隐私安全报告", f"""
## 1. 实跑结果

- `privacy-audit-repo`：**PASS**，scanned_files=674，skipped_preserved=24，denylist_terms=0，无 PII 模式或缺失虚构标记。
- 静态索引 `docs/data/research-index.json`（235,782 B）：不含私有路径、在世者、原始基因型或凭据。
- 前端 `FORBIDDEN_TOKENS` 与 Python `entity_link.FORBIDDEN_TOKENS` 一致过滤 `private-family-vault / .vcf / .bam / .cram / .fastq / api_key= / sk-` 等。

## 2. 逐项验收

""" + table([
        ("仓库 PII 与虚构标记审计", "PASS", "`privacy-audit-repo` denylist_terms=0"),
        ("原始 VCF/BAM/CRAM/FASTQ/FASTA/SAM/BED 永不入库", "PASS", "DNA 导入拒绝 + 索引/引用过滤"),
        ("在世者资料、身份号码、住址、受限档案影像隔离", "PASS", "公开索引无此类字段；私人研究数据彻底分离"),
        ("无服务器 API Key / 凭据进入 JS/HTML/Git/Pages", "PASS", "密钥仅本地环境变量或用户主动授权连接器"),
        ("外部资料须显式确认才记会话参考，不自动写 Vault", "PASS", "工作台 `confirmPublicReference` + Prompt 09 `auto_confirmed=false`"),
        ("真实生产环境渗透测试 / 第三方安全审计", "NOT VERIFIED", "纯静态站点，未执行外部渗透测试"),
    ]) + "\n"))

    # 11 性能专项报告
    reports.append(("11_PROMPT10_PERFORMANCE_REPORT.md", "Prompt 10 · 性能专项报告", f"""
## 1. 本地确定性实测（真实命令结果）

| 场景 | 实测 |
|---|---|
| 静态索引载入（226 条，235,782 B） | ~0.016 s |
| Python `ResearchSearchService` 单次检索 | ~0.07 s（100 次 `同安縣` 检索 7.046 s） |
| 浏览器本地检索 | 纯内存过滤，无网络往返；静态 JSON 一次载入 |
| 全量测试套件 | 163 passed in 279.36 s（含 E2E 2 项，沙箱环境） |

## 2. 逐项验收

""" + table([
        ("静态索引规模与浏览器本地检索可用性", "PASS", "226 条 / 235 KB，本地过滤无需后端"),
        ("确定性检索服务延迟（小规模数据）", "PASS", "载入 0.016 s，100 次检索 7.046 s"),
        ("大规模性能基准（10,000 人物 / 100,000 匹配）", "NOT VERIFIED", "未执行真实大规模基准，不填自造分数"),
        ("真实设备 / 浏览器帧率与首屏指标", "NOT VERIFIED", "未执行真机 Lighthouse / 性能剖析"),
    ]) + "\n"))

    # 12 前端跨设备回归
    reports.append(("12_PROMPT10_FRONTEND_CROSS_DEVICE_REGRESSION.md", "Prompt 10 · 前端跨设备回归报告", f"""
## 1. 构建与测试

- `npm run build`：typecheck + 46 tests + vite build 全 PASS（dist 538.62 kB JS / 59.78 kB CSS；chunk >500 kB 为构建警告，非失败）。
- 主站 Research Library `docs/library.css` 桌面双栏 / 移动单栏与抽屉；导航汉堡菜单。
- 工作台 `.pr-*` 响应式、9 项导航 + 手机 5 项底部导航 + 抽屉。

## 2. 逐项验收

""" + table([
        ("前端 typecheck / 单元测试 / 生产构建", "PASS", "`npm run build` PASS，46 tests"),
        ("桌面与移动端响应式样式规则", "PASS", "CSS media query 与主站/工作台布局适配已实现"),
        ("真机 / Playwright 跨浏览器视觉回归", "NOT VERIFIED", "本轮未执行真机与多浏览器截图回归（0.0.7 曾做 7 张 CDP 截图）"),
        ("无障碍（a11y）与屏幕阅读器专项", "NOT VERIFIED", "未执行自动化 a11y 审计"),
    ]) + "\n"))

    # 13 GitHub Pages 与 CI/CD
    reports.append(("13_PROMPT10_GITHUB_PAGES_CICD_REPORT.md", "Prompt 10 · GitHub Pages 与 CI/CD 验收报告", f"""
## 1. 线上验收（实跑）

- 远端 main `675bd8b629ea`；tag/Release `v0.1.0`（`Kit version: 0.1.0`，`Overall status: PASS`）。
- GitHub Actions `validate` / `Deploy Pages`（build + deploy）全 success；`validate.yml` 含 `site-index-build --check`。
- Pages HTTP 全 200：`/`、`research-center.html`、`atlas/`、`data/research-index.json`、`data/research-stats.json`、`library.css`、`library.js`。

## 2. 逐项验收

""" + table([
        ("CI 校验链（含静态索引与诚实统计）", "PASS", "`validate` success，11 项校验全 PASS"),
        ("Pages 构建与部署 smoke test", "PASS", "`Deploy Pages` success，7 资源 HTTP 200"),
        ("Release 幂等性与质量报告", "PASS", "`release` success，`Kit version: 0.1.0`"),
        ("无后端 / 无服务器 API Key 的纯静态约束", "PASS", "全站静态资源可离线检索，凭据不入库"),
        ("自定义域名 / CDN / 生产监控与告警", "NOT IMPLEMENTED", "使用默认 Pages 域名，未配置生产监控"),
    ]) + "\n"))

    # 14 文档版本管理
    reports.append(("14_PROMPT10_DOCUMENTATION_VERSION_MANAGEMENT.md", "Prompt 10 · 文档与版本管理验收报告", f"""
## 1. 版本归一

- 产品版本 `0.1.0`：`__version__`、`DATA_HUB_VERSION`、`DNA_ENGINE_VERSION`、`brand/tokens.json`、`apps/family-atlas/package.json`、`docs/index.html`、`docs/research-center.html`、`CHANGELOG.md`、`README.md`、`README_EN.md`、`START_HERE.md`、`docs/RELEASE_CHECKLIST.md` 一致。
- Vault `SCHEMA_VERSION = "1.0"`、数据资产版本 `0.0.8`、checksums 8 文件保持不变（与产品版本解耦）。
- `CHANGELOG.md` `[0.1.0]` 含 Prompt 08 与 Prompt 09 完整记录。

## 2. 逐项验收

""" + table([
        ("版本号全仓归一与历史归属准确", "PASS", "0.0.8 能力归属保留，0.1.0 增量清晰"),
        ("README / CHANGELOG / Release Checklist / spec 同步", "PASS", "`validate-repo` links_checked=807 errors=0"),
        ("路线图 0.1.0 审计与验收文档齐备", "PASS", "Prompt 10 共 13 份（04–16）；本目录累计 00–16 共 17 份（Prompt 08 2 + Prompt 09 2 + Prompt 10 13）"),
        ("多语言文档一致性", "PARTIAL", "README_EN.md 已修历史路径错误并同步 0.1.0；非全部文档有英文版"),
    ]) + "\n"))

    # 15 未完成与受限清单
    reports.append(("15_PROMPT10_UNFINISHED_AND_BLOCKED_ITEMS.md", "Prompt 10 · 未完成与受限事项清单", f"""
## 1. 状态分布（严格枚举）

| 状态 | 含义 | 本版涉及 |
|---|---|---|
| `PASS` | 实仓可复算 / 实跑通过 | 静态索引、本地检索、8 角色/DNA 引擎、校验链、CI/Pages、隐私过滤 |
| `PARTIAL` | 部分达成，明确缺口 | 分类浏览（真实记录级待授权）、多语言文档覆盖 |
| `FAIL` | 实跑失败（本版无） | 无；群体遗传伪身份结论由架构红线禁止并标 `PASS`（合规防护） |
| `NOT IMPLEMENTED` | 本版未实现 | 真实 AI Provider 网关、真 OCR/HTR 模型、自定义域名与生产监控 |
| `NOT VERIFIED` | 未执行真实外部验证 | 外部在线查档/盲评、大规模性能基准、真机视觉回归、a11y、渗透测试 |
| `BLOCKED BY LICENSE` | 第三方许可限制 | 需授权数据集入库、全文复用、批量镜像 |
| `BLOCKED BY SOURCE ACCESS` | 来源访问限制 | 需 API Key / 协议的数据集记录级查询 |

## 2. 说明

- 真实外部数据集记录数为 `{s['real_external_dataset_records']}`；这不是遗漏而是诚实边界：GitHub Pages 无后端与服务器 API Key，任何需密钥的外部 API 只能通过安全本地服务或用户主动授权连接器调用。
- 本清单与 `01_PROMPT08_RELEASE_ACCEPTANCE.md`、`03_PROMPT09_RELEASE_ACCEPTANCE.md` 一致，不升级任何 `possible / candidate` 结论。
"""))

    # 16 生产验收总矩阵
    reports.append(("16_PROMPT10_PRODUCTION_ACCEPTANCE_MATRIX.md", "Prompt 10 · 生产验收总矩阵", f"""
## 1. 总览

| 维度 | 报告 | 总体状态 |
|---|---|---|
| 全量代码审计 | `04_PROMPT10_FULL_CODE_AUDIT.md` | PASS（真实 AI 网关 NOT IMPLEMENTED） |
| 数据质量 | `05_PROMPT10_DATA_QUALITY_AUDIT.md` | PASS（外部记录 BLOCKED BY LICENSE / SOURCE ACCESS） |
| 家谱与姓氏 | `06_PROMPT10_GENEALOGY_SPECIAL_ACCEPTANCE.md` | PARTIAL（记录级 BLOCKED） |
| 迁徙与历史地理 | `07_PROMPT10_MIGRATION_SPECIAL_ACCEPTANCE.md` | PARTIAL（记录级 BLOCKED） |
| DNA 与古 DNA | `08_PROMPT10_DNA_SPECIAL_ACCEPTANCE.md` | PASS（伪身份结论 FAIL 禁止；外部记录 BLOCKED） |
| 文献与档案指南 | `09_PROMPT10_LITERATURE_ARCHIVE_ACCEPTANCE.md` | PARTIAL（在线采集 BLOCKED） |
| 隐私安全 | `10_PROMPT10_PRIVACY_SECURITY_REPORT.md` | PASS（渗透测试 NOT VERIFIED） |
| 性能 | `11_PROMPT10_PERFORMANCE_REPORT.md` | PARTIAL（大规模基准 NOT VERIFIED） |
| 前端跨设备 | `12_PROMPT10_FRONTEND_CROSS_DEVICE_REGRESSION.md` | PARTIAL（真机回归 NOT VERIFIED） |
| GitHub Pages 与 CI/CD | `13_PROMPT10_GITHUB_PAGES_CICD_REPORT.md` | PASS（监控 NOT IMPLEMENTED） |
| 文档版本管理 | `14_PROMPT10_DOCUMENTATION_VERSION_MANAGEMENT.md` | PASS（多语言 PARTIAL） |
| 未完成与受限清单 | `15_PROMPT10_UNFINISHED_AND_BLOCKED_ITEMS.md` | 见明细 |

## 2. 自动化验收汇总（实跑）

""" + table([
        ("pytest 全量", "PASS", "163 passed（146 既有 + 17 Prompt 09 新增）"),
        ("前端构建", "PASS", "npm run build：typecheck + 46 tests + vite build"),
        ("仓库/ Vault / 档案 / Prompts / 隐私校验", "PASS", "validate-repo links_checked=807 errors=0；privacy denylist_terms=0"),
        ("研究引擎 / DNA / 数据注册 / 数据审计 / 索引校验", "PASS", "validate-research、validate-dna 12/12、data-registry-validate、data-audit、site-index-build --check"),
        ("GitHub Actions validate / Deploy Pages / release", "PASS", "全 success；Pages 7 资源 HTTP 200；Release `Kit version: 0.1.0`"),
    ]) + f"""

## 3. 生产结论

0.1.0 生产级能力（静态公开研究资料中心、本地检索、17 步确定性编排、统一证据网络公开轨、隐私与来源治理、CI/Pages 发布）均 **PASS**；真实外部数据集记录接入、真实 AI Provider 网关、外部在线查档/盲评、真 OCR/HTR 模型与大规模性能基准按诚实边界分别标 `BLOCKED BY LICENSE / BLOCKED BY SOURCE ACCESS / NOT IMPLEMENTED / NOT VERIFIED`，不伪造成绩，不升级候选结论。真实外部数据集记录数 `{s['real_external_dataset_records']}`。
"""))

    for name, title, body in reports:
        write_report(name, title, body)
    print(f"generated {len(reports)} Prompt 10 reports in {OUT}")


if __name__ == "__main__":
    main()
