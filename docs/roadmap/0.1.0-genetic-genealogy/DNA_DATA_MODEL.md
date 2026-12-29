# DNA 数据模型（DNA_DATA_MODEL）

完整规范见 `spec/dna-research-data-model.md`；JSON Schema 见 `schema/dna/`（9 个）；Python 实现见 `scripts/uRoot/dna/models.py` 与 `store.py`；工作台 TS 类型见 `apps/family-atlas/src/dna.ts`。

## 核心实体

| 实体 | 关键字段 | 说明 |
|---|---|---|
| `DNAProfile` | `profile_id`、`pseudonymous_kit_id`、`owner_person_ref`、`provider`、`test_type`、`genome_build`、`data_version`、`tested_at`、`imported_at`、`consent_ref`、`encryption_status` | 脱敏 Kit；`raw_retained` 恒 false |
| `DNAMatch` | `match_id`、`profile_id`、`external_match_id`、`display_alias`、`total_shared_cm`、`segment_count`、`largest_segment_cm`、`provider_relationship_raw`、`shared_match_refs`、`source_artifact_sha256`、`linked_person_ref` | 保留原始关系预测与源文件哈希 |
| `DNASegment` | `segment_id`、`match_id`、`chromosome`、`start_position`、`end_position`、`start_cm`、`end_cm`、`snp_count`、`genome_build`、`phase`、`source_row_ref`、`quality_status` | 禁止跨 build 直接比较 |
| `HaplogroupObservation` | `observation_id`、`profile_id`、`lineage_type`、`haplogroup`、`terminal_snp`、`marker_data_reference`、`provider`、`resolution`、`observation_date`、`source_ref` | Y-DNA / mtDNA 分开 |
| `DNACluster` | `cluster_id`、`profile_id`、`match_ids`、`algorithm`、`algorithm_version`、`shared_match_edges`、`candidate_branch_label`、`status` | 连通分量算法 |
| `DNATriangulation` | `triangulation_id`、`participants`（≥3）、`chromosome`、`genome_build`、`overlap_start/end/bp`、`pair_checks`、`status` | 候选观察 |
| `DNAClaim` | `claim_id`、`claim_type`、`subject_refs`、`hypothesis`、`supporting_evidence`、`opposing_evidence`、`status`、`gps_status` | 研究命题/冲突 |
| `ConsentRecord` | `consent_id`、`subject_ref`、`provider`、`scope`、`purpose`、`granted_at`、`expires_at`、`status`、`withdrawn_at` | 授权与撤回 |
| `ImportReport` | `import_id`、`source_file`、`sha256`、`adapter`、`test_type`、`profile_id`、`rows_total/accepted/rejected/duplicates`、`warnings/errors` | 导入可复查 |

## 双轨关系

- 家谱/社会关系：`biological`、`adopted`、`foster`、`step`、`jisi`、`lineage_designated`、`unknown`（原有类型完整保留）。
- 遗传观察：`dna_match`、`shared_segment`、`y_dna_lineage_match`、`mt_dna_lineage_match`、`triangulation_observation`、`candidate_biological_relationship`。
- **不得因为 DNA 支持生物学亲缘就自动改写家庭关系记录**；联合证据网络用独立轨道与线型表达。

## 存储

- 扩展目录：`<vault>/dna-research/`（`_meta/dna-schema.yml` + `consent/kits/matches/segments/clusters/haplogroups/triangulations/claims/hypotheses/reports/encrypted`）。
- 不改 Vault Schema 1.0；`schema_version` 当前 `1.0`；`migrate()` 幂等，遇到更高版本拒绝。
- 原始基因型文件禁止入库；敏感本地文件使用 AES-256-GCM + PBKDF2-SHA256 密文信封。
- 工作台层 DNA 数据以密文保存（口令派生密钥，不落盘）；未设置口令时只保存在当前页面内存。

## 示例（纯虚构）

```yaml
schema_version: "1.0"
record_type: matches
match_id: SYN-M-001
profile_id: SYN-PROFILE-001
external_match_id: SYN-EXT-001
display_alias: 虚构匹配甲
total_shared_cm: 850.0
segment_count: 4
largest_segment_cm: 120.0
provider_relationship_raw: 1st-2nd cousin
shared_match_refs: [SYN-M-002, SYN-M-003]
provider: uroot
linked_person_ref: P000002
status: unreviewed
```

## 迁移与兼容

- 新增 DNA 数据不需要修改既有 `Person`/`Family`/GEDCOM 字段；通过 `linked_person_ref`/`owner_person_ref` 关联。
- 支持导出/导入 bundle（`uroot-dna-research-bundle`）并按 ID 去重；支持 `detach_person()` 与 `delete_dna_layer()` 而不破坏家谱。
- 旧版工作区与 `.uroot` 加密备份保持兼容；DNA 数据作为独立密文命名空间，不混入家谱明文 IndexedDB 记录。
