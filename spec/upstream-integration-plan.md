# 上游方法吸收与集成路线规格（0.0.1）

- 法律与版权文件：`THIRD_PARTY_NOTICES.md`、根 `LICENSE`
- 关联：[agentic-research-architecture.md](agentic-research-architecture.md)、[agent-evaluation-framework.md](agent-evaluation-framework.md)、[family-report-generation.md](family-report-generation.md)

## 1. 两个参考上游与本次集成方式

uRoot 的 AI Research Engine 设计吸收了两个公开 MIT 许可项目的方法论思想：

1. **`sliday/genealogy-research`**（参考项目版权署名：`Copyright (c) 2026 Stas Kulesh`，MIT License）：
   主要借鉴**文献证据处理纪律**——扫描件哈希固化、接触表（montage）总览、证据坐标裁剪、检索日志登记、HTR/转录结果核验、证据引用定位与成品报告（PDF 构建）的可复核流水线。
2. **`mattprusak/autoresearch-genealogy`**（参考项目版权署名：`Copyright (c) 2026 Matt Prusak`，MIT License；根 `LICENSE` 亦保留此版权声明且哈希锁定不得修改）：
   主要借鉴**多角色研究编排与自治迭代边界**——把研究拆成角色化任务、DAG 依赖调度、红队反证、状态外化与断点恢复、以可测量指标驱动的评测循环，同时坚持「AI 不直写正式家谱、补丁必须人工审批」。

**本次 0.0.1 的实现方式：独立自研，未复制上游源代码。**

- `scripts/uRoot/research/` 下全部 19 个 Python 模块、`agents/roles/*.yaml`、`schema/research/*.json`、`evals/research-evals/E01`–`E36.json`、10 篇规格文档与测试代码均为本仓库独立编写；
- 没有从上述两个上游仓库逐文件拷贝源码，因此各文件头部不强制附带对应上游文件级版权行，但在根目录 `THIRD_PARTY_NOTICES.md` 中完整列出两位上游作者的版权行与 MIT 许可全文，向方法来源致谢并保持透明；
- 未来若维护者决定**直接移植或改写上游某个源文件**进入本仓库，必须在移植前核对上游仓库最新 LICENSE 文件：若上游文件本身含版权头，必须原样保留该文件版权头；同时在 `THIRD_PARTY_NOTICES.md` 增补「直接移植文件清单」与对应路径，并更新根 `LICENSE` 或 `NOTICES` 的许可合规说明（注意根 `LICENSE` 若受归档哈希或测试约束，优先新建 `THIRD_PARTY_LICENSES/` 目录存放完整副本而非破坏受保护文件）。

## 2. 方法到 uRoot 原生能力的映射表

| 上游方法概念 | uRoot 0.0.1 落地模块与接口 | 本地化改造重点 |
|---|---|---|
| 证据扫描与哈希链 | `docintel.hash_artifact` / `verify_artifact` / `evidence_crop` / `scan_montage` / `scan_log_update` | 所有裁剪框与接触表回写源图 `sha256`，防止「裁自哪张图说不清」 |
| 检索与查档闭环 | `docintel.register_search` / `archive_request_draft` | 检索记录直接服务 GPS 第 1 要素 `reasonably_exhaustive`；查档函只生成草稿（`not_sent`），验证码/登录/付费一律交人工 |
| 转录/释读核验 | `docintel.nine_layer_record` / `htr_search` / `vertical_order_sort` | 上游偏欧美拉丁文献，uRoot 新增**中文九层分离**、简繁异体表、竖排右起列序与**中文禁拉丁式模糊匹配** |
| 多 Agent 角色分工 | `agents/roles/*.yaml`（8 角色）+ `orchestrator.build_plan`（T01–T08） | 角色 YAML 模型无关（`model_agnostic: true`）、`can_modify_master_vault: false`，不绑定某家商业模型 |
| 自动迭代与搜索循环 | `orchestrator.execute_ready_tasks` + `tasks.deduplicate_tasks` + `query_signature` | 增加 DAG 拓扑分层、默认 4 线程（推荐 3–5）真实并发上限与查询签名去重，避免无限重搜 |
| 状态外化与恢复 | `state.py`（`research-state.md`、`save_checkpoint`、`resume_case`）+ `research-log.md` | 面向跨周/跨月真实查档：区分中断 `running`、待审 `needs_review`、等用户 `waiting_for_user` |
| 红队反思 | `redteam.run_red_team`（精确 9 字段） | 来源独立性硬检查、空白不等于否定、候选只来自给定候选池、独立报告目录、绝不写主库 |
| 评估与版本对比 | `evals.run_eval_suite`（36 虚构案例 + 7 fatal 自检）/ `compare_eval_reports` / `build_blind_review_pack` | 7 类家谱研究特有致命错误一票否决；外部盲评只出未执行包，绝不伪造外部跑分 |
| 谱系交付 | `heritage.build_heritage_report`（HTML/MD/PDF）+ `apps/family-atlas` | 离线自包含、在世者全字段级脱敏、非亲生关系标签、GPS 待考标注、迁徙不做假地理编码 |

