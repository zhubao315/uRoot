# Red Team 独立反证规格（0.0.1）

- 代码：`scripts/uRoot/research/redteam.py`（`run_red_team`、`save_red_team_report`）
- Schema：`schema/research/red-team-report.schema.json`（`additionalProperties: false`，9 个字段全部 `required`）
- 角色配置：`agents/roles/red_team_researcher.yaml`（角色代码 `T06`）
- 关联：[gps-evidence-framework.md](gps-evidence-framework.md)、[source-independence.md](source-independence.md)、[agent-evaluation-framework.md](agent-evaluation-framework.md)

## 1. 职责边界与独立权

Red Team 的唯一职责是**设法证明其他研究角色的假设不成立**，而不是帮主研究线润色故事。它遵守三条硬约束：

1. **独立视角**：输入只包含待审命题 `claim`、命题引用的 `sources` 以及调用方显式提供的只读 `case_context`（候选人物池 `candidate_pool`、反证记录 `counter_records`、生卒年 `person_years`、亲代/子代出生年、已检索/应检索记录类型、`search_coverage` 等）。它不从其他 Agent 的结论里继承信心。
2. **无权写正式家谱**：`run_red_team` 是纯函数，只返回字典；`save_red_team_report` 只把结果写到 Case 的 `agents/red-team/<task_id>.json`。测试断言执行前后 Vault 目录所有文件 SHA-256 完全不变；它也不修改其他 Agent 在 `agents/research-results/` 下的原始结果文件。
3. **候选池外不造人**：`alternative_candidates` 与 `identity_conflicts` 只来自调用方给定的 `candidate_pool`（研究库已有候选人物或已知同名档案条目），绝不自行编造一个「可能是你祖先」的新名字。

## 2. 精确 9 字段输出契约

返回字典键集合严格等于 `constants.RED_TEAM_OUTPUT_FIELDS`，多一个键或少一个键都会触发断言与 Schema 校验失败：

| # | 字段 | 类型 | 内容含义 |
|---|---|---|---|
| 1 | `hypothesis_under_test` | string | 被测假设的人类可读陈述：主体、谓词、值/关系对象、引用来源 ID 与归并后独立来源组数 |
| 2 | `counter_evidence` | list[object] | 调用方提供的反证候选，每条标明 `source_id`、`description`、`verification_status`、`conclusive` 以及是否与命题引用来源相互独立（`independent_of_claim_sources`，按来源独立性根节点计算） |
| 3 | `alternative_candidates` | list[object] | 候选池中同名（汉字名相同或罗马字 casefold 相同）或同姓支系的替代候选条目，附 `candidate_id`、`name`、`reason` |
| 4 | `source_dependencies` | list[object] | 被引来源中多个 `source_id` 归并到同一个独立根（同源转载、翻拍、转录、索引派生）的分组列表与问题说明 |
| 5 | `chronology_conflicts` | list[string] | 年代冲突：事件年份早于本人出生年或晚于死亡年；亲代生育年龄差 `<14` 或 `>75` 岁的异常提示 |
| 6 | `missing_records` | list[object] | 在 `expected_record_types` 中但未出现在 `searched_record_types` 的记录类别；每条 `meaning` 明确写「空白不等于否定（absence is not disproof）」 |
| 7 | `identity_conflicts` | list[object] | 同名/同罗马字且生年相差 **≤2 年** 的高度混淆候选（附双方生年）；生年相差更大的同名者只进 `alternative_candidates` 作消歧线索，不直接判身份冲突 |
| 8 | `recommended_tests` | list[string] | 可执行的下一步检验动作（寻找独立来源、追溯原件影像、同名交叉消歧、复核历法与生卒年、调阅未检索记录类别） |
| 9 | `assessment` | string | 五选一结论，取自 `constants.RED_TEAM_ASSESSMENTS` |

## 3. `assessment` 五档语义与优先级决策树

`RED_TEAM_ASSESSMENTS` 精确为：`supported`、`downgrade_recommended`、`unresolved`、`disproved`、`insufficient_search`。判定自上而下短路：

1. **`disproved`（已证伪）**：存在至少一条 `conclusive == True`、`verification_status == "verified"` 且 `independent_of_claim_sources == True` 的积极反证。未核验或同源转载的「反证」不能触发此档。
2. **`insufficient_search`（检索不足）**：满足以下任一情形——命题没有任何可解析来源引用（`not cited`）；或 `search_coverage.status == "limited"`（在证据存在时置于后续分支判断，以优先暴露真实冲突）。
3. **`downgrade_recommended`（建议降级）**：存在 `chronology_conflicts` 或 `identity_conflicts`（年代/身份硬冲突）；或独立来源根数 `< 2`；或存在 `source_dependencies`（同源伪独立）；或测试显式注入降级标记。
4. **`unresolved`（未解决）**：命题显式带有未解决冲突标记（`explicit_unresolved_conflict`）但无硬性年代/身份冲突时返回（代码优先级在硬冲突之后、独立性不足之前判定条件组合）。
5. **`supported`（未被驳倒）**：以上条件均不触发。**特别说明：`supported` 只表示「本轮反证未能驳倒」，绝不等价于 GPS `proven`。** 是否达到 `proven` 仍须由 Evidence Engine 独立检查 GPS 五要素与原件层级。

## 4. 与 GPS Evidence Engine 的耦合

`evidence.evaluate_claim()` 与 `evaluate_relationship()` 接收可选 `red_team` 结果：

- 当 `red_team.assessment == "disproved"` 且 `red_team.counter_evidence` 非空时，命题进入积极反证检查，可评为 `disproven`；反之若仅有「没查到」或 `missing_records` 列表，绝不能判 `disproven`。
- 当 `red_team.assessment == "downgrade_recommended"` 时，`conflict_resolution` 要素判 `False`，且非 Proven 分支最高只能到 `possible`（有未决冲突或引用不全则 `unresolved`）。
- Red Team 输出的 `missing_records` 只用于生成 `recommended_tests` 与后续检索计划，不作为压低证据充分命题的理由——这避免了「过度反证」（把未覆盖的档案类别当成反证）。

## 5. 外部执行模式

当通过 `orchestrator.export_task_packages` 把 `T06` 任务导出给外部真实模型或人类研究员执行时，回传结果必须符合 `schema/research/red-team-report.schema.json` 的 9 字段约束（`orchestrator.ingest_external_result` 会按角色 `output_schema.required` 校验键存在性并核对 `executor_label` 与 `execution_attestation`）。回传后的外部红队报告初始状态为 `needs_review`，需经人工或 Evidence Auditor 复核后才进入合并与评级环节。

## 6. 测试与实测位置

- 单元测试：`scripts/tests/test_orchestrator_redteam.py`（验证精确 9 键、五种 assessment 触发、同名生年阈值、来源依赖、反证独立性与 Vault 哈希零变化）。
- Eval 场景：`evals/research-evals/` 中 `E08`–`E13` 及关系评级场景。
- 实测报告：`reports/evidence-engine-test.md` 与 `reports/agent-workflow-test.md`。
