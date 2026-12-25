# Research Orchestrator 规格（0.0.1）

- 代码：`scripts/uRoot/research/orchestrator.py`、`tasks.py`、`state.py`
- 关联：[agentic-research-architecture.md](agentic-research-architecture.md)、[research-state-and-resume.md](research-state-and-resume.md)、[research-case-data-model.md](research-case-data-model.md)

## 1. 任务模型：精确 25 字段

`tasks.make_task()` 生成、`tasks.validate_task()` 强校验的任务字典字段集合固定为：

`task_id`, `case_id`, `title`, `objective`, `role`, `task_type`, `status`, `priority`, `depends_on`, `assigned_model`, `prompt_or_instructions`, `inputs`, `expected_outputs`, `allowed_tools`, `forbidden_actions`, `query_signature`, `output_path`, `attempt`, `max_attempts`, `created_at`, `updated_at`, `started_at`, `finished_at`, `result_summary`, `error`。

- `assigned_model` 默认 `null`：角色不绑定具体模型，由外部任务包执行者或未来模型路由器决定。
- `query_signature` 由 `query_signature(case_id, role, task_type, query, scope)` 生成：对字符串做 `casefold()` 并压缩连续空白，字典按 key 排序、列表排序后取规范化 JSON 的 SHA-256 前 24 位。空白或大小写差异的重复查询签名一致。
- 去重：`deduplicate_tasks(tasks)` 保留先出现者，后续同签名任务置 `status="cancelled"` 并在 `result_summary.deduplicated_from` 写入保留任务 ID（仍满足精确 25 字段，不新增字段）。`_dep_state()` 对前置为 `cancelled` 的任务自动沿 `deduplicated_from` 指针追踪到保留任务的结果。

## 2. 状态机与展示映射

内部状态共 8 个（`constants.TASK_STATUSES`）：

`queued`, `running`, `waiting_for_user`, `needs_review`, `completed`, `blocked`, `failed`, `cancelled`。

展示映射（`constants.TASK_STATUS_DISPLAY`，展示于 `research-state.md` 与 `registers/tasks.csv`）：

| 内部状态 | 展示状态 | 含义 |
|---|---|---|
| `queued` | Queued | 待执行（含已导出外部任务包等待外部执行） |
| `running` | Running | 正在执行 |
| `waiting_for_user` | Awaiting User | 等待用户补充材料、授权、验证码或查档反馈 |
| `needs_review` | Awaiting Review | 已产出结果（候选命题/草稿/外部回传），等待审核 |
| `completed` | Verified | 该**任务执行**已完成并通过 Schema/流程产出检查（不等于命题 GPS Proven） |
| `blocked` | Blocked | 被人工阻塞或前置失败阻塞，`result_summary` 保留原因 |
| `failed` | Rejected | 执行报错或被拒绝（展示层归入 Rejected） |
| `cancelled` | Rejected | 被取消（含重复任务去重取消） |

`transition_task()` 按 `ALLOWED_TRANSITIONS` 校验合法跃迁（如 `queued` 不允许直接跳到 `completed`，必须经 `running` 与 `needs_review`）；`force=True` 仅供内部断点恢复与状态同步路径使用并写入日志。注意区分「任务状态 `completed`」与「命题结论 `proven`」：前者只表示工作流节点执行完毕，后者只由 GPS 引擎给出。

## 3. DAG 构建与分层拓扑

- `build_plan(case_dir, objective=..., extra_subtasks=None)` 生成 T01–T08 主干 DAG（依赖关系见架构文档第 4 节），并支持挂载额外子任务（如不同支系或不同馆藏检索线的并行分支）。
- `topological_layers(tasks)` 使用 Kahn 算法按层返回可并行任务列表：先检查自环与未声明依赖，再逐层选出所有前置已完成的节点；若某轮没有就绪节点且仍有剩余任务，立即抛出 `ValueError`（消息包含涉及环节点 ID），杜绝带环执行。
- 主干 T01–T08 的理论分层为：
  - L0：`T01`
  - L1：`T02`、`T03`（若挂载额外支系分支且依赖 T01，也在本层并发）
  - L2：`T04`、`T05`
  - L3：`T06`
  - L4：`T07`
  - L5：`T08`

