# GPS Evidence Framework 规格（0.0.1）

- 代码：`scripts/uRoot/research/evidence.py`（`evaluate_claim`、`evaluate_relationship`、`audit_evidence`）
- 关联：[source-independence.md](source-independence.md)、[red-team-research.md](red-team-research.md)、[agent-evaluation-framework.md](agent-evaluation-framework.md)

## 1. 评级对象与五级结论

GPS（Genealogical Proof Standard）五级结论常量 `constants.GPS_STATUSES`：

- `proven` — 已证实（Proven）
- `probable` — 很可能（Probable）
- `possible` — 可能（Possible）
- `unresolved` — 未解决（Unresolved）
- `disproven` — 已证伪（Disproven）

**评级粒度**：只针对单条 Claim（事实/身份命题）或 RelationshipClaim（关系命题）。`evaluate_claim()` 与 `evaluate_relationship()` 的返回对象中没有也不允许出现「人物总分」或「某人可信度百分比」。一个历史人物完全可能「生年 Proven、配偶关系 Possible、父亲关系 Unresolved」同时成立。

**`requested_status` 永不覆盖证据结论**：命题可带 `requested_status`（例如研究者的初步判断或保守期望），引擎把它原样放入返回的 `requested_status` 字段；若与实际计算不同则 `requested_status_ignored: true`，绝不因为它写了 `proven` 就越级，也不因它保守写 `possible` 而压低已满足五要素的评级。

## 2. 来源记录 12 字段契约

`evidence.normalize_source(record)` 校验并规范化以下字段（`SOURCE_FIELDS`）：

`artifact_id`（载体/文件 ID）、`source_id`（来源记录 ID，必填）、`originality`（原件层级）、`information_type`（信息性质）、`directness`（直接/间接）、`informant`（陈述人，可空）、`independence_group`（独立来源组，默认 `GROUP-<source_id>`）、`locator`（精确卷叶/页码/行号/档号定位）、`repository`（馆藏或保管处）、`sha256`（原件或影像二进制哈希，可空）、`transcription_status`（转录复核状态）、`verification_status`（核验状态，默认 `unverified`）。

受控词表（`constants.py`）：
- `ORIGINALITY_TYPES`：`original`, `image-of-original`, `official-copy`, `index`, `transcript`, `derivative`, `unknown`
- 支撑 Proven 的原件层级 `ORIGINAL_BACKED_ORIGINALITY`：`original`, `image-of-original`, `official-copy`
- `INFORMATION_TYPES`：`primary`, `secondary`, `derived`, `unknown`；`DIRECTNESS_TYPES`：`direct`, `indirect`, `circumstantial`, `unknown`
- `VERIFICATION_STATUSES`：`verified`, `partially_verified`, `unverified`, `failed_verification`
- 附加链字段 `derived_from`（派生来源 ID 或 artifact_id 列表）与 `citation`（引文文本）用于独立性归并与引用完整性判断。

## 3. GPS 五要素的可执行判定

`evaluate_claim()` 返回 `gps_elements` 字典，每项含 `passed: bool` 与可读的 `detail`：

1. **`reasonably_exhaustive`（合理穷尽检索）**：满足以下任一条件为 True——
   - `search_coverage.status == "reasonably_exhaustive"` 且 `repositories_searched` 中至少有 1 个具名且带检索范围 `scope` 的馆藏（或字符串具名条目），或 `search_log` 中有 ≥2 条带 `repository` 和 `scope` 的检索记录；
   - 未显式声明 `status: "limited"` 且 `search_log` 有 ≥2 个不同馆藏和 ≥2 种不同检索范围记录。
   仅写一句「查过了」或 `status: "limited"` 一律为 False。
