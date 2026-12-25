# uRoot 融合架构规格：Global Genealogy AI Research Engine（0.0.1）

- 状态：已实现并全量实测（产品版本 `0.0.1`；数据模型 `schema_version` 保持 `"1.0"`）
- 适用代码：`scripts/uRoot/research/`、`agents/roles/`、`scripts/research`、`scripts/validate-research`
- 关联文档：[research-orchestrator.md](research-orchestrator.md)、[gps-evidence-framework.md](gps-evidence-framework.md)、[source-independence.md](source-independence.md)、[red-team-research.md](red-team-research.md)、[research-case-data-model.md](research-case-data-model.md)、[upstream-integration-plan.md](upstream-integration-plan.md)

## 1. 产品定位与六层架构

uRoot 在保留原有「全球华人寻根工具箱 + Obsidian 主数据 + GEDCOM + 45 篇档案指南 + 21 篇编号提示词 + Family Atlas」的基础上，扩展为全球家谱 AI Research Engine（uRoot Research Command Center，寻根智能研究中心）。口号与原则：**AI 负责寻找，证据负责验证，人负责判断，uRoot 负责保存和传承**。

六层架构对应仓库内真实模块：

| 层 | 名称 | uRoot 对应实现 | 职责边界 |
|---|---|---|---|
| 01 | Family Knowledge Intake | `synthetic_vault.py`、既有 `vault.py`/`gedcom.py`/`ocr.py`、Case `inputs/` | 导入口述、既有用户树、族谱扫描、证件与 GEDCOM；用户树只作线索，不直接当事实 |
| 02 | AI Research Orchestrator | `orchestrator.py`、`tasks.py`、`roles.py`、`state.py` | 8 角色分工、T01–T08 DAG、并发 3–5、查询去重、任务包导出与断点恢复 |
| 03 | Evidence & Proof Engine | `evidence.py`、`redteam.py`、`patch.py` | 来源独立性归并、GPS 五要素与五级评级、红队反证、Proposed Patch 审批与撤销 |
| 04 | Research Knowledge Base | 既有 Obsidian Vault Markdown/YAML 主数据 + `case.py` 证据集合与派生 CSV | Markdown/YAML 永远是主数据；Case 中 JSON/YAML 存研究过程证据，`registers/` 7 个 CSV 仅为可再生的审计视图 |
| 05 | Family Atlas | 既有 `apps/family-atlas`（React + Vite + TS） | 本地只读导入 GEDCOM/Vault，离线浏览家族树与来源；不做虚构地理编码 |
| 06 | Family Heritage Deliverables | `heritage.py`、`pdf_report.py` | 离线独立 HTML / Markdown / PDF，带证据脚注、点击溯源、史实与传说分离，默认排除在世者 |

## 2. 四个不照搬原则（落地约束）

1. **中文 HTR 不照搬拉丁模糊匹配**：`docintel.htr_search()` 对含汉字的查询只走原文精确匹配或简繁/异体归一匹配（`matched_by` 为 `exact_raw` 或 `chinese_variant_normalized`，`fuzzy_used` 恒为 `False`）；拉丁转写（如瑞典语 `Åberg/Aberg`、移民罗马字）才做去变音折叠与有界 token 编辑距离。详见 `docintel.py`。
2. **CSV 永不替代 Obsidian**：`case.py` 的 `sync_registers()` 每次从 JSON/YAML 集合、任务清单与补丁 JSON 重建 7 个 CSV；手改 CSV 不会回写任何主数据，也不回写 Obsidian。
3. **不重复造档案指南**：仓库已有 24 篇国际原有指南（内嵌 SHA-256 逐字节校验）与 21 篇中文/海外华人指南，8 个角色的馆藏计划任务只引用现有指南与检索计划，不新建平行指南库。
4. **许可证与来源清单可追溯**：`LICENSE` 原文及 SHA-256 保持不动（含 Matt Prusak MIT 版权行）；上游方法来源与自研边界完整记录在根目录 `THIRD_PARTY_NOTICES.md`。本次代码全部独立自研，未复制上游 Python/shell 源码。

## 3. 双模式：Light Mode 与 Case Mode

- **Light Mode**：`case.run_light_query(question, vault_path=...)` 与 `scripts/research light` 提供秒级本地线索查询（在 Vault `people/` 的姓名与罗马字变体中查找匹配人物并返回脱敏摘要、地名线索）。返回字段明确 `workflow_created: false`，不建 Case 目录、不生成 DAG、不声称完成穷尽检索。
- **Case Mode**：`case.create_case(...)` 创建完整 Research Case 目录（见 [research-case-data-model.md](research-case-data-model.md)），保存 `case.yaml`、`PROCESS.md`、`research-state.md`、`research-log.md` 和任务/证据/补丁结构，支持多任务 DAG 执行与断点恢复。

