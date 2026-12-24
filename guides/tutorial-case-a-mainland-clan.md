# 教程案例 A：大陆宗族（Tutorial Case A — Mainland Clan）

> **纯虚构教学案例**：陈氏家族、人名、地名、族谱、馆藏、档号、日期与事件均为虚构，不对应真实个人、宗族或机构。  
> 配套数据：[fixtures/demo-vault/](../fixtures/demo-vault/README.md)（`P000001`–`P000008`、`P000021`、`FAM000001`–`FAM000002`、`FAM000004`、`CLAN0001`、`SUR0001`、`JIAPU0001`、`PLACE0001`、`DOC0001`、`TRN0001`、`SRC0001`、`SRC0002`、`SRC0004`、`SRC0008`、`EVT0002`、`REQ0001`）。  
> 对应验收案例：[examples/case-a-mainland-clan.md](../examples/case-a-mainland-clan.md)。相关：[工作流：族谱扫描分析](../workflows/jiapu-scan-analysis.md)、[提示词 03](../prompts/03-jiapu-lineage-reading.md)、[复核卡 03](../review-cards/03-jiapu-lineage-reading.md)

## 场景设定（虚构）

- 家族口述：祖籍“福建同安樟溪”（虚构），长辈记得“守仁公—永福公—国梁/国栋”几代，但说不清国栋是永福亲生还是过继。
- 手上材料：一部《同安樟溪陈氏支谱》民国二十年（1931）石印本（虚构）卷三第 1 页扫描件；一张陈永福墓碑拓片（虚构，1998 年重立）；一段长辈口述（虚构）。
- 目标问题：
  1. 陈永福的生卒与父母是谁？有哪些独立来源支持？
  2. 陈国栋与陈永福、陈永禄的关系是什么（亲生/嗣子）？
  3. 哪位祖先被载为“陈金木”，与后续新加坡线索如何衔接？

## 步骤 1：登记来源与附件

1. `SRC0001` 族谱（`source_type: jiapu_scan`、`reliability: primary`、`citation` 写谱名/版本/卷页/藏处）。
2. `SRC0004` 墓碑拓片（`source_type: tombstone`、`primary`，记碑名/年代/位置/拓片藏处）。
3. `SRC0002` 口述（`oral_interview`、`secondary` / 口述通常 `moderate_signal`）。
4. `DOC0001` 扫描页（`jiapu_id: JIAPU0001`、`file` 指向 `attachments/originals/…svg`）与 `TRN0001` 转录（人工复核后的 `raw_text`，`ocr_generated: false`）。
5. `JIAPU0001` 族谱实体：`clan_id`、`surname_id`、`edition`、`compiled_date`、`coverage`（注“缺卷首，实际起讫待核”）、`holdings`（虚构馆藏、`access_status: needs_verification`）、`document_ids`。
6. `CLAN0001` 宗族与 `SUR0001` 姓氏（堂号/郡望/字辈标“待核”）。

## 步骤 2：读谱与 OCR/人工复核

- 对扫描页运行 OCR（可选）：
  ```bash
  scripts/ocr_pipeline --input fixtures/ocr/sample_pages.json \
    --output /tmp/case-a-ocr --backend mock --synthetic \
    --document-id DOC0001 --start-id TRN0001
  ```
- OCR 草稿只提供转录起点（`status: lead`、`evidence_tier: speculative`、低置信度 `[?]`）。
- **人工对照原图**后写成 `TRN0001`（`reviewed`），关键原文（虚构）：
  > 守仁公：長子永福，次子永祿（出繼三房守義公為嗣）。永福：子三，長國梁、次國棟（承永祿嗣）、三國材。永祿早卒，以國棟為嗣。

## 步骤 3：建人物与家庭（关系诚实）

1. `P000007` 陈守仁 + `P000008` 林尾妹 → `FAM000004`，子女：`P000001` 陈永福（`biological`）、`P000005` 陈永禄（`biological`）。
2. `P000001` 陈永福 + `P000002` 王秀英 → `FAM000001`，子女：
   - `P000003` 陈国梁（`biological`）；
   - `P000004` 陈国栋（`jisi`）——`note` 写原文依据：永禄早逝，其子国栋出继永福为嗣；不是默认亲生，也不是现代收养；
   - `P000021` 陈氏佚名（`unknown`）——谱中“一女”未记名，待考（`living_status: unknown`，私有）。
3. `P000005` 陈永禄 + `P000006` 李阿妹 → `FAM000002`，子女 `P000004` 陈国栋（`biological`，生父关系）；因此国栋在生父家庭是 `biological`，在嗣父家庭是 `jisi`。这并不矛盾：记录的是不同关系层面。
4. 所有人物 `family_ids` 与家庭互反；非亲生关系有非空 `note`。

