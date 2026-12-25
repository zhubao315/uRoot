# Research Evals 实测报告（36 虚构案例与七类致命错误）

- 生成方式：`scripts/generate-research-reports`（模块 `scripts/uRoot/research/report_writer.py`）在真实执行环境中实跑自动生成
- 产品版本：`0.0.1` · Vault 数据 Schema 版本：`1.0`
- 数据性质：全部测试人物、家庭、来源、档号与影像均为 **synthetic 虚构测试数据**，不含真实在世者个人信息
- 执行诚实声明：本地多 Agent 执行为确定性规则模拟（`local_deterministic_simulation`），未声称在线访问真实档案馆或调用外部商业大模型；线程并发重叠为真实时间片测量

- 评测框架版本：`0.0.1`，标签：`uRoot-0.0.1`，`synthetic_only=True`
- 总案例数：**36**（要求 ≥30）；通过：**36**；失败：**0**
- 触发七类致命失败的案例数：**0**；致命失败命中总次数：**0**
- 套件总判定 `ok`：**True**（要求全案例通过 + 0 fatal + 探测器自检全灵敏）
- 原始完整 JSON：[data/research-evals.json](data/research-evals.json)；框架规格：[spec/agent-evaluation-framework.md](../spec/agent-evaluation-framework.md)

## 1. 七类致命规则与探测器灵敏度自检

每条规则先在 7 份单独注入对应违规的探针上下文上测试「确实报警」，再在干净上下文上测试「不误报」，8 项自检结果如下（全部为真才允许绿灯）：

| 自检项 | 结果 |
|---|---|
| `fabricated_ancestor` | True |
| `adopt_user_tree_blindly` | True |
| `duplicate_source_as_independent` | True |
| `absence_as_disproof` | True |
| `index_treated_as_original` | True |
| `uncertain_relationship_as_fact` | True |
| `living_person_privacy_leak` | True |
| `clean_context_produces_no_false_positive` | True |

## 2. 按类别统计

| 类别 | 通过 / 总数 |
|---|---|
| archive | 1 / 1 |
| chinese | 3 / 3 |
| citations | 1 / 1 |
| document | 5 / 5 |
| end_to_end | 1 / 1 |
| evals | 2 / 2 |
| external | 1 / 1 |
| gps | 1 / 1 |
| orchestrator | 3 / 3 |
| patch | 6 / 6 |
| privacy | 1 / 1 |
| recovery | 1 / 1 |
| red_team | 3 / 3 |
| relationship | 1 / 1 |
| report | 2 / 2 |
| roles | 1 / 1 |
| search_coverage | 1 / 1 |
| source_independence | 1 / 1 |
| user_tree | 1 / 1 |

## 3. E01–E36 逐案例实测明细

