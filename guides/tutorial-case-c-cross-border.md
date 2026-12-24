# 教程案例 C：跨境大陆—香港—台湾（Tutorial Case C — Cross-Border）

> **纯虚构教学案例**：澄海下林林氏、林阿水、林春生、郑秀英、林小燕、林建宏及所有日期、地点、户籍摘录、馆藏均为虚构，不对应真实个人、家族或机构。  
> 配套数据：[fixtures/demo-vault/](../fixtures/demo-vault/README.md)（`P000012`–`P000020`、`FAM000005`–`FAM000007`、`CLAN0002`、`SUR0002`、`JIAPU0002`、`PLACE0002`–`PLACE0004`、`SRC0005`–`SRC0007`、`DOC0002`、`TRN0002`、`MIG0002`、`MIG0003`、`HYP0003`、`EVT0001` 不属本案）。  
> 对应验收案例：[examples/case-c-cross-border.md](../examples/case-c-cross-border.md)。相关：[海外/跨境工作流](../workflows/overseas-chinese-reverse-tracing.md)、[历史地名映射](../reference/historical-place-mapping.md)、[迁徙时间线](../workflows/migration-timeline.md)

## 场景设定（虚构）

- 家族口述：祖上从广东澄海“下林”迁到香港九龙，1955 年前后再迁台北；有一支入赘改姓：郑志豪因入赘婚从母姓郑，但在下林林氏族谱残页里可能仍按父姓记作“林志豪”（`HYP0003`，待查）。家里还有一位在世者林建宏（`P000020`，台北）。
- 已有来源（全部虚构）：
  - 《澄海下林林氏家乘》残卷（`SRC0005`，仅存第 5 页，民国年间抄本）；
  - 香港户籍誊本摘录（`SRC0006`，1946 年林阿水迁港线索）；
  - 台北户籍誊本摘录（`SRC0007`，1955 年林春梅迁台线索）；
  - 口述访谈/家族笔记（可另建，演示中略）；
  - 残卷扫描 `DOC0002` 与 OCR 草稿 `TRN0002`（`ocr_generated: true`、`status: lead`、`speculative`，含 `[?]`）。
- 目标问题：
  1. 林阿水—林春生—林春梅的世系与迁移路线？
  2. 郑志豪/林志豪的入赘改姓与族谱记载如何处理？
  3. 林小燕（收养）与林建宏（在世）的隐私与关系如何诚实记录与排除？

## 步骤 1：登记三地来源与地点

1. 来源：`SRC0005`（澄海残卷，`jiapu_scan`，`primary`/或视抄本质量 `secondary`）、`SRC0006`（香港誊本摘录，`archive_record`，`secondary`/索引摘录）、`SRC0007`（台北誊本摘录，`archive_record`，`secondary`）。
2. 地点：`PLACE0002` 澄海下林（虚构）、`PLACE0003` 香港九龙（虚构示例场景）、`PLACE0004` 台北（虚构示例场景）。保留历史地名原文（如“潮州府澄海县”“新界/九龙”等按实际）；`modern_mapping` 标待核；香港/台北不架空历史沿革。
3. 族谱 `JIAPU0002`（`CLAN0002` 澄海下林林氏、`SUR0002` 林氏；`volumes: unknown`；`coverage` 说明残卷缺页）；`DOC0002`、`TRN0002` 与 `DOC0002` 的附件。

## 步骤 2：OCR 草稿与人工复核

```bash
scripts/ocr_pipeline --input fixtures/ocr/sample_pages.json \
  --output /tmp/case-c-ocr --backend mock --synthetic \
  --document-id DOC0002 --start-id TRN0002
```
- 实际写入的 `TRN0002` 为**未复核 OCR 草稿示例**：`status: lead`、`evidence_tier: speculative`、`ocr_generated: true`、`reviewed_by: null`、`uncertainty_markers: ["[?]"]`，正文含 `[?]`。
- 教程做法：先保持草稿状态，对照原图逐字核对后，另存/更新为 `transcribed`/`reviewed` 的正式转录（填 `reviewed_by` 与日期）；**不得**把 `TRN0002` 草稿本身当已核实录用来直接升级人物/关系。

## 步骤 3：跨境世系与关系类型

1. `P000012` 林阿水 + `P000013` 陈玉兰 → `FAM000005`（`patrilocal`）；子女 `P000014` 林春生、`P000015` 林春梅（均 `biological`，据残卷/口述候选，`moderate_signal`、`reviewed`）。
2. 迁徙：`MIG0002` 林阿水 1946 年由澄海赴香港（`from_place` `PLACE0002`、`to_place` `PLACE0003`、`date` 年精度、来源 `SRC0006` + 口述）；`MIG0003` 林春梅 1955 年由香港赴台北（来源 `SRC0007` + 口述）。注意林春生是否同行/何时赴港需按来源；不补造船名/路线。
3. `FAM000006` 林春生 + 郑秀英（`P000014` + `P000016`）：`residence_type: uxorilocal`（入赘/从妻居示例）。子女：
   - `P000017` 郑志豪：`biological`（随母姓郑？按原文/口述：因入赘婚从母姓；记录时保留姓氏来源说明）；
   - `P000018` 林小燕：`relation_type: adopted`，`note` 写清收养依据（原文/口述）——**非默认亲生**。
