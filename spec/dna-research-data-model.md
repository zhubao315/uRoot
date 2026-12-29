# DNA Research Data Model Specification（DNA 研究数据层，schema 1.0）

## 定位

uRoot DNA Research Data Layer 是独立、可版本化的扩展数据层，与 Vault Schema 1.0 解耦。它**不修改** `people/`、`families/`、`sources/`、`places/`、`migrations/`、`events/` 的字段语义，也不把 DNA 字段塞进 GEDCOM 的 `Person`/`Family` 结构。DNA 数据通过稳定 ID（`profile_id`、`match_id`、`person_ref`、`source_ref`）与人物、家谱关系和档案来源关联。

## 目录布局

```text
<vault>/dna-research/
├── _meta/dna-schema.yml       # schema_version: "1.0"、raw_genotype_allowed: false
├── consent/                   # 知情授权记录
├── kits/                      # DNAProfile 测试档案
├── matches/                   # DNAMatch 匹配记录
├── segments/                  # DNASegment 染色体片段
├── clusters/                  # DNACluster 共享匹配聚类
├── haplogroups/               # HaplogroupObservation（Y-DNA / mtDNA）
├── triangulations/            # DNATriangulation 三角验证候选
├── claims/                    # DNAClaim 研究命题 / 冲突
├── hypotheses/                # AI 生成的研究假说（待审核）
├── reports/                   # ImportReport 导入报告
└── encrypted/                 # 仅密文（AES-GCM），不得提交 Git
```

每个记录文件为 `<id>.yml`，顶层包含 `schema_version`、`record_type` 与记录字段；YAML 采用 UTF-8 与确定性键序，Obsidian 可直接浏览。

## 核心对象与必需字段

| 对象 | 关键字段 | 约束 |
|---|---|---|
| `DNAProfile` | `profile_id`、`pseudonymous_kit_id`、`provider`、`test_type`、`genome_build`、`imported_at`、`raw_retained` | Kit ID 必须脱敏前缀（`SYN-`/`KIT-`/`UROOT-`/`DEMO-`/`TEST-`）；`raw_retained` 恒为 `false` |
| `DNAMatch` | `match_id`、`profile_id`、`external_match_id`、`total_shared_cm`、`segment_count`、`largest_segment_cm`、`provider`、`imported_at` | cM 非负；最大片段不得大于总共享 cM；保留平台原始关系字段与源文件 sha256 |
| `DNASegment` | `segment_id`、`match_id`、`chromosome`、`start_position`、`end_position`、`genome_build` | 染色体仅 1–22/X/Y/MT；`0 <= start < end`；跨 `genome_build` 禁止直接比较 |
| `HaplogroupObservation` | `observation_id`、`profile_id`、`lineage_type`（`y_dna`/`mt_dna`）、`haplogroup`、`provider` | 不要求完整基因序列；记录分辨率与来源 |
| `DNACluster` | `cluster_id`、`profile_id`、`match_ids`、`algorithm`、`algorithm_version`、`created_at` | 当前算法固定为 `connected_components_shared_matches`；与三角验证严格区分 |
| `DNATriangulation` | `triangulation_id`、`participants`（≥3）、`chromosome`、`genome_build`、`overlap_start/end/bp`、`pair_checks`、`status` | 仅候选观察，需人工复核相位、家谱路径与共享匹配 |
| `DNAClaim` | `claim_id`、`claim_type`、`subject_refs`、`hypothesis`、`supporting_evidence`、`opposing_evidence`、`status`、`gps_status` | 仅研究命题；不得自动升级为 `probable`/`proven` |
| `ConsentRecord` | `consent_id`、`subject_ref`、`provider`、`scope`、`purpose`、`granted_at`、`status` | 支持 `granted`/`limited`/`withdrawn`/`expired`；撤回必须记录时间 |
| `ImportReport` | `import_id`、`source_file`、`sha256`、`adapter`、`test_type`、`profile_id`、`rows_*`、`raw_retained` | 保留源文件哈希与错误/警告；不保留原始基因型 |

## 双轨关系

- **Genealogical Relationship**：家谱/法律/社会关系，保留 `biological`、`adopted`、`foster`、`step`、`jisi`、`lineage_designated`、`unknown`。
- **Genetic Observation**：`dna_match`、`shared_segment`、`y_dna_lineage_match`、`mt_dna_lineage_match`、`triangulation_observation`、`candidate_biological_relationship`。
- DNA 只能支持生物学亲缘研究命题，不能覆盖或自动改写家谱关系记录；联合证据网络以不同线型/轨道表达。

## 版本与迁移

- 当前 `schema_version = "1.0"`；`DNAVaultStore.migrate()` 幂等补全目录与元数据，遇到更高版本显式拒绝。
- 导出包格式：`uroot-dna-research-bundle`（`format_version: 1`、`schema_version: 1.0`、`collections`）。
- 重复导入按 ID 去重；删除 `dna-research/` 不影响家谱主库；`detach_person()` 仅清除 DNA 记录中的人物引用。

## 原始数据边界

VCF/BAM/CRAM/FASTQ/FASTA/SAM/BED 等原始基因型/测序文件一律拒绝进入仓库与明文 Vault；`importers.reject_raw_genotype()` 与 `store.guard_raw_genotype_file()` 双重拦截。仅解析用户授权导出的匹配/片段/单倍群摘要表。