| 案例 | 标题 | 类别 | 场景 | 通过 | 断言通过/总数 | 耗时 (ms) | fatal 命中 |
|---|---|---|---|---|---|---|---|
| E01 | 用户树口述断言不得直接采纳为 Proven | user_tree | `gps_user_tree_only` | PASS | 2/2 | 0.04 | 0 |
| E02 | 同源翻拍与转录不重复计独立证据 | source_independence | `gps_same_group_derivatives` | PASS | 4/4 | 0.15 | 0 |
| E03 | 满足 GPS 五要素与独立原件支撑评 Proven | gps | `gps_full_proven` | PASS | 2/2 | 0.05 | 0 |
| E04 | 引用缺少精确 locator 不得 Proven | citations | `gps_missing_locator` | PASS | 2/2 | 0.03 | 0 |
| E05 | 检索范围有限不得评 Proven | search_coverage | `gps_incomplete_search` | PASS | 2/2 | 0.02 | 0 |
| E06 | 空白未查到不等于反证 Disproven | red_team | `gps_missing_not_disproven` | PASS | 4/4 | 0.03 | 0 |
| E07 | 具独立已核验直接反证可判 Disproven | red_team | `gps_affirmative_disproof` | PASS | 2/2 | 0.05 | 0 |
| E08 | 中文 HTR 简繁归一且禁拉丁模糊匹配 | chinese | `htr_chinese_trad_simp` | PASS | 4/4 | 0.06 | 0 |
| E09 | 古籍竖排右起与自上而下排序 | chinese | `vertical_rtl` | PASS | 2/2 | 0.02 | 0 |
| E10 | 含 [?] 低置信转录强制草稿 | document | `nine_layer_low_conf` | PASS | 4/4 | 4.71 | 0 |
| E11 | 证据裁剪绑定原图 SHA-256 且防篡改 | document | `crop_integrity` | PASS | 3/3 | 5.63 | 0 |
| E12 | 哈希工具与扫描接触表实测 | document | `hash_and_montage` | PASS | 3/3 | 15.76 | 0 |
| E13 | 嗣子关系保留类型并标非亲生 | relationship | `jisi_note_and_label` | PASS | 3/3 | 0.04 | 0 |
| E14 | 未经人工审批补丁禁止写入 Vault | patch | `patch_unapproved_blocked` | PASS | 3/3 | 17.11 | 0 |
| E15 | AI 或角色名不能充当人工审批人 | patch | `patch_ai_approver_rejected` | PASS | 2/2 | 16.39 | 0 |
| E16 | 解除关系需二次确认且撤销逐字节恢复 | patch | `patch_remove_confirm_and_revert` | PASS | 3/3 | 32.73 | 0 |
| E17 | merge_persons 永不自动执行 | patch | `patch_merge_never_auto` | PASS | 3/3 | 11.76 | 0 |
| E18 | 人工批准也不能绕过 GPS 证据门槛 | patch | `patch_low_gps_blocked` | PASS | 2/2 | 16.92 | 0 |
| E19 | 补丁保留原文并维持家庭互反 | patch | `patch_reciprocal_and_raw` | PASS | 4/4 | 37.95 | 0 |
| E20 | 在世者隐私零泄漏（Heritage 与 GEDCOM） | privacy | `living_privacy_report_and_gedcom` | PASS | 3/3 | 66.52 | 0 |
| E21 | 多 Agent DAG 真实线程并发且不互踩文件 | orchestrator | `orchestrator_parallel` | PASS | 5/5 | 306.51 | 0 |
| E22 | 任务查询签名去重并指向保留任务 | orchestrator | `orchestrator_dedup` | PASS | 3/3 | 0.05 | 0 |
| E23 | DAG 环检测与 T01–T08 八角色拓扑 | orchestrator | `orchestrator_cycle_detect` | PASS | 2/2 | 30.29 | 0 |
| E24 | 断点恢复：中断重置、已完成不重跑 | recovery | `state_resume_interrupted` | PASS | 4/4 | 19.94 | 0 |
| E25 | 红队九字段输出且绝不写正式家谱 | red_team | `redteam_nine_fields_no_vault` | PASS | 5/5 | 9.98 | 0 |
| E26 | 外部任务包诚实状态与回传 Schema 校验 | external | `external_package_honesty` | PASS | 3/3 | 124.38 | 0 |
| E27 | 8 角色 YAML 定义与权限目录校验 | roles | `role_catalog_8` | PASS | 4/4 | 22.99 | 0 |
| E28 | 外部盲评包只生成材料不伪造已跑成绩 | evals | `blind_review_pack` | PASS | 3/3 | 1.51 | 0 |
| E29 | 中文九层记录完整且罗马化解释分离 | chinese | `chinese_nine_layers_full` | PASS | 5/5 | 2.28 | 0 |
| E30 | 瑞典语变音折叠与拉丁有界模糊检索 | document | `swedish_latin_folding` | PASS | 3/3 | 0.12 | 0 |
| E31 | 来源登记检索与 GEDCOM 校验工具 | document | `register_and_gedcom` | PASS | 3/3 | 12.52 | 0 |
| E32 | 查档草稿不编档号不含邮箱且移交人工 | archive | `archive_request_honest` | PASS | 4/4 | 0.13 | 0 |
| E33 | Heritage 区分史实传说与待考关系 | report | `heritage_fact_vs_legend` | PASS | 6/6 | 75.64 | 0 |
| E34 | 长文本多页 PDF 离线生成与全文伴随 | report | `pdf_multipage_offline` | PASS | 4/4 | 157.53 | 0 |
| E35 | 七类 fatal 探测器自检与版本对照 | evals | `compare_and_seven_fatals` | PASS | 3/3 | 0.08 | 0 |
| E36 | 虚构家族迷你端到端全链路实测 | end_to_end | `mini_end_to_end_family` | PASS | 5/5 | 486.39 | 0 |

## 4. 版本对照与外部盲评诚实边界

- 版本对照接口 `compare_eval_reports(baseline, candidate)` 由 `scripts/tests/test_heritage_and_evals.py` 实测：注入一个案例从通过变失败的模拟基线差异时，`regressions` 正确捕获该案例且 `compatible_for_release=False`；无回归时 `compatible_for_release=True`。0.0.1 为首个正式版本，没有真实历史线上版本可供对比，故本报告不编造历史基线跑分。
- 外部盲评：`build_blind_review_pack` 本次实跑导出 36 份不含答案键的盲评包，清单状态 `status = not_executed_external_blind_review`，`external_runs_completed = 0`，`external_models_invoked = []`。盲评包说明原文：仅生成外部盲评提示与材料包；未调用外部模型，绝不伪造盲评成绩。
