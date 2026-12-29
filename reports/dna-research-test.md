# DNA Research Engine Test Report（0.0.7）

## 测试范围

- 数据模型校验：`DNAProfile`、`DNAMatch`、`DNASegment`、`HaplogroupObservation`、`DNACluster`、`DNATriangulation`、`DNAClaim`、`ConsentRecord`、`ImportReport`。
- 导入适配器：`uroot` 标准模板与 `AncestryDNA` 风格表头、去重、直接标识符脱敏、原始基因型拒绝、片段/共享匹配/单倍群导入。
- 确定性算法：cM 关系范围（不唯一）、匹配统计、共享匹配连通分量聚类、跨参考基因组拒绝比较、三片段三角验证候选、内婚/家谱坍缩/混合 build 质量标记、Y/mtDNA 谱系边界。
- 存储与隐私：`dna-research/` 扩展目录、迁移幂等、导出/导入去重、人物脱离、删除扩展层不影响家谱、AES-GCM 加密往返与错误口令、云端摘要 opt-in 与字段白名单。
- AI 研究编排：13 步工作流、假说 16 个必需字段、仅 `local_deterministic_simulation`、最高 `possible/unresolved`、无自动补丁、Prompt Injection 识别、档案研究计划。
- 联合证据网络：双轨关系、不同线型、DNA-家谱冲突、年龄/迁徙/重复来源冲突、证据详情、报告生成。
- Evals：12 个纯虚构 DNA 研究场景全部通过。

## 实测结果

| 项目 | 结果 |
|---|---|
| `scripts/tests/test_dna_research.py` | **22 passed** |
| `scripts/dna-research evals` | **12/12 passed** |
| `scripts/validate-dna` | PASS（9 schemas、12/12 evals、raw genotype 扫描通过） |
| 既有 Python 测试 | 全量运行见 CI（本版本新增 DNA 测试，未削弱既有测试） |
| 工作台 TypeScript 测试 | 见工作台构建输出（新增 `dna.test.ts`） |

## 诚实边界

- 本地 AI 研究编排是确定性规则模拟（`local_deterministic_simulation`），不是真实大模型调用；真实 Provider 网关、Tool Calling 与多模态文档理解仍未实现。
- 关系范围参考表为粗略筛查区间，不是概率模型；不能由 cM 唯一确定亲属关系。
- 三角验证仅输出候选观察，不确认共同祖先；需要真实片段数据、相位与人工复核。
- 工作台本地加密与 Python 加密均未做外部密码学审计；删除不保证物理介质覆写。
- 性能验收（10,000 人物 / 100,000 DNA 匹配）未在真实大规模数据上实测，仅完成算法复杂度与界面结构设计，相关声明均为「待验证」。
