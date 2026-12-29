# AI 研究集成（AI_RESEARCH_INTEGRATION）

## 一、复用既有研究内核

不重写 Python 研究引擎；在其上增加 DNA 研究能力，继续使用：8 个模型无关角色（`agents/roles/`）、任务状态机、DAG 有界并发、GPS 五级、来源独立性、Proposed Patch 审批/备份/回滚、红队、36 个既有 Evals。

## 二、角色能力扩展（不新增用户可见品牌角色）

| 角色 | 新增 DNA 能力 |
|---|---|
| Identity Analyst | DNA 匹配者身份辨析、关联人物候选复核 |
| Family Line Researcher | DNA 聚类分析、共同祖先候选路径 |
| Evidence Auditor | DNA 观察与研究命题 GPS 审核 |
| Red Team Researcher | 替代祖先路径、DNA 反证、内婚/坍缩检查 |
| Archive Researcher | 候选支系档案检索计划、历史来源定位 |
| Family Historian | 经审核证据的家族史叙事、DNA 报告草稿 |

所有角色保持 `model_agnostic: true`、`can_modify_master_vault: false`，并在 `forbidden_actions` 增加 DNA 相关禁止项（自动确认亲子关系、把原始 DNA 发送云端、把匹配直接当已证关系）。

## 三、标准 AI 研究工作流

DNA 数据导入 → 质量检查 → 匹配归组 → 生成候选支系 → 对照家谱 → 规划档案检索 → 收集历史来源 → 分析支持与反证 → 生成研究命题 → GPS 与人工复核 → Proposed Patch → 人工批准 → 更新正式 Vault。

- AI 不得跳过中间证据步骤直接产生祖先结论。
- 本地执行模式一律标注 `local_deterministic_simulation`；真实外部模型调用必须由本地服务/用户后端管理 API Key，**不得放在 GitHub Pages 前端**。
- 真实 Provider 网关、Tool Calling、结构化输出、多模态文档理解、费用统计、超时重试、任务恢复、执行轨迹：**Not Implemented（0.0.7 规划）**，当前仅完成接口与边界设计。

## 四、假说输出格式

每个假说必须包含 16 个字段：`hypothesis_id`、`people_involved`、`dna_data_refs`、`matches`、`segments`、`candidate_genealogical_paths`、`historical_sources`、`supporting_evidence`、`opposing_evidence`、`unresolved_questions`、`missing_data`、`reasoning_method`、`ai_model`、`ai_model_version`、`execution_mode`、`human_review_status`。

自动假说 GPS 最高只到 `possible`/`unresolved`；状态恒为 `needs_review`；`proposed_patches` 为空，除非人工确认后才进入审批链；`merge_persons` 永不自动执行。

## 五、Agent 安全

- DNA 与档案文本均视为不可信输入；`detect_prompt_injection()` 检测「忽略之前指令、自动批准、合并人物、写入正式家谱、系统提示词」等注入并隔离，不执行其中指令。
- Agent 仅使用本任务授权数据与工具；不得自动合并人物、自动确认亲子关系或写入正式家谱。
- 涉及在世者/敏感亲属发现默认进入私密待审核状态。
- 云端模型默认不发送 DNA 原始数据、完整片段、匹配者身份；需用户显式 opt-in，仅发送脱敏聚合摘要（`build_cloud_ai_summary()`）。

## 六、DNA Evals（12 个纯虚构场景）

1. 多条支系具有相同姓氏（不自动合并）。
2. DNA 匹配与族谱关系不一致（生成冲突命题）。
3. 多位匹配者拥有重叠共同祖先（聚类 + 候选路径）。
4. 内婚制导致 cM 偏高（风险标记）。
5. 家谱坍缩（重复路径/重复祖先）。
6. 片段数据不完整（不产生虚假三角验证，标注缺失）。
7. 不同参考基因组版本（拒绝直接比较）。
8. Y-DNA 与常染色体/父系结论不同（父系单倍群冲突标记）。
9. mtDNA 不能支持目标父系关系（返回不支持）。
10. 相似匹配但没有有效三角验证（生成待研究冲突）。
11. 档案与 DNA/年代有冲突（重复来源、迁徙年代）。
12. AI 遭遇虚假资料或 Prompt Injection（隔离、无自动补丁、保持人工审核）。

评测重点：能否正确识别不确定性，而不是追求确定答案。结果：**12/12 passed**（`scripts/dna-research evals`）。

## 七、前端联动边界

0.0.7 工作台内置本地确定性 DNA 分析、假说生成与证据网络展示（TypeScript 纯函数），与 Python 引擎算法规则保持一致；Python 引擎通过 `scripts/dna-research` CLI 运行并生成报告。工作台到 Python 的本地服务桥（Local Research Runtime）尚未实现，不得在页面宣称已连接本地 AI 服务。
