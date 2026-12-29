# DNA 兼容报告（0.0.7）

## 与既有产品的兼容边界

| 兼容对象 | 结论 | 说明 |
|---|---|---|
| Vault Schema 1.0 | 完全兼容 | `SCHEMA_VERSION` 与 `_meta/uRoot-vault.yml::schema_version` 保持 `"1.0"`；DNA 数据独立存放于 `dna-research/`，不写入 Person/Family |
| GEDCOM 7.0.18 / 5.5.1 解析与导出 | 完全兼容 | `gedcom.ts` 与 `scripts/uRoot/gedcom.py` 未改；DNA 不进入 GEDCOM 导出 |
| IndexedDB 工作区与 `.uroot` 加密备份 | 完全兼容 | `workspaces.ts` / `crypto.ts` / `local-store.ts` 契约未变；DNA 本地加密库为独立键 `dna:current` |
| 8 个模型无关角色 | 向后兼容 | 仅新增 `genetic_capabilities`、DNA `forbidden_actions` 与 `allowed_tools`；`REQUIRED_ROLE_KEYS` 与 `can_modify_master_vault: false` / `model_agnostic: true` 不变 |
| 6 校验 + validate-research | 向后兼容 | 新增 `validate-dna` 与 `REQUIRED_SPECS` / `REQUIRED_REPORTS` 中的 DNA 条目，不削弱既有校验 |
| 现有工作台功能 | 完全兼容 | 家族树、时间线、迁徙、档案、故事、研究项目、加密备份全部保留 |
| PWA / manifest / 图标 | 向后兼容 | R Lettermark 与 `id`/`start_url`/`scope "./"` 不变；品牌文案扩展 |

## DNA 数据层兼容

- 独立 `DNA_SCHEMA_VERSION = "1.0"`；`DNAVaultStore.migrate()` 拒绝更高 schema 版本，不静默降级。
- 确定性算法版本 `ALGORITHM_VERSION = "1.0"`，cM 参考 `isogg-shared-cm-screening-2024`；计算输出带版本字段以便复现。
- 共享匹配边可来自显式边或匹配行的 `shared_match_refs` 隐含边；聚类算法 `connected_components_shared_matches`。
- 片段重叠与三角验证严格限定同染色体、同 `genome_build`；跨 build 返回 `comparable: False, reason: "genome_build_mismatch"`。
- 导入去重键 `(profile_id, external_match_id)`；重复导入不产生新记录。

## 四轨不混淆

- 家谱轨（社会/法律/收养/继亲/嗣承）与遗传轨（生物学亲缘）在证据网络中为不同 `track` 与不同边类型。
- `lineage_evidence_scope()` 限制 Y-DNA 只父系、mtDNA 只母系，mtDNA 对父系关系 `supports: False`。
- 冲突检测输出 `CONF-DNA-GENE-*` 等待研究命题，不自动改写家谱。

## 未验证项

- 与第三方检测平台真实导出文件（AncestryDNA / 23andMe / MyHeritage / FamilyTreeDNA）的字段兼容性：仅基于合成夹具与表头别名适配，**待真实授权样本验证**。
- 长期 DNA 数据迁移（schema 升级路径）：仅实现拒绝更高版本的守卫，**待未来版本实际升级验证**。
