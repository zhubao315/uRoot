# 验收案例 A：大陆宗族（福建同安樟溪陈氏，纯虚构）

> **纯虚构声明**：本案例中的陈氏家族、人名、地名“福建同安樟溪”、族谱《同安樟溪陈氏支谱》、馆藏、档号、墓碑、日期与访谈均为虚构，不对应任何真实个人、宗族、地方或机构。  
> 配套数据：[fixtures/demo-vault](../fixtures/demo-vault/README.md) 的 `P000001`–`P000008`、`P000021`、`FAM000001/2/4`、`CLAN0001`、`SUR0001`、`JIAPU0001`、`PLACE0001`、`DOC0001`、`TRN0001`、`SRC0001/2/4/8`、`EVT0002`、`REQ0001`。  
> 配套教程：[guides/tutorial-case-a-mainland-clan.md](../guides/tutorial-case-a-mainland-clan.md)。

## 1. 验收目标

验证工具箱能在一个“只知道祖籍县名、几代口传人名、一部不完整族谱”的大陆宗族场景中：

1. 从族谱/墓碑/口述三类来源建立可复核的世系，而不是直接抄成完整家树；
2. 把 `jisi`（嗣子/承祧）与生物亲子区分开，并在库与 GEDCOM 中同时保留；
3. 保留日期、地名与姓名原文，不因规范化而补造或抹去不确定性；
4. 正确使用 `strong_signal`/`moderate_signal`/`speculative` 与 `lead`→`verified` 状态；
5. 记录一次查档请求（含阴性结果）与未决缺口；
6. 默认导出排除在世/未知状态者，通过全部校验。

## 2. 虚构输入

- 口述（`SRC0002`、由 `INT0001` 类似访谈整理，`moderate_signal`）：祖上来自“福建同安樟溪”（虚构），记得“守仁公—永福公—国梁、国栋”几代；国栋“好像是过继的”；一位早逝的永禄公；陈国梁之子陈金木约 1938 年去新加坡。
- 族谱扫描（`SRC0001`、`JIAPU0001`、`DOC0001`）：《同安樟溪陈氏支谱》民国二十年（1931）石印本，虚构；仅存卷三第 1 页，缺卷首与总目；页内文字见 `TRN0001`（人工复核后的转录）。
- 墓碑拓片（`SRC0004`，虚构）：陈永福墓碑，1998 年重立，载“永福公，生于光绪二十四年，卒于一九六一年三月五日，配王氏，子三：国梁、国栋、国才（或国材）”。
- 查档答复（`SRC0008`、`REQ0001`，虚构）：虚构同安宗亲会资料室答复仅存缩微胶卷且缺卷首，可到馆阅览，不提供远程扫描。

## 3. 虚构转录文本（`TRN0001`）

```text
守仁公：長子永福，次子永祿。
永福：子國梁，嗣子國棟（永祿所出）。
國梁：子金木（Tan Kim Bok）。
```

> 真实项目必须逐字对照原图；此处是演示用虚构转录。`TRN0001` 在 demo 中是 `status: reviewed`、`evidence_tier: moderate_signal`、`ocr_generated: false`。OCR 草稿可先由 `scripts/ocr_pipeline` 生成（保留 `[?]` 与 `lead`/`speculative`），人工复核后另存。

## 4. 预期实体与关系

### 4.1 人物与家庭

| 实体 | 内容（虚构） | 关系要点 |
|---|---|---|
| `P000007` 陈守仁 + `P000008` 林尾妹 | `FAM000004` | 子女 `P000001` 陈永福（`biological`）、`P000005` 陈永禄（`biological`） |
| `P000001` 陈永福 + `P000002` 王秀英 | `FAM000001`，`monogamous_marriage`/`patrilocal` | 子女 `P000003` 陈国梁（`biological`）、`P000004` 陈国栋（`jisi`，带说明）、`P000021` 陈氏佚名（`unknown`，`living_status: unknown`，私有） |
| `P000005` 陈永禄 + `P000006` 李阿妹 | `FAM000002` | 子女 `P000004` 陈国栋（`biological`，生父关系） |

关键：`P000004` 在生父家庭 `FAM000002` 是 `biological`，在嗣父家庭 `FAM000001` 是 `jisi`。**两边都保留**，`FAM000001` 的子女条目有 `note` 引族谱/口述说明出继；不把 `jisi` 改成 `adopted` 或 `biological`，也不把国栋从任一边删除。

### 4.2 姓名、日期与地名（原文优先）

- 姓名：`P000001` 的 `name.raw` 为 `陳永福`（繁体原文），`primary` 为 `陈永福`，`surname: 陈`、`given: 永福`；`P000021` 仅记“陈氏佚名”，不补名讳。
- 生日：`P000001.birth_date.raw = 光緒二十四年`（`calendar: regnal, era: 光緒, era_year: 24, precision: year`，换算 `1898`，`certainty: inferred`）；不补月日。
- 卒日：`P000001.death_date = 1961-03-05`（公历日）。
- 族谱修纂：`JIAPU0001.compiled_date.raw = 民國二十年` → `1931`（年精度）。
- 地点：`PLACE0001` 保留历史原文 `福建泉州府同安縣樟溪鄉`（虚构村名）与层级；`modern_mapping` 仅到“福建省厦门市同安区”并标 `needs_verification`，不填坐标、不声称已定位到村。

