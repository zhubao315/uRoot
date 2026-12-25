# Orchestrator 实现报告（0.0.1）

- 生成方式：`scripts/generate-research-reports`（模块 `scripts/uRoot/research/report_writer.py`）在真实执行环境中实跑自动生成
- 产品版本：`0.0.1` · Vault 数据 Schema 版本：`1.0`
- 数据性质：全部测试人物、家庭、来源、档号与影像均为 **synthetic 虚构测试数据**，不含真实在世者个人信息
- 执行诚实声明：本地多 Agent 执行为确定性规则模拟（`local_deterministic_simulation`），未声称在线访问真实档案馆或调用外部商业大模型；线程并发重叠为真实时间片测量

## 1. 六层架构落地与编排入口

实现规格见 [spec/agentic-research-architecture.md](../spec/agentic-research-architecture.md) 与 [spec/research-orchestrator.md](../spec/research-orchestrator.md)，编排代码位于 `scripts/uRoot/research/orchestrator.py`，CLI 入口为 `scripts/research`。
调度器采用 Kahn 拓扑分层（环依赖直接报错）、有界 `ThreadPoolExecutor` 并发（默认 `max_workers=4`，推荐区间 3–5）、查询签名 `query_signature` 去重与主线程串行合并。Worker 只原子写入各自 `agents/research-results/<task_id>.json`，从根本上避免并发写冲突。

## 2. 八角色契约与工具白名单实测

- 角色目录校验（`validate_role_catalog`）：**PASS**，角色数 `8`，角色代码 `T01, T02, T03, T04, T05, T06, T07, T08`（精确 T01–T08）
- 任务 Schema 精确字段数：`25` 个（`validate_task` 结果 `True`）；非法状态值注入被拒绝：`True`；`queued` 越级直跳 `completed` 被拒绝：`True`
- 内部 8 状态机：`queued, running, waiting_for_user, needs_review, completed, blocked, failed, cancelled`

| 代码 | 角色 ID | 角色名称 | model_agnostic | 可写主库 | 允许工具数 | 禁止操作数 | 输入必需键 | 输出必需键 | 完成条件数 |
|---|---|---|---|---|---|---|---|---|---|
| T01 | `chief_researcher` | Chief Researcher | True | False | 4 | 7 | 4 | 4 | 3 |
| T02 | `family_line_researcher` | Family Line Researcher | True | False | 5 | 7 | 2 | 4 | 3 |
| T03 | `archive_researcher` | Archive Researcher | True | False | 3 | 8 | 2 | 4 | 3 |
| T04 | `document_analyst` | Document Analyst | True | False | 6 | 8 | 2 | 4 | 3 |
| T05 | `identity_analyst` | Identity Analyst | True | False | 4 | 8 | 2 | 4 | 3 |
| T06 | `red_team_researcher` | Red Team Researcher | True | False | 4 | 10 | 3 | 9 | 3 |
| T07 | `evidence_auditor` | Evidence Auditor | True | False | 4 | 8 | 4 | 4 | 3 |
| T08 | `family_historian` | Family Historian | True | False | 4 | 8 | 3 | 4 | 3 |

## 3. A/B/C 三虚构家族 DAG 与真实并发测量

每家额外注入 3 条同层并发分支（`EX-BR1..3`）以检验同层多 worker 时间片重叠，合计 11 个计划任务。

| 案例 | 计划任务 | 执行任务 | 配置 max_workers | 峰值并发 worker 数 | 同层时间片重叠对数 | parallelism_observed | 执行类型 |
|---|---|---|---|---|---|---|---|
| A（虚构） | 11 | 11 | 4 | 4 | 3 | True | `local_deterministic_simulation` |
| B（虚构） | 11 | 11 | 4 | 4 | 3 | True | `local_deterministic_simulation` |
| C（虚构） | 11 | 11 | 4 | 4 | 3 | True | `local_deterministic_simulation` |

## 4. 外部任务包模式：诚实性实测

测试实测（详见 [data/agent-workflow-probes.json](data/agent-workflow-probes.json)）：

- 导出 T02、T03 外部任务包（`package.json` + `PROMPT.md` 均落盘：`True`）后，两任务立即状态仍为 `{'T02': 'queued', 'T03': 'queued'}`；`simulation_performed` 标记为 `False`（即**导出不是执行**）。
- 缺少 `execution_attestation` 的回传被拒绝：`True`。
- 补齐执行证明与角色必需输出键后，T02 进入 `needs_review`（Awaiting Review，而非直接 completed/Verified）；其余未回传任务仍保持 queued：`True`。
- 默认 `scripts/research run` 在本地运行明确标注 `execution_kind: local_deterministic_simulation` 与 `is_external_archive_lookup: False`，绝不把规则脚本输出伪装成外部在线查档或外部大模型并行推理。

## 5. 相关 pytest 实测

全量测试共 `77/77` 通过（本次运行总耗时 `8.519` 秒），其中新增编排/红队测试模块 `scripts/tests/test_orchestrator_redteam.py` 的实测统计：`{"total": 6, "failed": 0}`。
