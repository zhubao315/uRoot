# Agent Workflow 端到端测试报告

- 生成方式：`scripts/generate-research-reports`（模块 `scripts/uRoot/research/report_writer.py`）在真实执行环境中实跑自动生成
- 产品版本：`0.0.1` · Vault 数据 Schema 版本：`1.0`
- 数据性质：全部测试人物、家庭、来源、档号与影像均为 **synthetic 虚构测试数据**，不含真实在世者个人信息
- 执行诚实声明：本地多 Agent 执行为确定性规则模拟（`local_deterministic_simulation`），未声称在线访问真实档案馆或调用外部商业大模型；线程并发重叠为真实时间片测量

本报告验证从 Case 建立、8 角色 DAG 执行、红队反证、GPS 审计到补丁审批/撤销/恢复的完整工作流。规格见 [spec/research-case-data-model.md](../spec/research-case-data-model.md)、[spec/research-state-and-resume.md](../spec/research-state-and-resume.md)。

## 1. Case 目录、7 个派生 CSV 与任务工作流

派生 CSV 清单由 `constants.REGISTER_SPECS` 固定（`claims.csv`, `relationships.csv`, `sources.csv`, `artifacts.csv`, `tasks.csv`, `conflicts.csv`, `proposals.csv`），全部由 Case 内 JSON/YAML 规范状态经 `sync_registers()` 重建，CSV 不是主数据。

| 案例 | Case 工作区结构完整 | 7 个 CSV 全部生成 | 各 CSV 实测数据行数 | 初始 Vault 校验 | 补丁后最终 Vault 校验 |
|---|---|---|---|---|---|
| A | True | True | `{"artifacts.csv": 2, "claims.csv": 2, "conflicts.csv": 1, "proposals.csv": 4, "relationships.csv": 1, "sources.csv": 3, "tasks.csv": 11}` | True | True |
| B | True | True | `{"artifacts.csv": 2, "claims.csv": 2, "conflicts.csv": 1, "proposals.csv": 4, "relationships.csv": 1, "sources.csv": 3, "tasks.csv": 11}` | True | True |
| C | True | True | `{"artifacts.csv": 2, "claims.csv": 2, "conflicts.csv": 1, "proposals.csv": 4, "relationships.csv": 0, "sources.csv": 3, "tasks.csv": 11}` | True | True |

## 2. 审批安全、merge 拦截与断点恢复

- 外部任务包回传后统一进入 `needs_review`（需人工审核，不自动视为 Verified），与状态机 `ALLOWED_TRANSITIONS` 一致。
- 未人工审批直接 `apply_patch` 被拦截：`True`；人工审批后 `apply_patch` 状态：`applied`；随后 `revert_patch` 逐字节恢复原主库哈希：`True`。
- `merge_persons` 风险等级为 `critical`：即便审批通过也绝不自动合并人物，改为在 `proposals/manual-checklists/` 写出人工合并核对清单并抛出 `PatchSafetyError`（已在 `test_research_case_patch.py` 与 E25 类评测中实测）。
- 断点恢复 `resume_case`：把中断残留的 `running` 重置为 `queued` 并将半成品文件移入 `_interrupted/` 隔离目录；`completed` 与 `needs_review` 保留不重跑；`blocked` 与 `waiting_for_user` 保留原因与状态；递增 `resume_count` 并写 `state/resume-history.json`。
- `update_person` 保留 `name.raw` 与 `birth_date.raw` 原文；写库前自动备份原文件到 `proposals/backups/<proposal_id>/`；写后若 `validate_vault` 失败自动回滚（`test_research_case_patch.py` 含失败回滚测试）。

## 3. 新增工作流测试模块实跑统计

| 测试模块 | 用例数 | 失败数 |
|---|---|---|
| `scripts/tests/test_docintel.py` | 6 | 0 |
| `scripts/tests/test_e2e_families.py` | 2 | 0 |
| `scripts/tests/test_gps_evidence.py` | 12 | 0 |
| `scripts/tests/test_heritage_and_evals.py` | 3 | 0 |
| `scripts/tests/test_orchestrator_redteam.py` | 6 | 0 |
| `scripts/tests/test_research_case_patch.py` | 6 | 0 |

## 4. 外部盲评机制诚实性

本次实跑生成的外部盲评材料包状态为 `not_executed_external_blind_review`，已调用外部模型数 `[]`，完成外部运行次数 `0`。我们明确声明：0.0.1 未执行外部模型盲评，报告不伪造外部模型分数。详见 [spec/agent-evaluation-framework.md](../spec/agent-evaluation-framework.md)。
