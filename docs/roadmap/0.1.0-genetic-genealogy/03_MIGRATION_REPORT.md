# 迁移报告（0.0.6 → 0.0.7）

## 不迁移任何既有正式数据

本次升级**不需要**迁移用户 Vault、GEDCOM、IndexedDB 工作区或 `.uroot` 加密备份。所有既有数据契约保持不变：

- `SCHEMA_VERSION = "1.0"` 与 `_meta/uRoot-vault.yml::schema_version = "1.0"` 不变。
- GEDCOM 7.0.18 / 5.5.1 解析与导出不变。
- IndexedDB 键 `uroot-family-atlas-local` v2 与 legacy `current` 不变；`.uroot` 备份信封 `uroot-encrypted-workspace` v1 不变。

## 新增的独立数据层

| 新增项 | 位置 | 迁移影响 |
|---|---|---|
| DNA Research Data Layer | `dna-research/`（扩展目录，YAML） | 首次导入时由 `ensure_layout()` 创建；无既有目录的用户不受影响 |
| DNA 本地加密库 | IndexedDB `dna:current` | 仅设置口令后写入；与家谱工作区隔离 |
| 9 个 DNA Schema | `schema/dna/` | 新增，不改动 `schema/research/` 4 个 Schema |
| DNA 9 个二级页与证据中心 | `apps/family-atlas/src/` | 首次打开为空态，不自动导入虚构样例 |

## 品牌与导航迁移

- 品牌文字扩展为 `uRoot · Global Genealogy & Genetic Research Platform` / 中文「全球家族谱系与基因溯源研究平台」；R Lettermark 图形与 `name: uRoot` 不变，不建立新品牌。
- 工作台导航由原 6 项扩展为 9 项：原「家族树」→「家族图谱」，原「档案探索」→「历史档案中心」，原「家族故事」→「家族研究报告」，原「迁徙记录」并入「时间线与迁徙地图」；新增「研究总览」「DNA 亲缘研究」「证据核验中心」「数据与隐私设置」。原 6 项功能均保留，无删除。

## 角色配置迁移

8 个 `agents/roles/*.yaml` 追加 `genetic_capabilities`、DNA 相关 `forbidden_actions` 与 `allowed_tools`；`model_agnostic`、`can_modify_master_vault: false`、既有 `focus`/`instructions`/`forbidden_actions` 全部保留。旧 Case 与断点恢复文件可继续读取。

## 回滚路径

版本为独立 commit（0.0.7），回滚到 `v0.0.6` 即可恢复旧界面与引擎；DNA 扩展目录与本地加密库独立存在，删除 `dna-research/` 或通过「数据与隐私设置」删除本浏览器 DNA 副本即可清除新增数据，不影响家谱主库。

## 待验证

- 真实用户大规模 Vault + DNA 组合的升级演练：**待验证**（当前仅合成夹具与本地测试）。
