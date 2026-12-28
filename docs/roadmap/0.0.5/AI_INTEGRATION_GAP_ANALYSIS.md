# uRoot 0.0.5 · AI 集成断点分析（Prompt 01）

> 基线：`9454ef6`（0.0.4）
> 目的：讲清「AI 寻根研究平台」与当前实现之间的真实差距，避免 0.0.5 扩大能力宣称，并为 0.0.6+ 的 AI 能力排序提供依据。
> 依据：`scripts/uRoot/research/orchestrator.py`、`tasks.py`、`roles.py`、`agents/roles/*.yaml`、`README.md` 诚实边界段。

## 1. 四类执行方式的现状

| 执行方式 | 定义 | 当前状态 | 代码证据 |
|---|---|---|---|
| 真实 AI 调用 | 引擎内直接调用本地/云端模型 API | **未实现** | 无 `api_key` / `openai` / `anthropic` / HTTP 客户端；`requirements.txt` 仅 `pyyaml pytest pillow` |
| 确定性模拟 | 本地规则引擎按固定逻辑产出候选与评级 | **已实现** | `orchestrator.py:_local_handler` 固定 `execution_kind = "local_deterministic_simulation"`，`execute_ready_tasks` 默认同类标注 |
| 外部任务包 | 导出 prompt + schema，交外部/人工执行后回传信封 | **已实现（桥接）** | `export_task_packages` 写 `model_agnostic: True`、`【实际模型或工具】`、`【执行摘要/运行日志哈希等证明，不得留空】`；`ingest_external_result` 强制 `executor_label` + `execution_attestation` 并强制 `needs_review` |
| 人工执行 | 人工审批补丁、人工核验、线下查档 | **已实现** | Proposed Patch 人工审批链、`validate_vault` 失败回滚、`merge_persons` 永不自动执行 |

## 2. 断点点位

### 断点 A：角色与模型之间没有适配器
- 8 个角色 YAML 声明 `model_agnostic: true`、`can_modify_master_vault: false`，是**模型无关的行为契约**。
- `tasks.py:make_task` 有 `assigned_model` 字段，但没有任何代码消费它去路由到具体模型。
- 结论：角色体系已就绪，缺的是「角色 prompt → 模型适配器 → 结构化回执」这一层。

### 断点 B：编排器只有本地确定性 handler
- `orchestrator.py` 的 DAG 规划、有界 4 线程并发、断点恢复、依赖状态机都已实现。
- 但任务执行节点 `_local_handler` 只做确定性规则模拟，并可导出外部任务包；它不会主动发起模型请求。
- 结论：调度骨架完整，缺「执行后端可插拔」。

### 断点 C：前后端没有运行时通道
- Python 引擎（CLI/文件驱动）与 TypeScript 研究工作台（浏览器 PWA）之间**只有文件交换**（GEDCOM / Vault Markdown / ZIP / `.uroot`）。
- 工作台无 AI 交互面板、无任务提交、无 Case 状态回显；它是只读浏览器。
- 结论：客户端是「研究资料浏览器」，不是「AI 研究控制台」。

### 断点 D：数据双向能力缺失
- 方向仅 `Python 引擎 → Vault/GEDCOM → 工作台只读展示`。
- 工作台不能把研究操作写回正式 Vault；官方写入口仍是 `scripts/research` + Proposed Patch 人工审批。
- 结论：这是**刻意的安全设计**（在世者隐私与正式库完整性），不是缺陷；但需在文档中说明，避免被误解为「双向同步」。

### 断点 E：证据与 AI 输出之间靠人工审核衔接
- 外部任务包回传后强制进入 `needs_review`，GPS 评级与补丁审批均需人工确认。
- 这是「不把 AI 输出当作已证事实」的落地机制，应保留。
- 结论：AI 集成的目标不是绕过审核，而是**减少人工重复劳动、提高候选质量**，审核链不可削弱。

## 3. 与 0.0.5 方案「AI 新能力」的对照

| 用户帖提及方向 | 0.0.5 是否做 | 归属版本 | 价值/风险 |
|---|---|---|---|
| 统一产品与品牌、收敛入口 | ✅ 是 | 0.0.5 | 高价值、低风险 |
| Local Research Runtime（本地模型运行时） | ❌ 否 | 0.0.6+ | 高价值、中风险（依赖、算力、离线体积） |
| AI Research Engine 2.0（真实 AI 调用） | ❌ 否 | 0.0.6+ | 最高价值、最高风险（成本、幻觉、隐私） |
| 多模态档案与混合检索 | ❌ 否 | 0.0.7+ | 高价值、高复杂度 |
| 证据知识图谱 | ❌ 否 | 0.0.7+ | 中高价值 |
| AI 治理与评测 | ❌ 否 | 0.0.8+ | 必需配套（先有真实 AI 再谈治理） |

## 4. 0.0.5 的诚实表述建议

面向用户页面与 README 统一表述为：

> uRoot 的研究引擎提供六层架构、8 个模型无关角色、GPS 五级证据治理与人工审批补丁链。当前本地运行为**确定性规则模拟**，可导出**外部任务包**接入你自己的模型或人工执行并强制回传执行证明与人工审核；**引擎内真实 AI 调用与本地模型运行时正在规划中，尚未作为已实现能力发布**。

禁止将 `local_deterministic_simulation` 写成「AI 已自动完成查档/推理」，禁止伪造外部在线查档或盲评成绩。

## 5. 0.0.6+ AI 集成的前置条件（清单）

1. 模型适配器抽象层（OpenAI 兼容 / 本地 Ollama / 自定义端点），密钥仅本地、不入库、不进公开仓库。
2. 角色 prompt 编译与结构化输出 Schema 绑定（复用现有 `schema/research/`）。
3. `assigned_model` 路由与 `execution_kind` 扩展（新增 `real_ai_call`，与 `local_deterministic_simulation`、`external_task_package` 并列）。
4. 成本/超时/重试/离线降级策略；默认本地优先与隐私开关。
5. 真实 AI 结果一律 `needs_review`，沿用 GPS 评级与 Proposed Patch 人工审批，不削弱校验。
6. AI 治理与评测（36 Evals 扩展 + 红队反证 + 幻觉检测）作为发布门槛。
