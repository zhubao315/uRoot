# DNA Research Engine Specification（DNA 导入与确定性分析引擎）

## 职责

`scripts/uRoot/dna/` 提供独立于 React 工作台的 DNA 数据层、导入适配器、确定性算法与 AI 研究编排。CLI 入口为 `scripts/dna-research`，校验入口为 `scripts/validate-dna`。

## 支持格式（第一阶段）

| 数据 | 文件 | 适配器 | 说明 |
|---|---|---|---|
| 匹配摘要 | CSV/TSV | `uroot`、`ancestrydna`、`23andme`、`myheritage`、`familytreedna`、`generic` | 自动识别表头；支持 `#` 注释行与虚构标记；必需列：匹配 ID + 共享 cM |
| 共享匹配 | CSV/TSV | `shared_matches` | `match_id + shared_match_id` 或 `match_a + match_b` |
| 染色体片段 | CSV/TSV | `segments` | 必需列：`match_id`、`chromosome`、`start_position`、`end_position`；`genome_build` 缺省为 `unknown` |
| 单倍群 | CSV/TSV | `haplogroups` | `lineage_type`（`y_dna`/`mt_dna`）与 `haplogroup` |

不实现网页爬虫、登录绕过或未经授权的第三方平台 API。原始基因型/测序文件（VCF/BAM/CRAM/FASTQ/FASTA/SAM/BED）直接拒绝。

## 导入流程

1. 格式识别（分隔符、表头、注释）→ 2. 字段映射 → 3. 平台与测试类型识别 → 4. 原始字段保留（直接标识符脱敏）→ 5. 规范化转换 → 6. 文件 sha256 → 7. 重复记录检测 → 8. 数据质量校验 → 9. 隐私过滤 → 10. 预览/人工确认（CLI 输出报告，工作台导入前预览）→ 11. 本地保存（DNA 层 YAML；敏感文件走加密）。

每次导入生成 `ImportReport`，记录 `rows_total/accepted/rejected/duplicates/warnings/errors` 与源文件哈希；原始文件不被覆盖。

## 确定性算法（版本 1.0）

- **cM 关系范围**：`relationship_ranges(total_cm)` 使用版本化粗略筛查区间（`uroot-internal-screening-envelope-v1`（0.0.8 更正；原 `isogg-shared-cm-screening-2024` 无官方出处，详见 `docs/roadmap/0.0.8-data-expansion/06_DNA_RESEARCH_SOURCE_PLAN.md`）），永远返回 `unique: false` 并附免责声明；同一 cM 可能对应多个关系，不能换算成唯一称谓或概率。
- **匹配统计**：`match_statistics()` 输出数量、总/均值/最大/最小 cM、平均最大片段、平均片段数、已关联人物数。
- **共享匹配聚类**：`cluster_matches()` 对共享匹配边（显式共享匹配行 + `shared_match_refs`）做连通分量（并查集），输出确定性 `DNACluster`。**共享匹配聚类不等于片段三角验证。**
- **片段重叠**：`segment_overlap()` 仅在同染色体且同 `genome_build` 时比较；跨版本返回 `comparable: false, reason: genome_build_mismatch`，不做隐式坐标转换。
- **三角验证**：`find_triangulations()` 要求 ≥3 个匹配者在同染色体、同参考基因组下两两片段重叠达到阈值；输出 `candidate` 状态与逐对检查，不宣称已确认共同祖先。
- **单倍群**：`haplogroup_summary()` 分别汇总 Y-DNA 与 mtDNA；`lineage_evidence_scope()` 明确 Y-DNA 只沿父系、mtDNA 只沿母系，mtDNA 不能支持父系关系；`haplogroup_lineage_conflicts()` 标记同一父系 Y 单倍群不一致。
- **质量控制**：`quality_flags()` 检测重复 match/segment、混合参考基因组、未知 build、孤立片段、缺失共享匹配、内婚制/家谱坍缩风险、低分辨率单倍群。
- **分析包**：`analyze_profile()` 汇总统计、聚类、三角验证、关系候选、单倍群与质量标记。

## AI 研究编排

- 阶段固定为 13 步：导入 → 质量检查 → 匹配归组 → 候选支系 → 家谱对照 → 档案检索规划 → 历史来源收集 → 支持/反证 → 命题生成 → GPS 与人工复核 → Proposed Patch → 人工批准 → 更新正式 Vault。
- `generate_hypotheses()` 每个假说包含 16 个必需字段（`hypothesis_id`、`people_involved`、`dna_data_refs`、`matches`、`segments`、`candidate_genealogical_paths`、`historical_sources`、`supporting_evidence`、`opposing_evidence`、`unresolved_questions`、`missing_data`、`reasoning_method`、`ai_model`、`ai_model_version`、`execution_mode`、`human_review_status`）。
- 本地执行模式明确标注 `local_deterministic_simulation`；自动假说 GPS 最高只到 `possible`/`unresolved`，不得自动升级；`proposed_patches` 为空，`can_modify_master_vault` 恒为 `false`，`merge_persons` 永不自动执行。
- `detect_prompt_injection()` 将 DNA/档案文本视为不可信输入，检测并隔离注入指令，不执行其中要求。
- `build_archive_research_plan()` 针对候选支系生成档案检索计划（族谱、户籍、地方志、墓志、移民档案），检索不到不等于反证。

## Evals

`dna_evals()` 运行 12 个纯虚构场景：同姓多支系、DNA 与家谱不一致、重叠共同祖先、内婚制高 cM、家谱坍缩、片段不完整、参考基因组不同、Y-DNA 冲突、mtDNA 不能支持父系、无有效三角验证、档案/年代冲突、Prompt Injection。评测重点是识别不确定性，而非追求确定答案。

## 版本

引擎版本 `0.0.7`；算法版本 `1.0`；关系参考表版本 `uroot-internal-screening-envelope-v1`（0.0.8 更正；原 `isogg-shared-cm-screening-2024` 无官方出处，详见 `docs/roadmap/0.0.8-data-expansion/06_DNA_RESEARCH_SOURCE_PLAN.md`）。所有计算保存算法版本、输入 ID 与输出报告，原始文件不被覆盖。