4. `FAM000007` 周文彬（`P000019`）+ 林春梅（`P000015`）：`neolocal`；子女 `P000020` 林建宏（`biological`，`living_status: living`，`private`）。
5. `CLAN0002` 关联人物/家庭/族谱/地点；`SUR0002` 记堂号/郡望/字辈（标“待核/残卷不足”）。

> 注意：入赘/从妻居（`uxorilocal`）与子女姓氏是两件事；`adopted`、`jisi` 等关系必须有 `note`。不能因为“入赘”就把亲子关系改成非亲生或反过来。

## 步骤 4：假设 HYP0003（郑志豪 vs 林志豪）

- 背景：口述称郑志豪因入赘婚从母姓郑，族谱残卷上或记“林志豪”（虚构）。
- 证据：残卷残页只存第 5 页，字迹/虫蛀；同名/同辈可能；缺乏出生日期与父母全名对读。
- 处理：`status: lead`、`evidence_tier: speculative`、`claim`/`supporting_evidence`/`counter_evidence`/`test_plan`/`decision` 写清“不把‘林志豪’当已确认别名”；不要把 `P000017` 与任何“林志豪”候选合并。可新建一个“待考记录”或仅在 `HYP0003` 里记录，不凭空建真实人物。
- 同名辨析：`scripts/name_match --vault fixtures/demo-vault --person-a P000017 --person-b P000018`（仅示例工具调用；亲子/同辈比较也得候选而非合并）或 `--a "郑志豪" --b "林志豪"` 输出仅作线索，`auto_merge_allowed: false`。

## 步骤 5：隐私与导出

- `P000020` 林建宏（在世）：`privacy.level: private`、`living: true`、`sensitive: false`（如涉及敏感再设 true）；不在公开文档写其生日/学校/工作/住址。demo 导出默认排除（报告列出 `P000020`）。
- `P000018` 林小燕虽为已故（demo），收养关系敏感 → 归属家庭/记录如含敏感信息则 `private`/`sensitive: true`；本 demo 中 `FAM000006` 标 `family`（虚构演示），真实项目应评估。
- 香港/台湾户籍誊本含个人资料，取得与引用遵守当地个人资料保护规则与档案机构规定；不在公开库放完整誊本影像。
- 导出检查：
  ```bash
  scripts/gedcom_export fixtures/demo-vault --version 7.0.18 -o /tmp/case-c.ged
  scripts/gedcom_export fixtures/demo-vault --version 5.5.1 -o /tmp/case-c-5.ged
  ```
  确认 `P000020` 默认不导出；`P000018` 的 `adopted` 用 `PEDI ADOPTED`/`_HRRL adopted` 保留；`uxorilocal`、`relationship_type` 写家庭 `NOTE`。

## 步骤 6：缺口与下一步

- 残卷其余页/完整族谱；林阿水赴港船单/入境记录；林春梅赴台入境/户籍迁移记录；郑志豪/林志豪对读证据；林小燕收养文书（如存在且可查）；三地地名旧称与今区对照。
- 待办写入 `Open_Questions.md`、`hypothesis` 与 `Research_Log.md`。

## 人工复核检查点

- [ ] 香港/台湾/大陆三段来源与地点分别登记，未把“澄海下林”等直接当唯一今地名？
- [ ] `MIG0002`/`MIG0003` 的起点终点日期来源清楚，无补造船名/港口？
- [ ] `uxorilocal` 未改变亲子/收养关系；`P000018` 有 `adopted` + `note`？
- [ ] `HYP0003` 保持待查，未合并人物或确认别名？
- [ ] OCR 草稿 `TRN0002` 保持 `lead`/`speculative` 且含 `[?]`，未冒充复核本？
- [ ] 在世者 `P000020` 私有并被默认 GEDCOM 排除？
- [ ] 所有内容明显为虚构示例，未使用真实馆藏号/个人资料？

## 本案例对应数据（虚构演示库）

- 人物：`P000012` 林阿水、`P000013` 陈玉兰、`P000014` 林春生、`P000015` 林春梅、`P000016` 郑秀英、`P000017` 郑志豪、`P000018` 林小燕、`P000019` 周文彬、`P000020` 林建宏（在世）。
- 家庭：`FAM000005`、`FAM000006`（`uxorilocal`，含 `adopted`）、`FAM000007`。
- 其他：`CLAN0002`、`SUR0002`、`JIAPU0002`、`PLACE0002`–`PLACE0004`、`SRC0005`–`SRC0007`、`DOC0002`、`TRN0002`、`MIG0002`、`MIG0003`、`HYP0003`。
