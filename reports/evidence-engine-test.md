# Evidence Engine（GPS 与来源独立性）实测报告

- 生成方式：`scripts/generate-research-reports`（模块 `scripts/uRoot/research/report_writer.py`）在真实执行环境中实跑自动生成
- 产品版本：`0.0.1` · Vault 数据 Schema 版本：`1.0`
- 数据性质：全部测试人物、家庭、来源、档号与影像均为 **synthetic 虚构测试数据**，不含真实在世者个人信息
- 执行诚实声明：本地多 Agent 执行为确定性规则模拟（`local_deterministic_simulation`），未声称在线访问真实档案馆或调用外部商业大模型；线程并发重叠为真实时间片测量

规格：[spec/gps-evidence-framework.md](../spec/gps-evidence-framework.md)、[spec/source-independence.md](../spec/source-independence.md)、[spec/red-team-research.md](../spec/red-team-research.md)。实现代码：`evidence.py` 与 `redteam.py`。原始探针结果存于 [data/evidence-probes.json](data/evidence-probes.json)。

## 1. 五级结论粒度与五要素实测

五级结论集合 `proven, probable, possible, unresolved, disproven` 仅落在 Claim 与 Relationship 上，从不输出人物总分。

| 实测探针 | 实测输出 | 结论说明 |
|---|---|---|
| 五要素全齐 + 2 个独立原件/影像组 + 核验引用（并附 `requested_status: disproven`） | status=`proven`，五要素通过 `5/5`，`requested_status_ignored=True` | 调用方期望状态不越权改写证据结论 |
| 纯检索索引（index）来源 + 引用齐全 | status=`possible` | 纯索引/转录永远封顶 Possible，不能 Proven |
| 只引用 1 组来源（独立组不足） | status=`possible`，未过要素 `analysis_correlation` | 分析关联与穷尽互证要素拦截 |
| 3 条派生链 + 1 条同 sha256 重复件（输入 4 个不同来源标签） | 归并后独立组 `1` 组 | `independence_group` + `derived_from` 传递闭包 + `sha256` 归并真实生效 |
| 标记 `disproven_only_from_missing_records=True`（仅因没查到） | status=`proven`（非 disproven：`True`） | 检索空白绝不解释为否定 |
| 具积极独立反证来源 `disproven_by` | status=`disproven` | Disproven 必须建立在积极反证之上 |
| 嗣子（jisi）关系命题满足证据门槛 | GPS=`possible`，relation_type=`jisi`，non_biological=`True` | Proven 的是「嗣子关系」，不改写为 biological |
| 派生链互相引用成环（X↔Y） | audit ok=`False`，检出环数 `1` | 循环保守并组并在审计中显式报警 |

## 2. Red Team 红队实测（精确 9 字段与不改主库）

- 输出字段数 `9`（契约固定 9 字段，Schema `additionalProperties: false`）：`alternative_candidates, assessment, chronology_conflicts, counter_evidence, hypothesis_under_test, identity_conflicts, missing_records, recommended_tests, source_dependencies`。
- 探针输入（转录派生索引、年代异常 1790 早于出生 1842、候选池存在生年差 1 年的同名者、缺少户籍档案类别）得到 `assessment = downgrade_recommended`；替代候选 `1` 条，其中高度身份冲突 `1` 条，来源依赖组 `1` 组。
- 对 `missing_records` 的固定释义原文：`未检索或未查到该类记录；空白不等于否定（absence is not disproof）`。
- 单元测试已断言：红队执行前后 Vault 全部 Markdown 文件 SHA-256 完全不变，报告只写入 Case 的 `agents/red-team/`。

## 3. A/B/C 三家族证据评级与补丁门禁实测

| 家族 | Claim 状态分布 | 关系状态分布 | 独立性组数 | 未审批补丁被拒 | 弱 GPS 补丁被门槛拦截 | 撤销逐字节一致 | 应用后/撤销后 Vault 校验 |
|---|---|---|---|---|---|---|---|
| A（虚构） | `{"proven": 1, "possible": 1}` | `{"REL-A-JISI": "possible"}` | 2 | 1 | 1 | 1 | True / True |
| B（虚构） | `{"proven": 1, "possible": 1}` | `{"REL-B-FATHER": "possible"}` | 2 | 1 | 1 | 1 | True / True |
| C（虚构） | `{"proven": 1, "possible": 1}` | `{}` | 2 | 1 | 1 | 1 | True / True |

补充撤销防护实测（[data/agent-workflow-probes.json](data/agent-workflow-probes.json) 中 `patch_live_probe`）：`revert_patch` 在应用后无外部人工改动时把主库逐字节恢复到应用前哈希：True。

相关 pytest：`scripts/tests/test_gps_evidence.py`（12 项）与 `scripts/tests/test_research_case_patch.py`（6 项），全部通过：True。