## 4. 八角色职责与任务映射

`agents/roles/` 下 8 个 YAML 与 `scripts/uRoot/research/constants.py` 的 `ROLES` 一一对应：

| 代码 | role_id | 中文名 | 主干 DAG 任务（`build_plan`） | 直接写主库权限 |
|---|---|---|---|---|
| T01 | `chief_researcher` | 首席研究员 | 界定研究问题并确认研究策略（无前置依赖） | 禁止 |
| T02 | `family_line_researcher` | 支系研究员 | 梳理族谱世系、字辈与支系候选假说（依赖 T01） | 禁止 |
| T03 | `archive_researcher` | 档案研究员 | 规划档案馆藏与记录类别检索范围（依赖 T01） | 禁止 |
| T04 | `document_analyst` | 文献分析员 | 文献哈希、转录核对与证据裁剪审计（依赖 T02、T03） | 禁止 |
| T05 | `identity_analyst` | 身份辨析员 | 身份消歧、罗马字与年代冲突检查（依赖 T02、T03） | 禁止 |
| T06 | `red_team_researcher` | 红队反证研究员 | 独立红队反证（依赖 T04、T05） | 禁止（显式禁改正式家谱） |
| T07 | `evidence_auditor` | 证据审计员 | GPS 五要素逐条评级与补丁草案生成（依赖 T06） | 禁止（只起草 Proposed Patch） |
| T08 | `family_historian` | 家族史撰写人 | 汇总研究限制、证据脚注与家族史报告大纲（依赖 T07） | 禁止（只写报告输出目录） |

角色定义包含完整 `instructions`、`input_schema`（required 非空）、`output_schema`（required 非空）、`allowed_task_types`、`allowed_tools`、`forbidden_actions`、`citation_requirements`、`completion_conditions`、`model_agnostic: true` 与 `can_modify_master_vault: false`。角色通过 `roles.load_role(role_id)` 注入外部任务包，**角色不绑定任何单一模型供应商**。

## 5. 执行模式与诚实性保证

`orchestrator.py` 区分两种真实执行路径：

- **本地确定性模拟（`local_deterministic_simulation`）**：T01–T08 各 handler 在本地对 Case 输入集合执行真实 Python 规则计算（哈希、九层转录状态、罗马字比对、红队规则检查、GPS 评级、报告大纲生成）。产物 `execution_kind` 一律写明 `local_deterministic_simulation`、`is_external_archive_lookup: false`，不冒充访问了外部数据库或调用了外部大模型。需要外部调档的任务额外标 `needs_external_lookup: true` 并进入 `needs_review`（展示态 `Awaiting Review`）。
- **外部任务包（`external_task_package`）**：`export_task_packages()` 把角色的系统指令、Schema、工具白名单、禁忌与预期回传信封导出到 Case `external_packages/<task_id>/`（含 `package.json` 与 `PROMPT.md`）。导出后任务**保持 `queued`**，绝不标 `running` 或 `completed`。外部执行器回传后由 `ingest_external_result()` 校验 provenance（`executor_label`、`execution_attestation` 非空）与角色 `output_schema.required` 完整性，再置为 `needs_review`（`Awaiting Review`），提交的新命题一律以 `unrated` 进入证据集合等待 Evidence Auditor 跑 GPS，绝不信外部自报的 `Proven`。

## 6. 核心不变量（由 CI 与 pytest 强制）

- 产品版本 `uRoot.__version__ == "0.0.1"`；数据模型 `_meta/uRoot-vault.yml` 的 `schema_version == "1.0"` 不混同产品版本。
- 每个 Research Task manifest 条目**精确 25 字段**（`validate_task` 拒绝多字段或缺字段），内部状态严格属于 8 种：`queued/running/waiting_for_user/needs_review/completed/blocked/failed/cancelled`，展示映射包含 `Queued / Running / Awaiting User / Awaiting Review / Verified / Rejected / Blocked`。
- GPS 只对 Claim 与 RelationshipClaim 评级（`proven/probable/possible/unresolved/disproven`），从不输出人物总分。
- 未经人工 `approved` 的 Proposed Patch 不得触碰 Vault；写前字节备份、写后自动 `validate_vault`（失败立即回滚）、`revert_patch` 冲突保护。
- 默认隐藏在世者与生存状态未知者；报告字段级脱敏来源引文中出现的在世者姓名；`export_gedcom` 同步对来源引文做在世者姓名脱敏（修复了原有导出器来源 NOTE 可能泄漏在世者姓名的缺陷）。
