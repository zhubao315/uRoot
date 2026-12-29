# 纯虚构数据样本（synthetic fictional 虚构）

> 本目录下所有记录均为 **纯虚构（synthetic fictional 虚构）**，仅用于验证 Open Research Data Hub 的数据结构、溯源链、授权门禁与测试流水线。
> 不代表任何真实馆藏、家谱、人物、档案号、侨批、古 DNA 样本或研究结论；不得用于公开统计展示，不得当作真实资料引用。

## 样本清单

| 文件 | 模型 | 用途 |
|---|---|---|
| `genealogy/synthetic-jiapu-catalog.json` | `JiapuCatalog` | 家谱目录字段与「无谱页不自动补全世系」约束 |
| `authority/synthetic-person-authority.json` | `PersonAuthority` | 外部人物始终 Candidate Identity，与自家祖先分离 |
| `migration/synthetic-migration-events.json` | `MigrationEvent` | 迁徙事件、原始地名保留、地图线路有来源或标假设 |
| `qiaopi/synthetic-qiaopi-catalog.json` | `QiaopiCatalog` | 原始货币与日期保留、不推测收件人亲属关系 |
| `genetics/synthetic-ancient-dna-samples.json` | `AncientDNASampleReference` | 样本绑定原始论文、群体结果不写进现代个人家谱 |
| `evidence/synthetic-evidence-fragments.json` | `EvidenceFragment` | 16 字段页码级溯源、AI 不自动确认关系 |

所有样本来自 `scripts/uRoot/data_hub/catalog.py` 的确定性构建函数；`data/public/` 与 `data/derived/` 不含虚构人物统计。
