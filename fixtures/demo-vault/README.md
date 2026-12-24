# fixtures/demo-vault（纯虚构演示库）

> **虚构声明**：本目录下的全部数据均为纯虚构示例（SYNTHETIC FICTIONAL DEMO VAULT），覆盖全部 14 类实体（person、family、clan、surname、jiapu、place、source、document、transcription、migration、event、archive_request、interview、hypothesis）；不对应任何真实个人、宗族、机构、馆藏或事件。

- 21 位人物（含 1 位在世 `P000011`、`P000020` 与 1 位 `living_status: unknown` 的 `P000021`，默认 GEDCOM 导出会排除在世/未知状态者）；
- 7 个家庭，包含 `jisi`（`P000004`）与 `adopted`（`P000018`）非亲生关系及对应的说明；
- 2 个宗族、2 个姓氏、`family_ids`/`clan_ids` 互反；
- 2 个族谱实体与 2 个扫描件/转录（`TRN0001` 已人工复核，`TRN0002` 为 OCR 草稿，`status: lead`）；
- 3 段迁徙（同安→新加坡、澄海→香港、香港→台北）；
- 3 条假设（`HYP0001` corroborated、`HYP0002` rejected、`HYP0003` lead）；
- 1 条查档请求（虚构答复）。

验证命令：

```bash
scripts/validate-vault fixtures/demo-vault
scripts/gedcom_export fixtures/demo-vault --version 7.0.18 -o /tmp/demo-7.ged
scripts/gedcom_validate /tmp/demo-7.ged --version 7.0.18 --completeness-vault fixtures/demo-vault --json
```

完整示例与验收判定见仓库根目录的 [examples](../../examples/README.md) 与 [fixtures/acceptance](../acceptance/README.md)。
