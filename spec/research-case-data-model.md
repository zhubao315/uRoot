# Research Case 数据模型与目录契约（0.0.1）

- 代码：`scripts/uRoot/research/case.py`、`constants.py`、`tasks.py`
- JSON Schema：`schema/research/task.schema.json`、`schema/research/claim.schema.json`、`schema/research/proposed-patch.schema.json`
- 关联：[agentic-research-architecture.md](agentic-research-architecture.md)、[research-state-and-resume.md](research-state-and-resume.md)、[research-orchestrator.md](research-orchestrator.md)

## 1. 主数据原则：Markdown/YAML 为体，CSV 为用

uRoot 严格区分三层数据：

1. **正式家谱主数据（Master Vault）**：用户的 Obsidian Vault 中 Markdown + YAML frontmatter 实体文件（`_meta/uRoot-vault.yml` 中 `schema_version` 为 `"1.0"`，该数据模型版本号与产品版本 `0.0.1` 相互独立）。**AI 不得直接写入主库**，任何变更必须经 Proposed Patch 与人工审批（见下文第 5 节）。
2. **Case 研究过程主数据**：Case 目录内的 YAML（`case.yaml`、`tasks/manifest.yaml`）与 JSON 集合（`evidence/*/*.json`、`state/research-state.json`、各 `proposals/<action>/<proposal_id>.json`）。这些是可审计、可断点恢复的规范存储。
3. **派生审计视图（CSV）**：`registers/` 下 7 个 CSV 由 `case.sync_registers()` 从上述 YAML/JSON/补丁文件整体重建。CSV 仅供 Excel、表格工具快速审阅，**手改 CSV 不会改研究主数据，也不会回写 Vault**。每次 `sync_registers()` 同时生成 `registers/README.md` 说明这一点。

## 2. Case 完整目录树

`case.create_case(case_dir, case_id, title, ...)` 创建以下结构（`CASE_SUBDIRS`）并初始化 `case.yaml`、`PROCESS.md`、`research-log.md`、`research-state.md`、`tasks/manifest.yaml`：

```text
<case-dir>/
  case.yaml                       # Case 元数据：case_id/title/mode/fictional/max_workers/vault_path/objective/created_at
  PROCESS.md                      # 七条研究铁律（双模式、主数据、AI 不直写、GPS 粒度、独立性、诚实并发、隐私）
  research-state.md               # 人类可读当前阶段、进度、下一步与阻塞原因
  research-log.md                 # 追加式研究日志（时间戳 + 事件说明，不覆盖历史）
  inputs/                         # brief.json 研究简报、候选池、约束
  state/
    research-state.json           # 机器可读状态与 resume_count
    checkpoints/                  # ckpt-NNNN.json 快照（manifest + research-state）
    resume-history.json           # 每次断点恢复的处置明细
  tasks/
    manifest.yaml                 # 全部任务的规范清单（每项精确 25 字段）
    queue/                        # 各状态任务的可检视镜像文件
    running/
    completed/
  agents/
    research-results/             # <task_id>.json（原子写入；中断残留移至 _interrupted/）
    red-team/                     # 红队 9 字段报告
    audit/                        # 证据审计与合规报告
  evidence/
    artifacts/artifacts.json      # 原件/影像登记与 sha256
    claims/claims.json            # 事实命题及 GPS 评级
    relationships/relationships.json  # 关系命题（含 relation_type）及 GPS 评级
    crops/crops.json              # 证据裁剪框与来源坐标
    source-citations/sources.json # 12 字段来源记录
    conflicts.json                # 冲突登记与处置状态
    search-log.json               # 检索日志
  registers/                      # 7 个派生 CSV + README.md（禁止手改当主库）
  proposals/
    add_person/ update_person/ add_relationship/ remove_relationship/ merge_persons/
    approved/ rejected/ applied/  # 说明性子目录；提案真实位置固定在其 action 子目录，状态写在 JSON 内
    backups/<proposal_id>/        # 写入 Vault 前的原文件逐字节备份
    manual-checklists/            # merge_persons 拒绝自动执行后生成的人工合并核对清单
    audit-trail.jsonl             # 提案创建/审批/拒绝/应用/撤销的追加审计链
  external_packages/              # 导出的外部任务包（package.json + PROMPT.md）
  reports/                        # Case 级导出报告（含 Heritage 三格式）
```

`save_tasks()` 在更新 `tasks/manifest.yaml` 的同时，把任务摘要镜像到 `tasks/queue`、`tasks/running`、`tasks/completed` 子目录，方便人工在文件管理器中直接查看任务分布；加载任务永远以 `manifest.yaml` 为准。

## 3. Research Task 精确 25 字段

`constants.TASK_FIELDS` 与 `task.schema.json` 定义且仅定义以下 25 个字段（`additionalProperties: false`）：