## 4. 有界并发与无写冲突合并

`execute_ready_tasks(case_dir, max_workers=None, max_layers=None, custom_handlers=None, default_sleep=0.0)` 的规则：

1. **默认并发**：读取 `case.yaml` 的 `max_workers`（默认 `4`，推荐区间 3–5，代码不照搬 50+ 并发）；显式参数经 `clamp_workers()` 限制为正整数。
2. **主线程写清单，worker 只写自己的结果文件**：提交线程池前由主线程把本层任务转为 `running` 并调用 `save_tasks()` 原子更新 `task-manifest.yaml`（写临时 `.tmp` 后 `replace`）。每个 worker 内部仅原子写入 `task["output_path"]`（默认 `agents/research-results/<task_id>.json`），文件名按 `task_id` 天然隔离，多 worker 永不写同一个文件。
3. **自定义 handler**：`custom_handlers` 支持按 `task_type` 注册或 `*` 兜底，用于测试与用户扩展；未指定时使用内置确定性规则 handler（详见架构文档第 5 节）。
4. **真实并发度量**：`SimulationConcurrency` 用 `threading.Lock` 保护活动计数，记录真实线程名集合（`worker_threads_used`）与 `peak_active_workers`；主线程以统一 `batch_t0` 基准收集同层任务 `start`/`end` 单调时钟区间，计算 `overlapping_task_pairs`（只比较同层任务时间区间），得出 `parallelism_observed`。这保证「并行」是用真实时间重叠证明的，不是口头宣称。
5. **主线程串行合并**：`as_completed` 收齐结果后，主线程逐任务更新状态（`completed`/`needs_review`/…）与 `result_summary`、合并候选命题/关系到 JSON 集合并将 Evidence Auditor 的评级写回 `claims`/`relationships` 的 `gps_status` 与 `independent_count`；Proposed Patch 起草（`create_proposal`）也只在主线程执行，避免并发分配 `PROP-000x` 序号冲突。每层完成后调用 `save_tasks`、`save_checkpoint` 并刷新 `research-state.md`。
6. **依赖门控**：`_dep_state()` 要求前置状态在 `completed` 或 `needs_review` 才放行（因为上游结果文件已产出，即使其内容处于待审态也可供下游做反证或审计；命题是否可写主库由后续证据门槛与人工审批独立把关）。前置 `failed`/`blocked`/无指针 `cancelled` 会把本任务标为 `blocked` 并说明原因。

## 5. 外部任务包协议

- `export_task_packages(case_dir, task_ids=None)` 只挑选 `queued` 任务导出到 `external_packages/<task_id>/`：`package.json` 包含角色 `instructions`、`input_schema`、`output_schema`、`allowed_tools`、`forbidden_actions`、`citation_requirements`、`completion_conditions`、`inputs` 以及标准 `expected_return_envelope` 模板；`PROMPT.md` 为对应人类可读任务提示。返回 manifest 写 `status: "awaiting_external_execution"`、`simulation_performed: false`。
- 回传信封必填：`task_id`（须与目标任务一致）、`executor_label`、`execution_attestation`（运行日志摘要/哈希等证明，不能空）、`output`（对象，包含角色 `output_schema.required` 全部键）；可选 `model_or_tool`、`executed_at`、`claims`、`relationships`。
- `ingest_external_result` 成功后写入 worker 结果文件（`execution_kind="external_task_package"`），把任务置为 `needs_review`，并把附带 claims 强制设为 `gps_status="unrated"` 后合并，等 Evidence Auditor 重评。任何一步不合规抛 `ValueError` 且不修改任务状态。

## 6. 命令行入口

`scripts/research`（可执行 shebang 脚本）提供：`init-case`、`light`、`plan`、`run`、`resume`、`export-packages`、`ingest-result`、`hash-artifact`、`htr-search`、`gedcom-check`、`eval`、`audit`、`propose`、`review`、`apply-patch`、`revert-patch`、`heritage`、`evals`。例如 `scripts/research plan <case_dir>`、`scripts/research run <case_dir> --max-workers 4`。
