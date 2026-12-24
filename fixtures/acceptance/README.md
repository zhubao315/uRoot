# fixtures/acceptance（验收说明，纯虚构）

> **虚构声明**：本目录说明三个验收案例（大陆宗族 A、新加坡海外华人 B、大陆—香港—台湾跨境 C）的输入、步骤、预期结果与判定。案例正文见仓库根目录的 [examples/](../../examples/README.md)；配套虚构数据见 [fixtures/demo-vault](../demo-vault/README.md)。

## 案例

| 案例 | 对应文件 | 重点验证 |
|---|---|---|
| A：大陆宗族 | [../examples/case-a-mainland-clan.md](../../examples/case-a-mainland-clan.md) | 族谱/墓碑/口述三源、非亲生关系（`jisi`/`adopted`）、原文保留、默认导出排除 |
| B：新加坡海外华人 | [../examples/case-b-overseas-singapore.md](../../examples/case-b-overseas-singapore.md) | 两端证据矩阵、罗马字姓名变体、同名不合并、`corroborated` 不升 `verified` |
| C：跨境大陆—香港—台湾 | [../examples/case-c-cross-border.md](../../examples/case-c-cross-border.md) | 三地来源与迁徙、入赘（`uxorilocal`）、OCR 草稿不冒充复核、同名别名待查 |

## 如何复现

```bash
scripts/validate-vault fixtures/demo-vault
scripts/gedcom_export fixtures/demo-vault --version 7.0.18 -o /tmp/acceptance.ged
scripts/gedcom_export fixtures/demo-vault --version 5.5.1 -o /tmp/acceptance-5.ged
scripts/gedcom_validate /tmp/acceptance.ged --version 7.0.18 --completeness-vault fixtures/demo-vault --json
python3 -m pytest -q scripts/tests
```

预期（当前实现）：

- demo vault 校验 PASS，包含全部 14 类实体与 21 人；
- 7.0.18 与 5.5.1 导出均通过校验；默认导出 18 人、7 家庭、8 来源，排除 `P000011`、`P000020`、`P000021`；
- `P000004` 在 `FAM000001` 为 `jisi`（GEDCOM `PEDI OTHER` + `_HRRL jisi` + `NOTE`）；
- `P000018` 为 `adopted`（GEDCOM `PEDI ADOPTED` + `NOTE`）。

## 边界声明

- 所有输入、输出与预期均为虚构；工具的正确行为被验证，历史结论不是。
- 真实研究请使用自己的来源，并遵守个人物流/档案机构规则；新增档案指南为 `desk_checked`，不等于已逐馆实测。