`task_id`、`case_id`、`title`、`objective`、`role`（8 角色 ID 之一）、`task_type`、`status`、`priority`、`depends_on`（上游 `task_id` 列表）、`assigned_model`（默认 `null`，体现模型无关 `model_agnostic`）、`prompt_or_instructions`、`inputs`、`expected_outputs`、`allowed_tools`（必须属于 `KNOWN_TOOLS`）、`forbidden_actions`、`query_signature`（查询签名哈希，用于跨任务去重）、`output_path`（固定为 `agents/research-results/<task_id>.json`）、`attempt`、`max_attempts`、`created_at`、`updated_at`、`started_at`、`finished_at`、`result_summary`、`error`。

`tasks.validate_task()` 断言：键集合与 25 字段完全一致、`role` 合法、`allowed_tools` 均在已知工具表内、依赖不指向自己。未知字段（例如某 Agent 私自塞入 `auto_approve: true` 或额外内部状态）直接抛错，不会静默透传。

## 4. 内部 8 状态与外部展示态映射

内部状态机 `TASK_STATUSES` 精确 8 个：`queued`、`running`、`waiting_for_user`、`needs_review`、`completed`、`blocked`、`failed`、`cancelled`。状态跃迁受 `ALLOWED_TRANSITIONS` 严格约束（`transition_task`）：

| 内部状态 | 展示态（`TASK_STATUS_DISPLAY`） | 允许跃迁目标 |
|---|---|---|
| `queued` | `Queued` | `running`, `blocked`, `cancelled`, `waiting_for_user` |
| `running` | `Running` | `waiting_for_user`, `needs_review`, `completed`, `blocked`, `failed`, `queued` |
| `waiting_for_user` | `Awaiting User` | `queued`, `running`, `blocked`, `cancelled` |
| `needs_review` | `Awaiting Review` | `completed`, `queued`, `blocked`, `cancelled`, `failed` |
| `completed` | `Verified` | 仅 `needs_review`（重开复核） |
| `blocked` | `Blocked` | `queued`, `cancelled` |
| `failed` | `Rejected` | `queued`, `cancelled` |
| `cancelled` | `Rejected` | 无（终态） |

例如 `queued` 不能一步跳到 `completed`（必须先经 `running` 与审核/完成路径）；`completed` 也不能随意退回 `queued` 重跑。

## 5. 7 个派生 CSV 文件名与列定义

`constants.REGISTER_SPECS` 固定下列文件名与列顺序（`csv.DictWriter` 写出，`lineterminator="\n"`，列表字段序列化为分号分隔字符串）：

1. `claims.csv`：`claim_id, subject_id, predicate, value_text, claim_type, gps_status, independent_groups, source_ids`
2. `relationships.csv`：`relationship_id, from_person, to_person, relation_type, gps_status, independent_groups, note, source_ids`
3. `sources.csv`：`source_id, artifact_id, originality, information_type, independence_group, independent_root, repository, locator, verification_status, sha256`
4. `artifacts.csv`：`artifact_id, filename, sha256, size_bytes, media_type, verification_status, repository`
5. `tasks.csv`：`task_id, role, task_type, status, display_status, priority, depends_on, query_signature, attempt`
6. `conflicts.csv`：`conflict_id, subject, description, disposition, resolution_note, related_claim_ids`
7. `proposals.csv`：`proposal_id, action, risk, status, target_id, approver, reason`

## 6. Proposed Patch 与证据包契约

`schema/research/proposed-patch.schema.json` 规定补丁载荷包含 `proposal_id`、`case_id`、`action`（5 类之一）、`target_id`、`payload`、以及证据包信息（`evidence_packet`：命题 ID、GPS 等级、来源引用、分析说明、冲突报告摘要）。风险分级固定 `PATCH_RISK`：

- `low`：`add_person`（要求目标命题 `proven` 或 `probable`）
- `medium`：`update_person`（要求 `proven` 或 `probable`）
- `high`：`add_relationship`（要求 `proven` 且不存在未决冲突拦截）、`remove_relationship`（要求 `proven` 或 `disproven`，且应用时必须 `second_confirmation=True`）
- `critical`：`merge_persons`（**永不自动执行**，即使人工批准也拒绝直接写库并生成 `manual-checklists/` 人工合并清单）

审批人 `approver` 必须是非空自然人标识，拒绝角色名（如 `chief_researcher`）及 `ai`/`system`/`bot`/`agent`。应用时先备份原文件到 `proposals/backups/<proposal_id>/`，写入后立刻运行 `validate_vault`；若校验失败自动从备份恢复并抛错。撤销 `revert_patch` 前会校验当前文件 SHA-256 仍等于该补丁应用后的哈希，防止盲目覆盖人工后续修改。

## 7. Light Mode 与 Case Mode 边界

`case.run_light_query(question, vault_path=...)` 面向「这个人名在库里有吗」「这个地名/年号怎么对应」一类快速查询：返回 `mode: "light"`、`workflow_created: False` 与只读匹配结果，不创建 Case 目录、不生成 DAG 任务、不调用外部检索。一旦问题涉及多来源交叉验证、写库提案、跨档案协查或断点续研，必须进入 Case Mode。