> 关键点：不要把国栋“二选一”或简单从一边删掉；也不要把 `jisi` 写成 `adopted` 或 `biological`。GEDCOM 导出时 `jisi` 会写成 `PEDI OTHER` + `_HRRL jisi` + `NOTE`（见 [GEDCOM 导出](../reference/gedcom-chinese-export.md)）。

## 步骤 4：日期、地名与证据分级

- 日期保留原文：陈永福生“光緒二十四年”（`calendar: regnal, era: 光緒, era_year: 24, precision: year` → 1898，`certainty: inferred`）；卒“1961-03-05”（公历）。
- 墓碑（虚构）与族谱（虚构）在姓名、生卒年与子女数上互相吻合 → 对“陈永福身份与生卒”给 `strong_signal` + 人工复核 → 最终 `verified`（演示库中 `P000001` 即如此；因两来源独立：原谱与碑刻）。
- 国栋的嗣子身分：族谱原文明载，但需注意版本/转抄 → `moderate_signal`、`reviewed`（不升 `verified`，除非另有出继文书或族产记录互证）。
- 口述（`SRC0002`）：提供“约 1938 年金木公下南洋”等线索，`moderate_signal`，不是 `strong_signal`。
- 地点 `PLACE0001` 同安樟溪（虚构）：`names` 保留原文；`modern_mapping` 标 `needs_verification`，不填坐标。

## 步骤 5：AI 草稿与复核（可选）

- 把去标识化后的转录原文与版面说明交给提示词 [02](../prompts/02-jiapu-scan-analysis.md) / [03](../prompts/03-jiapu-lineage-reading.md)，要求列人物、关系候选与待核项，不得补全缺卷首或编造世系。
- 用 [复核卡 02](../review-cards/02-jiapu-scan-analysis.md)/[03](../review-cards/03-jiapu-lineage-reading.md) 检查：有没有把“一女”补成名字？有没有把国栋当永福亲生？有没有编造字辈/堂号？逐条对照 `TRN0001` 原图。

## 步骤 6：查档与缺口

- 向虚构同安宗亲会资料室发出查档请求 `REQ0001`（询问卷首/完整卷次），获答复（`SRC0008`，虚构）：仅存缩微卷且缺卷首。未找到卷首 → 写阴性/缺口记录（阴性不是“不存在”）。
- `Open_Questions.md`：卷首缺失；国栋出继文书未見；陈国才（三国材）后裔未查；陈永福墓碑与族谱差一年？等。
- 校验：
  ```bash
  scripts/validate-vault fixtures/demo-vault
  scripts/gedcom_export fixtures/demo-vault --version 7.0.18 -o /tmp/case-a.ged
  ```

## 步骤 7：导出与分享检查

- 默认 GEDCOM 导出包含已故祖先（demo 中排除 3 位在世/未知者，包括 `P000021` 与新加坡分支在世者 `P000011`、`P000020`），国栋的 `jisi` 以 `PEDI OTHER`/`_HRRL jisi`/`NOTE` 保留。
- 公开/家庭分享前按 [分享前清单](../checklists/share-safely.md)：在世者、未成年、收养/过继等敏感信息默认 `private`。
- 所有示例数据均为虚构，不把这些姓名/馆藏/档号当真实资料引用。

## 人工复核检查点

- [ ] 国栋在 `FAM000001` 为 `jisi` 且在 `FAM000002` 为 `biological`，两边 `note`/来源清楚？
- [ ] 陈永福 `verified` 有族谱 + 墓碑两个独立来源且经人工复核？
- [ ] 缺卷首/未详女性/未查支派保留为缺口，没有补全？
- [ ] 日期原文与换算分离，`certainty` 正确？
- [ ] 在世/未知者未进入默认导出？
- [ ] 所有内容标注虚构/仅作演示？

## 本案例对应数据（虚构演示库）

- 人物：`P000001` 陈永福、`P000002` 王秀英、`P000003` 陈国梁、`P000004` 陈国栋、`P000005` 陈永禄、`P000006` 李阿妹、`P000007` 陈守仁、`P000008` 林尾妹、`P000021` 陈氏佚名。
- 家庭：`FAM000001`（永福/秀英，含 `jisi` 与 `unknown`）、`FAM000002`（永禄/阿妹）、`FAM000004`（守仁/林尾妹）。
- 其他：`CLAN0001`、`SUR0001`、`JIAPU0001`、`PLACE0001`、`DOC0001`、`TRN0001`、`SRC0001`/`SRC0002`/`SRC0004`/`SRC0008`、`EVT0002`、`REQ0001`、`HYP0001`（跨境身份线索）。
