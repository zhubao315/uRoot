# uRoot Research Roles（8 个角色定义）

本目录定义 Global Genealogy AI Research Engine 的 8 个研究角色。设计详见 [spec/agentic-research-architecture.md](../../spec/agentic-research-architecture.md) 与 [spec/research-orchestrator.md](../../spec/research-orchestrator.md)。

## 角色清单

| 文件 | 代码 | 角色 | 中文名 | 核心职责 |
|---|---|---|---|---|
| `chief_researcher.yaml` | T01 | Chief Researcher | 首席研究员 | 拆解研究问题与 DAG、控制并发与停止条件 |
| `family_line_researcher.yaml` | T02 | Family Line Researcher | 支系研究员 | 世系、字辈、房支与嗣子/出继候选关系 |
| `archive_researcher.yaml` | T03 | Archive Researcher | 档案研究员 | 馆藏计划、检索日志、查档草稿（不代过验证码） |
| `document_analyst.yaml` | T04 | Document Analyst | 文献分析员 | 哈希、裁剪、接触表、九层转录与中文检索 |
| `identity_analyst.yaml` | T05 | Identity Analyst | 身份辨析员 | 同名消歧、方言罗马字、年代与地名核对 |
| `red_team_researcher.yaml` | T06 | Red Team Researcher | 红队反证研究员 | 专司反证、替代候选与来源依赖，禁止改家谱 |
| `evidence_auditor.yaml` | T07 | Evidence Auditor | 证据审计员 | GPS 五要素评级、来源独立性与补丁草案 |
| `family_historian.yaml` | T08 | Family Historian | 家族史撰写人 | 离线报告、脚注、史实与传说分离 |

## 硬约束

- **角色不绑模型**：所有 YAML 均 `model_agnostic: true`，执行器由运行配置或外部任务包决定。
- **零直写主库权限**：8 个角色全部 `can_modify_master_vault: false`，并在 `forbidden_actions` 中显式禁止未经批准修改正式家谱；Red Team 额外禁止 `modify_official_family_tree`。
- **YAML 字段契约**：由 `scripts/uRoot/research/roles.py` 加载与校验（恰好 8 个角色、代码 T01–T08 唯一、必需字段齐全、工具名在注册表内、schema required 列表非空）。可用 `scripts/validate-research` 复核。
- **YAML 不是提示词占位符**：`instructions` 与 `input_schema`/`output_schema` 会被 Orchestrator 写入外部任务包（`external_task_packages`），也会被 `validate-research` 在 CI 中实际解析检查。
