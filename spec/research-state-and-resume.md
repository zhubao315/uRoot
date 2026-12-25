# Research State 与断点恢复规格（0.0.1）

- 代码：`scripts/uRoot/research/state.py`、`case.py`、`orchestrator.py`
- 关联：[research-case-data-model.md](research-case-data-model.md)、[research-orchestrator.md](research-orchestrator.md)

## 1. 三层状态记录：实时日志、当前快照与检查点

长时间家谱研究经常因用户查档等待、外部模型超时、人工休假或机器重启而跨天执行。uRoot 用三份互补文件保证「过程可追溯、进度可恢复」：

1. **`research-log.md`（追加式时间线）**：`case.append_log(case_dir, message)` 以 UTC 时间戳向文件尾部追加条目。创建 Case、任务开始/完成/失败、人工审批、补丁应用/撤销、断点恢复均写入日志。日志从不回写改写历史行。
2. **`state/research-state.json` + 根目录 `research-state.md`（当前快照）**：`state.update_research_state(case_dir, phase=..., summary=..., next_actions=..., blockers=..., execution_mode=...)` 同时更新机器可读 JSON 与人类可读 Markdown。字段包括 `case_id`、`phase`、`summary`、`next_actions`、`blockers`、`execution_mode`（默认 `local_deterministic_simulation`，诚实标明本地执行为确定性模拟）、`updated_at`、`resume_count`。
   `render_research_state_md` 渲染时还会嵌入各状态任务计数表与最新任务清单摘要，方便在 Obsidian 中直接打开 `research-state.md` 看清「现在卡在哪、下一步做什么」。`research-state.md` 底部固定声明：正式 Vault 的每次修改必须对应一个带 before/after diff、证据包、审核人与撤销备份的 Proposed Patch。
3. **`state/checkpoints/ckpt-NNNN.json`（显式检查点）**：`state.save_checkpoint(case_dir, label=...)` 按目录已有 `ckpt-*.json` 数量递增编号（`ckpt-0001`、`ckpt-0002`…），快照保存当时的 `tasks/manifest.yaml` 原文与 `research-state.json` 原文，避免后续 YAML 重排或字段变更导致恢复歧义。`save_checkpoint` 返回仓库相对路径字符串（如 `state/checkpoints/ckpt-0001.json`），供外部调度器或人工记录「安全点」。

## 2. 任务结果原子落盘（防半成品文件）

DAG 执行器 `orchestrator.execute_ready_tasks` 在多线程 worker 中不直接并发改共享清单，而是：

- 每个 worker 把结构化结果写到自己的 `agents/research-results/<task_id>.json`；
- 写入通过 `_atomic_write_json` 完成：先写同目录 `*.tmp` 临时文件，再 `replace()` 原子替换目标文件。进程崩溃最多留下未被引用的 `.tmp` 文件，不会留下半个 JSON；
- 只有主线程在合并阶段串行读取结果文件、更新 `case.yaml` 任务状态、合并 `claims.json` 与 `relationships.json`、运行 GPS 评级与生成提案。因此 `PROP` 编号、独立来源根与 CSV 物化都不会发生多线程竞态覆盖。

## 3. `resume_case` 断点恢复语义

当进程被中断或外部执行超时后重新接管 Case，调用 `state.resume_case(case_dir, checkpoint=None)`，执行以下确定性规则：

### 3.1 按任务状态分类处置

- **`running`（中断时仍在跑）**：一律重置为 `queued`，`error` 标记为 `"interrupted_during_run_reset_by_resume"`，`result_summary.resumed_from_running = True`。如果对应的 `output_path` 已有部分结果文件（例如中断前落盘的半成品），**移入隔离目录** `agents/research-results/_interrupted/<filename>.<timestamp>`，绝不与重跑后的新结果混淆，也便于事后取证。重置后由执行器按 DAG 依赖重新调度（重跑前也会受 `query_signature` 去重与已有结果保护）。
- **`completed` 与 `needs_review`**：列入 `kept_completed` 原样保留，**绝不自动重跑**。`completed` 代表已完成合并，`needs_review` 代表外部结果已回传正等待人工审核，重跑只会浪费成本并覆盖待审证据。
- **`blocked` 与 `waiting_for_user`**：列入 `kept_blocked_or_waiting`，保留阻塞原因或「等待用户补材料」状态，不擅自唤醒（例如还在等用户去档案馆取号、等用户登录网站做验证码）。
- **`queued` / `failed` / `cancelled`**：保持原状，分别走正常就绪调度、人工决定是否重试、终态不重跑。

### 3.2 恢复后的簿记

`resume_case` 完成分类后依次执行：

1. `save_tasks(cdir, tasks)` 原子更新 `tasks/manifest.yaml` 与 `tasks/queue|running|completed` 镜像；
2. 将 `state/research-state.json` 的 `resume_count` 加 1 并写回，同时重渲染 `research-state.md`；
3. 向 `state/resume-history.json`（数组）追加一条 `{resumed_at, reset_to_queued, kept_completed, kept_blocked_or_waiting}`，历史记录永不覆盖；
4. 向 `research-log.md` 追加中文说明（多少个中断任务重置、多少个已完成/待审保留）；
5. 调用 `sync_registers` 重建 7 个派生 CSV，保证审计视图与新状态一致。

返回值为本次追加的 history 条目字典（含 `reset_to_queued`、`kept_completed`、`kept_blocked_or_waiting` 三个列表），便于测试与外部 UI 展示「这次恢复了什么」。函数签名中的 `checkpoint` 参数预留用于未来指定从某个检查点回滚；0.0.1 默认从 Case 当前磁盘清单与产物实况恢复（这通常比回滚到旧检查点更安全，因为能保留中断前已落盘的外部回传结果）。

## 4. 外部任务包的断点衔接

外部任务包导出（`orchestrator.export_task_packages`）后任务保持 `queued`，状态不会因「导出过」被改成 `running` 或 `completed`。外部执行者回传 `ingest_external_result` 成功后任务进入 `needs_review`（展示态 `Awaiting Review`）。若用户在回传前重启系统，`resume_case` 看到 `queued` 不动，看到已回传的 `needs_review` 保留，完美衔接人工审核断点。

## 5. 测试覆盖

`scripts/tests/test_research_case_patch.py` 与 `scripts/tests/test_orchestrator_redteam.py` 验证：

- `save_checkpoint` 编号递增与快照可解析；
- 人工把某任务置为 `running` 并预置半成品输出文件后执行 `resume_case`，该任务被重置为 `queued`、半成品移入 `_interrupted/`、`resume_count` 递增；
- 预置的 `completed` 与 `needs_review` 任务不被重置；
- `research-log.md` 长度与追加条目递增，历史行不被改写。