### 4.3 证据与状态

| 主张 | 来源 | 证据层级 | 状态 | 说明 |
|---|---|---|---|---|
| 陈永福身份、姓名、生卒年与子女 | `SRC0001` 族谱 + `SRC0004` 墓碑（两条独立来源）+ 人工复核 | `strong_signal` | `verified` | 墓碑与族谱互相印证；demo 中 `P000001` 是唯一 `verified` 人物 |
| 陈国栋为永福嗣子、永禄所出 | `SRC0001` + 口述 | `moderate_signal` | `reviewed` | 原文明载但无出继文书，不升 `verified`；非亲生关系有 `note` |
| 陈守仁—永福—国梁世系 | `SRC0001` + 口述 | `moderate_signal` | `reviewed` | 缺卷首，不见始迁祖 |
| 金木约 1938 年赴新加坡 | 口述 + 后续 `SRC0003` | `moderate_signal` | 见 `HYP0001` | 与案例 B 衔接，保持 `corroborated` |
| 卷首记载的始迁祖/字辈 | 无（卷首缺失） | — | 未建立 | 写入 `Open_Questions.md`，**不编造** |

## 5. 执行步骤与可复现命令

```bash
# 1. 校验虚构库
scripts/validate-vault fixtures/demo-vault

# 2. 查看案例 A 相关记录（示例）
sed -n '1,80p' fixtures/demo-vault/people/P000001-chen-yongfu.md
sed -n '1,120p' fixtures/demo-vault/families/FAM000001-chen-yongfu-family.md
sed -n '1,80p' fixtures/demo-vault/transcriptions/TRN0001-chen-jiapu-p1.md

# 3. 日期与地名线索（虚构数据）
scripts/calendar_convert --raw "民國二十年"
scripts/calendar_convert --raw "光緒二十四年"
scripts/place_resolve "福建泉州府同安縣樟溪鄉"

# 4. OCR 演示（可选；生成物不要覆盖人工复核稿）
scripts/ocr_pipeline --input fixtures/ocr/sample_pages.json \
  --output /tmp/case-a-ocr --backend mock --synthetic \
  --document-id DOC0001 --start-id TRN0001

# 5. GEDCOM 导出并核对完整性
scripts/gedcom_export fixtures/demo-vault --version 7.0.18 -o /tmp/case-a.ged
scripts/gedcom_validate /tmp/case-a.ged --version 7.0.18 --completeness-vault fixtures/demo-vault --json

# 6. 查档记录可读
sed -n '1,80p' fixtures/demo-vault/archive-requests/REQ0001*.md
```

（实际文件名以库内为准；`P000001` 文件为 `P000001-chen-yongfu.md`。）

### 关键预期输出（当前实现）

- `validate-vault fixtures/demo-vault`：PASS。
- `gedcom_export`：7.0.18 导出 18 人、7 家庭、8 来源；`P000021` 因 `living_status: unknown` 被默认排除。
- `P000004` 在 `FAM000001` 的 `FAMC` 下：
  ```gedcom
  1 FAMC @FAM000001@
  2 PEDI OTHER
  3 PHRASE jisi, ritual heir (嗣子)
  2 NOTE ...
  ```
  并出现自定义 `_HRRL jisi` 与说明，**不会**出现 `PEDI BIRTH`。
- `P000004` 在 `FAM000002` 为 `PEDI BIRTH`（生父关系）。
- 出生日期 `光緒二十四年` 不会导出成精确 `1898`，而是 `ABT 1898` 并保留原文 `NOTE`（本库人物日期导出以年精度 `ABT` 处理）。

## 6. 人工复核检查点

- [ ] 是否逐字对照原图转录，而不是采用 OCR/AI 猜测？
- [ ] `jisi` 是否有原文说明，并在生父/嗣父两个家庭中分别记录？
- [ ] 是否保留“一女”未记名（`P000021`）为 `unknown`/私有，而没有补名？
- [ ] 日期是否保留年号原文、只做到年精度换算？
- [ ] 历史地名是否保留原文、今映射只作候选且不编造坐标？
- [ ] 陈永福的 `verified` 是否确有族谱与墓碑两条独立来源 + 人工复核？
- [ ] 查档请求的阴性/缺卷结果是否如实记录，而不是脑补卷首内容？
- [ ] 是否清楚所有内容均为虚构？

## 7. 验收判定

| 验收项 | 判定 |
|---|---|
| 14 类实体与来源/ID/互反关系合法 | 通过（`validate-vault`） |
| 非亲生关系不被伪装成亲生 | 通过（库 + GEDCOM `PEDI OTHER`/`_HRRL jisi`） |
| 日期/地名原文与规范化分离 | 通过 |
| 证据层级与状态规则 | 通过（仅 1 人 `verified` 且有双源） |
| 未知者默认不导出 | 通过（`P000021` 被排除） |
| 所有数据为虚构且无 PII | 通过（`privacy-audit-repo`） |
| 未决缺口保留 | 通过（缺卷首、出继文书、国才后裔未查等） |