## 3. 六层架构与 uRoot 既有资产的衔接

uRoot 没有把参考项目变成另一个平行工具，而是嵌入 uRoot 原有生态（六层对应见 [agentic-research-architecture.md](agentic-research-architecture.md)）：

- **01 Intake / 输入层**：直接读取 uRoot 14 类实体 Vault（`schema_version: "1.0"`），复用 `calendar_convert`、`name_match`（永不自动合并）、`place_resolve` 和方言罗马字表；用户自带家谱树只作为**线索（lead）**，不能凭用户树断言直接 Proven。
- **02 Orchestrator**：`scripts/research` CLI 提供 `case`、`plan`、`run`、`export-packages`、`ingest-result`、`resume` 等子命令；本地执行明确标记 `local_deterministic_simulation`。
- **03 Evidence & Proof**：`evidence.py` 五级 GPS + 独立性并查集 + `patch.py` 五级风险提案与撤销。补充并修复了 `scripts/uRoot/gedcom.py` 在世者姓名可能经来源引文泄漏的问题。
- **04 Research Knowledge Base**：主库保持 Obsidian Markdown/YAML；Case 内 JSON/YAML 为过程主数据，7 个 CSV 可再生；24 篇原有国际档案指南 SHA-256 内嵌校验、21 篇新增华人指南、21 个编号提示词（`prompts/00`–`20`）均保持不变。
- **05 Family Atlas**：`apps/family-atlas` 继续只读消费 GEDCOM 或 Vault，不参与自动合并；Heritage HTML 提供另一种单文件离线谱系阅读方式，两者互补。
- **06 Deliverables**：Heritage 三格式与既有 `gedcom_export`（7.0.18 / 5.5.1）并行，共享隐私排除与 `PEDI OTHER` / 非亲生关系表达。

## 4. 0.0.1 之后的集成演进计划（里程碑 M1–M4）

版本号从 `0.0.1` 起步，路线图不再用 `v1.1` 充当当前产品版本（后续里程碑代号见 `spec/07_implementation_roadmap.md`）：

- **M1（0.0.x 系列）——真实外部模型连接器与文献 OCR 后端接入**：在 `external_packages` 协议之上提供可选的本地/私有 LLM runner 适配器（仍要求 `execution_attestation`、角色输出 Schema 校验与 `needs_review` 人工关卡）；接入真实 HTR/OCR 后端输出置信度框供 `nine_layer_record` 消费，所有 `[?]` 仍强制 `draft`/`lead`。
- **M2（0.1.0 候选）——在线目录辅助检索（只读）与地理编码**：在用户提供合规网络与凭据且明确确认的前提下，为 `archive_researcher` 增加只读公开目录查询工具，检索结果自动写入 `search_log` 与 `sources.csv`（`verification_status` 初始 `unverified`）；迁徙路线可选离线/明确来源的地理编码，未编码时继续如实标注。
- **M3（0.1.x 系列）——外部盲评实跑与基准库扩容**：由维护者实际调用独立外部模型运行 `build_blind_review_pack` 产出的盲评包，把人工评分明细入库，并把盲评状态更新为真实的执行记录；新增更多方言罗马字、港澳与东南亚华人档案评测场景。
- **M4（长期）——家族协作与审计可视化**：为 Proposed Patch diff、红队报告与断点恢复提供本地 Web 审核台，支持多位家族成员在离线局域网内分别批注提案；任何合并与删除仍需双人确认。

## 5. 不可妥协的持续约束

无论未来集成哪个上游的新版本或哪种模型：

1. 未经用户明确要求绝不 `git push`；提交前必须通过全部校验脚本与 pytest；
2. 24 篇原有指南逐字节不动；`prompts/` 顶层编号始终只含 `00`–`20`（新增研究提示词若需入库须放独立目录如 `prompts/research/` 或角色 YAML 内嵌 instructions，不挤占顶层编号校验）；
3. 不把普通提示词、本地模拟或导出未执行的任务包伪装成已完成的多 Agent 在线检索；不编造人物、网址、档号或档案检索结果；
4. 不削弱 `privacy.py` 的隐私正则与在世者脱敏测试；产品版本号继续遵循语义化版本规范从 `0.0.1` 递增，数据 schema 版本与产品版本解耦。
