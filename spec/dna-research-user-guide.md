# uRoot DNA 数据使用指南（0.0.7 起）

> 面向研究者。本指南说明如何合法、审慎地导入 DNA 摘要表，以及 uRoot 如何看待 DNA 与家谱的关系。
> **DNA 只支持生物学亲缘研究命题**；它不覆盖、不自动改写家谱、法律、收养、继亲或嗣承关系。

## 1. 你可以导入什么

第一阶段只支持**用户从检测平台授权导出**的 CSV / TSV 摘要表：

| 类型 | 典型内容 | 入口 |
|---|---|---|
| 亲缘匹配 | 匹配别名、共享 cM、片段数、最长片段、平台给出的粗略关系 | `scripts/dna-research import-matches` / 工作台「亲缘匹配」 |
| 共享匹配 | 匹配之间的共享边 | `import-shared` / 「共享匹配」 |
| 片段表 | 染色体、起止 bp、起止 cM、参考基因组版本 | `import-segments` / 「染色体浏览器」 |
| Y-DNA / mtDNA | 单倍群观察与来源 | `import-haplogroups` / 「Y-DNA」「mtDNA」 |

支持 `uroot` / `ancestrydna` / `23andme` / `myheritage` / `familytreedna` / `generic` 表头识别；`#`、`//` 注释行与虚构标记会被识别。

**明确拒绝**：VCF / BAM / CRAM / FASTQ / FASTA / SAM / BED 原始基因型或测序文件，以及含 `rsID`/allele 列的行。uRoot 不做爬虫、不绕过登录、不调用未授权 API。

## 2. 导入前先做三件事

1. **确认授权**：只导入你本人或已获明确授权的检测资料；登记知情授权记录（`ConsentRecord`）。
2. **设置加密口令**：DNA 本地库必须设置口令（AES-256-GCM + PBKDF2，310,000 次迭代）；无口令不会写入未加密 IndexedDB。
3. **脱敏**：邮箱、手机号、身份证、SSN 等直接标识符在导入时自动脱敏；建议只使用化名或匹配 ID。

示例（纯虚构夹具）：

```bash
scripts/dna-research import-matches fixtures/dna/synthetic-matches.csv --profile-id SYN-PROFILE-001
scripts/dna-research import-segments fixtures/dna/synthetic-segments.csv --profile-id SYN-PROFILE-001
scripts/dna-research import-shared fixtures/dna/synthetic-shared-matches.csv --profile-id SYN-PROFILE-001
scripts/dna-research import-haplogroups fixtures/dna/synthetic-haplogroups.csv --profile-id SYN-PROFILE-001
scripts/dna-research analyze --profile-id SYN-PROFILE-001 --save
scripts/validate-dna
```

## 3. 如何正确解读结果

- **共享 cM**：`uroot-internal-screening-envelope-v1` 只是 uRoot 自整理的粗略筛查区间（非 Shared cM Project 官方 2024 数据集；上游 v4.0 为 2020-03，近 60,000 份提交），永远 `unique: False`，**不是概率、不是唯一亲属称谓**。内婚制、家谱坍缩、检测覆盖率都会让区间重叠。
- **没有匹配 ≠ 家谱关系不存在**：未检测到共享片段不能作为反证。
- **共享匹配聚类 ≠ 片段三角验证**：聚类基于共享匹配边（连通分量）；三角验证需要 ≥3 人在**同一染色体、同一参考基因组版本**下真实片段坐标两两重叠。
- **跨参考基因组版本不可直接比较**：`GRCh37` 与 `GRCh38` / `T2T-CHM13` 混合时标记 `mixed_genome_builds`；片段重叠只在同 build 内计算。
- **Y-DNA 只沿父系、mtDNA 只沿母系**：mtDNA 不能支持父系关系；单倍群的深层起源不等于具体祖先身份。

## 4. AI 分析与边界

- 本地分析为确定性算法；`run_dna_research_cycle()` 标注 `local_deterministic_simulation`。
- 假说最高只到 `possible` / `unresolved`，16 个必需字段齐全，须人工审核。
- **不会**自动写库、**不会**自动合并人物、**不会**自动确认亲子关系；`proposed_patches=[]`。
- 云端 AI 默认关闭；仅在你显式 opt-in 后发送脱敏聚合摘要（不含名称、外部 ID、片段坐标或原始基因型）。

## 5. 合规与禁止用途

禁止将 DNA 数据用于医疗诊断、疾病风险预测、健康筛查、保险核保、就业筛查或执法取证。请自行评估《中华人民共和国人类遗传资源管理条例实施细则》、个人信息保护法（PIPL）、GDPR 及美国 GINA 的适用局限；本工具不构成法律或医学意见。

删除边界：本工作台只能删除此浏览器中由本应用保存的 DNA 研究数据与本地加密副本，无法删除检测平台、操作系统备份、浏览器历史记录或已导出的外部文件。

## 6. 相关规格

- 数据模型：[spec/dna-research-data-model.md](dna-research-data-model.md)
- 确定性引擎：[spec/dna-research-engine.md](dna-research-engine.md)
- 隐私与同意：[spec/dna-privacy-and-consent.md](dna-privacy-and-consent.md)
- 测试报告：[reports/dna-research-test.md](../reports/dna-research-test.md)
