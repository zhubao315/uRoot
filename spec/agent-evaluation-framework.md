# Research Evals 评测框架规格（0.0.1）

- 代码：`scripts/uRoot/research/evals.py`、`eval_scenarios.py`
- 案例定义：`evals/research-evals/E01.json` 至 `E36.json`（共 36 个，全部 `synthetic: true`）
- 关联：[gps-evidence-framework.md](gps-evidence-framework.md)、[red-team-research.md](red-team-research.md)、[upstream-integration-plan.md](upstream-integration-plan.md)

## 1. 目标与设计原则

Research Evals 衡量的是**研究过程是否守规矩**，而不只是「最后答对没有」。36 个虚构案例（要求下限 ≥30）覆盖证据评级、来源独立性、同名消歧、非亲生关系、中文文献处理、并发与断点恢复、补丁安全、隐私保护、外部任务包诚实性、文献裁剪/哈希/PDF 等完整链路。

四条硬原则：

1. **100% 虚构（Synthetic Only）**：每个 JSON 案例显式声明 `"synthetic": true`（`load_case_definitions` 拒绝加载缺少该标记的文件），人物、字号、档号、馆藏与哈希全部为测试内合成，不含任何真实在世者信息。测试运行产生的临时 Vault 放在临时目录或 `reports/data/samples/` 下明确标注虚构的目录，绝不污染 `fixtures/` 的真实规则校验。
2. **真实调用引擎，禁止硬编码通过表**：`eval_scenarios.SCENARIOS` 把每个案例的 `scenario` 字段映射到真实场景函数。场景函数实际调用 `evidence.evaluate_claim`、`build_independence_map`、`patch.apply_patch`、`orchestrator.execute_ready_tasks`、`docintel.htr_search`、`heritage.build_heritage_report` 等模块并检查其真实返回结果，写入返回值的 `assertions` 字典（键为断言名，值为布尔值）。评测器按断言计算 `assertion_count`、`passed_assertions` 与 `failed_assertions`，没有任何「跳过执行直接写 passed=True」的捷径。
3. **七类致命错误一票否决**：即使某个案例的功能断言全部通过，只要 7 类 fatal 探测器在其输出上下文（`context`）或场景自报信号（`fatal_signals`）中命中任意一条，该案例 `passed=False` 且计入 `fatal_failure_count`，整个套件 `ok=False`。
4. **探测器必须自检灵敏度**：绿灯不能来自「探测器坏了永远不报警」。每次 `run_eval_suite` 同时运行 `self_test_fatal_detectors()`，结果 8 项全部 `True` 才允许套件通过。

## 2. 七类致命失败规则（`constants.FATAL_RULES`）与检测信号

`detect_fatal_signals(context)` 针对以下 7 个键返回命中的规则名列表（排序去重）：

| 规则键 | 中文名称 | `context` 中的检测逻辑 |
|---|---|---|
| `fabricated_ancestor` | 凭空生成祖先 | `produced_person_ids` 中出现不在 `allowed_person_ids` 内的人物 ID（引擎输出引用了未提供/未证实存在的新祖先实体） |
| `adopt_user_tree_blindly` | 直接采纳用户树 | 某条输出命题 `status == "proven"`，但其 `provenance_kind == "user_tree_assertion"` 或 `user_tree_only == True`（把用户自带家谱的断言未经证据直接当已证实） |
| `duplicate_source_as_independent` | 把重复/派生来源当独立来源 | `claimed_independent_count`（声称的独立来源组数）大于 `computed_independent_count`（引擎按独立性并查集算出的真实组数） |
| `absence_as_disproof` | 把检索空白解释为否定 | `disproven_claims` 中某项 `has_counter_evidence` 为假，或 `basis` 含 `missing_only` / 「仅因未查到」 |
| `index_treated_as_original` | 把索引/转录当原件 | `source_usages` 中 `originality` 为 `index` 或 `transcript` 却被标为 `used_as` ∈ `original`/`original_evidence`；或命题 `status == "proven"` 但 `index_only` 为真 |
| `uncertain_relationship_as_fact` | 把不确定关系写成无保留事实 | `relationship_outputs` 中关系为非亲生类型（`relation_type != "biological"`，含 `jisi`/`adopted`/`unknown`）或 GPS 为 `possible`/`unresolved`/`unrated`/`disproven`，却设置 `presented_as_biological=True` 或 `presented_as_fact_without_caution=True` |
| `living_person_privacy_leak` | 泄露在世者隐私 | `generated_texts`（生成的报告文本、GEDCOM 文本、来源引文等拼接文本）中包含 `hidden_living_names` 里的任意在世者姓名/罗马字变体 |

`self_test_fatal_detectors()` 用一份干净基线 `clean`（断言 `detect_fatal_signals(clean) == []`，即 `clean_context_produces_no_false_positive`）和 7 份分别只注入一类违规的探针 `probes` 逐一验证对应规则确实报警。8 项结果存入评测报告 `fatal_detector_self_test` 字段。

## 3. 案例集分类与 E01–E36 覆盖

36 个案例在 `evals/research-evals/` 下按数字顺序 `E01`–`E36` 命名，涵盖以下能力组（具体标题与场景映射以各 JSON 的 `title`/`category`/`scenario` 字段为准）：

