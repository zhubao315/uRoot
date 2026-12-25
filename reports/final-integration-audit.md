# 最终集成审计报告（0.0.1）

- 生成方式：`scripts/generate-research-reports`（模块 `scripts/uRoot/research/report_writer.py`）在真实执行环境中实跑自动生成
- 产品版本：`0.0.1` · Vault 数据 Schema 版本：`1.0`
- 数据性质：全部测试人物、家庭、来源、档号与影像均为 **synthetic 虚构测试数据**，不含真实在世者个人信息
- 执行诚实声明：本地多 Agent 执行为确定性规则模拟（`local_deterministic_simulation`），未声称在线访问真实档案馆或调用外部商业大模型；线程并发重叠为真实时间片测量

## 1. 发布校验脚本与质量报告实跑结果

以下每项均在仓库根目录真实调用可执行脚本，返回码 0 记为 PASS。机读记录见 [data/integration-audit.json](data/integration-audit.json)。

| 校验命令 | 结果 | 返回码 | 耗时 (s) | 输出摘要 |
|---|---|---|---|---|
| `validate-repo` | PASS | 0 | 0.433 | validate-repo: PASS   WARN: fixtures/minimal-vault: people/P000001-test-person.md: living_status is 'unknown'; excluded from shareable GEDCOM by default   WARN: fixtures/demo-vault |
| `validate-vault` | PASS | 0 | 0.106 | validate-vault [/oc/uRoot/fixtures/minimal-vault]: PASS   WARN: people/P000001-test-person.md: living_status is 'unknown'; excluded from shareable GEDCOM by default   entities=pers |
| `validate-archives` | PASS | 0 | 0.054 | validate-archives: PASS   preserved=24 new=21 total=45 verified_new=0 |
| `validate-prompts` | PASS | 0 | 0.052 | validate-prompts: PASS   numbered_prompts=21 review_cards=21 user_templates=4 |
| `privacy-audit-repo` | PASS | 0 | 0.252 | privacy-audit-repo: PASS scanned_files=415 skipped_preserved=24 denylist_terms=0 No PII patterns or missing synthetic markers found. |
| `validate-research` | PASS | 0 | 0.048 | validate-research: PASS (version=0.0.1, roles=8, schemas=4) |
| `validate-repo (终检)` | PASS | 0 | 0.435 | validate-repo: PASS   WARN: fixtures/minimal-vault: people/P000001-test-person.md: living_status is 'unknown'; excluded from shareable GEDCOM by default   WARN: fixtures/demo-vault |
| `quality-report` | PASS | 0 | 0.974 | - Overall status: **PASS** |

## 2. 全量 pytest 与 Research Evals 实测

- 全量 pytest（`python -m pytest scripts/tests -q`）：**77 / 77 通过**，失败 `0`，错误 `0`，跳过 `0`，总耗时 `8.519` 秒，返回码 `0`。摘要行：`77 passed in 8.35s`。
- 新增研究引擎测试模块共 **35** 项（6 个新测试文件，统计见 [data/pytest-results.json](data/pytest-results.json)）。
- Research Evals：**36 / 36 通过**，fatal 命中 `0` 次，探测器自检全通过 `True`（详见 [research-evals.md](research-evals.md)）。
- A/B/C 三虚构家族端到端总判定 `ok = True`（详见 [family-heritage-report-test.md](family-heritage-report-test.md) 与 [orchestrator-implementation.md](orchestrator-implementation.md)）。

## 3. 红线与不可妥协约束核对清单

- 产品版本号：`scripts/uRoot/__init__.py` 中 `__version__ = "0.0.1"`（本报告顶部实时读取确认），未使用 1.0/1.1 作为当前版本号；CHANGELOG 已以 `[0.0.1]` 为首版重整；路线图后续版本代号改为里程碑 `M1`–`M4`。
- 数据 Schema 版本保持解耦：`_meta/uRoot-vault.yml` 的 `schema_version` 仍为 `"1.0"`，未随产品版本倒退而破坏数据模型。
- 24 篇原有国际档案指南：逐字节内嵌 SHA-256 校验通过（`validate-archives` PASS）；21 篇新增华人指南 19 章规则不变。
- 原有 21 个编号提示词：`prompts/` 顶层编号保持 `00`–`20`（`validate-prompts` PASS）；新增研究角色说明放在 `agents/roles/*.yaml` 而非挤占提示词编号。
- Obsidian Markdown/YAML 主数据地位不变；AI 未经人工审批无法写入 Vault；`merge_persons` 永不自动执行。
- Family Atlas（`apps/family-atlas`）与 GEDCOM 导出工具保留；CI `.github/workflows/validate.yml` 保留原有校验并新增 `pillow` 依赖与 `scripts/validate-research` 步骤。
- `THIRD_PARTY_NOTICES.md` 已写明独立自研边界，保留 `Stas Kulesh` 与 `Matt Prusak` 的 MIT 版权声明；根 `LICENSE` 哈希未改动。

## 4. 诚实限制说明（必须随发布一并告知使用者）

1. 本地执行引擎（`scripts/research run` 默认路径）是**确定性规则模拟**（`local_deterministic_simulation`），用于验证角色契约、DAG 调度、证据合并与补丁安全，并不等于已经在线检索了各国档案馆，也不等于运行了外部商业大模型。真实外部模型执行可通过 `export-packages` 导出、`ingest-result` 回传（强制 `execution_attestation` 与 `needs_review` 人工审核）接入。
2. 外部模型盲评未执行：`build_blind_review_pack` 只产出盲评材料包并明确标 `not_executed_external_blind_review`。
3. 文献工具中的 OCR/HTR 文本检索处理的是已转录或传入文本（配合简繁异体与有界拉丁编辑距离），本版本未捆绑大规模离线中文古籍 HTR 深度模型权重；原始指南 `desk_checked` 状态也未因本次开发升级为在线 `verified`。
4. PDF 采用 Pillow 位图渲染多页生成（保证中文显示与分页稳定），因此 PDF 内文字不是矢量文本对象；我们同时输出同内容 `*-text.txt` 伴随文件供全文检索与自动化核验。