2. **`complete_citations`（完整引用与核验）**：`source_ids` 非空且无未解析引用（未知/编造的来源 ID 记入 `unknown_refs`）；每个被引来源都能解析出非空 `locator`（来源记录本身或对应 citation 上的页/卷/行定位）与引用文本（`citation`/`quotation`/`source_citation` 至少一处非空，且必须有对应 `citations` 条目）；所有被引来源 `verification_status` 必须为 `"verified"`。任何来源未核验或缺 locator 均为 False。
3. **`analysis_correlation`（分析与关联比对）**：`analysis_note`（或 `analysis`）非空且长度 ≥ 20 字符（迫使研究者说明如何比对/换算/排除矛盾，而非只罗列链接），**且**按来源独立性归并后的独立来源根数量 `independent_count >= 2`。
4. **`conflict_resolution`（解决冲突）**：命题 `conflicts` 列表中没有 `disposition`（或 `status`）不在 `{"resolved", "explained"}` 中的未决冲突；且红队报告 `red_team.assessment` 不属于 `disproved` 或 `downgrade_recommended`。
5. **`sound_conclusion`（合理结论）**：主体（`subject_id`/`from_person`）、谓词 `predicate`、值 `value`（关系命题则为 `to_person`）完整，关系命题必须有合法非空 `relation_type`；无 `unknown_refs`。

## 4. 五级定级决策树（严格顺序）

1. **Disproven（已证伪）**：命题结构 `sound_ok` 且存在**积极反证**——显式 `disproven_by`（反证来源列表非空），或 `conflict_disposition == "disproved"`，或红队 `assessment == "disproved"` 且红队 `counter_evidence` 列表非空。**安全护栏**：若显式标记 `disproven_only_from_missing_records: true`，或 `disproven_basis` 含「仅因未查到」/`absence_only`，立即取消 Disproven（空白不能解释为否定）。
2. **Proven（已证实）**：五要素全部 `passed == True` **且**至少有一个 `originality` 属于 `ORIGINAL_BACKED_ORIGINALITY`（原件/原件影像/官方副本）且 `verification_status == "verified"` 的被引来源。纯 `index`/`transcript` 永远不满足 Proven。
3. **非 Proven 分支**：
   - 若红队 `assessment == "downgrade_recommended"`：有未决冲突或引用不完整则 `unresolved`，否则封顶 `possible`。
   - 若命题结构不完整或引用了不存在的来源 ID：`unresolved`。
   - 若有完整核验引用、独立组数 ≥2 且非纯索引、分析说明 ≥10 字符：`probable`（说明已有两组以上独立见证，但穷尽检索、深度分析或冲突闭合仍有缺口）。
   - 其余情况：只要有 ≥1 条带定位的可引来源且结构合理，封顶 `possible`（纯索引/转录来源同样只允许到 `possible`）；完全没有可定位来源则 `unresolved`。

## 5. 关系命题专项规则（`evaluate_relationship`）

- 输入 `relation_type` 取自 uRoot 的 7 类关系：`biological`、`adopted`、`step`、`foster`、`jisi`、`lineage_designated`、`unknown`。
- 返回额外字段 `relation_type` 与 `non_biological`（凡非 `biological` 均为 `True`）。对 `jisi` 评 `Proven` 的含义是「已证实此人为嗣子关系」，**绝不会把 `relation_type` 改写成 `biological`**。
- 若声明 `relation_type="biological"` 但显式 `explicit_biological_evidence: false`，则不允许输出 `proven`（降至 `possible`）。
- 写补丁层面对非亲生关系继续强制 `note`（见 `patch.py` 与 `heritage.py`），报告层对非亲生或 Possible/Unresolved 关系显示「待考」。

## 6. 批量审计输出

`audit_evidence(claims, relationships, sources)` 输出：`independence`（分组与循环信息）、`claim_ratings`、`relationship_ratings`、`status_counts`（五个等级各自计数）与 `warnings`（包括派生链循环警告，以及命题自带的 `asserted_independent_count` 与实际计算 `independent_count` 不符时的警告）。`ok` 在无派生循环时为 True。

## 7. 测试与实测位置

- 单元测试：`scripts/tests/test_gps_evidence.py`
- Eval 场景：`E01`–`E07`、`E13`（`evals/research-evals/`）
- 实测报告：`reports/evidence-engine-test.md`
