# 验收案例（Examples）

> **所有人物、宗族、地名、机构、馆藏、档号、事件与日期均为纯虚构示例**，仅用于演示 `huaren-roots` 的工作流、校验器与导出规则，不对应任何真实个人、家族或机构。

本目录有三个端到端验收案例，每个案例都对应 [fixtures/demo-vault](../fixtures/demo-vault/README.md) 中的一组虚构实体，并给出可复现的命令与预期结果。

| 案例 | 情景 | 重点验证 | 对应数据 |
|---|---|---|---|
| [案例 A：大陆宗族](case-a-mainland-clan.md) | 福建同安樟溪陈氏，族谱、墓碑、口述与查档 | 族谱 OCR/人工复核、`jisi` 非亲生关系、日期与地名原文保留、`verified` 的证据条件 | `P000001`–`P000008`、`P000021`、`FAM000001/2/4` 等 |
| [案例 B：海外新加坡](case-b-overseas-singapore.md) | 陈金木 / Tan Kim Bok，闽南侨居新加坡 | 罗马字姓名变体、两端证据矩阵、同名不合并、`corroborated` 不升级 `verified` | `P000009`–`P000011`、`MIG0001`、`HYP0001`、`HYP0002` 等 |
| [案例 C：跨境大陆—香港—台湾](case-c-cross-border.md) | 澄海下林林氏经香港到台北，含入赘改姓与收养 | 三地来源与迁徙、`uxorilocal`、`adopted`、OCR 草稿保持 `lead`、在世者默认排除 | `P000012`–`P000020`、`FAM000005/6/7`、`MIG0002/3` 等 |

## 如何复现

在仓库根目录运行：

```bash
scripts/validate-vault fixtures/demo-vault
scripts/gedcom_export fixtures/demo-vault --version 7.0.18 -o /tmp/demo-7.ged
scripts/gedcom_export fixtures/demo-vault --version 5.5.1 -o /tmp/demo-5.ged
scripts/gedcom_validate /tmp/demo-7.ged --version 7.0.18 --completeness-vault fixtures/demo-vault --json
python3 -m pytest -q scripts/tests
```

预期（当前实现）：

- `validate-vault fixtures/demo-vault` → PASS；21 位人物、7 个家庭、8 个来源及全部 14 类实体。
- 7.0.18 导出 → 18 位人物、7 个家庭、8 个来源；默认排除 `P000011`（在世）、`P000020`（在世）、`P000021`（生死状态 `unknown`）。
- 5.5.1 导出 → 同样 18 位人物、7 个家庭、8 个来源；`CHAR UTF-8`、CRLF 换行、无 `SCHMA`。
- `P000004` 在 `FAM000001` 中为 `jisi` → GEDCOM `PEDI OTHER`、`_HRRL jisi`、`NOTE`；`P000018` 为 `adopted` → `PEDI ADOPTED（无 `_HRRL`）、`NOTE`。
- 所有 fixture 文本带合成标记；`scripts/privacy-audit-repo` 通过。

## 对应关系与边界

- 更偏“手把手教程”的版本见 [guides/tutorial-case-a-mainland-clan.md](../guides/tutorial-case-a-mainland-clan.md)、[guides/tutorial-case-b-overseas-singapore.md](../guides/tutorial-case-b-overseas-singapore.md)、[guides/tutorial-case-c-cross-border.md](../guides/tutorial-case-c-cross-border.md)。
- 完整演示库见 [fixtures/demo-vault](../fixtures/demo-vault/README.md)；最小库见 `fixtures/minimal-vault/`。
- 金标准输出示例（姓名候选、历法换算、地名线索、GEDCOM 与 OCR 清单）见 `fixtures/golden-runs/`；验收说明见 [fixtures/acceptance/README.md](../fixtures/acceptance/README.md)。
- **虚构声明**：这些案例的“预期结果”只验证工具与流程；不是真实历史结论。真实研究必须使用自己的来源并遵守隐私与档案机构规则。