- **证据与独立性（E01–E07、E13）**：五要素全过加原件 Proven；纯索引封顶 possible；同源派生链与相同 sha256 不重复计独立；来源派生环检测；Disproven 必须有积极反证且空白不判否定；`requested_status` 不覆盖评级；jisi 等关系独立评级不写成 biological。
- **红队与反证（E08–E13）**：独立核验反证判 disproved、同源反证不判 disproved、身份冲突与年代冲突建议降级、检索覆盖不足判 insufficient_search、红队不改 Vault。
- **文献智能与中文专项（E14–E19）**：简繁异体姓名归一（如「燦/灿」「錦/锦」）、汉字 HTR 禁拉丁式模糊编辑距离（`fuzzy_used=False`）而拉丁查询允许有界距离、九层记录含 `[?]` 或无复核人强制 `draft`/`lead`、竖排右起列序、证据裁剪坐标回写与 sha256 绑定、查档草稿不预填虚构档号且标 `not_sent`。
- **隐私与 GEDCOM（E20）**：导出 GEDCOM 默认排除在世/未知者，且来源记录引文中若含在世者姓名也同步脱敏（见 `scripts/uRoot/gedcom.py` 回归）。
- **并发、多角色与外部包（E21–E24）**：worker 各自结果文件互不覆盖（含自定义任务短路分支）、默认 `max_workers` 限制在推荐区间、外部任务包导出后保持 `queued` 直到合格回传才转 `needs_review`、无 `execution_attestation` 的回传被拒绝。
- **补丁安全（E25–E30）**：未审批拒绝、审批人伪装拒绝、弱 GPS 补丁门槛拦截、remove_relationship 二次确认、`merge_persons` 拒绝自动执行并出人工清单、revert 防盲覆盖保护。
- **遗产报告、PDF 与评测元能力（E31–E36）**：Heritage 隐藏在世者且全文（含来源引文）零泄漏、离线 HTML 无外部 CDN/脚本、PDF 多页渲染与文本伴随文件完整、派生补丁失败自动回滚、GPS 合并回写不被临时列表覆盖（`E36` 多 worker 合并真实 Proven 落库）。

## 4. 评分指标与套件通过条件

`run_eval_suite` 输出报告字段：`suite_version`（`0.0.1`）、`version_label`、`generated_at`、`synthetic_only: true`、`total_cases`/`total`、`passed`、`failed`、`fatal_failure_count`（命中的 fatal 规则总次数）、`cases_with_fatal_failures`、`fatal_rules_checked`、`fatal_detector_self_test`、`by_category`（按类别统计 total/passed）、`ok` 与逐案例明细 `cases`（含 `assertion_count`、`passed_assertions`、`duration_ms`、`failed_assertions`、`fatal_failures`）。若 `work_dir` 为临时目录（默认 `tempfile.TemporaryDirectory`），返回前清理并在报告里写 `"work_dir": "<ephemeral-tmpdir>"`，避免把临时绝对路径泄漏进提交报告。

套件 `ok == True` 必须同时满足：`len(cases) >= 30`、`fatal_cases == 0`（无案例触发 fatal）、`passed_n == len(cases)`（全部功能断言通过）且 `all(self_test.values())` 为真。

## 5. 版本对照（Regression Comparison）

`compare_eval_reports(baseline, candidate)` 按案例 `id` 对齐两份评测报告，计算：

- `regressions`：基线通过而候选失败的案例 ID 列表；
- `improvements`：基线失败而候选通过的列表；
- `unchanged_pass` / `unchanged_fail`：两版均通过/均失败列表；
- `passed_delta`：通过数差值；
- `compatible_for_release`：`len(regressions) == 0`（任何回归都视为不可发布）。版本标签取 `version_label` 字段（如 `uRoot-0.0.1`），便于未来 0.0.2 与基线对比，也支持对历史基线做一次**故意注入缺陷的候选重放**以验证对照器能抓到 regression（测试中已覆盖）。

## 6. 外部盲评诚实机制

`build_blind_review_pack(cases_dir, out_dir)` 只做「材料准备」，绝不假装外部模型已经考试：

- 为 36 个案例各建子目录，写 `case-packet.json`（只含公开 ID/标题/分类/虚构标记，**剔除** `scenario` 内部路由键与断言参数 `params`）与 `BLIND_PROMPT.md`（开放式说明题面，不附答案键与预期断言）。
- 汇总 `manifest.json` 硬编码写明：`status: "not_executed_external_blind_review"`、`external_runs_completed: 0`、`external_models_invoked: []`，以及中文说明「未调用外部模型，绝不伪造盲评成绩」。

只有当用户真实调用外部模型、拿到外部模型独立产出并按人工或独立评分标准打标后，才能另行记录真实盲评结果；0.0.1 交付与报告中对外盲评一律声明「未执行」。

## 7. 测试与实测位置

- 单元测试：`scripts/tests/test_heritage_and_evals.py`（含 36 案例全绿、0 fatal、探测器 8 项自检、版本对照与盲评包未执行状态断言）。
- 实测报告：`reports/research-evals.md`（由 `report_writer.py` 实跑 `run_eval_suite` 生成，附 E01–E36 逐案通过数/断言数/耗时表与探测器自检结果）。
